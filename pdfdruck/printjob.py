# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Build and send a print job â shared by the print dialog and right-click printing."""

from __future__ import annotations

import logging
import os
import re
import shutil
import subprocess
import tempfile

from . import calib, colorconv, config, layout, printers, printroute
from .l10n import tr

log = logging.getLogger(__name__)


def make_plans(sizes, pages, sheet, settings: layout.LayoutSettings, reverse: bool = False, trims=None, bleeds=None):
    """Plan the sheets for a print job; for booklets ``reverse`` reverses the order of the sheets."""
    plans = layout.plan(sizes, pages, sheet, settings, trims, bleeds)
    if settings.handling == "booklet" and reverse:  # for booklets, reverse the sheets
        step = 2 if settings.booklet_sides == "both" else 1
        groups = [plans[i : i + step] for i in range(0, len(plans), step)]
        plans = [p for g in reversed(groups) for p in g]
    return plans


def apply_borderless(caps, values: dict, settings: layout.LayoutSettings):
    """Reconcile borderless: the switch in the layout switches the device (paper variant/option/IPP); if borderless
    paper is already chosen, the layout counts as borderless. -> (values, layout). Error if it is not possible.
    """
    import dataclasses

    if caps is None or caps.backend == "pdf":
        return values, settings
    if settings.borderless and not caps.is_borderless(values):
        values, ok = caps.set_borderless(values, True)
        if not ok:
            raise RuntimeError(
                tr(
                    "Randlos geht mit diesem Drucker bzw. Papierformat nicht – "
                    "anderes Format wählen oder „Randlos“ ausschalten."
                )
            )
    elif not settings.borderless and caps.is_borderless(values):
        settings = dataclasses.replace(settings, borderless=True)
    return values, settings


def short_edge_choice(caps: printers.PrinterCaps):
    """(option name, value) for duplex on the short edge â or None."""
    key = caps.roles.get("duplex") if caps else None
    if not key:
        return None
    rx = re.compile(r"tumble|short|kurz", re.I)
    for c in caps.options[key].choices:
        both = c.value + " " + c.text
        if rx.search(both) and not re.search(r"no\s*tumble", both, re.I):
            return key, c.value
    return None


def resolve_tray(session, printer: str, values: dict, weight: int = 0, live: bool = True):
    """Apply automatic tray selection (if stored and active for the printer).
    Returns (values, hint, warning). values is not modified but copied.
    """
    from . import trays

    pc = session.cfg.get("printers", {}).get(printer, {})
    tl = trays.trays_of(pc)
    if not tl or not pc.get("tray_auto", True):
        return values, "", False
    caps = session.caps_for(printer)
    skey, mkey, pkey = caps.roles.get("source"), caps.roles.get("mediatype"), caps.roles.get("pagesize")
    if not skey or not pkey:
        return values, "", False
    st = trays.live_status(pc.get("tray_host", ""), force=True) if (live and pc.get("tray_live")) else None
    labels = {c.value: c.text for c in caps.options[skey].choices}
    p = trays.pick(tl, values.get(pkey, ""), weight, st, labels)
    out = dict(values)
    if p.tray:
        out[skey] = p.tray.slot
        if p.tray.media and mkey:
            out[mkey] = p.tray.media
    return out, p.note, p.warn


def step2_values(caps: printers.PrinterCaps, values: dict, settings: layout.LayoutSettings) -> dict:
    """Step and repeat with step 2: paper = target size from step 2 (not the imposition sheet from step 1).
    The size from the device list, otherwise the driver's size with these measures. Unchanged without step 2.
    ValueError if the printer does not have the target size.
    """
    if not layout.is_step2(settings) or caps.backend == "pdf":
        return values
    key = caps.roles.get("pagesize")
    if not key or key not in caps.options:
        return values
    out = dict(values)
    fmt = getattr(settings, "sr2_format", "") or ""
    if fmt and fmt != "custom" and fmt in {c.value for c in caps.options[key].choices}:
        out[key] = fmt
        return out
    w, h = settings.sr2_w_mm * layout.MM, settings.sr2_h_mm * layout.MM
    v = printers.find_paper(caps, w, h)
    if v is None:
        raise ValueError(
            tr(
                "Schritt 2: Zielformat {0:g} × {1:g} mm gibt es bei {2} nicht – bitte ein Format aus "
                "der Liste des Druckers wählen."
            ).format(settings.sr2_w_mm, settings.sr2_h_mm, caps.name)
        )
    out[key] = v
    return out


