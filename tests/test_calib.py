# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
"""Calibration per print condition (1.21.5/1.21.6): curves, storage, quick adjustment, where it works, strip charts
with ArgyllCMS (imitated by fake_argyll.py), measuring, check and correction."""

import os
import sys
import tempfile
import types

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for _v in ("XDG_CONFIG_HOME", "XDG_STATE_HOME", "PDFDRUCK_CONFIG_DIR", "APPDATA"):  # never the real settings
    os.environ[_v] = tempfile.mkdtemp(prefix="pm-calib-")

import numpy as np  # noqa: E402

from pdfdruck import calib, cfgvalidate, printjob, shared  # noqa: E402


def test_curves_keep_the_rules():
    assert calib.tables({}, False) is None and calib.tables({"temperature": 30}, True) is None  # no colour unasked
    for v in ({"brightness": 50}, {"brightness": -50}, {"contrast": 50}, {"contrast": -50, "temperature": 50}):
        lut = calib.tables(v, False)
        assert lut.shape == (3, 256)
        for c in lut:
            assert c[0] == 0 and c[255] == 255 and np.all(np.diff(c.astype(int)) >= 0)  # fixed ends, rising
    light = calib.tables({"brightness": 20}, True)
    assert light.shape == (256,) and light[128] > 128
    warm = calib.tables({"temperature": 40}, False)
    assert warm[0][128] > warm[1][128] > warm[2][128]  # warmer: more red, less blue
    band = np.full((2, 3, 3), 128, np.uint8)
    out = calib.apply(band, warm)
    assert out[0, 0, 0] > 128 > out[0, 0, 2] and calib.apply(band, None) is band
    grey = np.full((2, 3, 1), 128, np.uint8)
    assert calib.apply(grey, warm)[0, 0, 0] == warm[1][128]  # grey strip: the neutral curve
    assert calib.combine({"brightness": 40}, {"brightness": 30, "contrast": "x"}) == {
        "brightness": 50.0,
        "contrast": 0.0,
        "temperature": 0.0,
    }
    assert calib.encode_lut(None) == "" and calib.decode_lut("") is None and calib.decode_lut("rgb:kaputt") is None
    assert np.array_equal(calib.decode_lut(calib.encode_lut(warm)), warm)
    assert np.array_equal(calib.decode_lut(calib.encode_lut(light)), light)
    from PIL import Image

    img = Image.new("RGB", (2, 2), (128, 128, 128))
    assert calib.apply_pil(img, warm).getpixel((0, 0))[0] == warm[0][128]


def test_conditions_and_store():
    a = calib.condition("EPSON T7700", "Plain Paper 80", False)
    assert a.key() == calib.condition("EPSON T7700", "Plain Paper 80 ", False).key()
    assert a.key() != calib.condition("EPSON T7700", "Plain Paper 80", True).key()
    assert a.key() != calib.condition("Colorwave", "Plain Paper 80", False).key()
    # no shared folder here: per user, with the hint
    old = shared.path
    try:
        shared.path = lambda sub="hotfolder": "/gibt/es/nicht/" + sub
        d, kind = calib.store({})
        text = calib.store_text({}).lower()
        assert kind == "user" and ("nur für dich" in text or "only for you" in text)
        with tempfile.TemporaryDirectory() as sh, tempfile.TemporaryDirectory() as adm:
            os.makedirs(os.path.join(sh, "kalibrierung"))
            shared.path = lambda sub="hotfolder": os.path.join(sh, sub)
            assert calib.store({}) == (os.path.join(sh, "kalibrierung"), "shared")
            assert calib.store({"calibration_dir": adm}) == (adm, "admin")  # the administration's folder first
            assert calib.store({"calibration_dir": "/weg"})[1] == "shared"  # missing: the next one
            # save, load, conflict
            e = calib.load(a, {"calibration_dir": adm})
            assert e["rev"] == 0 and e["state"] == "none" and calib.is_neutral(e["fine"], False)
            calib.save_fine(a, {"brightness": 7}, {"calibration_dir": adm})
            e = calib.load(a, {"calibration_dir": adm})
            assert e["rev"] == 1 and e["fine"]["brightness"] == 7 and e["updated"]
            try:
                calib.save(a, e, {"calibration_dir": adm}, expect_rev=0)
                raise AssertionError("no conflict")
            except calib.ConflictError:
                pass
            assert [x["printer"] for x in calib.all_conditions({"calibration_dir": adm})] == ["EPSON T7700"]
            assert not [n for n in os.listdir(adm) if n.startswith(".")]  # no temporary files left
            # taken over once from elsewhere (the add-on's table), then saved
            b = calib.condition("EPSON T7700", "Photo Paper", False)
            calls = []

            def mig():
                calls.append(1)
                return {"contrast": 12}

            assert calib.fine_for(b, {"calibration_dir": adm}, mig)["contrast"] == 12
            assert calib.fine_for(b, {"calibration_dir": adm}, mig)["contrast"] == 12 and len(calls) == 1
            assert calib.load(b, {"calibration_dir": adm}).get("migrated") is True
    finally:
        shared.path = old


