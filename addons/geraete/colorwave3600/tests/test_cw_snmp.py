# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
"""The on_rolls hook against a fake ColorWave on localhost (SNMP over UDP): rolls with grammage, raw rows in the
log, SNMP v1 fallback, no answer -> None, settings, papers remembered."""

from _stub import Api, FakeColorWave, load_addon, roll_row, run, submodule, table

addon = load_addon()
snmp = submodule("snmp")
snmp.TIMEOUT_S = 0.3

ROLLS_REAL = [  # the usual loading; the device reports no grammage in column 20
    roll_row(1, 914, "Papier 160 g"),
    roll_row(2, 914, "Papier 80 g"),
    roll_row(3, 841, "Papier 80 g"),
    roll_row(4, 594, "Papier 80 g"),
]


def _with(fake: FakeColorWave, settings=None, lang=""):
    snmp.PORT = fake.start()
    api = Api("lpd://127.0.0.1/lp", settings, lang)
    addon.register(api)
    return api


def test_registers_rolls_and_settings_only():
    """Only on_rolls and the settings – no print route, no plan defaults."""
    api = Api()
    addon.register(api)
    assert set(api.hooks) == {"rolls"}
    assert api.settings_spec["fields"][0]["key"] == "community"
    assert api.settings_spec["table"]["rows"] == "media"


def test_rolls_with_weight_from_the_name():
    """The device reports no grammage: it comes from the media name, so the two 914 mm rolls differ."""
    fake = FakeColorWave(table(ROLLS_REAL))
    try:
        api = _with(fake)
        rolls = api.hooks["rolls"]("Colorwave 3600-PS")
        assert [(r.width_mm, r.weight) for r in rolls] == [(914.0, 160), (914.0, 80), (841.0, 80), (594.0, 80)]
        assert [r.name for r in rolls] == ["Rolle 1", "Rolle 2", "Rolle 3", "Rolle 4"]
        assert [r.device for r in rolls] == ["roll-1", "roll-2", "roll-3", "roll-4"]
        assert all(r.origin == "snmp" and r.remaining_m == 50.0 for r in rolls)
        e = api.entry("rolls")
        assert e["host"] == "127.0.0.1" and e["device"] == "Oce ColorWave 3600"
        assert len(e["raw"]) == 4 and e["raw"][0]["media_name"] == "Papier 160 g" and e["raw"][0]["weight"] == -2
        assert [r["weight_from"] for r in e["rolls"]] == ["name"] * 4
        assert "rolls: same width, grammage missing or equal – the core takes the first roll" not in api.messages()
        assert all(n.startswith(("1.3.6.1.2.1.1.1.0", "1.3.6.1.2.1.43.8.2.1")) for _v, _p, n in fake.requests)
    finally:
        fake.stop()


def test_weight_from_the_device_and_from_the_table():
    """Column 20 when the device reports it and the user entered nothing; the user's table per paper first."""
    rows = [roll_row(1, 914, "Heavy", weight=160), roll_row(2, 914, "Standard"), roll_row(3, 841, "Standard")]
    fake = FakeColorWave(table(rows))
    try:
        api = _with(fake, {"table": {"Standard": {"weight": 80}}})
        rolls = api.hooks["rolls"]("Colorwave 3600-PS")
        assert [r.weight for r in rolls] == [160, 80, 80]
        assert [r["weight_from"] for r in api.entry("rolls")["rolls"]] == ["device", "setting", "setting"]
    finally:
        fake.stop()


def test_table_beats_one_value_for_all_papers():
    """The device reports the same grammage for every paper: the user's entries decide, the plan roll is known."""
    rows = [roll_row(1, 914, "Papier schwer", weight=80), roll_row(2, 914, "Papier", weight=80)]
    fake = FakeColorWave(table(rows))
    try:
        api = _with(fake)
        api.hooks["rolls"]("Colorwave 3600-PS")
        assert api.entry("rolls: same width, grammage missing or equal – the core takes the first roll")["widths"] == [
            914.0
        ]
        api = Api("lpd://127.0.0.1/lp", {"table": {"Papier schwer": {"weight": 160}, "Papier": {"weight": 80}}})
        addon.register(api)
        rolls = api.hooks["rolls"]("Colorwave 3600-PS")
        assert [r.weight for r in rolls] == [160, 80]
        assert [r["weight_from"] for r in api.entry("rolls")["rolls"]] == ["setting", "setting"]
        assert "rolls: same width, grammage missing or equal – the core takes the first roll" not in api.messages()
    finally:
        fake.stop()


def test_unknown_twins_are_logged_and_papers_remembered():
    """Same width, grammage unknown: rolls are still returned, the log says why the core may take the first;
    the papers become rows of the table (kept in the settings, also after a restart)."""
    rows = [roll_row(1, 914, "Standard"), roll_row(2, 914, "Bond"), roll_row(3, 594, "Bond")]
    fake = FakeColorWave(table(rows))
    try:
        api = _with(fake, {"community": "public"})
        rolls = api.hooks["rolls"]("Colorwave 3600-PS")
        assert [r.weight for r in rolls] == [0, 0, 0]
        assert api.entry("rolls: same width, grammage missing or equal – the core takes the first roll")["widths"] == [
            914.0
        ]
        assert api.settings()["table"] == {"Standard": {}, "Bond": {}}
        assert api.settings()["community"] == "public"
        api.hooks["rolls"]("Colorwave 3600-PS")
        assert [m for m in api.messages() if m == "papers remembered"] == ["papers remembered"]
    finally:
        fake.stop()


def test_snmp_v1_only():
    """A device that only speaks SNMP v1 is read as well."""
    fake = FakeColorWave(table(ROLLS_REAL), v1_only=True)
    try:
        api = _with(fake)
        rolls = api.hooks["rolls"]("Colorwave 3600-PS")
        assert len(rolls) == 4
        assert {v for v, _p, _o in fake.requests} == {snmp.V2C, snmp.V1}
    finally:
        fake.stop()


def test_no_answer_and_no_rolls_give_none():
    """No answer, no address or no roll in the table: None, so the core goes on with its own detection."""
    fake = FakeColorWave(silent=True)
    try:
        api = _with(fake)
        assert api.hooks["rolls"]("Colorwave 3600-PS") is None
        assert "SNMP: no answer" in api.entry("rolls: SNMP failed")["error"]
    finally:
        fake.stop()
    api = Api("")
    addon.register(api)
    assert api.hooks["rolls"]("Colorwave 3600-PS") is None
    assert "rolls: no address" in api.messages()
    fake = FakeColorWave({})  # answers, but has no Printer MIB
    try:
        api = _with(fake)
        assert api.hooks["rolls"]("Colorwave 3600-PS") is None
    finally:
        fake.stop()


def test_community_from_the_settings():
    """The community of the settings goes into the requests."""
    seen = []
    fake = FakeColorWave(table(ROLLS_REAL))
    orig = snmp.request

    def spy(community, *a, **k):
        seen.append(community)
        return orig(community, *a, **k)

    snmp.request = spy
    try:
        api = _with(fake, {"community": " plotter "})
        assert api.hooks["rolls"]("Colorwave 3600-PS")
        assert set(seen) == {"plotter"}
    finally:
        snmp.request = orig
        fake.stop()


def test_english_names():
    """Roll names come translated."""
    fake = FakeColorWave(table(ROLLS_REAL[:1]))
    try:
        api = _with(fake, lang="en")
        assert api.hooks["rolls"]("Colorwave 3600-PS")[0].name == "Roll 1"
    finally:
        fake.stop()


if __name__ == "__main__":
    run(dict(globals()))