def default_printer(session) -> str | None:
    """Printer to use when none is chosen: the session's, otherwise the configured or system default."""
    if session.printer:
        return session.printer
    try:
        plist = printers.list_printers()
    except Exception:  # noqa: BLE001 – printer/driver query: works without the value
        return None
    return next((p.name for p in plist if p.is_default), plist[0].name if plist else None)


class _Timing:
    """Seconds per part of sending (1.21.7, for druck-vorschau.log): vorbereiten, setzen, speichern, farbe, treiber.
    ``into`` None: nothing is measured."""

    def __init__(self, into: dict | None):
        self.into = into

    def __call__(self, name: str):
        import contextlib
        import time

        @contextlib.contextmanager
        def cm():
            t0 = time.monotonic()
            try:
                yield
            finally:
                if self.into is not None:
                    self.into[name] = round(self.into.get(name, 0.0) + time.monotonic() - t0, 2)

        return cm()


def submit_document(
    doc,
    title: str,
    session,
    printer: str,
    pages: list[int],
    settings: layout.LayoutSettings,
    copies: int = 1,
    collate: bool = True,
    reverse: bool = False,
    values: dict | None = None,
    manip=None,
    file: str | None = None,
    timing: dict | None = None,
) -> int:
    """Impose, optional color conversion, assemble the options, send to CUPS.
    values: paper = imposition sheet (step 1). With step 2 the paper is set to the target size here.
    file: source file for the print log (if switched on).
    timing: receives the seconds per part (vorbereiten, setzen, speichern, farbe, treiber) – the print dialog
    writes them to druck-vorschau.log (1.21.7).
    """
    from . import printlog

    if printer == printers.PDF_TARGET or not printlog.enabled(session.cfg):
        return _submit(
            doc, title, session, printer, pages, settings, copies, collate, reverse, values, manip, {}, timing
        )
    caps = session.caps_for(printer)
    vals = dict(values if values is not None else session.values_for(printer))
    info = {}
    try:
        jid = _submit(
            doc, title, session, printer, pages, settings, copies, collate, reverse, values, manip, info, timing
        )
    except Exception as e:
        printlog.write(
            printlog.build(
                caps,
                printer,
                file,
                title,
                pages,
                settings,
                info.get("values") or vals,
                copies,
                collate,
                reverse,
                session.color_for(printer),
                None,
                error=str(e),
                sheet_mm=info.get("sheet_mm"),
                out_pages=info.get("out_pages"),
            ),
            session.cfg,
        )
        raise
    rec = printlog.build(
        caps,
        printer,
        file,
        title,
        pages,
        settings,
        info.get("values") or vals,
        copies,
        collate,
        reverse,
        session.color_for(printer),
        jid,
        sheet_mm=info.get("sheet_mm"),
        out_pages=info.get("out_pages"),
    )
    rec["job"]["sent"] = info.get("sent")
    printlog.write(rec, session.cfg)
    return jid


def _submit(
    doc, title, session, printer, pages, settings, copies, collate, reverse, values, manip, info: dict, timing=None
) -> int:
    part = _Timing(timing)
    with part("vorbereiten"):
        prep = _prepare(doc, session, printer, pages, settings, reverse, values, manip)
    doc, src_doc, caps, values, settings, sheet, plans, step2 = prep

    def imposed():
        with part("setzen"):
            if step2:
                t = layout.step2_sheet(settings)
                info["sheet_mm"] = [round(t.width / layout.MM, 1), round(t.height / layout.MM, 1)]
                return layout.impose_step2(doc, sheet, plans, settings)
            info["sheet_mm"] = [round(sheet.width / layout.MM, 1), round(sheet.height / layout.MM, 1)]
            return layout.impose_with(doc, sheet, plans, settings)

    return _submit_imposed(
        doc, src_doc, caps, values, plans, imposed, title, session, printer, copies, collate, info, part
    )


