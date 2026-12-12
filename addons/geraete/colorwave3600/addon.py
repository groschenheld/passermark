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
  * log_driver    – Windows: the ticket lines of the installed driver's PPD into the log (read only)
  * add_settings  – SNMP community and the grammage per paper (for papers whose grammage the device does not report)
  * add_route     – unless switched off in the settings: "LPR mit Rollenwahl (Job-Ticket)": the PDF over LPR with an Océ Job Ticket "MediaSource roll <n>",
                    so the device prints on the roll Passermark chose (without a ticket it takes its default:
                    the first roll of the fitting width). Greyscale is refused: the ticket knows no colour mode.
Colour and quality are not touched.
Only the API is used – no imports from the core (pdfdruck).
"""

from __future__ import annotations

import os

from . import device, driverinfo, ojt, snmp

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
    "fields": [
        {"key": "community", "label": "SNMP-Community", "type": "text", "default": "public"},
        {
            "key": "ticket_route",
            "label": "Druckweg „LPR mit Rollenwahl (Job-Ticket)“ anbieten (wirkt nach Neustart)",
            "type": "bool",
            "default": True,
        },
        {
            "key": "ticket_form",
            "label": "Form des Job-Tickets",
            "type": "choice",
            "choices": [["driver", "Wie der Océ-Treiber"], ["manual", "Wie im Handbuch (OJT 2.0, wie 0.2.0)"]],
            "default": "driver",
        },
    ],
}


def _settings(api) -> dict:
    try:
        st = api.settings()
    except Exception:  # noqa: BLE001 – broken settings: defaults
        st = None
    return st if isinstance(st, dict) else {}


_DRIVER_LOGGED: set = set()


def log_driver(api, printer: str) -> None:
    """Once per printer and run: the ticket lines of the installed Windows driver (PPD) into the log – only read,
    to find the job ticket words for print quality and colour mode (see driverinfo)."""
    if printer in _DRIVER_LOGGED:
        return
    _DRIVER_LOGGED.add(printer)
    info = driverinfo.read(printer)
    if info is None:
        api.log("driver: not read", printer=printer)
    else:
        api.log("driver", printer=printer, **info)


def rolls_for(api, printer: str):
    """Hook on_rolls: the rolls loaded in the ColorWave (None if the device cannot be asked – the core goes on)."""
    log_driver(api, printer)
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


ROUTE = "lpr-ticket"


def _address(api, printer: str) -> tuple:
    """(host, queue) of the printer: queue from lpd://host/queue, else "lp" (the ColorWave takes any name)."""
    try:
        uri = api.device_uri(printer) or ""
    except Exception:  # noqa: BLE001 – no address
        uri = ""
    return device.host_of(uri), device.queue_of(uri) or "lp"


def _user() -> str:
    return os.environ.get("USERNAME") or os.environ.get("USER") or ""


def _note(level: str, text: str) -> dict:
    return {"level": level, "text": text}


def _parts(job) -> list:
    """The print pages of the job: ``job.parts`` if the core hands several plans as one job (proposal, see README:
    each with pdf_path and roll; job.copies = sets, job.collate), else the job itself."""
    parts = getattr(job, "parts", None)
    return list(parts) if isinstance(parts, (list, tuple)) and parts else [job]


def check_job(api, job) -> list:
    """Check before the route prints: greyscale, address, roll number at the device. Errors stop the print.

    Greyscale passes only if the core already made the PDF grey (``job.gray_pdf`` True – proposal, as the core does
    for LPR since 1.21.2): the ticket has no colour mode, a colour PDF would print in colour."""
    notes = []
    if getattr(job, "color", "") == "gray" and getattr(job, "gray_pdf", False) is not True:
        notes.append(
            _note(
                "error",
                api.tr(
                    "Graustufen gehen über diesen Druckweg nicht: Das Job-Ticket kennt keinen Farbmodus, die "
                    "ColorWave würde farbig drucken. Am Addon-Knopf einen anderen Druckweg wählen."
                ),
            )
        )
    host, _queue = _address(api, job.printer)
    if not host:
        notes.append(
            _note("error", api.tr("Keine Geräteadresse für {0}. Unter „Rollen …“ eintragen.").format(job.printer))
        )
    for roll in [getattr(p, "roll", None) for p in _parts(job)]:
        if not ojt.roll_number(roll):
            name = (getattr(roll, "name", "") or getattr(roll, "device", "") or "–") if roll is not None else "–"
            notes.append(
                _note("error", api.tr("Rolle am Gerät unbekannt ({0}). Bitte die Rollen neu lesen.").format(name))
            )
            break
    if notes:
        api.log(
            "route: refused", printer=job.printer, color=getattr(job, "color", ""), notes=[n["text"] for n in notes]
        )
    return notes