class _Caps:
    backend = "cups"
    name = "P"
    roles = {"mediatype": "MediaType", "color": "ColorModel"}

    def __init__(self, backend="cups"):
        from pdfdruck import printers

        self.backend = backend
        self.options = {
            "MediaType": printers.Option(
                "MediaType",
                "Medium",
                "",
                [printers.Choice("276", "Plain Paper"), printers.Choice("280", "Photo")],
                "276",
            ),
            "ColorModel": printers.Option(
                "ColorModel", "Farbe", "", [printers.Choice("2", "Farbe"), printers.Choice("1", "Graustufen")], "2"
            ),
        }


def test_where_it_works_and_the_job_value():
    sess = types.SimpleNamespace(cfg={})
    assert printjob.adjust_possible(sess, "P", None)[0] is False  # output folder
    ok, why = printjob.adjust_possible(sess, "P", _Caps("cups"))
    assert not ok and why  # PDF to the driver: no curve
    from pdfdruck import printers_win

    old = printers_win.print_settings
    try:
        printers_win.print_settings = lambda *_a: ("raster", 0)
        assert printjob.adjust_possible(sess, "P", _Caps("win")) == (True, "")
        printers_win.print_settings = lambda *_a: ("postscript", 0)
        assert printjob.adjust_possible(sess, "P", _Caps("win"))[0] is False
    finally:
        printers_win.print_settings = old
    direct = types.SimpleNamespace(cfg={"printers": {"P": {"route": {"uri": "lpd://127.0.0.1/lp"}}}})
    assert printjob.adjust_possible(direct, "P", _Caps("win"))[0] is False  # direct: PDF unchanged
    c = printjob.print_condition("P", _Caps(), {"MediaType": "280", "ColorModel": "1"})
    assert c.media == "Photo" and c.mode == "gray"
    with tempfile.TemporaryDirectory() as adm:
        sess = types.SimpleNamespace(cfg={"calibration_dir": adm})
        calib.save_fine(printjob.print_condition("P", _Caps(), {}), {"brightness": 10}, sess.cfg)
        lut = calib.decode_lut(printjob.adjustment(sess, "P", _Caps(), {}, {"brightness": 5, "temperature": 3}))
        assert np.array_equal(lut, calib.tables({"brightness": 15, "temperature": 3}, False))
        assert printjob.adjustment(sess, "P", _Caps(), {}, {"brightness": -10}) == ""  # sums to nothing