def _prepare(doc, session, printer, pages, settings, reverse, values, manip):
    """Flatten, optional manipulation, booklet spreads, sheets: everything before imposing."""
    caps = session.caps_for(printer)
    if values is None:
        values = session.values_for(printer)
    values, settings = apply_borderless(caps, values, settings)
    flat = layout.flattened(doc)  # form values/comments onto the sheet as well
    if (
        manip is not None and manip.active
    ):  # only on explicit request any more (e.g. scripts)  # document manipulation: crop, CMYK
        from . import pdfmanip

        changed, _notes = pdfmanip.apply(flat, manip)
        if flat is not doc:
            flat.close()
        flat = changed
    src_doc = doc
    doc = flat
    spread_from = None
    if layout.is_booklet_spreads(settings):
        spread_from = settings
        # booklet as printer's spreads: first build the opened spreads, then impose them with the step-and-repeat logic
        spreads, pages, settings, _notes = layout.spread_source(doc, pages, settings, layout.page_trims(doc))
        if doc is not src_doc:
            doc.close()
        doc = flat = spreads
        reverse = False
    w, h, ia = caps.sheet_for(values)
    if caps.backend == "pdf" and values.get("PageSize") == "DOC" and pages:
        w, h = doc.get_page_size(pages[0])
        ia = None
    sheet = layout.Sheet(w, h, ia)
    sizes = [doc.get_page_size(i) for i in range(len(doc))]
    plans = make_plans(sizes, pages, sheet, settings, reverse, layout.page_trims(doc), layout.page_doc_bleeds(doc))
    if spread_from is not None:
        layout.mark_spread_duplex(plans, spread_from)
    if not plans:
        raise RuntimeError(tr("Nichts zu drucken (Seiten-/Bogenbereich leer?)"))
    step2 = layout.is_step2(settings)
    if step2:  # step and repeat with step 2: both steps as when saving,
        values = step2_values(caps, values, settings)  # paper = target size from step 2
    return doc, src_doc, caps, values, settings, sheet, plans, step2


def _submit_imposed(doc, src_doc, caps, values, plans, imposed, title, session, printer, copies, collate, info, part):
    if caps.backend == "pdf":  # Save as PDF: unchanged, without a color profile
        try:
            out = imposed()
            dst = values["__out__"]
            pw = values.get("__password__")
            if pw:  # first unencrypted into the cache, then protected to the destination
                tmpd = tempfile.mkdtemp(prefix="pdfdruck-")
                try:
                    plain = os.path.join(tmpd, "plain.pdf")
                    out.save(plain)
                    out.close()
                    from .repair import encrypt_file

                    part = dst + ".part"
                    encrypt_file(plain, part, pw)
                    os.replace(part, dst)
                finally:
                    shutil.rmtree(tmpd, ignore_errors=True)
            else:
                with part("speichern"):
                    out.save(dst)
                out.close()
        finally:
            if doc is not src_doc:
                doc.close()
        return 0
    tmp = tempfile.mkdtemp(prefix="pdfdruck-", dir=os.environ.get("XDG_RUNTIME_DIR") or None)
    try:
        job = os.path.join(tmp, "job.pdf")
        out = imposed()
        info["out_pages"] = len(out)  # pages of the sent file per copy (print log)
        with part("speichern"):
            out.save(job)
        out.close()
        job_values = dict(values)
        if any(p.duplex_short for p in plans):
            dc = short_edge_choice(caps)
            if dc:
                job_values[dc[0]] = dc[1]
        info["values"] = job_values
        sent = info["sent"] = {}
        return send_prepared(session, printer, caps, job, title, job_values, copies, collate, sent, timing=part.into)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        if doc is not src_doc:
            doc.close()


def media_text(caps, values: dict) -> str:
    """Media type of the job as the driver shows it (print condition, calib.py)."""
    key = (getattr(caps, "roles", None) or {}).get("mediatype")
    if not key:
        return ""
    v = (values or {}).get(key)
    opt = (getattr(caps, "options", None) or {}).get(key)
    if v is None and opt is not None:
        v = opt.default
    if v is None:
        return ""
    for c in getattr(opt, "choices", None) or []:
        if str(c.value) == str(v):
            return c.text or str(v)
    return str(v)


def print_condition(printer: str, caps, values: dict):
    """Print condition of a normal print: printer, media type of the driver, colour or grey."""
    return calib.condition(printer, media_text(caps, values), printers.wants_gray(caps, values))


