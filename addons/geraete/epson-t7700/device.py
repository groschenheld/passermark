# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""The Epson on the network: its IPP address, what it reports (rolls, formats, state) and job states.

Facts found at the device (Epson print program, Nov./Dec. 2026):
  * IPP 2.0 over TLS: ipps://<address>:631/ipp/print, self-signed certificate. The machine fleet (virtual
    printers for tests) speaks plain ipp only: on 631 with its own IP, on 6310 and up in ports mode.
  * Rolls are media-source roll-1, roll-2 …; media-col-ready lists a roll once with margins and possibly once
    more without (borderless) – the entry with margins counts.
  * Media types are Epson keywords (com.epson-…, stationery). The user paper com.epson-usersetting must never be
    sent back as media-type: it never matches the loaded paper and the job is held.
"""

from __future__ import annotations

import re
import time
import urllib.parse

from . import ippclient as ipp

PORT = 631
PORT_ALT = 443  # the core's own roll query also tries ipps on 443 – some firmware answers only there
RAW_PORTS = (515, 9100, 9101, 9102, 9103)  # LPD and raw printing: never send IPP there (it prints as text)
REACH_TIMEOUT_S = 5.0  # per address tried
PATH = "/ipp/print"
USER_PAPER = "com.epson-usersetting"
PWG_MIME = "image/pwg-raster"
CACHE_S = 10

PRINTER_ATTRS = [
    "printer-make-and-model",
    "printer-state",
    "printer-state-reasons",
    "printer-is-accepting-jobs",
    "media-col-ready",
    "media-source-supported",
    "media-type-supported",
    "document-format-supported",
    "print-color-mode-supported",
    "pwg-raster-document-resolution-supported",
    "pwg-raster-document-type-supported",
]

JOB_STATES = {3: "pending", 4: "pending-held", 5: "processing", 6: "processing-stopped", 7: "canceled"}
JOB_STATES.update({8: "aborted", 9: "completed"})

_cache: dict = {}  # uri -> (time, attrs)
_working: dict = {}  # first candidate uri -> the uri that answered last time
_media_types: dict = {}  # (printer, source) -> media-type keyword (from the last roll query)


def host_of(device: str) -> str:
    """Host of a device URI or address: ipp://h:631/…, socket://h:9100, lpd://h/q, h, IP_10.0.0.5 -> h."""
    d = (device or "").strip()
    if not d:
        return ""
    if "://" not in d:
        d = "x://" + d
    try:
        host = urllib.parse.urlsplit(d).hostname or ""
    except ValueError:
        return ""
    m = re.fullmatch(r"(?:ip_)?(\d{1,3}(?:\.\d{1,3}){3})(?:[-_].*)?", host, re.I)  # Windows port "IP_10.0.0.5"
    if m:
        return m.group(1)
    if "._ipp" in host or host.upper().startswith("WSD-"):
        return ""  # DNS-SD / WSD names are no address
    return host


def uri_for(device: str) -> str:
    """IPP address of the Epson: ipps on port 631 – an ipp:// or ipps:// URI with a path is kept as it is."""
    d = (device or "").strip()
    if re.match(r"^ipps?://", d, re.I) and urllib.parse.urlsplit(d).path not in ("", "/"):
        return d
    host = host_of(d)
    return f"ipps://{host}:{PORT}{PATH}" if host else ""


def _given_port(device: str) -> tuple:
    """(scheme, port) of an address that names an IPP port itself ("h:6310", "ipp://h:6310", "ipps://h:8443"),
    else ("", 0). Ports of socket:// and lpd:// queues and the raw/LPD ports never count: an IPP request sent
    there would be printed as text."""
    d = (device or "").strip()
    scheme = d.split("://", 1)[0].lower() if "://" in d else ""
    if scheme not in ("", "ipp", "ipps", "http", "https"):
        return "", 0
    try:
        port = urllib.parse.urlsplit(d if scheme else "x://" + d).port
    except ValueError:
        return "", 0
    if not port or port in RAW_PORTS:
        return "", 0
    return ("ipps" if scheme in ("ipps", "https") else "ipp"), port