def test_admin_folder_is_checked():
    base = {"layout": {}, "printers": {}, "color_profiles": [], "materials": []}
    for good in ("", "/srv/kalibrierung"):
        cfgvalidate._check_calibration_dir(dict(base, calibration_dir=good), False)
    cfgvalidate._check_calibration_dir(dict(base, calibration_dir="\\\\server\\kalibrierung"), True)
    for bad in ("relativ/ordner", 5, "/a\nb", "x" * 500):
        try:
            cfgvalidate._check_calibration_dir(dict(base, calibration_dir=bad), False)
            raise AssertionError(bad)
        except ValueError:
            pass


def _srgb_lab():
    from PIL import Image, ImageCms

    t = ImageCms.buildTransform(ImageCms.createProfile("sRGB"), ImageCms.createProfile("LAB"), "RGB", "LAB")

    def lab(dev, gamma=1.0):
        rgb = tuple(int(round(255 * (x / 255) ** gamma)) for x in (dev * 3 if len(dev) == 1 else dev))
        o = ImageCms.applyTransform(Image.new("RGB", (1, 1), rgb), t).getpixel((0, 0))
        return (o[0] * 100 / 255, o[1] - 128, o[2] - 128)

    return lab


HERE = os.path.dirname(os.path.abspath(__file__))


def _fake_argyll(d: str) -> str:
    """A folder with targen, printtarg and chartread imitations (sh wrappers around fake_argyll.py)."""
    b = os.path.join(d, "bin")
    os.makedirs(b, exist_ok=True)
    for name in ("targen", "printtarg", "chartread"):
        p = os.path.join(b, name)
        with open(p, "w") as f:
            f.write(f'#!/bin/sh\nexec "{sys.executable}" "{os.path.join(HERE, "fake_argyll.py")}" {name} "$@"\n')
        os.chmod(p, 0o755)
    return b


USAGE = """usage: printtarg [-v] [-i instr] [-r] [-s] [-p size] basname
 -v                    Verbose mode
 -i 20 | 22 | 41 | 51 | SS | i1 | CM   Select target instrument (default DTP41)
                       20 = DTP20, 22 = DTP22, 41 = DTP41, 51 = DTP51,
                       SS = SpectroScan, i1 = i1Pro, CM = ColorMunki
 -a scale              Scale patch and spacer size by factor (e.g. 0.857 or 1.5 etc.)
"""