def adjustment(session, printer: str, caps, values: dict, quick: dict | None = None) -> str:
    """Job value calib.ADJUST_KEY: fine and measured correction of the print condition + quick adjustment
    ("" = nothing)."""
    try:
        c = print_condition(printer, caps, values)
        return calib.encode_lut(calib.lut_for(c, getattr(session, "cfg", None), quick or {}))
    except Exception:  # noqa: BLE001 – no calibration readable: print unchanged
        return ""


def adjust_possible(session, printer: str, caps) -> tuple[bool, str]:
    """Can a calibration curve work on the way this printer prints? (calib.py) -> (yes, reason if not).
    Only where Passermark makes the pixels itself: Windows in raster mode. A PDF to CUPS/IPP/LPR stays as it is."""
    if caps is None:
        return False, tr("Ausgabe-Ordner: Die Datei bleibt unverändert.")
    route = printroute.route_for(getattr(session, "cfg", {}) or {}, printer)
    if route.direct:
        return False, tr("Direktdruck: Das PDF geht unverändert ans Gerät – keine Anpassung möglich.")
    if caps.backend == "win":
        from .printers_win import print_settings

        mode = print_settings(printer)[0]
        if mode in ("auto", "raster", "raster_jpeg"):
            return True, ""
        return False, tr(
            "Windows-Druckmethode „{0}“: Passermark rastert nicht selbst – Anpassung nur mit der Methode Raster "
            "(Druckmethode im Druckdialog)."
        ).format(mode)
    return False, tr(
        "Das PDF geht unverändert an den Treiber – eine Kurve lässt sich hier nicht anbringen (kommt mit dem "
        "eigenen Profil)."
    )


def send_prepared(
    session,
    printer: str,
    caps,
    job: str,
    title: str,
    values: dict,
    copies: int = 1,
    collate: bool = True,
    sent: dict | None = None,
    timing: dict | None = None,
) -> int:
    """Send a fully imposed PDF: colour profile of the printer (admin), all driver options, copies.
    Shared by normal printing and plan printing. sent: receives the options that were sent.
    timing: receives the seconds for "farbe" (profile conversion) and "treiber" (handing over).
    """
    part = _Timing(timing)
    opts = caps.job_options(values)
    if sent is not None:
        sent.clear()
    pid, intent = session.color_for(printer)
    prof = config.profile_by_id(session.cfg, pid) if pid else None
    tmp = tempfile.mkdtemp(prefix="pdfdruck-", dir=os.environ.get("XDG_RUNTIME_DIR") or None)
    try:
        if prof:
            conv = os.path.join(tmp, "job-icc.pdf")
            with part("farbe"):
                colorconv.convert(job, conv, prof["file"], intent, bool(prof.get("bpc", True)))
            job = conv
            opts.update({k: str(v) for k, v in (prof.get("driver_options") or {}).items()})
        if values.get(printers.COLOR_OFF_KEY) == "1" and caps.backend != "win":  # Windows: DEVMODE (printers_win)
            off = printers.color_off_option(caps)
            if off:
                opts[off[0]] = off[1]
        if caps.backend == "win" and calib.ADJUST_KEY not in values:  # normal printing: fine correction (1.21.5)
            adj = adjustment(session, printer, caps, values)
            if adj:
                values = dict(values, **{calib.ADJUST_KEY: adj})
        route = printroute.route_for(session.cfg, printer)
        if route.direct:  # set up for this printer: straight to the device – no driver, no silent fallback
            gray = printers.wants_gray(caps, values)
            with part("treiber"):
                return _send_direct(route, printer, job, title, copies, sent, gray)
        if caps.backend == "win":  # Windows: via GDI to the vendor driver
            from .printers_win import print_pdf

            if sent is not None:
                sent.update(opts)
                if values.get(printers.COLOR_OFF_KEY) == "1":
                    sent["ICMMethod"] = "none"
            with part("treiber"):
                return print_pdf(printer, job, title, values, copies, collate)
        opts.update(
            {
                "copies": str(copies),
                "collate": "true" if collate else "false",
                "multiple-document-handling": "separate-documents-collated-copies"
                if collate
                else "separate-documents-uncollated-copies",
                # The PDF is already imposed exactly onto the sheet:
                "print-scaling": "none",
                "fit-to-page": "false",
                "number-up": "1",
            }
        )
        if sent is not None:
            sent.update(opts)
        with part("treiber"):
            return printers.submit(printer, job, title, opts)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


