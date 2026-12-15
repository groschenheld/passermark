# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Calibration with strip test charts (1.21.6): patches, measuring, check against a reference, correction curves.

The chart comes from ArgyllCMS (argyll.py): Passermark's structured patches (grey wedge, ramps of the three
channels, red/green/blue) plus an even spread from targen, laid out by printtarg for the instrument – quick about 250
patches, full about 950; grey mode about 50 / 100. Printed in device values (no
profile), measured strip by strip with chartread, or read from a CGATS file (patches matched by SAMPLE_ID, otherwise
by device values).

Checking: the first measurement of a print condition becomes its *reference* (the state it should keep). Later
measurements are compared with it (ΔE 2000): mean, maximum, grey balance → "passt" / "nachziehen" /
"neu kalibrieren". Correcting: per channel the measured strength (distance to the measured paper white) along the
ramps is brought back to that of the reference – a rising curve per channel (grey: one). Only where Passermark makes
the pixels (calib.py); elsewhere the advice is to calibrate the device.
"""

from __future__ import annotations

import datetime
import math

import numpy as np

from . import argyll, colorlab
from .l10n import tr

PASS_MEAN, PASS_MAX = 2.0, 4.0  # ΔE 2000 against the reference
REDO_MEAN = 4.0


def classify(dev) -> str:
    """Kind of a patch from its device values: white, k (grey), c/m/y (one channel lowered), red/green/blue, mix."""
    if len(dev) == 1:
        return "white" if dev[0] >= 255 else "k"
    r, g, b = dev
    if r == g == b:
        return "white" if r >= 255 else "k"
    if g == b == 255:
        return "c"
    if r == b == 255:
        return "m"
    if r == g == 255:
        return "y"
    if r == 255 and g == b:
        return "red"
    if g == 255 and r == b:
        return "green"
    if b == 255 and r == g:
        return "blue"
    return "mix"


def patches(chart: dict | None) -> list[dict]:
    """The patches of a chart entry (argyll.make_chart): [{"id", "loc", "kind", "dev"}] in the order of the set."""
    if not chart or not chart.get("ti1"):
        return []
    fields, rows = argyll.first_table(chart["ti1"])
    if "SAMPLE_ID" not in fields:
        return []
    devf = argyll.device_fields(fields)
    ii, di = fields.index("SAMPLE_ID"), [fields.index(f) for f in devf]
    locs = argyll.locations(chart.get("ti2") or "")
    out = []
    for r in rows:
        if len(r) < len(fields):
            continue
        dev = argyll.dev_of(r[i] for i in di)
        out.append({"id": r[ii], "loc": locs.get(r[ii], ""), "kind": classify(dev), "dev": dev})
    return out


def tolerance(pts: list) -> int:
    """How many patches may be missing for a measurement to count as complete."""
    return max(2, len(pts) // 50)


def complete(pts: list, labs: dict) -> bool:
    """Enough patches measured?"""
    return bool(pts) and len(labs) >= len(pts) - tolerance(pts)


def describe(chart: dict | None) -> str:
    """One line about the chart: patches, strips, pages, instrument, paper, date."""
    if not chart:
        return tr("Noch kein Testsatz angelegt.")
    when = str(chart.get("created") or "")
    try:
        when = datetime.date.fromisoformat(when[:10]).strftime("%d.%m.%Y")
    except ValueError:
        pass
    return tr("{0}: {1} Felder, {2} Streifen auf {3} Seite(n) · Messgerät {4} · {5} · angelegt am {6}").format(
        tr("Voll") if chart.get("size") == "full" else tr("Schnell"),
        chart.get("patches", "?"),
        chart.get("strips", "?"),
        chart.get("pages", "?"),
        chart.get("instrument", "?"),
        chart.get("paper", "?"),
        when or "?",
    )


# --------------------------------------------------------------------------- #
# measurements
# --------------------------------------------------------------------------- #
def match(pts: list, measured: list) -> dict:
    """Measurements (colorlab.parse_cgats) to the chart: {sample id: Lab, …}. By SAMPLE_ID/NAME first, otherwise by
    the device values (RGB_/GRAY_ in % or 0–255), otherwise by order (same number of patches)."""
    ids = {str(p["id"]).upper(): p["id"] for p in pts}
    out = {}
    for m in measured:
        n = ids.get(str(m.get("name") or "").strip().upper())
        if n is not None and n not in out:
            out[n] = tuple(m["lab"])
    if len(out) >= len(pts) - tolerance(pts):
        return out
    out = {}
    taken = set()
    for m in measured:
        dev = m.get("device") or {}
        grey = [v for k, v in dev.items() if k.startswith("GRAY")]
        vals = [dev.get(k) for k in ("RGB_R", "RGB_G", "RGB_B")] if "RGB_R" in dev else grey[:1] or [None]
        if None in vals:
            continue
        scale = 255.0 / 100.0 if max(vals) <= 100.0 else 1.0
        vals = tuple(round(v * scale) for v in vals)
        for p in pts:
            if p["id"] not in taken and tuple(p["dev"]) == vals[: len(p["dev"])]:
                out[p["id"]] = tuple(m["lab"])
                taken.add(p["id"])
                break
    if len(out) >= len(pts) - tolerance(pts):
        return out
    if len(measured) == len(pts):
        return {p["id"]: tuple(m["lab"]) for p, m in zip(pts, measured, strict=True)}
    return out


def paper(pts: list, labs: dict):
    """Measured paper white (mean of the white patches) or None."""
    w = [labs[p["id"]] for p in pts if p["kind"] == "white" and p["id"] in labs]
    return colorlab.mean_lab(w) if w else None


def compare(pts: list, labs: dict, ref: dict) -> dict:
    """ΔE 2000 of every patch against the reference -> {"rows": [(id, ref, now, de)], "mean", "max", "grey",
    "verdict", "level"}; level: ok | touch | redo | none."""
    rows = []
    for p in pts:
        a, b = ref.get(p["id"]), labs.get(p["id"])
        if a is None or b is None:
            continue
        rows.append((p["id"], tuple(a), tuple(b), round(colorlab.delta_e(tuple(a), tuple(b)), 2)))
    if not rows:
        return {
            "rows": [],
            "mean": None,
            "max": None,
            "grey": None,
            "level": "none",
            "verdict": tr("nichts zu vergleichen"),
        }
    des = [r[3] for r in rows]
    kinds = {p["id"]: p["kind"] for p in pts}
    grey = [r[3] for r in rows if kinds.get(r[0]) == "k"]
    mean, mx = sum(des) / len(des), max(des)
    if mean <= PASS_MEAN and mx <= PASS_MAX * 2:
        level, text = "ok", tr("passt – nichts zu tun")
    elif mean <= REDO_MEAN:
        level, text = "touch", tr("leichte Abweichung – nachziehen (Korrektur übernehmen bzw. am Gerät kalibrieren)")
    else:
        level, text = "redo", tr("deutliche Abweichung – Gerät kalibrieren, dann neu messen")
    return {
        "rows": rows,
        "mean": round(mean, 2),
        "max": round(mx, 2),
        "grey": round(sum(grey) / len(grey), 2) if grey else None,
        "level": level,
        "verdict": text,
    }


def _strength(lab, white) -> float:
    return math.dist(lab, white)


def _ramp(pts, labs, white, kind, channel: int):
    """(device values rising, strengths) of a ramp incl. paper white at 255."""
    acc = {255.0: [0.0]}
    for p in pts:
        if p["kind"] == kind and p["id"] in labs:
            acc.setdefault(float(p["dev"][channel]), []).append(_strength(labs[p["id"]], white))
    xs = sorted(acc)  # the same device value more than once: mean
    return np.asarray(xs), np.asarray([sum(acc[x]) / len(acc[x]) for x in xs])


def _linearise(x_now, y_now, x_ref, y_ref) -> np.ndarray:
    """Curve input value -> output value so that the strength now equals that of the reference."""
    grid = np.arange(256, dtype=np.float64)
    now = np.interp(grid, x_now, y_now)
    ref = np.interp(grid, x_ref, y_ref)
    # strength falls with the device value; make it strictly falling to invert it
    now = np.maximum.accumulate(now[::-1])[::-1]
    now = now + np.linspace(1e-6, 0, 256)
    out = np.interp(ref, now[::-1], grid[::-1])  # find v' with now(v') = ref(v)
    out = np.clip(np.round(out), 0, 255)
    out[255] = 255
    out = np.maximum.accumulate(out)
    return out.astype(int)


def correction(pts: list, labs: dict, ref: dict, gray: bool) -> dict | None:
    """Correction curves that bring the device back to its reference -> {"k": [...]} or {"r", "g", "b"}; None if
    the measurement is incomplete."""
    w_now, w_ref = paper(pts, labs), paper(pts, ref)
    if w_now is None or w_ref is None:
        return None
    if gray:
        a = _ramp(pts, labs, w_now, "k", 0)
        b = _ramp(pts, ref, w_ref, "k", 0)
        if len(a[0]) < 4 or len(b[0]) < 4:
            return None
        return {"k": _linearise(*a, *b).tolist()}
    out = {}
    for key, kind, ch in (("r", "c", 0), ("g", "m", 1), ("b", "y", 2)):
        a = _ramp(pts, labs, w_now, kind, ch)
        b = _ramp(pts, ref, w_ref, kind, ch)
        if len(a[0]) < 4 or len(b[0]) < 4:
            return None
        out[key] = _linearise(*a, *b).tolist()
    return out


def due(entry: dict, today: datetime.date | None = None) -> bool:
    """Is a check due (interval in days since the last measurement)?"""
    days = int(entry.get("interval_days") or 0)
    last = entry.get("measured")
    if days <= 0 or not last:
        return False
    try:
        d = datetime.date.fromisoformat(str(last)[:10])
    except ValueError:
        return True
    return ((today or datetime.date.today()) - d).days >= days


def badge(entry: dict) -> str:
    """One line for the print dialog: calibrated when, ΔE, check due – or not calibrated."""
    if not entry or not entry.get("reference"):
        return tr("Nicht kalibriert")
    last = str(entry.get("measured") or "")[:10]
    try:
        last = datetime.date.fromisoformat(last).strftime("%d.%m.%Y")
    except ValueError:
        pass
    text = tr("Kalibriert am {0}").format(last or "?")
    if entry.get("last_mean") is not None:
        text += " · " + tr("ΔE {0:.1f}").format(float(entry["last_mean"]))
    if entry.get("correct"):
        text += " · " + tr("Korrektur an")
    if due(entry):
        text += " · " + tr("Prüfung fällig")
    return text
