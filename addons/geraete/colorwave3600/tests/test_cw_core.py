# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
"""The add-on in the real framework (pdfdruck/addons.py, Passermark 1.21): installed from its folder, loaded by
the manager, matched to the ColorWave, rolls through the core's own calls and the roll the core then chooses for a
large plan – against a fake ColorWave on localhost. Settings, logs and add-ons go into temporary folders."""

import importlib.util
import os
import sys
import tempfile
import types

from _stub import ADDON, FakeColorWave, FakeLpd, core, roll_row, run, table

PRINTER = "Colorwave 3600-PS"
ROWS = [  # the usual loading; the device reports no grammage in column 20, but names it in the media name
    roll_row(1, 914, "Papier 160 g"),
    roll_row(2, 914, "Papier 80 g"),
    roll_row(3, 841, "Papier 80 g"),
    roll_row(4, 594, "Papier 80 g"),
]


def _framework():
    core("l10n")  # sets up sys.path and the temporary settings folders
    if importlib.util.find_spec("pdfdruck.addons") is None:
        return None
    return core("addons")


addons = _framework()


def _loaded(port: int):
    rolls = core("rolls")
    rolls.set_user_host(PRINTER, "127.0.0.1")
    addons.install_folder(ADDON)
    addons.reset()
    m = addons.manager()
    m.load()
    lo = m.loaded["colorwave3600"]
    assert lo.active, lo.error
    snmp = sys.modules["passermark_addons.colorwave3600.snmp"]
    snmp.PORT, snmp.TIMEOUT_S = port, 0.3
    return m, lo


def test_installed_loaded_and_matched():
    """Installed from the folder: tests are not copied, the add-on loads and fits only the ColorWave 3600."""
    fake = FakeColorWave(table(ROWS))
    try:
        m, lo = _loaded(fake.start())
        assert not os.path.exists(os.path.join(lo.path, "tests"))
        for name in (PRINTER, "Colorwave 3600-HPGL2", "Océ ColorWave 3600", "CW3600 Plan"):
            assert [x.manifest.id for x in m.for_printer(name, "-")] == ["colorwave3600"], name
        for name in ("Canon colorWAVE 3800", "Colorwave 3500", "EPSON SC-T7700DPS Series"):
            assert m.for_printer(name, "-") == [], name
        assert [(x.manifest.id, k) for x, k, _label in m.routes(PRINTER)] == [("colorwave3600", "lpr-ticket")]
        assert m.chosen_route(PRINTER) == (lo, "lpr-ticket")  # the core takes an add-on's route by itself
        assert m.plan_defaults(PRINTER, "plan") == {}
    finally:
        fake.stop()


def test_large_plan_goes_to_the_80_g_roll():
    """The core asks the add-on for the rolls and then puts a 914 mm plan on the 80 g roll. Without the add-on
    (the core's own reading of the same rows) the grammage is unknown and the first roll – 160 g – wins."""
    planprint, rolls, snmp_core = core("planprint"), core("rolls"), core("snmp")
    fake = FakeColorWave(table(ROWS))
    try:
        m, lo = _loaded(fake.start())
        found, who = m.rolls(PRINTER)
        assert who is lo
        st = rolls.for_printer(None, PRINTER)
        assert st.origin == "addon"
        assert [(r.width_mm, r.weight, r.device) for r in st.rolls] == [
            (914.0, 160, "roll-1"),
            (914.0, 80, "roll-2"),
            (841.0, 80, "roll-3"),
            (594.0, 80, "roll-4"),
        ]
        ok, note = planprint.eligible(st.rolls, (80,))
        assert not note and [r.device for r in ok] == ["roll-2", "roll-3", "roll-4"]
        fit = planprint.choose(914, 1100, ok)
        assert ok[fit.roll].device == "roll-2" and ok[fit.roll].weight == 80

        # the same rows read the core's way: no grammage -> the 160 g roll is taken
        snmp = sys.modules["passermark_addons.colorwave3600.snmp"]
        _descr, raw = snmp.input_table("127.0.0.1")
        plain = rolls.from_snmp([snmp_core.interpret_row(r) for r in raw])
        assert [r.weight for r in plain] == [0, 0, 0, 0]
        ok2, _n = planprint.eligible(plain, (80,))
        fit2 = planprint.choose(914, 1100, ok2)
        assert ok2[fit2.roll].device == "roll-1"
    finally:
        fake.stop()


