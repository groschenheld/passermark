# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
"""The add-on in the real framework (pdfdruck/addons.py, Passermark 1.21.5): installed from its folder, loaded by
the manager, rolls, rotation and the print route through the core's own calls – against a fake Epson on
localhost. Settings, logs and add-ons go into temporary folders, never into the real ones."""

import importlib.util
import json
import os
import sys
import tempfile
import types

from _stub import ADDON, FakeEpson, core, make_pdf, media_col, run

PRINTER = "EPSON SC-T7700DPS Series"
TMP = tempfile.mkdtemp(prefix="pm-epson-core-")


def _framework():
    core("l10n")  # sets up sys.path and the temporary settings folders
    if importlib.util.find_spec("pdfdruck.addons") is None:
        return None
    return core("addons")


addons = _framework()


def _too_old() -> str:
    """The core's version if it is older than the add-on's "requires" (the manager would not load it), else ""."""
    with open(os.path.join(ADDON, "addon.json"), encoding="utf-8") as f:
        need = json.load(f)["requires"]
    have = str(getattr(sys.modules.get("pdfdruck"), "__version__", "0"))

    def key(v):
        return tuple(int(x) for x in v.split(".")[:3] if x.isdigit())

    return have if key(have) < key(need) else ""


def _loaded(uri: str):
    rolls = core("rolls")
    rolls.set_user_host(PRINTER, uri)
    addons.install_folder(ADDON)
    addons.reset()
    m = addons.manager()
    m.load()
    lo = m.loaded["epson-t7700"]
    assert lo.active, lo.error
    return m, lo


def _job(path: str, roll, color="gray", cancelled=None):
    return types.SimpleNamespace(
        pdf_path=path,
        printer=PRINTER,
        roll=roll,
        pieces=[(841.0, 300.0, False)],
        copies=1,
        color=color,
        kind="plan",
        title="Testplan",
        material=None,
        progress=lambda f: None,
        cancelled=cancelled or (lambda: False),
    )


def test_installed_loaded_and_matched():
    """Installed from the folder: tests are not copied, the add-on loads, fits the Epson, offers its route."""
    fake = FakeEpson()
    try:
        m, lo = _loaded(fake.start())
        assert not os.path.exists(os.path.join(lo.path, "tests"))
        assert [lo.manifest.id for lo in m.for_printer(PRINTER)] == ["epson-t7700"]
        assert m.for_printer("Colorwave 3600-PS") == []
        assert [k for _lo, k, _l in m.routes(PRINTER)] == ["epson-ipp"]
        assert m.chosen_route(PRINTER) == (lo, "epson-ipp")
        assert m.plan_defaults(PRINTER, "plan") == {} and m.plan_defaults(PRINTER, "poster") == {}
        assert lo.routes["epson-ipp"].get("calibrate") is True  # the core calibrates the strips (1.21.5)
    finally:
        fake.stop()


def test_rotation_as_hias_wants_it():
    """With the add-on loaded the core rotates automatically (least paper, 3 mm edge may be trimmed): A2 across the
    594 roll, A1 across the 841 roll, A0 along the 841 roll (Hias, 12.12.2026)."""
    m, _lo = _loaded("ipp://127.0.0.1:9/ipp/print")
    pp = core("planprint")
    rolls = core("rolls")
    s = pp.PlanSettings(**m.plan_defaults(PRINTER, "plan"))
    on = [rolls.Roll(594.0, name="594"), rolls.Roll(841.0, name="841")]
    for size, want in (
        ((420, 594), (594, 594, 420)),  # A2: across the 594 roll
        ((594, 841), (841, 841, 594)),  # A1: across the 841 roll
        ((841, 1189), (841, 841, 1189)),  # A0: along the 841 roll
        ((594.0, 420.0), (594, 594, 420)),  # A2 landscape as delivered
    ):
        f = pp.choose(size[0], size[1], on, s.rotate, s.edge_tol_mm)
        assert (round(f.width_mm), round(f.across), round(f.along)) == want, (size, f)


def test_rolls_through_the_core():
    """The core asks the add-on for the rolls: width, the device's paper name, the roll on the device."""
    fake = FakeEpson(rolls=[media_col("roll-1", 914.0, "stationery"), media_col("roll-2", 1117.6, "com.epson-matte")])
    try:
        m, lo = _loaded(fake.start())
        found, who = m.rolls(PRINTER)
        assert who is lo
        assert [(r.device, r.width_mm, r.media) for r in found] == [
            ("roll-1", 914.0, "Plain Paper"),
            ("roll-2", 1117.6, "Matte"),
        ]
        assert lo.media == ["Matte", "Plain Paper"]
    finally:
        fake.stop()