def candidates(device: str) -> list:
    """IPP addresses to try for a device address from the core, in this order:
      1. an IPP port named in the address itself (machine fleet in ports mode: 6310 and up);
      2. ipps on 631, then on 443 (real Epson, as the core's own query);
      3. plain ipp on 631 (machine fleet with its own IP – it offers no TLS; a real Epson answers there too).
    An ipp:// or ipps:// URI with a path is kept as it is (only that one)."""
    first = uri_for(device)
    if not first:
        return []
    d = (device or "").strip()
    if re.match(r"^ipps?://", d, re.I) and urllib.parse.urlsplit(d).path not in ("", "/"):
        return [first]
    host = host_of(d)
    out = []
    scheme, port = _given_port(d)
    if port:
        out.append(f"{scheme}://{host}:{port}{PATH}")
    out += [first, f"ipps://{host}:{PORT_ALT}{PATH}", f"ipp://{host}:{PORT}{PATH}"]
    return list(dict.fromkeys(out))


def reach(device: str, force: bool = False) -> tuple:
    """(uri, attributes) of the first candidate that answers; the one that worked is tried first next time.
    Raises ipp.IppError with the errors of all candidates (the log shows every address tried); ("", {}) if
    there is no address at all."""
    cands = candidates(device)
    if not cands:
        return "", {}
    known = _working.get(cands[0])
    if known in cands:
        cands = [known] + [c for c in cands if c != known]
    errors = []
    for uri in cands:
        try:
            attrs = attributes(uri, force=force, timeout=REACH_TIMEOUT_S)
        except ipp.IppError as e:
            errors.append(f"{uri}: {e}")
            continue
        _working[candidates(device)[0]] = uri
        return uri, attrs
    raise ipp.IppError("; ".join(errors))


def attributes(uri: str, force: bool = False, timeout: float = 8.0) -> dict:
    """Get-Printer-Attributes (printer group) – cached a few seconds. Raises ipp.IppError."""
    hit = _cache.get(uri)
    if hit and not force and time.time() - hit[0] < CACHE_S:
        return hit[1]
    a = ipp.call(uri, ipp.OP_GET_PRINTER_ATTRIBUTES, {"requested-attributes": PRINTER_ATTRS}, timeout=timeout)
    if not a.ok:
        raise ipp.IppError(f"Get-Printer-Attributes 0x{a.status:04x} {a.message()}".strip(), a.status)
    attrs = a.group("printer")
    _cache[uri] = (time.time(), attrs)
    return attrs


def _one(col: dict, key: str, default=None):
    v = col.get(key)
    return v[0] if isinstance(v, list) and v else default


def paper_name(media_type: str, info: str = "") -> str:
    """Readable media name in the device's words: Plain Paper, a user paper's name on the device (else User
    Paper), else the keyword in words (com.epson-premium-glossy -> Premium Glossy). Deliberately not translated:
    the name is also the key of the calibration per material and must not change with the language."""
    t = (media_type or "").strip()
    if t == USER_PAPER:
        return info.strip() or "User Paper"
    if t in ("", "stationery"):
        return "Plain Paper"
    t = re.sub(r"^com\.epson-", "", t).replace("-", " ").replace("_", " ")
    return " ".join(w.capitalize() for w in t.split())