DIRECT_LOG = "druck-direkt.log"
DIRECT_LOG_LINES = 200


def _log_direct(entry: dict):
    """Every direct job briefly in druck-direkt.log (log folder, the last 200) – like druck-windows.log; nothing if
    the error logs are switched off."""
    import datetime
    import json

    try:
        from . import crashlog

        if not crashlog.enabled():
            return
        d = crashlog.log_dir()
        os.makedirs(d, exist_ok=True)
        p = os.path.join(d, DIRECT_LOG)
        lines = []
        if os.path.exists(p):
            with open(p, encoding="utf-8", errors="replace") as f:
                lines = f.read().splitlines()[-(DIRECT_LOG_LINES - 1) :]
        stamp = datetime.datetime.now().isoformat(timespec="seconds")
        lines.append(f"{stamp} {json.dumps(entry, ensure_ascii=False, default=str)}")
        with open(p, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    except Exception:  # noqa: BLE001 – the log must never stop a print
        pass


def _send_direct(route, printer: str, job: str, title: str, copies: int, sent, gray=False):
    """Direct route (IPP/LPR/port 9100): the finished PDF (or PWG raster over IPP), copies, grey.
    LPR and port 9100 cannot ask the device for grey: there the PDF itself is made grey first (Ghostscript) – grey
    never prints in colour. Without Ghostscript the job stops instead of going out in colour (1.21.2)."""
    media = printroute.page_mm(job)
    entry = {"printer": printer, "route": route.uri, "format": route.fmt or "auto", "media_mm": media}
    tmp = None
    try:
        if gray and route.kind in ("lpr", "raw"):
            tmp = tempfile.mkdtemp(prefix="pdfdruck-gray-", dir=os.environ.get("XDG_RUNTIME_DIR") or None)
            grey = os.path.join(tmp, "job-gray.pdf")
            try:
                colorconv.to_gray(job, grey)
            except (OSError, RuntimeError, subprocess.SubprocessError) as e:
                _log_direct(dict(entry, gray=True, error=str(e)[:300]))
                raise RuntimeError(
                    tr(
                        "Graustufen über {0}: Die Datei ließ sich nicht in Graustufen umwandeln – nicht gesendet ({1})"
                    ).format(route.uri, e)
                ) from e
            job = grey
            entry["gray_pdf"] = True
        entry.update(gray=gray, copies=copies, bytes=os.path.getsize(job))
        try:
            res = printroute.send(route, job, title, copies, media, "", gray)
        except printroute.RouteError as e:
            log.warning("Direktdruck %s → %s fehlgeschlagen: %s", printer, route.uri, e)
            _log_direct(dict(entry, error=str(e)[:300]))
            raise RuntimeError(tr("Direktdruck an {0} fehlgeschlagen: {1}").format(route.uri, e)) from e
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
    _log_direct(dict(entry, answer=res))
    if sent is not None:
        sent.clear()
        sent.update({"__route__": route.uri, "copies": str(copies)})
        if media:
            sent["media-size"] = f"{media[0]}x{media[1]}mm"
    jid = res.get("id")
    try:
        return int(jid)
    except (TypeError, ValueError):
        return 0


def print_file(path: str, session, password: str | None = None) -> tuple[str, int]:
    """Right-click printing: the whole file with the current session or admin defaults."""
    import pypdfium2 as pdfium

    from . import images

    printer = default_printer(session)
    if not printer:
        raise RuntimeError(tr("Kein Drucker eingerichtet."))
    if images.is_image(path):
        doc = images.images_to_document([path], float(session.cfg.get("image_default_dpi", 96)))
    else:
        doc = pdfium.PdfDocument(path, password=password)
    try:
        s = session.layout
        rev = session.reverse and s.handling != "booklet"
        pages = layout.select_pages(len(doc), "", session.subset, rev)
        vals, _note, _warn = resolve_tray(
            session, printer, session.values_for(printer), getattr(session, "weights", {}).get(printer, 0)
        )
        from . import printlog

        with printlog.source("rightclick"):
            jid = submit_document(
                doc,
                os.path.basename(path),
                session,
                printer,
                pages,
                s,
                session.copies,
                session.collate,
                session.reverse,
                values=vals,
                file=path,
            )
        return printer, jid
    finally:
        doc.close()
