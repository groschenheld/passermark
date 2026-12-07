# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
"""PWG raster for the Epson: page = roll width in whole points, roll in MediaPosition, shortest length, copies as
pages, row compression lossless, calibration applied, paper white stays white."""

import io
import os
import tempfile

import numpy as np
from _stub import Api, core, make_pdf, run, submodule

pwgjob = submodule("pwgjob")
calib = submodule("calib")
pwgraster = core("pwgraster")
TMP = tempfile.mkdtemp(prefix="pm-epson-pwg-")


def _write(pdf, **kw):
    args = dict(dpi=100, gray=False, crisp=True, roll_width_mm=914.0, source="roll-1", media_type="stationery")
    args.update(quality=5, lut=None, copies=1)
    args.update(kw)
    buf = io.BytesIO()
    info = pwgjob.write_pages(Api(), pdf, buf, **args)
    pages = pwgraster.read(b"RaS2" + buf.getvalue() * args["copies"])
    return info, pages


def test_media_position():
    """roll-N -> 39 + N, anything else 0 (as found at the device)."""
    assert pwgjob.media_position("roll-1") == 40
    assert pwgjob.media_position("roll-2") == 41
    assert pwgjob.media_position("auto") == 0


def test_geometry_roll_width_and_min_length():
    """Page = roll width rounded down to whole points; shorter than 220 mm -> filled up."""
    g = pwgjob.geometry(841 * 72 / 25.4, 100 * 72 / 25.4, 914.0, 600)
    assert g["page_pt"][0] == 2590  # 914 mm = 2590.87 pt -> 2590
    assert g["page_pt"][0] / 72 * 25.4 <= 914.0
    assert g["length_mm"] >= 220.0 and g["filled_mm"] > 70
    g = pwgjob.geometry(920 * 72 / 25.4, 1189 * 72 / 25.4, 914.0, 600)
    assert g["cut_mm"] > 5 and g["content_w"] == g["width_px"]


def test_plan_on_roll_header_and_position():
    """A 841 × 300 mm plan on the 914 roll: header as at the device, plan at the left edge, rest white."""
    pdf = os.path.join(TMP, "a.pdf")
    make_pdf(pdf, 841, 300)
    info, pages = _write(pdf)
    assert len(pages) == 1
    hd, img = pages[0]
    assert hd["position"] == 40 and hd["color_space"] == 19 and hd["dpi"] == 100
    assert hd["page_pt"] == (2590, 850)
    assert img.shape[1] == int(2590 / 72 * 100) and img.shape[2] == 3
    # rectangle 20..50 mm from the left, 20..30 mm from the top
    y, x = int(25 / 25.4 * 100), int(35 / 25.4 * 100)
    assert (img[y, x] < 30).all(), img[y, x]
    assert (img[y, int(880 / 25.4 * 100)] == 255).all()  # right of the plan: white (not cut, not shifted)
    assert (img[int(200 / 25.4 * 100)] == 255).all()
    assert info["filled_mm"] > 70


def test_grey_copies_and_short_page():
    """Grey: sGray, one channel; copies = repeated pages; a 150 mm page becomes 220 mm long with white."""
    pdf = os.path.join(TMP, "b.pdf")
    make_pdf(pdf, 594, 150, color=(1, 0, 0))
    info, pages = _write(pdf, gray=True, copies=3, source="roll-2")
    assert info["pages"] == 3 and len(pages) == 3
    for hd, img in pages:
        assert hd["color_space"] == 18 and hd["position"] == 41 and hd["pages"] == 3
        assert img.shape[2] == 1
        assert abs(img.shape[0] / 100 * 25.4 - 220) < 1
        assert (img[-5:] == 255).all()
    y, x = int(25 / 25.4 * 100), int(35 / 25.4 * 100)
    assert 0 < pages[0][1][y, x, 0] < 255  # red as grey


def test_rows_lossless_across_bands_and_long_runs():
    """Row compression: repeats over strip borders and runs longer than 256 rows decode exactly."""
    rng = np.random.default_rng(1)
    w = 77
    parts = [
        np.full((300, w, 3), 255, np.uint8),
        rng.integers(0, 256, (5, w, 3), dtype=np.uint8),
        np.repeat(rng.integers(0, 256, (1, w, 3), dtype=np.uint8), 600, axis=0),
        np.full((3, w, 3), 7, np.uint8),
    ]
    img = np.concatenate(parts)
    buf = io.BytesIO()
    buf.write(pwgraster.header(w, img.shape[0], 100, False, (10, 10), 1))
    rows = pwgjob.Rows(buf, pwgraster.encode_rows)
    for r0 in range(0, img.shape[0], 100):
        rows.add(img[r0 : r0 + 100])
    rows.flush()
    ((_hd, out),) = pwgraster.read(b"RaS2" + buf.getvalue())
    assert np.array_equal(out, img)


def test_calibration_applied_white_kept():
    """A darkening calibration changes the grey of the rectangle, the paper stays exactly white."""
    pdf = os.path.join(TMP, "c.pdf")
    make_pdf(pdf, 594, 250, color=(0.5, 0.5, 0.5))
    y, x = int(25 / 25.4 * 100), int(35 / 25.4 * 100)
    _i, plain = _write(pdf, gray=True)
    lut = calib.tables(calib.values({"brightness": -40}), gray=True)
    _i, dark = _write(pdf, gray=True, lut=lut)
    assert dark[0][1][y, x, 0] < plain[0][1][y, x, 0]
    assert (dark[0][1][int(200 / 25.4 * 100)] == 255).all()


def test_cancel():
    """cancelled() -> Cancelled while rasterising."""
    pdf = os.path.join(TMP, "d.pdf")
    make_pdf(pdf, 594, 841)
    try:
        _write(pdf, cancelled=lambda: True)
    except pwgjob.Cancelled:
        return
    raise AssertionError("not cancelled")


if __name__ == "__main__":
    run(dict(globals()))