def test_plan_dialog_query_asks_the_add_on():
    """The plan dialog's background query (rolls.live, from 1.21.1) gets the add-on rolls, so the calibration knows
    the papers. Without it (core 1.21.0) the dialog bypasses add-ons: skipped here."""
    rolls = core("rolls")
    if not callable(getattr(rolls, "live", None)):
        print("skipped: core without rolls.live (1.21.0)")
        return
    fake = FakeEpson(rolls=[media_col("roll-1", 914.0, "com.epson-premium-glossy")])
    try:
        _m, lo = _loaded(fake.start())
        st = rolls.live(PRINTER, "127.0.0.1")
        assert st.origin == "addon" and [r.media for r in st.rolls] == ["Premium Glossy"], st
        assert "Premium Glossy" in lo.media
    finally:
        fake.stop()


def test_print_route_through_the_core():
    """run_route: check (Validate-Job), then send – printed, job number of the device."""
    fake = FakeEpson()
    try:
        m, lo = _loaded(fake.start())
        found, _who = m.rolls(PRINTER)
        pdf = os.path.join(TMP, "plan.pdf")
        make_pdf(pdf, 914, 300)
        res = m.run_route(lo, "epson-ipp", _job(pdf, found[0]))
        assert res.ok and res.job_id == 42, res
        assert fake.ops().count(0x0002) == 1
        assert lo.active
    finally:
        fake.stop()


def test_core_calibrates_the_epson_strips():
    """1.21.5: the route asks the core to calibrate. Nothing set -> the raster goes out untouched; quick adjustment
    brightness +25 -> lighter; the old table value of 0.1 for "Plain Paper" becomes the fine correction of the
    print condition (Epson + Plain Paper + colour) and lightens every print on it."""
    pp = core("planprint")
    calib = core("calib")
    pwgraster = core("pwgraster")
    fake = FakeEpson(rolls=[media_col("roll-1", 914.0, "stationery")])
    try:
        m, lo = _loaded(fake.start())
        found, _who = m.rolls(PRINTER)
        assert found[0].media == "Plain Paper"
        via = pp.addon_route(PRINTER)
        assert via == (lo, "epson-ipp") and m.route_option(lo, "epson-ipp", "calibrate")
        pdf = os.path.join(TMP, "grey.pdf")
        make_pdf(pdf, 914, 300, color=(0.5, 0.5, 0.5))
        piece = types.SimpleNamespace(across=914.0, along=300.0, rotated=False)
        run_ = types.SimpleNamespace(pieces=[(piece, 0, 0)], copies=1)
        sess = types.SimpleNamespace(cfg={"calibration_dir": tempfile.mkdtemp(prefix="pm-epson-cal-")})
        y, x = int(25 / 25.4 * 600), int(35 / 25.4 * 600)

        def grey(st):
            pp._send_addon(via, [pp._part(pdf, run_, found[0], "t", {})], PRINTER, 1, "t", st, None, False, sess)
            doc = [d for op, _r, d in fake.requests if op == 0x0002][-1]
            ((_hd, img),) = pwgraster.read(doc)
            assert (img[int(250 / 25.4 * 600)] == 255).all()  # paper white stays white
            return int(img[y, x, 0])

        v0 = grey(pp.PlanSettings(color="color"))
        assert 120 <= v0 <= 136, v0  # nothing set: untouched
        v1 = grey(pp.PlanSettings(color="color", adj_brightness=25))
        assert v1 > v0 + 10, (v0, v1)  # quick adjustment: lighter
        addons.save_settings_of("epson-t7700", {"table": {"Plain Paper": {"brightness": 30}}})
        st = pp.PlanSettings(color="color")
        v2 = grey(st)
        assert v2 > v0 + 10, (v0, v2)  # the table of 0.1 became the fine correction
        cond = pp.print_condition(PRINTER, found[0], st)
        assert calib.load(cond, sess.cfg)["fine"]["brightness"] == 30
    finally:
        fake.stop()


def test_stop_reaches_the_user():
    """A refused roll/paper stops in check: the core raises AddonError with the add-on's text, nothing printed."""
    fake = FakeEpson(reject={"media-col"})
    try:
        m, lo = _loaded(fake.start())
        found, _who = m.rolls(PRINTER)
        pdf = os.path.join(TMP, "plan2.pdf")
        make_pdf(pdf, 914, 300)
        try:
            m.run_route(lo, "epson-ipp", _job(pdf, found[0]))
        except addons.AddonError as e:
            assert "media-col" in str(e), e
        else:
            raise AssertionError("printed despite refused media")
        assert 0x0002 not in fake.ops()
        assert lo.active  # a refusal is no add-on error
    finally:
        fake.stop()


if __name__ == "__main__":
    if addons is None:
        print("skipped: this Passermark has no add-on framework (pdfdruck/addons.py, 1.21)")
        sys.exit(0)
    if _too_old():
        print(f"skipped: Passermark {_too_old()} is older than the add-on needs (addon.json requires)")
        sys.exit(0)
    run(dict(globals()))
