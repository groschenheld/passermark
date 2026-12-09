# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Print route "Epson IPP (add-on)": the core's print PDF as PWG raster straight to the Epson, without a driver.

Sequence (facts found at the device with the Epson print program, Nov./Dec. 2026):
  1. Get-Printer-Attributes: is the chosen roll loaded, what media type, which PWG resolution.
  2. Validate-Job with exactly the attributes of the job. Rejected media attributes stop the print with a clear
     message (otherwise the Epson holds the job at the device). Grey refused (pure black on photo paper) ->
     process-monochrome, with a note.
  3. Rasterise into a work file (page = roll width, calibration per material), then Print-Job streamed.
     Busy (0x0506/0x0507): again every 15 s, for at most 30 minutes.
  4. Watch the job a little: held at the device (paper mismatch) -> message instead of a silent "ok".
Job attributes: no media-size (the Epson would take the job for a custom sheet and stop), media-col with the roll,
all four margins 3 mm and the media type unless it is a user paper; print-quality high, print-scaling none,
copies 1 (copies are repeated pages).
"""

from __future__ import annotations

import getpass
import os
import tempfile
import time

from . import calib, device, pwgjob
from . import ippclient as ipp

MARGIN = 300  # 1/100 mm = 3 mm, all four sides
PLAN_EDGE = 500  # 1/100 mm: plans carry 5 mm of white edge; a wider device margin cuts into the drawing
BUSY_EVERY_S = 15
BUSY_MAX_S = 30 * 60
WATCH_S = 40
WATCH_EVERY_S = 4
SEND_TIMEOUT_S = 600
CHUNK = 1 << 20
QUALITIES = (3, 4, 5)


class RouteFailed(Exception):
    """The job cannot be printed on this route; the text is meant for the user."""


def _get(job, key: str, default=None):
    if isinstance(job, dict):
        return job.get(key, default)
    return getattr(job, key, default)


def _roll_value(roll, key: str, default=None):
    if roll is None:
        return default
    if isinstance(roll, dict):
        return roll.get(key, default)
    return getattr(roll, key, default)


def _user() -> str:
    try:
        return getpass.getuser() or "passermark"
    except Exception:  # noqa: BLE001 – no user name in the environment: a neutral name is fine
        return "passermark"


def quality_of(settings: dict) -> int:
    """print-quality from the add-on settings (default 5 = high)."""
    try:
        q = int(str((settings or {}).get("quality", "5")))
    except ValueError:
        return 5
    return q if q in QUALITIES else 5


def calibration_of(settings: dict, media: str) -> dict:
    """Calibration values for the material ``media`` (row of the settings table; missing -> neutral)."""
    table = (settings or {}).get("table") or {}
    return calib.values(table.get(media) if isinstance(table, dict) else None)


class Plan:
    """Everything decided before sending: address, roll, media type, colour mode, attributes."""

    def __init__(self, api, job):
        self.api = api
        self.job = job
        tr = api.tr
        self.printer = str(_get(job, "printer", "") or "")
        try:
            dev = api.device_uri(self.printer)
        except Exception as e:  # noqa: BLE001 – the core could not find the address: message below
            api.log("device_uri failed", printer=self.printer, error=repr(e))
            dev = ""
        try:
            self.uri, self.attrs = device.reach(dev, force=True)
        except ipp.IppError as e:
            first = device.uri_for(dev)
            api.log("printer attributes failed", uri=first, error=str(e))
            raise RouteFailed(tr("Epson unter {0} nicht erreichbar: {1}").format(first, e)) from e
        if not self.uri:
            raise RouteFailed(
                tr("Keine Geräteadresse für „{0}“ gefunden – Adresse unter „Druckweg …“ eintragen.").format(
                    self.printer
                )
            )
        if not device.takes_pwg(self.attrs):
            raise RouteFailed(tr("Das Gerät nimmt kein PWG-Raster an – dieser Druckweg geht hier nicht."))
        roll = _get(job, "roll")
        self.source = str(_roll_value(roll, "device", "") or "")
        loaded = {r["source"]: r for r in device.rolls(self.attrs)}
        if not self.source.startswith("roll"):
            raise RouteFailed(tr("Keine Rolle des Geräts gewählt – Rollen neu lesen und eine Rolle wählen."))
        if self.source not in loaded:
            raise RouteFailed(tr("Rolle {0} ist am Gerät nicht eingelegt.").format(self.source))
        r = loaded[self.source]
        self.width_mm = r["width_mm"]
        want_w = float(_roll_value(roll, "width_mm", 0) or 0)
        if want_w and abs(want_w - self.width_mm) > 1.0:
            raise RouteFailed(
                tr("Auf {0} liegt jetzt eine Rolle mit {1} mm statt {2} mm – Rollen neu lesen.").format(
                    self.source, round(self.width_mm), round(want_w)
                )
            )
        self.media_type = r["media_type"]
        self.edge_tb = max(r.get("margins_tb") or [0])
        # The calibration key is always the device's paper name as the add-on reads it: rolls read by the core
        # itself carry the raw media-type ("stationery") instead of "Plain Paper".
        self.media = r["media"]
        self.roll_media = str(_roll_value(roll, "media", "") or "")
        device.remember_media(api, [self.media])
        self.gray = str(_get(job, "color", "color")) != "color"
        self.color_mode = "monochrome" if self.gray else "color"
        self.kind = str(_get(job, "kind", "plan") or "plan")
        self.crisp = self.kind != "poster"  # plans without smoothing (hard lines), posters with
        self.dpi = device.resolution(self.attrs, 600)
        st = api.settings() or {}
        self.quality = quality_of(st)
        self.calibration = calibration_of(st, self.media)
        self.title = str(_get(job, "title", "") or "Passermark")[:200]
        self.copies = max(1, int(_get(job, "copies", 1) or 1))
        self.notes: list = []

    def media_col(self) -> dict:
        """media-col: roll, margins, media type (not for a user paper) – never a media-size."""
        col = {"media-source": ipp.Kw(self.source)}
        for k in ("media-top-margin", "media-bottom-margin", "media-left-margin", "media-right-margin"):
            col[k] = MARGIN
        t = device.send_type(self.media_type)
        if t:
            col["media-type"] = ipp.Kw(t)
        return col

    def job_attrs(self) -> dict:
        """Job attributes of Validate-Job and Print-Job."""
        return {
            "copies": 1,
            "media-col": self.media_col(),
            "print-color-mode": ipp.Kw(self.color_mode),
            "print-quality": ipp.Enum(self.quality),
            "print-scaling": ipp.Kw("none"),
        }

    def op_attrs(self) -> dict:
        """Operation attributes of Validate-Job and Print-Job."""
        return {
            "requesting-user-name": _user()[:127],
            "job-name": self.title,
            "document-format": ipp.Mime(device.PWG_MIME),
        }

    def validate(self) -> list:
        """Validate-Job (with the grey fallback). -> notices [(level, text)]; raises RouteFailed on a stop."""
        tr = self.api.tr
        out = []
        if self.edge_tb > PLAN_EDGE:
            # Epson manual (Druckbereich): the menu margins top/bottom win over the job and that strip stays white.
            out.append(
                (
                    "warning",
                    tr(
                        "Der Drucker meldet für {0} oben/unten {1} mm Rand – dieser Streifen bleibt unbedruckt. "
                        "Am Gerät unter Papiereinstellung „Ränder oben/unten“ 3 mm wählen."
                    ).format(self.source, round(self.edge_tb / 100)),
                )
            )
        a = self._validate_once()
        bad = a.unsupported()
        if self.gray and "print-color-mode" in bad:
            self.color_mode = "process-monochrome"
            a = self._validate_once()
            bad = a.unsupported()
            out.append(("info", tr("Graustufen mit allen Tinten – das Papier erlaubt kein reines Schwarz.")))
        if a.status == 0x0501:  # Validate-Job unknown: go ahead
            return out
        if a.status in ipp.BUSY:
            out.append(("info", tr("Der Drucker ist gerade beschäftigt – der Auftrag wartet.")))
            return out
        if self.gray and "print-color-mode" in bad:
            raise RouteFailed(tr("Der Drucker lehnt Graustufen auf diesem Papier ab – nicht gedruckt."))
        media_bad = [n for n in bad if n.startswith("media")]
        if not a.ok or media_bad:
            names = ", ".join(bad) or a.message() or f"0x{a.status:04x}"
            raise RouteFailed(
                tr("Der Drucker lehnt die Einstellungen ab ({0}) – Rolle und Papiersorte am Gerät prüfen.").format(
                    names
                )
            )
        if bad:
            out.append(("warning", tr("Vom Drucker ersetzt: {0}").format(", ".join(bad))))
        return out

    def _validate_once(self):
        try:
            a = ipp.call(self.uri, ipp.OP_VALIDATE_JOB, self.op_attrs(), self.job_attrs(), timeout=30)
        except ipp.IppError as e:
            raise RouteFailed(self.api.tr("Epson unter {0} nicht erreichbar: {1}").format(self.uri, e)) from e
        self.api.log(
            "validate-job",
            status=f"0x{a.status:04x}",
            unsupported=a.unsupported(),
            message=a.message(),
            color_mode=self.color_mode,
            source=self.source,
            media_type=self.media_type,
        )
        return a

    def summary(self) -> dict:
        """What is sent (for the log)."""
        return {
            "uri": self.uri,
            "printer": self.printer,
            "source": self.source,
            "width_mm": self.width_mm,
            "media_type": self.media_type,
            "media": self.media,
            "roll_media": self.roll_media,
            "margins_tb_mm": self.edge_tb / 100,
            "color_mode": self.color_mode,
            "quality": self.quality,
            "dpi": self.dpi,
            "crisp": self.crisp,
            "copies": self.copies,
            "calibration": self.calibration,
        }


def _notice(api, level: str, text: str):
    cls = getattr(api, "Notice", None)
    if cls is not None:
        try:
            return cls(level, text)
        except TypeError:
            pass
    return {"level": level, "text": text}


def _result(api, ok: bool, message: str, job_id=None):
    cls = getattr(api, "RouteResult", None)
    if cls is not None:
        try:
            return cls(ok, message, job_id)
        except TypeError:
            pass
    return {"ok": ok, "message": message, "job_id": job_id}


def check(api, job) -> list:
    """Hook ``check``: Validate-Job before the print. Errors stop the print with their message."""
    try:
        plan = Plan(api, job)
        notes = plan.validate()
    except RouteFailed as e:
        api.log("check: stop", reason=str(e))
        return [_notice(api, "error", str(e))]
    api.log("check", **plan.summary())
    return [_notice(api, lvl, txt) for lvl, txt in notes]


def _wait(seconds: float, cancelled) -> bool:
    """Sleep in steps of one second; True if cancelled meanwhile."""
    end = time.time() + seconds
    while time.time() < end:
        if cancelled is not None and cancelled():
            return True
        time.sleep(min(1.0, max(0.0, end - time.time())))
    return False


def send(api, job):
    """Hook ``send``: validate, rasterise, Print-Job, watch the job. -> RouteResult."""
    tr = api.tr
    progress = _get(job, "progress")
    cancelled = _get(job, "cancelled")
    try:
        plan = Plan(api, job)
        notes = plan.validate()
    except RouteFailed as e:
        api.log("send: stop before raster", reason=str(e))
        return _result(api, False, str(e))
    api.log("send", **plan.summary())
    lut = calib.tables(plan.calibration, plan.gray)
    fd, work = tempfile.mkstemp(prefix="passermark-epson-", suffix=".pwg")
    os.close(fd)
    try:
        try:
            with open(work, "wb") as fh:
                info = pwgjob.write_pages(
                    api,
                    str(_get(job, "pdf_path")),
                    fh,
                    dpi=plan.dpi,
                    gray=plan.gray,
                    crisp=plan.crisp,
                    roll_width_mm=plan.width_mm,
                    source=plan.source,
                    media_type=device.send_type(plan.media_type),
                    quality=plan.quality,
                    lut=lut,
                    copies=plan.copies,
                    progress=(lambda f: progress(0.6 * f)) if progress else None,
                    cancelled=cancelled,
                )
        except pwgjob.Cancelled:
            api.log("cancelled while rasterising")
            return _result(api, False, tr("Abgebrochen."))
        except ValueError as e:
            api.log("raster refused", error=str(e))
            return _result(api, False, tr("Seite zu lang für die Rolle: {0}").format(e))
        api.log("raster", **info, bytes=os.path.getsize(work))
        if info.get("cut_mm", 0) > 1.0:  # up to 1 mm is the rounding down to whole points
            notes.append(
                (
                    "warning",
                    tr("Seite {0} mm breiter als die Rolle – der Rand wird abgeschnitten.").format(info["cut_mm"]),
                )
            )
        return _print(api, plan, work, notes, progress, cancelled)
    finally:
        try:
            os.unlink(work)
        except OSError:
            pass


def _print(api, plan: Plan, work: str, notes: list, progress, cancelled):
    tr = api.tr
    size = os.path.getsize(work)
    total = 4 + size * plan.copies
    sent = [0]

    def body():
        yield b"RaS2"
        for _ in range(plan.copies):
            with open(work, "rb") as f:
                while True:
                    if cancelled is not None and cancelled():
                        raise pwgjob.Cancelled()
                    b = f.read(CHUNK)
                    if not b:
                        break
                    sent[0] += len(b)
                    if progress is not None:
                        progress(0.6 + 0.4 * sent[0] / total)
                    yield b

    deadline = time.time() + BUSY_MAX_S
    while True:
        sent[0] = 0
        try:
            a = ipp.call(
                plan.uri, ipp.OP_PRINT_JOB, plan.op_attrs(), plan.job_attrs(), body=body(), timeout=SEND_TIMEOUT_S
            )
        except pwgjob.Cancelled:
            api.log("cancelled while sending")
            return _result(api, False, tr("Abgebrochen."))
        except ipp.IppError as e:
            api.log("print-job failed", error=str(e))
            return _result(api, False, tr("Senden an {0} fehlgeschlagen: {1}").format(plan.uri, e))
        api.log("print-job", status=f"0x{a.status:04x}", message=a.message(), unsupported=a.unsupported())
        if a.status in ipp.BUSY and time.time() < deadline:
            if _wait(BUSY_EVERY_S, cancelled):
                return _result(api, False, tr("Abgebrochen."))
            continue
        break
    if not a.ok:
        if a.status in ipp.BUSY:
            return _result(api, False, tr("Der Drucker war 30 Minuten lang beschäftigt – nicht gedruckt."))
        names = ", ".join(a.unsupported())
        return _result(
            api,
            False,
            tr("Der Drucker hat den Auftrag abgelehnt: {0}").format(
                (a.message() or f"0x{a.status:04x}") + (f" ({names})" if names else "")
            ),
        )
    job_id = a.first("job", "job-id")
    ok, msg = watch(api, plan.uri, job_id, cancelled)
    texts = [t for _lvl, t in notes] + ([msg] if msg else [])
    return _result(api, ok, " ".join(texts), job_id)


def watch(api, uri: str, job_id, cancelled=None, seconds: float = WATCH_S) -> tuple:
    """Watch the job at the device for a short while. -> (ok, message). Held -> not ok, with the reasons."""
    tr = api.tr
    if job_id is None:
        return True, ""
    end = time.time() + seconds
    last = {}
    while True:
        try:
            last = device.job_state(uri, job_id)
        except ipp.IppError as e:
            api.log("job state failed", job_id=job_id, error=str(e))
            return True, ""
        api.log("job state", job_id=job_id, **last)
        state = last.get("state", "")
        reasons = ", ".join(r for r in last.get("reasons", []) if r != "none")
        if state == "pending-held" or "held" in reasons:
            return False, tr(
                "Der Drucker hält den Auftrag an ({0}). Meist passen Rolle oder Papiersorte am Gerät nicht – "
                "am Gerät prüfen und den Auftrag dort fortsetzen oder abbrechen."
            ).format(reasons or state)
        if state in ("aborted", "canceled"):
            return False, tr("Der Auftrag wurde am Drucker abgebrochen ({0}).").format(reasons or state)
        if state in ("processing", "completed"):
            return True, ""
        if time.time() >= end:
            return True, ""
        if _wait(WATCH_EVERY_S, cancelled):
            return True, ""
