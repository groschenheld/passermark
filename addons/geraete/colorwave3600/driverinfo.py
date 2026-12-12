# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Read (never change) the description file of the installed Windows driver of the ColorWave, for the log.

Why: the keywords for print quality and colour mode in the Océ Job Ticket are not in the Programmer's Manual. Océ's
PostScript drivers carry their ticket lines in the PPD (*JCLBegin, *JCLOpenUI … "%!*Oce …" – as in the PPDs of the
Océ VarioPrint 2090/2100/2110). The PPD of "Driver Express" on the PC shows which words the ColorWave 3600 takes.

Only Windows; only reading: winspool GetPrinterDriverW (DRIVER_INFO_3) for the file names, then the .ppd file.
Any failure gives None – printing never depends on it. Only the standard library (ctypes).
"""

from __future__ import annotations

import os
import re
import sys

MAX_BYTES = 4 * 1024 * 1024
MAX_LINES = 400
MAX_CHARS = 200
_KEEP = re.compile(r"oce|ojt|jcl|ticket|qualit|color|colour|farb|mode|mediasource|inputslot|resolution", re.I)


def ticket_lines(text: str) -> list:
    """The lines of a PPD that matter for the ticket: JCL entries, everything with "Oce"/ticket/quality/colour,
    with the lines that continue a quoted string. At most MAX_LINES, each at most MAX_CHARS characters."""
    out, open_quote = [], False
    for line in text.splitlines():
        keep = open_quote or bool(_KEEP.search(line))
        if line.count('"') % 2:
            open_quote = not open_quote
        if keep and line.strip() and not line.startswith("*%"):
            out.append(line[:MAX_CHARS])
            if len(out) >= MAX_LINES:
                break
    return out


def _driver_files(printer: str) -> list:
    """Data file and dependent files of the printer's driver (Windows), [] elsewhere or on failure."""
    if sys.platform != "win32":
        return []
    import ctypes
    from ctypes import wintypes

    class DriverInfo3(ctypes.Structure):
        _fields_ = [
            ("cVersion", wintypes.DWORD),
            ("pName", wintypes.LPWSTR),
            ("pEnvironment", wintypes.LPWSTR),
            ("pDriverPath", wintypes.LPWSTR),
            ("pDataFile", wintypes.LPWSTR),
            ("pConfigFile", wintypes.LPWSTR),
            ("pHelpFile", wintypes.LPWSTR),
            ("pDependentFiles", ctypes.c_void_p),
            ("pMonitorName", wintypes.LPWSTR),
            ("pDefaultDataType", wintypes.LPWSTR),
        ]

    ws = ctypes.WinDLL("winspool.drv")
    h = wintypes.HANDLE()
    if not ws.OpenPrinterW(ctypes.c_wchar_p(printer), ctypes.byref(h), None):
        return []
    try:
        need = wintypes.DWORD()
        ws.GetPrinterDriverW(h, None, 3, None, 0, ctypes.byref(need))
        if not need.value:
            return []
        buf = ctypes.create_string_buffer(need.value)
        if not ws.GetPrinterDriverW(h, None, 3, buf, need, ctypes.byref(need)):
            return []
        info = ctypes.cast(buf, ctypes.POINTER(DriverInfo3)).contents
        files = [info.pDataFile or ""]
        p = info.pDependentFiles
        while p:  # MULTI_SZ: strings until an empty one
            s = ctypes.wstring_at(p)
            if not s:
                break
            files.append(s)
            p += (len(s) + 1) * ctypes.sizeof(ctypes.c_wchar)
        return [f for f in files if f]
    finally:
        ws.ClosePrinter(h)


def read(printer: str):
    """{"driver_files", "ppd", "lines"} for the printer's driver, or None (not Windows, no PPD, any failure)."""
    try:
        files = _driver_files(printer)
        ppds = [f for f in files if f.lower().endswith(".ppd") and os.path.isfile(f)]
        if not ppds:
            return {"driver_files": [os.path.basename(f) for f in files], "ppd": "", "lines": []} if files else None
        with open(ppds[0], "rb") as f:
            raw = f.read(MAX_BYTES)
        text = raw.decode("latin-1")
        return {"driver_files": [os.path.basename(f) for f in files], "ppd": ppds[0], "lines": ticket_lines(text)}
    except Exception:  # noqa: BLE001 – only for the log; never in the way
        return None