def _job(path, roll, color="color"):
    return types.SimpleNamespace(  # as planprint._send_addon builds it
        pdf_path=path,
        printer=PRINTER,
        roll=roll,
        pieces=[(914.0, 1100.0, False)],
        copies=1,
        color=color,
        kind="plan",
        title="Plan",
        material=None,
        progress=lambda f: None,
        cancelled=lambda: False,
    )


def test_large_plan_over_the_route_names_the_80_g_roll():
    """The roll the core chose for a 914 mm plan goes to the device as "MediaSource roll 2" (80 g), not left to
    the device (which would take roll 1, 160 g). Greyscale is stopped by the check, the add-on stays active."""
    planprint, rolls = core("planprint"), core("rolls")
    fake, lpd = FakeColorWave(table(ROWS)), FakeLpd()
    fd, path = tempfile.mkstemp(suffix=".pdf")
    os.write(fd, b"%PDF-1.7\n%%EOF\n")
    os.close(fd)
    try:
        m, lo = _loaded(fake.start())
        sys.modules["passermark_addons.colorwave3600.ojt"].PORT = lpd.start()
        st = rolls.for_printer(None, PRINTER)
        ok, _note = planprint.eligible(st.rolls, (80,))
        roll = ok[planprint.choose(914, 1100, ok).roll]
        res = m.run_route(lo, "lpr-ticket", _job(path, roll))
        assert res.ok and res.job_id
        data = lpd.wait()[0]["data"]
        assert b"\tMediaSource roll 2\r\n" in data and data.endswith(b"%!*OceJobData%!\r\n%PDF-1.7\n%%EOF\n")
        try:
            m.run_route(lo, "lpr-ticket", _job(path, roll, "gray"))
        except addons.AddonError as e:
            assert "Graustufen" in str(e)
        else:
            raise AssertionError("grey printed")
        assert len(lpd.jobs) == 1 and lo.active
    finally:
        fake.stop()
        lpd.stop()
        os.remove(path)


def test_switched_off_the_core_prints_itself():
    """ticket_route off: no route after the next load, the core prints as without the add-on."""
    fake = FakeColorWave(table(ROWS))
    try:
        addons.save_settings_of("colorwave3600", {"ticket_route": False})
        m, lo = _loaded(fake.start())
        assert m.routes(PRINTER) == [] and m.chosen_route(PRINTER) is None
        assert lo.active and m.rolls(PRINTER)[1] is lo
    finally:
        addons.save_settings_of("colorwave3600", {})
        fake.stop()


def test_papers_stay_in_the_settings():
    """The papers read become rows of the grammage table – also after a restart."""
    fake = FakeColorWave(table(ROWS))
    try:
        m, lo = _loaded(fake.start())
        m.rolls(PRINTER)
        assert lo.media == ["Papier 160 g", "Papier 80 g"]
        addons.reset()
        m2 = addons.manager()
        m2.load()
        assert {"Papier 160 g", "Papier 80 g"} <= set(addons.settings_of("colorwave3600")["table"])
    finally:
        fake.stop()


def test_device_silent_core_goes_on():
    """No answer from the device: the add-on gives nothing, stays active, the core uses its own detection."""
    fake = FakeColorWave(silent=True)
    try:
        m, lo = _loaded(fake.start())
        assert m.rolls(PRINTER) == (None, None)
        assert lo.active
    finally:
        fake.stop()


if __name__ == "__main__":
    if addons is None:
        print("skipped: this Passermark has no add-on framework (pdfdruck/addons.py, 1.21)")
        sys.exit(0)
    run(dict(globals()))
