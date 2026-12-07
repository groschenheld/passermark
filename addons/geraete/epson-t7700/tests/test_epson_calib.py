# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
"""Calibration per material: neutral changes nothing, paper white and black stay, curves rise, grey stays grey."""

import numpy as np
from _stub import run, submodule

calib = submodule("calib")


def test_neutral_gives_no_table():
    """All 0 (or nothing stored) -> no table: the raster goes out untouched."""
    assert calib.tables(calib.values({}), gray=False) is None
    assert calib.tables(calib.values(None), gray=True) is None
    assert calib.tables(calib.values({"brightness": 0, "contrast": 0, "temperature": 0}), gray=False) is None
    band = np.arange(256, dtype=np.uint8).reshape(1, 256, 1)
    assert calib.apply(band, None) is band


def test_grey_ignores_temperature():
    """Temperature alone does nothing to a grey job (it would tint the grey)."""
    assert calib.tables(calib.values({"temperature": 40}), gray=True) is None
    assert calib.tables(calib.values({"temperature": 40}), gray=False) is not None


def test_white_and_black_stay_and_curves_rise():
    """Paper white 255 and black 0 never move; every curve rises monotonically, for all extremes."""
    for b in (-50, -20, 0, 20, 50):
        for c in (-50, 0, 50):
            for t in (-50, 0, 50):
                lut = calib.tables(calib.values({"brightness": b, "contrast": c, "temperature": t}), gray=False)
                if lut is None:
                    continue
                for ch in lut:
                    assert ch[0] == 0 and ch[255] == 255, (b, c, t)
                    assert (np.diff(ch.astype(int)) >= 0).all(), (b, c, t)


def test_directions():
    """Brightness + lighter, - darker; contrast + darkens the quarter tone and lightens the three-quarter tone;
    warm: more red, less blue; a grey job stays neutral (one table for the single channel)."""
    light = calib.tables(calib.values({"brightness": 30}), gray=True)
    dark = calib.tables(calib.values({"brightness": -30}), gray=True)
    assert light.ndim == 1 and light[128] > 128 > dark[128]
    steep = calib.tables(calib.values({"contrast": 30}), gray=True)
    assert steep[64] < 64 and steep[192] > 192
    warm = calib.tables(calib.values({"temperature": 30}), gray=False)
    assert warm[0][128] > warm[1][128] > warm[2][128]
    band = np.full((2, 3, 1), 128, np.uint8)
    out = calib.apply(band, light)
    assert out.shape == band.shape and (out == light[128]).all()


def test_values_are_clamped():
    """Broken or out-of-range values are cleaned (text, None, > 50)."""
    v = calib.values({"brightness": "x", "contrast": 500, "temperature": None})
    assert v == {"brightness": 0.0, "contrast": 50.0, "temperature": 0.0}


if __name__ == "__main__":
    run(dict(globals()))