def send_job(api, job) -> dict:
    """Send the print page with the job ticket. Never raises: an exception would switch the add-on off."""
    try:
        host, queue = _address(api, job.printer)
        parts = _parts(job)
        rolls = [ojt.roll_number(p.roll) for p in parts]
        copies = max(1, int(getattr(job, "copies", 1) or 1))
        collate = getattr(job, "collate", True) is not False
        title = str(getattr(job, "title", "") or "Passermark")
        user = _user()
        form = _settings(api).get("ticket_form")
        form = form if form in ojt.FORMS else "driver"
        if len(parts) == 1:
            tkt = ojt.ticket(rolls[0], copies, title, user, form)
        else:
            tkt = ojt.ticket_set(rolls, copies, collate, title, user, form)
        api.log(
            "route: send",
            printer=job.printer,
            queue=queue,
            roll=rolls[0] if len(rolls) == 1 else rolls,
            roll_device=[getattr(p.roll, "device", "") for p in parts],
            width_mm=getattr(parts[0].roll, "width_mm", None),
            weight=getattr(parts[0].roll, "weight", None),
            copies=copies,
            collate=collate,
            color=getattr(job, "color", ""),
            gray_pdf=getattr(job, "gray_pdf", False) is True,
            form=form,
            ticket=tkt.decode("ascii").splitlines(),
        )
        num = ojt.send(host, queue, [p.pdf_path for p in parts], tkt, title, user, job.progress, job.cancelled)
    except ojt.LprError as e:
        if getattr(job, "cancelled", lambda: False)():
            api.log("route: cancelled", printer=job.printer)
            return {"ok": False, "message": api.tr("Abgebrochen.")}
        api.log("route: failed", printer=job.printer, error=str(e))
        return {"ok": False, "message": api.tr("Die ColorWave hat den Auftrag nicht angenommen: {0}").format(e)}
    except Exception as e:  # noqa: BLE001 – report, do not switch the add-on off
        api.log("route: failed", printer=getattr(job, "printer", ""), error=repr(e))
        return {"ok": False, "message": api.tr("Die ColorWave hat den Auftrag nicht angenommen: {0}").format(e)}
    api.log("route: sent", printer=job.printer, job=num, rolls=rolls)
    shown = ", ".join(str(r) for r in dict.fromkeys(rolls))
    return {"ok": True, "message": api.tr("An Rolle {0} gesendet.").format(shown), "job_id": num}


def _translated(api, spec: dict) -> dict:
    """The settings description with the labels translated."""
    out = dict(spec)
    out["title"] = api.tr(spec["title"])
    table = dict(spec["table"])
    table["columns"] = [dict(c, label=api.tr(c["label"])) for c in spec["table"]["columns"]]
    out["table"] = table
    out["fields"] = [
        dict(
            f,
            label=api.tr(f["label"]),
            **({"choices": [[k, api.tr(t)] for k, t in f["choices"]]} if "choices" in f else {}),
        )
        for f in spec["fields"]
    ]
    return out


def register(api):
    """Called once by the core when the add-on is loaded: register the hooks."""
    api.on_rolls(lambda printer: rolls_for(api, printer))
    api.add_settings(_translated(api, SETTINGS))
    # On unless switched off: the core takes an add-on's route for plan and poster by itself; switching it off
    # leaves printing to the core (driver or "Druckweg …") – rolls and grammage still come from the add-on.
    route = _settings(api).get("ticket_route") is not False
    if route:
        api.add_route(
            ROUTE,
            api.tr("LPR mit Rollenwahl (Job-Ticket)"),
            lambda job: send_job(api, job),
            lambda job: check_job(api, job),
        )
    api.log("registered", version=getattr(api, "version", "?"), ticket_route=route)
