# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Calibration per print condition (1.21.5, step 1 of the specification ``kalibrierung-spezifikation``).

A *print condition* is device + material + mode (colour/grey): the same paper on two devices are two conditions, the
same paper on another roll is the same condition. Per condition Passermark keeps:
  * the state (none yet; measuring and correcting follow in 1.21.6),
  * a fine correction – brightness, contrast, colour temperature – saved from the quick adjustment.

The quick adjustment for ONE print (print dialog, plan/poster) adds to the fine correction and is not kept.
Both become tone curves (lookup tables); rules (taken over from the Epson add-on):
  * all values 0 -> no table at all, the pixels go out untouched (no colour change unasked);
  * paper white (255) and full black (0) never move;
  * every curve rises (no tone reversals);
  * grey only gets brightness and contrast – colour temperature would tint it.
Curves only work where Passermark makes the pixels itself: add-on routes that render through the core
(``add_route(…, calibrate=True)``) and Windows printing in raster mode. A PDF that goes to the device as it is
(CUPS, LPR, IPP with PDF) cannot get a curve – that needs a profile (step 2).

Storage – one JSON file per condition, without admin rights:
  1. the folder set in the administration (``calibration_dir``, e.g. a network share for several PCs),
  2. the shared print folder: ``kalibrierung`` (``shared.py``),
  3. otherwise the user's own settings folder ("only for you").
