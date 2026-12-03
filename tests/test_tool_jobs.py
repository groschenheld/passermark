# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
"""Werkzeuge *Rastern …* and *RGB pflegen …*: background jobs that make a new document."""

import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ.setdefault("XDG_CONFIG_HOME", tempfile.mkdtemp(prefix="pm-tooljobs-cfg-"))

from pdfdruck import core  # noqa: E402


def _pdf(path, w_mm=210.0, h_mm=297.0):
    import pikepdf

    pdf = pikepdf.new()
    pdf.add_blank_page(page_size=(w_mm * 72 / 25.4, h_mm * 72 / 25.4))
    pdf.pages[0].Contents = pdf.make_stream(b"0 0 1 rg 20 20 200 200 re f 0.5 0.5 0.5 rg 300 300 50 50 re f")
    pdf.save(path)
    return path


def test_raster_job():
    import pikepdf

    with tempfile.TemporaryDirectory() as d:
        src = _pdf(os.path.join(d, "p.pdf"))
        dst = os.path.join(d, "r.pdf")
        r = core.run_job("raster", src, dst, {"dpi": 150, "gray": True, "crisp": True})
        assert r.info["pages"] == 1 and r.info["dpi"] == 150 and r.notes
        with pikepdf.open(dst) as pdf:
            imgs = list(pdf.pages[0].Resources.XObject.values())
            assert imgs and all(i.ColorSpace == "/DeviceGray" for i in imgs)
            assert [round(float(v)) for v in pdf.pages[0].MediaBox] == [0, 0, 595, 842]


def test_rgbcare_job():
    from pdfdruck import rgbcare

    with tempfile.TemporaryDirectory() as d:
        src = _pdf(os.path.join(d, "p.pdf"))
        dst = os.path.join(d, "c.pdf")
        r = core.run_job("rgbcare", src, dst, {"tag": True, "gray": True, "profiles": True})
        assert r.notes
        before = rgbcare.survey_bytes(open(src, "rb").read())
        after = rgbcare.survey_bytes(open(dst, "rb").read())
        assert before.untagged and not after.untagged and before.gray_vec and not after.gray_vec


if __name__ == "__main__":
    test_raster_job()
    print("ok test_raster_job")
    test_rgbcare_job()
    print("ok test_rgbcare_job")