def rolls(attrs: dict) -> list:
    """Loaded rolls from media-col-ready: [{"source", "width_mm", "media_type", "media", "margins", "margins_tb",
    "weight"}], sorted by source. ``margins`` is left/right, ``margins_tb`` top/bottom, in 1/100 mm.
    Borderless duplicates are dropped; a roll that exists only borderless is kept."""
    by_src: dict = {}
    for col in attrs.get("media-col-ready", []) or []:
        if not isinstance(col, dict):
            continue
        src = str(_one(col, "media-source", "") or "")
        if not src.startswith("roll"):
            continue
        size = _one(col, "media-size")
        x = _one(size, "x-dimension") if isinstance(size, dict) else None
        if not isinstance(x, int) or x <= 0:
            continue
        margins = [int(_one(col, k, 0) or 0) for k in ("media-left-margin", "media-right-margin")]
        entry = {
            "source": src,
            "width_mm": x / 100.0,
            "media_type": str(_one(col, "media-type", "") or ""),
            "media": paper_name(str(_one(col, "media-type", "") or ""), str(_one(col, "media-info", "") or "")),
            "margins": margins,
            "margins_tb": [int(_one(col, k, 0) or 0) for k in ("media-top-margin", "media-bottom-margin")],
            "weight": int(_one(col, "media-weight-metric", 0) or 0),
        }
        old = by_src.get(src)
        if old is None or (max(old["margins"]) == 0 and max(margins) > 0):
            by_src[src] = entry
    return [by_src[k] for k in sorted(by_src)]


def remember(printer: str, found: list) -> None:
    """Keep the media-type keyword per roll for the job (the core's Roll carries only the display name)."""
    for r in found:
        _media_types[(printer, r["source"])] = r["media_type"]


def media_type_for(printer: str, source: str, attrs: dict | None = None) -> str:
    """Media-type keyword of the roll: from the device answer if given, else from the last roll query."""
    if attrs:
        for r in rolls(attrs):
            if r["source"] == source:
                return r["media_type"]
    return _media_types.get((printer, source), "")


def send_type(media_type: str) -> str:
    """Media type to send in media-col ("" = leave out: unknown or user paper)."""
    t = (media_type or "").strip()
    return "" if not t or t == USER_PAPER or "usersetting" in t.lower() else t


def resolution(attrs: dict, wanted: int = 600) -> int:
    """PWG resolution: ``wanted`` if listed, else the nearest lower one, else the lowest; nothing listed -> wanted."""
    have = sorted(
        {int(r[0]) for r in attrs.get("pwg-raster-document-resolution-supported", []) if isinstance(r, (tuple, list))}
    )
    if not have:
        return wanted
    lower = [d for d in have if d <= wanted]
    return lower[-1] if lower else have[0]


def takes_pwg(attrs: dict) -> bool:
    """Whether the device lists PWG raster (or lists no formats at all)."""
    fm = [str(x).lower() for x in attrs.get("document-format-supported", []) or []]
    return not fm or PWG_MIME in fm


def job_state(uri: str, job_id: int, timeout: float = 8.0) -> dict:
    """Get-Job-Attributes -> {"state": "pending-held" …, "reasons": [...], "message": str} ({} if unknown)."""
    a = ipp.call(
        uri,
        ipp.OP_GET_JOB_ATTRIBUTES,
        {
            "job-id": int(job_id),
            "requested-attributes": [
                "job-state",
                "job-state-reasons",
                "job-state-message",
                "job-printer-state-message",
            ],
        },
        timeout=timeout,
    )
    if not a.ok:
        return {}
    st = a.first("job", "job-state")
    return {
        "state": JOB_STATES.get(st, str(st)),
        "reasons": [str(x) for x in a.group("job").get("job-state-reasons", []) if x],
        "message": str(
            a.first("job", "job-state-message", "") or a.first("job", "job-printer-state-message", "") or ""
        ),
    }


def remember_media(api, names: list) -> None:
    """Keep every paper read on a roll as a (neutral) row of the calibration table, so the settings show it
    after a restart too – the core only knows the papers of the rolls read in the running session, and its plan
    dialog (1.21) reads the rolls without asking the add-ons. Called from on_rolls and before every print."""
    names = [n for n in names if n]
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
