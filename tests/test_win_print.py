# SPDX-License-Identifier: GPL-3.0-or-later
"""Windows print path without Windows: win32gui/win32print/gdi32 rebuilt (tests/_winstub), the "driver" draws
all bands onto a canvas. Checks raster (gapless, pixel-exact), JPEG, PostScript selection and the error case."""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "_winstub"))
import fakewin
import numpy as np
import pypdfium2 as pdfium
import pypdfium2.raw as r

from pdfdruck import printers  # noqa: F401  load first: on Windows printers.py pulls in printers_win
from pdfdruck import printers_win as pw

# the job log (druck-windows.log) of the many test prints must never land in the user's real log folder
import tempfile as _tempfile  # noqa: E402

from pdfdruck import platform as _pl_guard  # noqa: E402

_LOGS = _tempfile.mkdtemp()
_pl_guard.user_log_dir = lambda: _LOGS

SAMPLE = os.path.join(HERE, "sample.pdf")
_ORIG_DEVMODE = pw._devmode_for_job


def _setup(**kw):
    g = fakewin.FakeGDI(**kw)
    pw._gdi32 = lambda: g
    pw._devmode_for_job = lambda *a, **k: None
    w, h = pdfium.PdfDocument(SAMPLE).get_page_size(0)
    fakewin.install(g, (int(round(w * g.dpi / 72)), int(round(h * g.dpi / 72))))
    return g


def test_raster_bands_exact_and_jpeg_smaller():
    ref = pdfium.PdfDocument(SAMPLE)[0].render(scale=150 / 72, fill_color=(255, 255, 255, 255)).to_pil().convert("RGB")
    sizes = {}
    for jpeg in (False, True):
        g = _setup(dpi=300, jpeg=jpeg)
        pw.print_settings = lambda jpeg=jpeg: ("raster_jpeg" if jpeg else "auto", 300)
        pw.BAND_BYTES = 2 * 1024 * 1024
        assert pw.print_pdf("T", SAMPLE, "t", {}, 1, True) == 42
        bands = [c for c in g.calls if c[0] == "band"]
        assert len(bands) > len(g.pages)  # wirklich in Streifen
        for a, b in zip(bands, bands[1:]):
            assert b[1] in (a[1] + a[2], 0)  # gapless
        diff = np.abs(np.asarray(g.pages[0].resize(ref.size), int) - np.asarray(ref, int)).mean()
        assert diff < 6, diff
        assert all(c[3] == (4 if jpeg else 0) for c in bands)
        sizes[jpeg] = g.bytes_sent
    assert sizes[True] < sizes[False] / 3


def test_postscript_driver_uses_pdfium_ps_and_resets():
    g = _setup(dpi=600, ps=True)
    log = []
    had = (hasattr(r, "FPDF_SetPrintMode"), hasattr(r, "FPDF_RenderPage"))
    r.FPDF_SetPrintMode = lambda m: log.append(("mode", m))
    r.FPDF_RenderPage = lambda *a: log.append(("render",))
    try:
        pw.print_settings = lambda: ("postscript", 0)
        pw.print_pdf("PS", SAMPLE, "t", {}, 1, True)
        assert [x for x in log if x[0] == "mode"] == [("mode", 3), ("mode", 0)]
        assert not any(c[0] == "band" for c in g.calls)
    finally:
        if not had[0]:
            del r.FPDF_SetPrintMode
        if not had[1]:
            del r.FPDF_RenderPage


def test_error_aborts_job():
    g = _setup(dpi=300)
    g.StretchDIBits = lambda *a: 0
    pw.print_settings = lambda: ("raster", 0)
    try:
        pw.print_pdf("X", SAMPLE, "t", {}, 1, True)
        assert False
    except RuntimeError:
        pass
    assert ("abort",) in g.calls


