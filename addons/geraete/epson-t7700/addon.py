# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Add-on Epson SureColor T7700D (Plan & Poster): entry point for add-on API 1.

Registers:
  * on_rolls          – rolls, width and paper read from the device over IPP (ipps, port 631)
  * on_plan_defaults  – plans: short side across the roll (the long side runs along the roll)
  * add_route         – print route "Epson IPP (Zusatz)": PWG raster straight to the device
  * add_settings      – print quality and the calibration per material
Only the API is used – no imports from the core (pdfdruck).
"""

from __future__ import annotations

from . import device, route
from . import ippclient as ipp

ROUTE_KEY = "epson-ipp"


def rolls_for(api, printer: str):
    """Hook on_rolls: the rolls loaded in the Epson (None if the device cannot be asked – the core goes on)."""
    try:
        dev = api.device_uri(printer)
    except Exception as e:  # noqa: BLE001 – no address: the core's own roll detection takes over
        api.log("rolls: no address", printer=printer, error=repr(e))
        return None
    try:
        uri, attrs = device.reach(dev, force=True)
    except ipp.IppError as e:
        api.log("rolls: device not reachable", device=dev, error=str(e))
        return None
    if not uri:
        api.log("rolls: no address", printer=printer, device=dev)
        return None
    found = device.rolls(attrs)
    device.remember(printer, found)
    api.log(
        "rolls",
        uri=uri,
        model=str((attrs.get("printer-make-and-model") or [""])[0]),
        rolls=[{k: r[k] for k in ("source", "width_mm", "media_type", "margins", "margins_tb")} for r in found],
    )
    remember_media(api, found)
    if not found:
        return None
    out = []
    for r in found:
        n = r["source"].split("-")[-1]
        out.append(
            api.Roll(
                width_mm=r["width_mm"],
                name=api.tr("Rolle {0}").format(n),
                weight=r["weight"],
                media=r["media"],
                origin="ipp",
                device=r["source"],
            )
        )
    return out


def remember_media(api, found: list) -> None:
    """Keep every paper read on a roll as a (neutral) row of the calibration table, so the settings show it
    after a restart too – the core only knows the papers of the rolls read in the running session."""
    names = [r["media"] for r in found if r.get("media")]
    try:
        st = api.settings() or {}
        table = st.get("table") if isinstance(st.get("table"), dict) else {}
        new = [n for n in dict.fromkeys(names) if n not in table]
        if not new:
            return
        table = dict(table)
        for n in new:
            table[n] = {}  # empty = all values at their default (0, unchanged)
        st["table"] = table
        api.save_settings(st)
        api.log("papers remembered", media=new)
    except Exception as e:  # noqa: BLE001 – remembering is a convenience; printing never depends on it
        api.log("papers not remembered", error=repr(e))


def plan_defaults(api, printer: str, kind: str):
    """Hook on_plan_defaults: plans go with the short side across the roll (Hias, 07.12.2026: a large plan was
    put with its long side across the roll – it must not be). Only a default; "Lage" in the dialog still rules."""
    if kind == "plan":
        return {"rotate": "short"}
    return None


SETTINGS = {
    "title": "Kalibrierung je Material",
    "table": {
        "rows": "media",
        "columns": [
            {"key": "brightness", "label": "Helligkeit", "type": "int", "min": -50, "max": 50, "default": 0},
            {"key": "contrast", "label": "Kontrast", "type": "int", "min": -50, "max": 50, "default": 0},
            {
                "key": "temperature",
                "label": "Farbtemperatur",
                "type": "int",
                "min": -50,
                "max": 50,
                "default": 0,
                "color_only": True,
            },
        ],
    },
    "fields": [
        {
            "key": "quality",
            "label": "Qualität",
            "type": "choice",
            "choices": [["5", "Hoch"], ["4", "Normal"]],
            "default": "5",
        }
    ],
}


def _translated(api, spec: dict) -> dict:
    """The settings description with the labels translated."""
    out = dict(spec)
    out["title"] = api.tr(spec["title"])
    table = dict(spec["table"])
    table["columns"] = [dict(c, label=api.tr(c["label"])) for c in spec["table"]["columns"]]
    out["table"] = table
    out["fields"] = [
        dict(f, label=api.tr(f["label"]), choices=[[k, api.tr(t)] for k, t in f.get("choices", [])])
        for f in spec["fields"]
    ]
    return out


def register(api):
    """Called once by the core when the add-on is loaded: register the hooks."""
    api.on_rolls(lambda printer: rolls_for(api, printer))
    api.on_plan_defaults(lambda printer, kind: plan_defaults(api, printer, kind))
    api.add_route(
        ROUTE_KEY,
        api.tr("Epson IPP (Zusatz)"),
        lambda job: route.send(api, job),
        lambda job: route.check(api, job),
    )
    api.add_settings(_translated(api, SETTINGS))
    api.log("registered", version=getattr(api, "version", "?"))
