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

SAMPLE = os.path.join(HERE, "sample.pdf")
_ORIG_DEVMODE = pw._devmode_for_job
_ORIG_SETTINGS = pw.print_settings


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
        pw.print_settings = lambda *_a, jpeg=jpeg: ("raster_jpeg" if jpeg else "auto", 300)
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
        pw.print_settings = lambda *_a: ("postscript", 0)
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
    pw.print_settings = lambda *_a: ("raster", 0)
    try:
        pw.print_pdf("X", SAMPLE, "t", {}, 1, True)
        assert False
    except RuntimeError:
        pass
    assert ("abort",) in g.calls


def test_cancel_aborts_job_and_is_logged():
    """1.21.7: "Abbrechen" while spooling – AbortDoc, nothing reaches the printer, the log says cancelled."""
    import json
    import tempfile

    from pdfdruck import platform as pl
    from pdfdruck import progress

    d = tempfile.mkdtemp()
    old = pl.user_log_dir
    pl.user_log_dir = lambda: d
    g = _setup(dpi=300)
    pw.print_settings = lambda *_a: ("raster", 0)

    def stop():
        raise progress.Cancelled()

    progress.HOOK = stop
    try:
        pw.print_pdf("X", SAMPLE, "t", {}, 1, True)
        assert False
    except progress.Cancelled:
        pass
    finally:
        progress.HOOK = None
        pl.user_log_dir = old
    assert ("abort",) in g.calls
    with open(os.path.join(d, "druck-windows.log"), encoding="utf-8") as f:
        last = json.loads(f.read().splitlines()[-1].split(" ", 1)[1])
    assert last.get("cancelled") is True and "error" not in last


def test_auto_is_plain_raster_even_if_driver_claims_more():
    """Automatic: never PostScript/JPEG – those led to blank sheets with some drivers."""
    g = _setup(dpi=300, ps=True, jpeg=True)
    pw.print_settings = lambda *_a: ("auto", 0)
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
        pw.print_settings = lambda *_a: ("auto", 0)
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


def test_test_print_all_modes():
    g = _setup(dpi=300, ps=False, jpeg=True)
    pw.print_settings = lambda *_a: ("auto", 0)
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
    pw.print_settings = lambda *_a: ("raster", 150)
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


def test_method_per_printer_and_raster_estimate():
    """1.21.6: the print method can be set per printer (print dialog); without one the default of File → Settings
    applies. Raster jobs are estimated so the dialog warns before GBs go to the driver."""
    import tempfile

    from pdfdruck import l10n

    old_env = os.environ.get("XDG_CONFIG_HOME"), os.environ.get("APPDATA")
    with tempfile.TemporaryDirectory() as d:
        os.environ["XDG_CONFIG_HOME"] = os.environ["APPDATA"] = d
        l10n._settings_cache = None
        try:
            st = l10n.load_settings()
            st["win_print_mode"] = "raster_jpeg"
            st["win_raster_dpi"] = 400
            l10n.save_settings(st)
            assert _ORIG_SETTINGS("Canon") == ("raster_jpeg", 400) and pw.printer_mode("Canon") == ""
            pw.set_printer_mode("Canon", "postscript")
            assert _ORIG_SETTINGS("Canon") == ("postscript", 400) and _ORIG_SETTINGS("Epson") == ("raster_jpeg", 400)
            assert _ORIG_SETTINGS("") == ("raster_jpeg", 400)  # the default itself
            pw.set_printer_mode("Canon", "")
            assert _ORIG_SETTINGS("Canon")[0] == "raster_jpeg" and l10n.load_settings()["win_print_modes"] == {}
            pw.set_printer_mode("Canon", "quatsch")  # unknown: back to the default
            assert pw.printer_mode("Canon") == ""
        finally:
            for k, v in zip(("XDG_CONFIG_HOME", "APPDATA"), old_env, strict=True):
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
            l10n._settings_cache = None
    sra3 = (320 * 72 / 25.4, 450 * 72 / 25.4)
    one = pw.raster_estimate([sra3], "auto")
    assert 55e6 < one < 65e6  # 3780 x 5315 px RGB at 300 dpi
    assert pw.raster_estimate([sra3] * 88, "raster") > pw.RASTER_WARN_BYTES  # the 88-page job: warning
    assert pw.raster_estimate([sra3] * 10, "auto") < pw.RASTER_WARN_BYTES
    assert pw.raster_estimate([sra3], "raster_jpeg") < one  # JPEG at 600 dpi: about a tenth of 4x the pixels
    assert pw.raster_estimate([sra3] * 88, "postscript") == 0 and pw.raster_estimate([sra3], "vector") == 0


def test_postscript_capable_asked_once_and_learned_from_jobs():
    """1.21.7: the print dialog warns when PostScript is chosen but the driver takes none."""
    pw._PS_KNOWN.clear()
    g = _setup(ps=False)
    assert pw.postscript_known("Raster") is None  # not asked yet: no blocking query
    assert pw.postscript_capable("Raster") is False and pw.postscript_known("Raster") is False
    g.ps = True
    assert pw.postscript_capable("Raster") is False  # cached for the program session
    pw._PS_KNOWN.clear()
    _setup(ps=True)
    pw.print_settings = lambda *_a: ("auto", 300)
    pw.print_pdf("Canon PS3", SAMPLE, "t", {}, 1, True)
    assert pw.postscript_known("Canon PS3") is True  # every job tells what the driver can do
    import win32gui

    win32gui.CreateDC = lambda *a: (_ for _ in ()).throw(OSError("kein Treiber"))
    assert pw.postscript_capable("Weg") is None
    pw._PS_KNOWN.clear()


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
            print("ok", k)