def test_gray_job_prints_grey_strips_even_in_postscript_mode():
    """Greyscale asked for: the strips are neutral grey (a driver that ignores the colour field prints no colour);
    PostScript/vector would bypass that – raster then."""
    g = _setup(dpi=150, ps=True)
    pw.print_settings = lambda: ("postscript", 0)
    pw.print_pdf("CW", SAMPLE, "t", {}, 1, True, gray=True)
    a = np.asarray(g.pages[0], int)
    assert pw.LAST_INFO["mode"] == "raster" and pw.LAST_INFO["gray"] and pw.LAST_INFO["gray_raster"]
    assert (a[..., 0] == a[..., 1]).all() and (a[..., 1] == a[..., 2]).all()
    ref = np.asarray(pdfium.PdfDocument(SAMPLE)[0].render(scale=0.5).to_pil().convert("RGB"), int)
    assert np.abs(ref[..., 0] - ref[..., 2]).max() > 30  # the sample does have colour


def test_auto_is_plain_raster_even_if_driver_claims_more():
    """Automatic: never PostScript/JPEG – those led to blank sheets with some drivers."""
    g = _setup(dpi=300, ps=True, jpeg=True)
    pw.print_settings = lambda: ("auto", 0)
    pw.BAND_BYTES = 24 * 1024 * 1024
    pw.print_pdf("Canon", SAMPLE, "t", {}, 1, True)
    bands = [c for c in g.calls if c[0] == "band"]
    assert bands and all(c[3] == 0 for c in bands)
    assert pw.LAST_INFO["mode"] == "raster" and pw.LAST_INFO["ps"] and pw.LAST_INFO["jpeg"]
    assert pw.LAST_INFO["raster_dpi"] == 300 and pw.LAST_INFO["pages"] == len(pdfium.PdfDocument(SAMPLE))


def test_job_log_written():
    import tempfile

    from pdfdruck import platform as pl

    d = tempfile.mkdtemp()
    old = pl.user_log_dir
    pl.user_log_dir = lambda: d
    try:
        _setup(dpi=300)
        pw.print_settings = lambda: ("auto", 0)
        pw.print_pdf("Büro-Drucker", SAMPLE, "t", {}, 1, True)
        g = _setup(dpi=300)
        g.StretchDIBits = lambda *a: 0
        try:
            pw.print_pdf("Büro-Drucker", SAMPLE, "t", {}, 1, True)
        except RuntimeError:
            pass
    finally:
        pl.user_log_dir = old
    lines = open(os.path.join(d, "druck-windows.log"), encoding="utf-8").read().splitlines()
    assert len(lines) == 2 and '"mode": "raster"' in lines[0] and "Büro-Drucker" in lines[0] and "error" in lines[1]
    # error logs switched off in the settings: no job log either
    from pdfdruck import crashlog

    old_en = crashlog.enabled
    crashlog.enabled = lambda: False
    pl.user_log_dir = lambda: d
    try:
        _setup(dpi=300)
        pw.print_pdf("Büro-Drucker", SAMPLE, "t", {}, 1, True)
    finally:
        crashlog.enabled = old_en
        pl.user_log_dir = old
    assert len(open(os.path.join(d, "druck-windows.log"), encoding="utf-8").read().splitlines()) == 2


def test_test_print_all_modes():
    g = _setup(dpi=300, ps=False, jpeg=True)
    pw.print_settings = lambda: ("auto", 0)
    had = hasattr(r, "FPDF_RenderPage")
    r.FPDF_RenderPage = lambda *a: g.calls.append(("vector",))
    try:
        res = dict(pw.test_print("T"))
    finally:
        if not had:
            del r.FPDF_RenderPage
    assert list(res) == [lab for _m, lab in pw.TEST_MODES]
    assert res["Raster"] == "ok" and res["Raster + JPEG"] == "ok" and res["Vektor (GDI)"] == "ok"
    assert "PostScript" in res["PostScript"] and res["PostScript"] != "ok"  # the driver cannot do it -> reported
    assert len(g.pages) == 4 and ("vector",) in g.calls


