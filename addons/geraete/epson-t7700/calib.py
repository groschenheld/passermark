# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Calibration per material: brightness, contrast and colour temperature as tone curves (lookup tables).

Rules:
  * all values 0 -> no table at all, the raster goes out untouched (no colour change unasked);
  * paper white (255) and full black (0) never move: no ink on blank paper, no grey instead of black;
  * every curve rises monotonically (no tone reversals, no banding from folded curves);
  * grey jobs only get brightness and contrast – colour temperature would tint the grey, so it is ignored there.
Values run from -50 to +50. Brightness +: lighter, contrast +: steeper, temperature +: warmer (more red, less blue).
"""

from __future__ import annotations

import numpy as np

KEYS = ("brightness", "contrast", "temperature")
LIMIT = 50


def _clamp(v) -> float:
    try:
        f = float(v)
    except (TypeError, ValueError):
        return 0.0
    return max(-LIMIT, min(LIMIT, f))


def values(entry) -> dict:
    """Clean calibration values from a settings entry (missing or broken -> 0)."""
    e = entry if isinstance(entry, dict) else {}
    return {k: _clamp(e.get(k, 0)) for k in KEYS}


def is_neutral(v: dict, gray: bool) -> bool:
    """Whether the values change nothing for this job (temperature does not count for grey)."""
    keys = ("brightness", "contrast") if gray else KEYS
    return all(abs(v.get(k, 0.0)) < 1e-9 for k in keys)


def _curve(x: np.ndarray, brightness: float, contrast: float) -> np.ndarray:
    """Tone curve on 0..1: contrast as a sine S-curve, brightness as a gamma; 0 and 1 stay fixed."""
    k = 0.8 * contrast / LIMIT  # |k| < 1 keeps the curve rising
    y = x - k * np.sin(2.0 * np.pi * x) / (2.0 * np.pi)
    g = 2.0 ** (-brightness / LIMIT)  # +50 -> gamma 0.5 (lighter), -50 -> gamma 2 (darker)
    return np.clip(y, 0.0, 1.0) ** g


def _to_lut(y: np.ndarray) -> np.ndarray:
    lut = np.clip(np.round(y * 255.0), 0, 255).astype(np.uint8)
    lut[0], lut[255] = 0, 255
    return lut


def tables(v: dict, gray: bool):
    """Lookup tables for the job: None (neutral), shape (256,) for grey, (3, 256) for RGB."""
    if is_neutral(v, gray):
        return None
    x = np.arange(256, dtype=np.float64) / 255.0
    base = _curve(x, v["brightness"], v["contrast"])
    if gray:
        return _to_lut(base)
    t = 0.25 * v["temperature"] / LIMIT  # per-channel gamma: warm = red up, blue down
    r = base ** (2.0**-t)
    b = base ** (2.0**t)
    return np.stack([_to_lut(r), _to_lut(base), _to_lut(b)])


def apply(band: np.ndarray, lut) -> np.ndarray:
    """Apply the tables to a strip (rows, width, 1 or 3) uint8; lut None -> the strip unchanged."""
    if lut is None:
        return band
    if lut.ndim == 1:
        return lut[band]
    out = np.empty_like(band)
    for c in range(band.shape[2]):
        out[..., c] = lut[c][band[..., c]]
    return out
