# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""The ColorWave 3600 on the network: its address and the rolls its SNMP input table reports.

What is known about the device (settings summary of the device, Dec. 2026):
  * no IPP and no port 9100 – LPR is on, so Passermark can read the rolls only over SNMP (Printer MIB);
  * typical rolls: 914 mm 160 g, 914 mm 80 g, 841 mm 80 g, 594 mm 80 g – they change several times a day.
Not known yet: whether the device reports the grammage (prtInputMediaWeight, column 20) and how it names its media.
Therefore the grammage is taken, in this order, from the user's table per paper (settings of the add-on), from
column 20 or from a number with "g" in the media name ("Papier 80 g", "Bond 80gsm", "160 g/m²"). The user's entry
comes first: the device may report one value for every paper (Hias, 09.12.2026: plans over 841 mm still on 160 g,
cause not known yet).
"""

from __future__ import annotations

import re
import urllib.parse

from .snmp import text as _text

CONTINUOUS_ROLL = 6
DIM_MM = {3: 0.00254, 4: 0.001}  # tenThousandthsOfInches, micrometers
CAP_M = {3: 2.54e-6, 4: 1e-6, 16: 0.3048, 17: 1.0}  # … feet, meters (8 = sheets: no length)
WEIGHT_MIN, WEIGHT_MAX = 40, 400
_ROLL = re.compile(r"roll|rolle|tekercs|rollo|rouleau", re.I)
_WEIGHT = re.compile(
    r"(?<![\d.,])(\d{2,3})(?:[.,]\d+)?\s*(?:g\s*/\s*m\s*(?:²|2|\^2)|gsm|grs?|g)(?![a-zäöüß])",
    re.I,
)


def host_of(device: str) -> str:
    """Host of a device URI or address: lpd://h/q, socket://h:9100, ipp://h/…, h, IP_10.0.0.5, 10.0.0.5-HPGL2 -> h."""
    d = (device or "").strip()
    if not d:
        return ""
    if "://" not in d:
        d = "x://" + d
    try:
        host = urllib.parse.urlsplit(d).hostname or ""
    except ValueError:
        return ""
    m = re.fullmatch(r"(?:ip_)?(\d{1,3}(?:\.\d{1,3}){3})(?:[-_].*)?", host, re.I)  # Windows ports
    if m:
        return m.group(1)
    if "._ipp" in host or host.upper().startswith("WSD-"):
        return ""  # DNS-SD / WSD names are no address
    return host


def queue_of(device: str) -> str:
    """LPR queue of an address lpd://host/queue ("" if there is none – the ColorWave takes any queue name)."""
    d = (device or "").strip()
    if not d.lower().startswith("lpd://"):
        return ""
    try:
        path = urllib.parse.urlsplit(d).path
    except ValueError:
        return ""
    return urllib.parse.unquote(path.strip("/"))


def weight_in(text: str) -> int:
    """Grammage written in a media name: "Papier 80 g" -> 80, "160g/m²" -> 160; 0 if there is none (or several)."""
    found = {int(m.group(1)) for m in _WEIGHT.finditer(text or "")}
    found = {w for w in found if WEIGHT_MIN <= w <= WEIGHT_MAX}
    return found.pop() if len(found) == 1 else 0


def _int(v):
    return v if isinstance(v, int) and not isinstance(v, bool) else None


def readable(raw: dict) -> dict:
    """A raw row with the texts decoded (for the log)."""
    return {k: (_text(v) if isinstance(v, bytes) else v) for k, v in raw.items()}


def is_roll(raw: dict, width_mm) -> bool:
    """Whether a row of the input table is a roll: type continuousRoll, a roll name, or a width without a length."""
    if raw.get("type") == CONTINUOUS_ROLL:
        return True
    if any(_ROLL.search(_text(raw.get(k))) for k in ("name", "description", "media_name")):
        return True
    if width_mm and raw.get("type") in (1, 2, None):  # "other"/"unknown": on plotters a roll has no length
        feed = _int(raw.get("feed_chosen"))
        if not feed or feed <= 0:
            feed = _int(raw.get("feed_declared"))
        return not (feed and feed > 0)
    return False


def roll_of(raw: dict, table: dict | None = None) -> dict | None:
    """One row of the input table -> roll dict (None if it is no roll or has no width).

    Keys: source (name of the source at the device, for the driver slot), label, width_mm, media, weight,
    weight_from ("setting" | "device" | "name" | ""), remaining_m, empty.
    ``table``: the user's grammage per paper, {media: {"weight": g}}.
    """
    f = DIM_MM.get(raw.get("dimunit"))
    x = _int(raw.get("xfeed_chosen"))
    if not x or x <= 0:
        x = _int(raw.get("xfeed_declared"))
    width = round(x * f, 1) if f and x and x > 0 else None
    if not width or not is_roll(raw, width):
        return None
    name, descr = _text(raw.get("name")), _text(raw.get("description"))
    media_name, media_type = _text(raw.get("media_name")), _text(raw.get("media_type"))
    media = media_name or media_type
    idx = str(raw.get("index", "")).split(".")[-1]
    weight, source = 0, ""
    if media and isinstance(table, dict):  # the user's entry wins: the device may report one value for all papers
        entry = table.get(media)
        try:
            w = int((entry or {}).get("weight") or 0) if isinstance(entry, dict) else 0
        except (TypeError, ValueError):
            w = 0
        if WEIGHT_MIN <= w <= WEIGHT_MAX:
            weight, source = w, "setting"
    w = _int(raw.get("weight"))
    if not weight and w and WEIGHT_MIN <= w <= WEIGHT_MAX:
        weight, source = w, "device"
    if not weight:
        for t in (media_name, media_type, descr):
            w = weight_in(t)
            if w:
                weight, source = w, "name"
                break
    remaining = None
    cf = CAP_M.get(raw.get("capunit"))
    lvl = _int(raw.get("level"))
    if cf and lvl is not None and lvl >= 0:
        remaining = round(lvl * cf, 2)
    return {
        "source": name or (f"roll-{idx}" if idx.isdigit() else descr),
        "label": descr or name,
        "number": idx if idx.isdigit() else "",
        "width_mm": width,
        "media": media,
        "weight": weight,
        "weight_from": source,
        "remaining_m": remaining,
        "empty": lvl == 0,
    }


def rolls(raw_rows: list, table: dict | None = None) -> list:
    """All rolls of the input table, in the order of the device."""

    def key(r):
        return [int(p) if p.isdigit() else 0 for p in str(r.get("index", "")).split(".")]

    out = []
    for raw in sorted(raw_rows, key=key):
        r = roll_of(raw, table)
        if r:
            out.append(r)
    return out


def twins_without_weight(found: list) -> list:
    """Widths that occur on more than one roll whose grammages are missing or equal – there the core cannot tell
    plan paper from heavy paper and takes the first roll."""
    by_width: dict = {}
    for r in found:
        by_width.setdefault(r["width_mm"], []).append(r)
    out = []
    for w, rs in by_width.items():
        ws = [r["weight"] for r in rs]
        if len(rs) > 1 and (0 in ws or len(set(ws)) < len(ws)):
            out.append(w)
    return sorted(out)
