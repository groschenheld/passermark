# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Add-on Canon/Océ ColorWave 3600 (Plan & Poster): entry point for add-on API 1.

Registers:
  * on_rolls      – rolls read from the device over SNMP (the device has no IPP), with the grammage from the
                    device, from the table per paper or from the media name – so that plans go to the 80 g roll
                    and not to the 160 g roll of the same width
  * add_settings  – SNMP community and the grammage per paper (for papers whose grammage the device does not report)
Printing stays with the core (driver or LPR); colour and quality are not touched.
Only the API is used – no imports from the core (pdfdruck).
"""

from __future__ import annotations

from . import device, snmp

SETTINGS = {
    "title": "Grammatur je Papier",
    "table": {
        "rows": "media",
        "columns": [
            {
                "key": "weight",
                "label": "Grammatur g/m² (0 = automatisch)",
                "type": "int",
                "min": 0,
                "max": 400,
                "default": 0,
            },
        ],
    },
    "fields": [{"key": "community", "label": "SNMP-Community", "type": "text", "default": "public"}],
}


def _settings(api) -> dict:
    try:
        st = api.settings()
    except Exception:  # noqa: BLE001 – broken settings: defaults
        st = None
    return st if isinstance(st, dict) else {}


def rolls_for(api, printer: str):
    """Hook on_rolls: the rolls loaded in the ColorWave (None if the device cannot be asked – the core goes on)."""
    try:
        host = device.host_of(api.device_uri(printer))
    except Exception as e:  # noqa: BLE001 – no address: the core's own roll detection takes over
        api.log("rolls: no address", printer=printer, error=repr(e))
        return None
    if not host:
        api.log("rolls: no address", printer=printer)
        return None
    st = _settings(api)
    community = str(st.get("community") or "public").strip() or "public"
    table = st.get("table") if isinstance(st.get("table"), dict) else {}
    try:
        descr, raw = snmp.input_table(host, community)
    except snmp.SnmpError as e:
        api.log("rolls: SNMP failed", host=host, error=str(e))
        return None
    found = device.rolls(raw, table)
    api.log(
        "rolls",
        host=host,
        device=descr,
        raw=[device.readable(r) for r in raw],
        rolls=[{k: r[k] for k in ("source", "width_mm", "media", "weight", "weight_from", "empty")} for r in found],
    )
    twins = device.twins_without_weight(found)
    if twins:
        api.log("rolls: same width, grammage missing or equal – the core takes the first roll", widths=twins)
    if not found:
        return None
    remember_media(api, found)
    return [
        api.Roll(
            width_mm=r["width_mm"],
            name=api.tr("Rolle {0}").format(r["number"]) if r["number"] else r["label"],
            weight=r["weight"],
            media=r["media"],
            remaining_m=r["remaining_m"],
            origin="snmp",
            device=r["source"],
            empty=r["empty"],
        )
        for r in found
    ]


def remember_media(api, found: list) -> None:
    """Keep every paper read on a roll as a row of the grammage table, so the settings show it after a restart
    too – the core only knows the papers of the rolls read in the running session."""
    names = [r["media"] for r in found if r.get("media")]
    try:
        st = _settings(api)
        table = st.get("table") if isinstance(st.get("table"), dict) else {}
        new = [n for n in dict.fromkeys(names) if n not in table]
        if not new:
            return
        table = dict(table)
        for n in new:
            table[n] = {}  # empty = 0 = the grammage reported by the device or written in the name
        st["table"] = table
        api.save_settings(st)
        api.log("papers remembered", media=new)
    except Exception as e:  # noqa: BLE001 – remembering is a convenience; the rolls never depend on it
        api.log("papers not remembered", error=repr(e))


def _translated(api, spec: dict) -> dict:
    """The settings description with the labels translated."""
    out = dict(spec)
    out["title"] = api.tr(spec["title"])
    table = dict(spec["table"])
    table["columns"] = [dict(c, label=api.tr(c["label"])) for c in spec["table"]["columns"]]
    out["table"] = table
    out["fields"] = [dict(f, label=api.tr(f["label"])) for f in spec["fields"]]
    return out


def register(api):
    """Called once by the core when the add-on is loaded: register the hooks."""
    api.on_rolls(lambda printer: rolls_for(api, printer))
    api.add_settings(_translated(api, SETTINGS))
    api.log("registered", version=getattr(api, "version", "?"))