def test_strip_chart_measure_compare_correct():
    """1.21.6: patch set (targen + Passermark's ramps), layout (printtarg) as a lossless PDF in device values,
    chartread through the terminal script, matching, ΔE against the reference, correction curves that bring a
    drifted device back (simulated: the device prints darker, gamma 1.25)."""
    if os.name == "nt":
        print("   (übersprungen: sh-Imitation)")
        return
    import subprocess

    import pypdfium2 as pdfium

    from pdfdruck import argyll
    from pdfdruck import calibchart as cc
    from pdfdruck import colorlab

    assert argyll.parse_instruments(USAGE) == [
        ("20", "DTP20"),
        ("22", "DTP22"),
        ("41", "DTP41"),
        ("51", "DTP51"),
        ("SS", "SpectroScan"),
        ("i1", "i1Pro"),
        ("CM", "ColorMunki"),
    ]
    assert argyll.paper_mm("610x1200") == (610.0, 1200.0) and argyll.resolution("A4") == 300
    assert argyll.resolution("1067x3000") < 300
    q, full = argyll.structured(False, "quick"), argyll.structured(False, "full")
    assert 60 < len(q) < 80 and len(full) > 140 and (128, 255, 255) not in q and (120, 255, 255) in q
    assert len(argyll.structured(True, "quick")) == 50
    assert cc.classify((255, 255, 255)) == "white" and cc.classify((40, 40, 40)) == "k"
    assert [cc.classify(d) for d in ((80, 255, 255), (255, 80, 255), (255, 255, 80))] == ["c", "m", "y"]
    assert cc.classify((255, 9, 9)) == "red" and cc.classify((1, 2, 3)) == "mix" and cc.classify((7,)) == "k"
    old_bin = os.environ.get("PASSERMARK_ARGYLL_BIN")
    with tempfile.TemporaryDirectory() as d:
        os.environ["PASSERMARK_ARGYLL_BIN"] = _fake_argyll(d)
        try:
            assert argyll.missing() == []
            wd = os.path.join(d, "messung")
            pdf = os.path.join(wd, "testsatz.pdf")
            chart = argyll.make_chart(wd, False, "quick", "i1", "A4", pdf)
            pts = cc.patches(chart)
            assert chart["patches"] == len(pts) > 240 and chart["strips"] == -(-len(pts) // 20) and chart["pages"] == 3
            assert len({p["id"] for p in pts}) == len(pts) and all(p["loc"] for p in pts)
            kinds = {k: sum(p["kind"] == k for p in pts) for k in ("white", "k", "c", "m", "y")}
            assert kinds["white"] >= 4 and kinds["k"] >= 16 and min(kinds["c"], kinds["m"], kinds["y"]) >= 12
            assert "NUMBER_OF_SETS 1" in chart["ti1"] and "DENSITY_EXTREME_VALUES" in chart["ti1"]  # 2nd table kept
            doc = pdfium.PdfDocument(pdf)
            assert len(doc) == 3 and [round(v) for v in doc[0].get_size()] == [595, 842]
            img = doc[0].render(scale=300 / 72).to_pil().convert("RGB")
            px = round(10 / 25.4 * 300)
            fields, rows = argyll.first_table(chart["ti2"])
            first = next(r for r in rows if r[1].strip('"') == "A1")
            want = argyll.dev_of(first[2:5])
            got = img.getpixel((px + px // 2, px + px // 2))
            assert all(abs(a - b) <= 1 for a, b in zip(got, want, strict=True)), (got, want)  # device values, lossless
            doc.close()
            # measuring: the script the terminal window runs (chartread, exit code into "fertig")
            done = os.path.join(wd, "fertig")
            sh = argyll.script(wd, argyll.tool("chartread"), argyll.chartread_args(2, True, False))
            assert "-c2 -p testsatz" in sh and "fertig" in sh
            bat = argyll.script("C:\\M", "C:\\Argyll\\bin\\chartread.exe", argyll.chartread_args(), win=True)
            assert '>"fertig.tmp" echo %errorlevel%' in bat and "chcp 65001" in bat
            assert argyll.terminal(["sh", "x"], which=lambda n: "/usr/bin/" + n if n == "xterm" else None) == [
                "/usr/bin/xterm",
                "-e",
                "sh",
                "x",
            ]
            assert argyll.terminal(["sh"], which=lambda n: None) is None
            with open(os.path.join(wd, "testsatz.ti2"), "w") as f:
                f.write(chart["ti2"])

            def run(gamma):
                with open(os.path.join(wd, "messen.sh"), "w") as f:
                    f.write(argyll.script(wd, argyll.tool("chartread"), argyll.chartread_args()))
                assert argyll.finished(done) is None or os.remove(done) is None
                subprocess.run(
                    ["sh", os.path.join(wd, "messen.sh")],
                    input="\n",
                    text=True,
                    capture_output=True,
                    env=dict(os.environ, FAKE_GAMMA=str(gamma)),
                    timeout=60,
                )
                assert argyll.finished(done) == 0
                return cc.match(pts, colorlab.parse_cgats(argyll.measured(wd)))

            ref = run(1.0)
            assert cc.complete(pts, ref) and len(ref) == len(pts)
            now = run(1.25)
        finally:
            if old_bin is None:
                os.environ.pop("PASSERMARK_ARGYLL_BIN", None)
            else:
                os.environ["PASSERMARK_ARGYLL_BIN"] = old_bin
    # matching by device values when the ids differ (another program's file of the same set)
    by_dev = [
        {
            "name": "",
            "lab": now[p["id"]],
            "device": {f"RGB_{c}": v / 2.55 for c, v in zip("RGB", p["dev"], strict=True)},
        }
        for p in pts
    ]
    assert cc.match(pts, by_dev) == now
    same = cc.compare(pts, ref, ref)
    assert same["level"] == "ok" and same["mean"] == 0
    r = cc.compare(pts, now, ref)
    assert r["level"] in ("touch", "redo") and r["mean"] > 1.5 and r["grey"] > 1
    cur = cc.correction(pts, now, ref, False)
    assert set(cur) == {"r", "g", "b"} and cur["r"][0] == 0 and cur["r"][255] == 255 and cur["r"][128] > 135
    assert all(np.all(np.diff(cur[k]) >= 0) for k in "rgb")
    lab = _srgb_lab()
    ref2 = {p["id"]: lab(p["dev"]) for p in pts}
    fixed = {p["id"]: lab(tuple(cur["rgb"[i]][p["dev"][i]] for i in range(3)), 1.25) for p in pts}
    drift = {p["id"]: lab(p["dev"], 1.25) for p in pts}
    assert cc.compare(pts, fixed, ref2)["mean"] < cc.compare(pts, drift, ref2)["mean"] / 2  # brought back
    # grey mode
    gpts = [{"id": str(i), "loc": "", "kind": cc.classify((v,)), "dev": (v,)} for i, v in enumerate(range(0, 256, 5))]
    gref = {p["id"]: lab(p["dev"]) for p in gpts}
    gnow = {p["id"]: lab(p["dev"], 0.8) for p in gpts}
    gc = cc.correction(gpts, gnow, gref, True)
    assert set(gc) == {"k"} and gc["k"][128] < 128  # device too light: darker curve
    assert cc.correction(gpts, {}, gref, True) is None
    assert "250" not in cc.describe(None) and str(len(pts)) in cc.describe(chart)


def test_curves_in_the_job_and_badge():
    import datetime

    from pdfdruck import calibchart as cc
    from pdfdruck import planprint as pp

    ident = list(range(256))
    darker = [max(0, v - 20) if 0 < v < 255 else v for v in ident]
    curves = {"r": darker, "g": ident, "b": ident}
    lut = calib.job_lut({}, {}, False, curves)
    assert lut[0][128] == 108 and lut[1][128] == 128
    both = calib.job_lut({"brightness": 20}, {}, False, curves)
    light = calib.tables({"brightness": 20}, False)
    assert both[0][128] == darker[light[0][128]]  # taste first, then the measured correction
    assert calib.job_lut({}, {}, False, {"r": ident, "g": ident, "b": ident}) is None
    assert calib.job_lut({}, {}, True, {"k": "kaputt"}) is None
    with tempfile.TemporaryDirectory() as adm:
        cfg = {"calibration_dir": adm}
        c = calib.condition("P", "Plain", False)
        e = calib.load(c, cfg)
        e.update(curves=curves, correct=False, reference={"A1": [95, 0, 0]}, measured="2026-12-01", interval_days=7)
        calib.save(c, e, cfg)
        assert calib.lut_for(c, cfg) is None  # correction off
        e = calib.load(c, cfg)
        e["correct"] = True
        calib.save(c, e, cfg)
        assert calib.lut_for(c, cfg)[0][128] == 108
        e = calib.load(c, cfg)
        assert cc.due(e, datetime.date(2026, 12, 9)) and not cc.due(e, datetime.date(2026, 12, 5))
        assert "Korrektur an" in cc.badge(e) or "correction on" in cc.badge(e).lower()
        assert cc.badge({}) in ("Nicht kalibriert", "Not calibrated")
        sess = types.SimpleNamespace(cfg=cfg)
        roll = types.SimpleNamespace(media="Plain")
        assert calib.decode_lut(pp.adjustment(sess, "P", roll, pp.PlanSettings(color="color")))[0][128] == 108
        assert pp.adjustment(sess, "P", roll, pp.PlanSettings(color="color", calib_chart=True)) == ""  # chart: raw


def test_adjust_box_keeps_its_width():
    """1.21.6 (video of 17.12.): the "Anpassung" box had two QHBoxLayout rows – the print dialog flips such rows and
    its forms by width (common.restack), the two swung against each other: the window drew itself over and over
    (ghost copies of the colour section) and the preview was rendered again and again. Grids and a label that does
    not set the width keep the box at one width."""
    with open(os.path.join(os.path.dirname(__file__), "..", "pdfdruck", "gui", "adjustbox.py"), encoding="utf-8") as f:
        src = f.read().split("class AdjustBox", 1)[1]
    assert "QHBoxLayout(" not in src and "QGridLayout(" in src
    assert "QSizePolicy.Policy.Ignored" in src and "store_text" in src and "setToolTip(calib.store_text" in src


def test_calib_window_never_modal():
    """1.21.6 (18.12., Linux/GNOME): opened from the print dialog as a modal dialog of the main window, the window
    manager pinned it to the main window – on the other screen, in a corner, moving it moved the main window.
    Now: never modal, belongs to the window it was opened from, placed on that one's screen."""
    gui = os.path.join(os.path.dirname(__file__), "..", "pdfdruck", "gui")
    with open(os.path.join(gui, "maincolour.py"), encoding="utf-8") as f:
        src = f.read().split("def calib_dialog", 1)[1].split("\n    def ", 1)[0]
    assert ".exec()" not in src and "opener=opener" in src and "dlg.show()" in src
    with open(os.path.join(gui, "adjustbox.py"), encoding="utf-8") as f:
        ab = f.read()
    assert "opener=self.window()" in ab and "modal=True" not in ab
    with open(os.path.join(gui, "calibdialog.py"), encoding="utf-8") as f:
        cd = f.read()
    assert "super().__init__(opener or win)" in cd and "self.setModal(False)" in cd and "def _place" in cd


def test_loaded_media_and_argyll_folder():
    """1.21.6 (18.12.): the calibration window asks the device what is loaded – rolls (add-on/IPP/SNMP) by their
    media, sheets per tray (IPP, also RIPs) as information – and offers the driver's media types; where ArgyllCMS
    lies can be chosen by hand and is remembered."""
    import types

    from pdfdruck import argyll, ipp, l10n, rolls

    opt = types.SimpleNamespace(
        choices=[types.SimpleNamespace(value="Plain", text="Normalpapier"), types.SimpleNamespace(value="H", text="")]
    )
    caps = types.SimpleNamespace(roles={"mediatype": "MediaType"}, options={"MediaType": opt})
    assert calib.driver_media(caps) == [("Normalpapier", "Normalpapier"), ("H", "H")]
    assert calib.driver_media(None) == []
    old_for, old_q, old_host = rolls.for_printer, ipp.query, rolls.host_for
    try:
        rolls.for_printer = lambda ses, p, live=True, force=False: rolls.RollState(
            [rolls.Roll(914.0, name="Rolle 1", media="Plain Paper", weight=80), rolls.Roll(610.0, media="")], "addon"
        )
        r = calib.loaded_media(types.SimpleNamespace(cfg={}), "Epson")
        assert [v for v, _t in r["rolls"]] == ["Plain Paper"] and "914 mm" in r["rolls"][0][1] and r["trays"] == []
        rolls.for_printer = lambda ses, p, live=True, force=False: rolls.RollState([], "none", "", "10.0.0.5")
        ipp.query = lambda host, timeout=3.0: ipp.DeviceStatus(
            trays={
                "tray-1": ipp.TrayState("tray-1", (210, 297), "", 80, "stationery", 50, "Fach 1"),
                "tray-2": ipp.TrayState("tray-2", (320, 450), "", 300, "", 0, "Fach 2", media_name="Karton matt"),
            }
        )
        r = calib.loaded_media(types.SimpleNamespace(cfg={}), "Fiery")
        assert r["rolls"] == [] and r["trays"][0] == "Fach 1: 210 × 297 mm · 80 g · stationery"
        assert r["trays"][1].startswith("Fach 2: 320 × 450 mm · 300 g · Karton matt")
        rolls.host_for = lambda ses, p: ""
        rolls.for_printer = lambda ses, p, live=True, force=False: rolls.RollState([], "none", "x")
        assert calib.loaded_media(types.SimpleNamespace(cfg={}), "Weit weg")["note"] == "x"
        assert calib.loaded_media(None, "") == {"rolls": [], "trays": [], "origin": "", "note": ""}
    finally:
        rolls.for_printer, ipp.query, rolls.host_for = old_for, old_q, old_host
    old_bin = os.environ.pop("PASSERMARK_ARGYLL_BIN", None)
    try:
        with tempfile.TemporaryDirectory() as d:
            exe = ".exe" if os.name == "nt" else ""
            os.makedirs(os.path.join(d, "Argyll_V3.3.0", "bin"))
            for n in ("targen", "printtarg", "chartread"):
                with open(os.path.join(d, "Argyll_V3.3.0", "bin", n + exe), "w") as f:
                    f.write("x")
            assert argyll.set_dir(os.path.join(d, "leer")) == ["targen", "printtarg", "chartread", "spotread"]
            assert argyll.chosen_dir() != os.path.join(d, "leer")  # nothing there: not remembered
            assert argyll.set_dir(os.path.join(d, "Argyll_V3.3.0")) == ["spotread"]  # "bin" found too
            assert argyll.tool("chartread") == os.path.join(d, "Argyll_V3.3.0", "bin", "chartread" + exe)
            assert argyll.where() == os.path.join(d, "Argyll_V3.3.0", "bin")
            assert l10n.load_settings()[argyll.SETTINGS_KEY] == os.path.join(d, "Argyll_V3.3.0")
            argyll.set_dir("")
            assert argyll.chosen_dir() == ""
    finally:
        if old_bin is not None:
            os.environ["PASSERMARK_ARGYLL_BIN"] = old_bin


def test_status_what_this_print_gets():
    """1.21.6 (19.12.): the window says whether the calibration is applied to this print – and the add-on's log too."""
    from pdfdruck.l10n import tr

    c = calib.condition("Epson", "Plain Paper", False)
    st = calib.status(c, None, {})
    assert st == {
        "condition": c.label(),
        "calibrated": False,
        "correction": False,
        "fine": False,
        "quick": False,
        "applies": False,
    }
    assert calib.status_text(st, True) == tr("Keine Korrektur – dieser Druck geht unverändert")
    assert calib.status_text(st, False, "x") == ""  # nothing there: nothing to say
    e = calib.load(c)
    e.update(reference={"1": [50, 0, 0]}, correct=True, curves={k: list(range(256)) for k in "rgb"})
    e["fine"] = {"brightness": 5.0, "contrast": 0.0, "temperature": 0.0}
    calib.save(c, e)
    st = calib.status(c, None, {"brightness": 0, "contrast": 3, "temperature": 0})
    assert st["calibrated"] and st["correction"] and st["fine"] and st["quick"] and st["applies"]
    t = calib.status_text(st, True)
    assert t == tr("Wird bei diesem Druck angewendet: {0}").format(
        ", ".join((tr("Korrektur aus der Messung"), tr("Feinkorrektur"), tr("Anpassung dieses Drucks")))
    )
    no = calib.status_text(st, False, "Der Druckweg des Addons übernimmt die Kalibrierung nicht.")
    assert no == tr("Wird NICHT angewendet – {0}").format("Der Druckweg des Addons übernimmt die Kalibrierung nicht.")
    e = calib.load(c)
    e.update(correct=False, fine={})
    calib.save(c, e, expect_rev=e["rev"])
    assert calib.status_text(calib.status(c), True) == tr("Kalibriert, Korrektur aus – dieser Druck geht unverändert")


def test_dialog_builds():
    """The calibration window and the quick adjustment build with the Qt stand-in (no device, no printers)."""
    import subprocess

    here = os.path.dirname(os.path.abspath(__file__))
    script = r"""
import os, sys, tempfile, types
os.environ["XDG_CONFIG_HOME"] = os.environ["APPDATA"] = tempfile.mkdtemp()
from pdfdruck import calib
from pdfdruck.gui import adjustbox, calibdialog
adm = tempfile.mkdtemp()
sess = types.SimpleNamespace(cfg={"calibration_dir": adm}, caps_for=lambda p: None)
dlg = calibdialog.CalibDialog(None, sess, "P", "Plain", False)
assert dlg.pts() == []
dlg.cond = lambda: calib.condition("P", "Plain")  # the stand-in's combo boxes keep no items
c = dlg.cond()
e = calib.load(c, sess.cfg)
ti1 = "BEGIN_DATA_FORMAT\nSAMPLE_ID RGB_R RGB_G RGB_B\nEND_DATA_FORMAT\nBEGIN_DATA\n" + "".join(
    f"{i} {v} 100 100\n" for i, v in enumerate(range(0, 101, 5), 1)) + "END_DATA\n"
e["chart"] = {"ti1": ti1, "ti2": "", "size": "quick", "patches": 21}
calib.save(c, e, sess.cfg)
assert len(dlg.pts()) == 21
cgats = "BEGIN_DATA_FORMAT\nSAMPLE_ID LAB_L LAB_A LAB_B\nEND_DATA_FORMAT\nBEGIN_DATA\n" + "".join(
    f"{i} {40 + i} 0 0\n" for i in range(1, 22)) + "END_DATA\n"
dlg._use(cgats)
assert len(dlg.labs) == 21
dlg._save_reference()
assert calib.load(dlg.cond(), sess.cfg)["reference"]
box = adjustbox.AdjustBox()
box.set_context(calib.condition("P", "Plain"), True, "", sess.cfg)
assert box.quick() == {"brightness": 0.0, "contrast": 0.0, "temperature": 0.0}
box.set_context(None, False, "nein")
assert box.quick() == calib.values({})
# 1.21.7: the plan/poster window has no parent – "Kalibrieren …" finds the document window anyway, also without a
# known material (then only the printer goes to the calibration window)
calls = []
sig = types.SimpleNamespace(connect=lambda f: None)
main = types.SimpleNamespace(
    calib_dialog=lambda *a, **k: calls.append(a) or types.SimpleNamespace(changed=sig, finished=sig),
    isActiveWindow=lambda: True,
    isVisible=lambda: True,
)
from PySide6.QtWidgets import QApplication
QApplication.topLevelWidgets = staticmethod(lambda: [object(), main])
box.window = lambda: None
box.set_context(None, True, "", sess.cfg, "Epson", "kein Material")
assert box._main() is main and box.no_cond == "kein Material"
box._calibrate()
assert calls == [("Epson", "", False)]
box.set_context(calib.condition("Epson", "Matt 140", True), True, "", sess.cfg)
box._calibrate()
assert calls[-1] == ("Epson", "Matt 140", True)
print("OK")
"""
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([os.path.join(here, "_qtstub"), os.path.join(here, "..")]))
    r = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True, env=env, timeout=300)
    assert r.returncode == 0 and "OK" in r.stdout, r.stdout + r.stderr


TESTS = [
    test_curves_keep_the_rules,
    test_conditions_and_store,
    test_where_it_works_and_the_job_value,
    test_admin_folder_is_checked,
    test_strip_chart_measure_compare_correct,
    test_curves_in_the_job_and_badge,
    test_adjust_box_keeps_its_width,
    test_calib_window_never_modal,
    test_loaded_media_and_argyll_folder,
    test_status_what_this_print_gets,
    test_dialog_builds,
]

if __name__ == "__main__":
    for t in TESTS:
        t()
        print("ok", t.__name__)