def test_custom_paper_size_devmode():
    """Custom format: DMPAPER_USER with width/length in 0.1 mm; standard formats as before."""

    class DM:
        Fields = 0

    pw.devmode_from_str = lambda printer, s: DM()
    dm = _ORIG_DEVMODE("T", {"PageSize": printers.custom_value(330, 1000)}, 1, True)
    assert dm.PaperSize == 256 and dm.PaperWidth == 3300 and dm.PaperLength == 10000
    assert dm.Fields & pw.DM_PAPERWIDTH and dm.Fields & pw.DM_PAPERLENGTH and dm.Fields & pw.DM_PAPERSIZE
    dm = _ORIG_DEVMODE("T", {"PageSize": "9"}, 1, True)
    assert dm.PaperSize == 9 and not hasattr(dm, "PaperWidth")


def test_devmode_is_sent_as_built():
    """1.20.3: no DocumentProperties merge any more (an Epson PS driver printed blank sheets with it) – the DEVMODE
    goes to CreateDC as built: user/material base, the public fields Passermark set."""
    import sys as _sys

    class DM:
        Fields = 0

    w32p = _sys.modules["win32print"]
    calls = []
    w32p.DocumentProperties = lambda *a: calls.append(a) or 1
    pw.devmode_from_str = lambda printer, s: DM()
    dm = _ORIG_DEVMODE("CW", {"PageSize": printers.custom_value(914, 1090.6), "ColorModel": "1"}, 1, True)
    assert isinstance(dm, DM) and dm.PaperWidth == 9140 and dm.Color == 1 and not calls
    delattr(w32p, "DocumentProperties")


def test_paper_fit():
    assert pw.paper_fit((914, 1091), (913.9, 1090.6)) == "same"
    assert pw.paper_fit((1091, 914), (913.9, 1090.6)) == "rotated"
    assert pw.paper_fit((914, 1200), (913.9, 1090.6)) == "larger"
    assert pw.paper_fit((914, 914), (913.9, 1090.6)) == ""  # would be cut off (Epson: "900 × 900")


def test_custom_size_not_taken_is_not_printed_cut_off():
    """The driver keeps another paper (914 × 914 instead of 914 × 1091): error instead of a cut-off print –
    first the landscape variant is tried."""
    import tempfile

    import pikepdf

    from pdfdruck import platform as pl

    pdf = pikepdf.new()
    pdf.add_blank_page(page_size=(913.9 * 72 / 25.4, 1090.6 * 72 / 25.4))
    path = os.path.join(tempfile.mkdtemp(), "plan.pdf")
    pdf.save(path)
    g = _setup(dpi=50)
    px = round(913.9 * 50 / 25.4)
    g.paper_px = (px, px)
    seen = []
    pw._devmode_for_job = lambda *a, **k: seen.append(k.get("swap"))
    pw.print_settings = lambda: ("raster", 150)
    old = pl.user_log_dir
    pl.user_log_dir = lambda: tempfile.mkdtemp()
    try:
        pw.print_pdf("Epson", path, "t", {"PageSize": printers.custom_value(913.9, 1090.6)}, 1, True)
        raise AssertionError("abgeschnitten gedruckt")
    except RuntimeError as e:
        assert "1091" in str(e) and seen == [False, True], (str(e), seen)
    finally:
        pl.user_log_dir = old
    assert not [c for c in g.calls if c[0] == "band"]
    # the driver turns the paper: the page is turned as well and printed completely
    g = _setup(dpi=50)
    g.paper_px = (round(1090.6 * 50 / 25.4), px)
    fakewin.install(g, g.paper_px)
    pw.print_pdf("Epson", path, "t", {"PageSize": printers.custom_value(913.9, 1090.6)}, 1, True)
    assert pw.LAST_INFO["fit"] == "rotated" and g.pages and g.pages[0].size == g.paper_px
    # set per printer (device lays the portrait page wrong): landscape is tried first
    seen.clear()
    g = _setup(dpi=50)
    g.paper_px = (round(1090.6 * 50 / 25.4), px)
    fakewin.install(g, g.paper_px)
    pw._devmode_for_job = lambda *a, **k: seen.append(k.get("swap"))
    vals = {"PageSize": printers.custom_value(913.9, 1090.6), printers.FEED_SWAP_KEY: "1"}
    pw.print_pdf("Epson", path, "t", vals, 1, True)
    assert seen[0] is True and pw.LAST_INFO["swap"] is True and pw.LAST_INFO["fit"] == "rotated"


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
            print("ok", k)
