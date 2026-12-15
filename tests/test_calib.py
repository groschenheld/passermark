# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
"""Calibration per print condition, step 1 (1.21.5): curves, storage, quick adjustment, where it works."""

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
    assert calib.encode({}, False) == "" and calib.decode("") is None
    v, g = calib.decode(calib.encode({"brightness": 5, "temperature": -7}, False))
    assert v == {"brightness": 5.0, "contrast": 0.0, "temperature": -7.0} and g is False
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
        printers_win.print_settings = lambda: ("raster", 0)
        assert printjob.adjust_possible(sess, "P", _Caps("win")) == (True, "")
        printers_win.print_settings = lambda: ("postscript", 0)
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
        v, gray = calib.decode(printjob.adjustment(sess, "P", _Caps(), {}, {"brightness": 5, "temperature": 3}))
        assert v == {"brightness": 15.0, "contrast": 0.0, "temperature": 3.0} and not gray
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


TESTS = [
    test_curves_keep_the_rules,
    test_conditions_and_store,
    test_where_it_works_and_the_job_value,
    test_admin_folder_is_checked,
]

if __name__ == "__main__":
    for t in TESTS:
        t()
        print("ok", t.__name__)