Writing is atomic (temporary file, then rename); ``rev`` notices when someone else saved in between.
"""

from __future__ import annotations

import contextlib
import contextvars
import datetime
import hashlib
import json
import os
import re
import tempfile
from dataclasses import dataclass

import numpy as np

from .l10n import tr

KEYS = ("brightness", "contrast", "temperature")
LIMIT = 50
SUB = "kalibrierung"
ADJUST_KEY = "__pm_adjust__"  # job value: "brightness,contrast,temperature,gray" for raster paths (printers_win)
MODES = ("color", "gray")


# --------------------------------------------------------------------------- #
# values and curves
# --------------------------------------------------------------------------- #
def _clamp(v) -> float:
    try:
        f = float(v)
    except (TypeError, ValueError):
        return 0.0
    if f != f:  # NaN
        return 0.0
    return max(-LIMIT, min(LIMIT, f))


def values(entry) -> dict:
    """Clean values from a dict (missing or broken -> 0)."""
    e = entry if isinstance(entry, dict) else {}
    return {k: _clamp(e.get(k, 0)) for k in KEYS}


def combine(*parts) -> dict:
    """Sum of several sets of values (fine correction + quick adjustment), each value within ±50."""
    out = dict.fromkeys(KEYS, 0.0)
    for p in parts:
        v = values(p)
        for k in KEYS:
            out[k] = _clamp(out[k] + v[k])
    return out


def is_neutral(v: dict, gray: bool) -> bool:
    """Whether the values change nothing for this job (temperature does not count for grey)."""
    keys = ("brightness", "contrast") if gray else KEYS
    return all(abs(values(v)[k]) < 1e-9 for k in keys)


def _curve(x: np.ndarray, brightness: float, contrast: float) -> np.ndarray:
    """Tone curve on 0..1: contrast as a sine S-curve, brightness as a gamma; 0 and 1 stay fixed."""
    k = 0.8 * contrast / LIMIT  # |k| < 1 keeps the curve rising
    y = x - k * np.sin(2.0 * np.pi * x) / (2.0 * np.pi)
    g = 2.0 ** (-brightness / LIMIT)  # +50 -> gamma 0.5 (lighter), -50 -> gamma 2 (darker)
    return np.clip(y, 0.0, 1.0) ** g


def _to_lut(y: np.ndarray) -> np.ndarray:
    lut = np.clip(np.round(y * 255.0), 0, 255).astype(np.uint8)
    lut[0], lut[255] = 0, 255
    return np.maximum.accumulate(lut)  # rising, also after rounding


def tables(v: dict, gray: bool):
    """Lookup tables for the job: None (neutral), shape (256,) for grey, (3, 256) for RGB."""
    v = values(v)
    if is_neutral(v, gray):
        return None
    x = np.arange(256, dtype=np.float64) / 255.0
    base = _curve(x, v["brightness"], v["contrast"])
    if gray:
        return _to_lut(base)
    t = 0.25 * v["temperature"] / LIMIT  # per-channel gamma: warm = red up, blue down
    return np.stack([_to_lut(base ** (2.0**-t)), _to_lut(base), _to_lut(base ** (2.0**t))])


def apply(band: np.ndarray, lut) -> np.ndarray:
    """Apply the tables to a strip (rows, width, 1 or 3) uint8; lut None -> the strip unchanged. A grey table on an
    RGB strip works on every channel, an RGB table on a grey strip uses its middle (green) curve."""
    if lut is None:
        return band
    if lut.ndim == 1:
        return lut[band]
    if band.ndim == 2 or band.shape[-1] == 1:
        return lut[1][band]
    out = np.empty_like(band)
    for c in range(min(3, band.shape[2])):
        out[..., c] = lut[c][band[..., c]]
    if band.shape[2] > 3:
        out[..., 3:] = band[..., 3:]
    return out


def apply_pil(img, lut):
    """The same for a PIL picture (L or RGB) – Windows raster printing."""
    if lut is None:
        return img
    if img.mode == "L":
        return img.point(list(lut if lut.ndim == 1 else lut[1]))
    rgb = img.convert("RGB")
    flat = list(lut) * 3 if lut.ndim == 1 else [int(x) for c in range(3) for x in lut[c]]
    return rgb.point(flat)


def encode(v: dict, gray: bool) -> str:
    """Values as job value (ADJUST_KEY): "" when neutral."""
    v = values(v)
    if is_neutral(v, gray):
        return ""
    return ",".join(f"{v[k]:g}" for k in KEYS) + ("," + ("1" if gray else "0"))


def decode(text: str):
    """Job value -> (values, gray) or None."""
    try:
        parts = [p.strip() for p in str(text or "").split(",")]
        if len(parts) != 4:
            return None
        v = values(dict(zip(KEYS, parts[:3], strict=True)))
        return v, parts[3] == "1"
    except (TypeError, ValueError):
        return None


# The core renders for an add-on route that asked for it (add_route(…, calibrate=True)): run_route sets the
# tables here, api.raster.render_bands applies them to every strip of this job.
_ACTIVE = contextvars.ContextVar("passermark_calibration", default=None)


@contextlib.contextmanager
def active(lut):
    """Use ``lut`` for api.raster.render_bands within this block (one add-on job)."""
    token = _ACTIVE.set(lut)
    try:
        yield
    finally:
        _ACTIVE.reset(token)


def current():
    """The tables of the add-on job being printed right now (None outside one)."""
    return _ACTIVE.get()


# --------------------------------------------------------------------------- #
# print conditions
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class Condition:
    """One print condition: printer + material + colour/grey."""

    printer: str
    media: str = ""  # material/media name as the device or the driver says it ("" = as set)
    mode: str = "color"  # color | gray

    def key(self) -> str:
        """File name: readable part + short hash (same printer/material always the same file)."""
        mode = self.mode if self.mode in MODES else "color"
        raw = f"{self.printer}\x1f{self.media}\x1f{mode}"
        slug = re.sub(r"[^A-Za-z0-9]+", "-", f"{self.printer}-{self.media or 'standard'}-{mode}").strip("-")[:60]
        return f"{slug}-{hashlib.sha1(raw.encode('utf-8')).hexdigest()[:10]}"

    def label(self) -> str:
        """ "Printer · material · colour" for the user."""
        mode = tr("Graustufen") if self.mode == "gray" else tr("Farbe")
        return f"{self.printer} · {self.media or tr('Material wie eingestellt')} · {mode}"


def condition(printer: str, media: str = "", gray: bool = False) -> Condition:
    """Condition from the printer, the media name and colour/grey."""
    return Condition(str(printer or ""), str(media or "").strip(), "gray" if gray else "color")


class ConflictError(RuntimeError):
    """Someone else saved this condition in the meantime."""


def _user_dir() -> str:
    from . import l10n

    return os.path.join(os.path.dirname(l10n._settings_file()), SUB)


def store(cfg: dict | None = None) -> tuple[str, str]:
    """(folder, kind) where conditions are kept: kind = admin | shared | user."""
    cfg = cfg if isinstance(cfg, dict) else {}
    d = str(cfg.get("calibration_dir") or "").strip()
    if d and os.path.isdir(d) and os.access(d, os.W_OK):
        return d, "admin"
    try:
        from . import shared

        p = shared.path(SUB)
        if os.path.isdir(p) and os.access(p, os.W_OK):
            return p, "shared"
    except Exception:  # noqa: BLE001 – no shared folder: the user's own one
        pass
    return _user_dir(), "user"


def store_text(cfg: dict | None = None) -> str:
    """Where the conditions are kept, as a sentence for the user."""
    d, kind = store(cfg)
    if kind == "user":
        return tr("Nur für dich gespeichert ({0}) – für alle: gemeinsamen Druckordner einrichten.").format(d)
    return tr("Für alle gespeichert ({0}).").format(d)


def _path(c: Condition, cfg=None) -> str:
    return os.path.join(store(cfg)[0], c.key() + ".json")


def load(c: Condition, cfg=None) -> dict:
    """The saved entry of the condition – or a new, neutral one (rev 0)."""
    base = {"printer": c.printer, "media": c.media, "mode": c.mode, "state": "none", "fine": values({}), "rev": 0}
    try:
        with open(_path(c, cfg), encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return base
    if not isinstance(d, dict):
        return base
    base.update({k: v for k, v in d.items() if k not in ("printer", "media", "mode")})
    base["fine"] = values(base.get("fine"))
    try:
        base["rev"] = int(base.get("rev") or 0)
    except (TypeError, ValueError):
        base["rev"] = 0
    return base


def save(c: Condition, entry: dict, cfg=None, expect_rev: int | None = None) -> dict:
    """Write the entry atomically; expect_rev = rev that was read – another value on disk -> ConflictError."""
    path = _path(c, cfg)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    now = load(c, cfg)
    if expect_rev is not None and now["rev"] != expect_rev:
        raise ConflictError(tr("Die Kalibrierung „{0}“ wurde inzwischen woanders gespeichert.").format(c.label()))
    out = dict(entry)
    out.update(printer=c.printer, media=c.media, mode=c.mode, fine=values(entry.get("fine")))
    out["rev"] = now["rev"] + 1
    out["updated"] = datetime.datetime.now().astimezone().replace(microsecond=0).isoformat()
    fd, tmp = tempfile.mkstemp(prefix=".cal-", suffix=".json", dir=os.path.dirname(path))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=1)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return out


def save_fine(c: Condition, fine: dict, cfg=None) -> dict:
    """Keep ``fine`` as the fine correction of the condition (quick adjustment "save for this material")."""
    e = load(c, cfg)
    e["fine"] = values(fine)
    return save(c, e, cfg, expect_rev=e["rev"])


def all_conditions(cfg=None) -> list[dict]:
    """Every saved condition of the current store (for the overview)."""
    d = store(cfg)[0]
    out = []
    try:
        names = sorted(os.listdir(d))
    except OSError:
        return []
    for n in names:
        if not n.endswith(".json") or n.startswith("."):
            continue
        try:
            with open(os.path.join(d, n), encoding="utf-8") as f:
                e = json.load(f)
            if isinstance(e, dict) and e.get("printer"):
                out.append(e)
        except (OSError, ValueError):
            continue
    return out


def fine_for(c: Condition, cfg=None, migrate=None) -> dict:
    """The fine correction of the condition. If nothing is saved yet, ``migrate()`` may supply values taken over
    once from elsewhere (the Epson add-on's table) – they are saved then, so it happens only once."""
    e = load(c, cfg)
    if e["rev"] == 0 and migrate is not None:
        try:
            old = migrate()
        except Exception:  # noqa: BLE001 – nothing to take over
            old = None
        if old and not is_neutral(old, c.mode == "gray"):
            e["fine"] = values(old)
            e["migrated"] = True
            try:
                save(c, e, cfg, expect_rev=0)
            except (OSError, ConflictError):
                pass
    return e["fine"]
