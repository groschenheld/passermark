# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
"""Rows of the SNMP input table -> rolls: width, grammage (device, table per paper, media name), roll detection,
order, address of the device."""

from _stub import run, submodule

dev = submodule("device")


def _row(idx="1.1", width_um=914000, weight=-2, media=b"", name=b"roll-1", descr=b"Roll 1", **extra):
    r = {
        "index": idx,
        "type": 6,
        "dimunit": 4,
        "xfeed_chosen": width_um,
        "capunit": 17,
        "level": 50,
        "media_name": media,
        "name": name,
        "description": descr,
        "weight": weight,
    }
    r.update(extra)
    return r


def test_weight_in_names():
    """Grammage written in a media name, in the usual spellings; nothing else counts as one."""
    cases = {
        "Papier 80 g": 80,
        "Bond 80g": 80,
        "Plain Paper 80gsm": 80,
        "Papier 160 g/m²": 160,
        "Paper 160g/m2": 160,
        "Papier 90 gr": 90,
        "Fotopapier 200 g/m^2": 200,
        "Papier 75,5 g": 75,
        "Rolle 2": 0,
        "914 mm": 0,
        "80 gloss": 0,
        "Papier 8 g": 0,  # below 40: no paper grammage
        "Karton 1000 g": 0,
        "80 g / 90 g": 0,  # two different numbers: unclear
        "": 0,
    }
    for text, want in cases.items():
        assert dev.weight_in(text) == want, (text, dev.weight_in(text), want)


def test_weight_order():
    """The user's table per paper wins; then column 20; the name comes last."""
    t = {"Papier 80 g": {"weight": 90}}
    r = dev.roll_of(_row(weight=80, media=b"Papier 80 g"), t)
    assert (r["weight"], r["weight_from"]) == (90, "setting")
    r = dev.roll_of(_row(weight=80, media=b"Papier 80 g"), {"Papier 80 g": {"weight": 0}})
    assert (r["weight"], r["weight_from"]) == (80, "device")
    r = dev.roll_of(_row(weight=-2, media=b"Papier 80 g"), t)
    assert (r["weight"], r["weight_from"]) == (90, "setting")
    r = dev.roll_of(_row(weight=-2, media=b"Papier 80 g"), {})
    assert (r["weight"], r["weight_from"]) == (80, "name")
    r = dev.roll_of(_row(weight=0, media=b"Standard"), {"Standard": {"weight": 0}})
    assert (r["weight"], r["weight_from"]) == (0, "")
    r = dev.roll_of(_row(weight=-2, media=b"", media_type=b"Papier 160 g"), None)
    assert (r["weight"], r["media"]) == (160, "Papier 160 g")


def test_broken_settings_are_ignored():
    """Rubbish in the table never breaks the roll detection."""
    for t in ({"Standard": "x"}, {"Standard": {"weight": "abc"}}, {"Standard": {"weight": 5000}}, "x", None):
        r = dev.roll_of(_row(media=b"Standard"), t)
        assert r["weight"] == 0 and r["weight_from"] == "", t


def test_width_units_and_remaining():
    """Micrometers and ten-thousandths of an inch; chosen width before declared width; metres and feet."""
    r = dev.roll_of(_row(width_um=841000))
    assert r["width_mm"] == 841.0 and r["remaining_m"] == 50.0 and not r["empty"]
    r = dev.roll_of(_row(dimunit=3, xfeed_chosen=-1, xfeed_declared=360000, capunit=16, level=100))
    assert r["width_mm"] == 914.4 and r["remaining_m"] == 30.48
    r = dev.roll_of(_row(level=0))
    assert r["empty"]


def test_rows_that_are_no_rolls():
    """Sheet trays and rows without a width are left out; a roll named as such counts even with type "other"."""
    assert dev.roll_of(_row(type=4, feed_chosen=297000, name=b"Tray 1", descr=b"Tray 1")) is None
    assert dev.roll_of(_row(xfeed_chosen=-2)) is None
    assert dev.roll_of(_row(dimunit=99)) is None
    assert dev.roll_of(_row(type=1, name=b"Rolle 3", descr=b"")) is not None
    assert dev.roll_of(_row(type=2, name=b"Input", descr=b"", feed_chosen=-1)) is not None


def test_source_and_label():
    """The source at the device keeps the roll number for the driver slot, also when the device names nothing."""
    r = dev.roll_of(_row(idx="1.3", name=b"", descr=b""))
    assert r["source"] == "roll-3" and r["number"] == "3"
    r = dev.roll_of(_row(idx="1.2", name=b"Roll 2", descr=b"Rolle 2 (oben)"))
    assert r["source"] == "Roll 2" and r["label"] == "Rolle 2 (oben)"


def test_order_of_the_device_and_twins():
    """Rolls in the order of the device (1.2 before 1.10); widths with two rolls and a missing or equal grammage."""
    rows = [
        _row("1.10", 594000, name=b"roll-10", media=b"Papier 80 g"),
        _row("1.1", 914000, name=b"roll-1", media=b"Papier"),
        _row("1.2", 914000, name=b"roll-2", media=b"Papier 80 g"),
    ]
    found = dev.rolls(rows)
    assert [r["source"] for r in found] == ["roll-1", "roll-2", "roll-10"]
    assert dev.twins_without_weight(found) == [914.0]
    found = dev.rolls(rows, {"Papier": {"weight": 160}})
    assert dev.twins_without_weight(found) == []
    found = dev.rolls(rows, {"Papier": {"weight": 80}})  # both 914 mm rolls 80 g: still the first one
    assert dev.twins_without_weight(found) == [914.0]


def test_host_of():
    """Address from what the core reports: URI, host, Windows port names."""
    cases = {
        "lpd://192.0.2.5/lp": "192.0.2.5",
        "socket://cw3600.local:9100": "cw3600.local",
        "192.0.2.5": "192.0.2.5",
        "IP_192.0.2.5": "192.0.2.5",
        "192.0.2.5-HPGL2": "192.0.2.5",
        "cw3600": "cw3600",
        "dnssd://Oce._ipp._tcp.local/": "",
        "": "",
    }
    for d, want in cases.items():
        assert dev.host_of(d) == want, (d, dev.host_of(d))


if __name__ == "__main__":
    run(dict(globals()))
