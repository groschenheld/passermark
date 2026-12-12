# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Print over LPR with an Océ Job Ticket in front of the PDF, so the ColorWave takes the roll Passermark chose.

Why: over LPR without a job ticket the device uses its own defaults (WebTools Express; manual ColorWave 3600, LPR)
– "Materialquelle: Automatisch" takes the first roll of the fitting width, the 160 g roll in roll 1.

Two forms of the same ticket (setting "Form des Job-Tickets"):

``driver`` (default since 0.2.2) – laid out as Océ's own PostScript drivers do it (PPD of the Océ VarioPrint
2090/2100/2110 in foomatic-db, *JCLBegin/*JCLToPSInterpreter): stream token "%!" around the separators, ticket token
"%!*Oce" + tab on every line, CR LF, BeginTicket 2.1, the data as block 1 (segment 1), no *OceJobEnd::

    %!*OceJobBegin%!
    %!*Oce<tab>BeginTicket 2.1
    %!*Oce<tab><tab>JobName "…"
    %!*Oce<tab><tab>BeginBlock 1
    %!*Oce<tab><tab><tab>segment 1
    %!*Oce<tab><tab>EndBlock
    %!*Oce<tab><tab>BeginOutput
    %!*Oce<tab><tab><tab>includeblock 1
    %!*Oce<tab><tab><tab>MediaSource roll <n>
    %!*Oce<tab><tab><tab>Copies <n>
    %!*Oce<tab><tab>EndOutput
    %!*Oce<tab>EndTicket
    %!*OceJobData%!
    <PDF>

``manual`` (0.2.0) – the plain form of the Océ Job Ticket Interface V2.0 Programmer's Manual ("ticket and one data
segment"): *OceJobBegin, BeginTicket 2.0 … EndTicket without tokens, *OceJobData, PDF, *OceJobEnd, LF.
On site with 0.2.0 (11.12.2026) the prints did not arrive.

Confirmed at the 3600 (12.12.2026): the driver form, roll choice by "MediaSource roll <n>".
Greyscale: "ColorMode monochrome", as the ColorWave 3600 PS driver writes it (not in the Programmer's Manual; not yet
checked at the device). Print quality: the driver sets it only in PostScript (setpagedevice … /Quality), not in the
ticket – there is no ticket word for it, so not for a PDF.
Only the standard library; LPR as in RFC 1179 (like the core's own LPR route).
"""

from __future__ import annotations

import os
import re
import socket

PORT = 515
CONNECT_TIMEOUT = 5.0
SEND_TIMEOUT = 600.0
CHUNK = 1 << 20
MAX_STRING = 120  # one ticket line has at most 255 characters
EOL = b"\n"
CRLF = b"\r\n"
FORMS = ("driver", "manual")
TOKEN = "%!*Oce"  # ticket token of the Océ PS drivers
STREAM_TOKEN = b"%!"
# Colour mode in the ticket: the strings of the ColorWave 3600 PS driver's ticket writer (Driver Express 1.35,
# ocetdsps.dll: "ColorMode color" / "ColorMode monochrome", in the output block; PPD option OCColorMode Gray).
GRAY_LINE = "ColorMode monochrome"


class LprError(Exception):
    """The device did not take the job (technical detail, the add-on puts it into a translated message)."""


def roll_number(roll) -> int:
    """Number of the roll at the device: "Roll 4" / "roll-4" (device name of the source) -> 4; 0 if unknown."""
    if roll is None:
        return 0
    m = re.fullmatch(r"\s*(?:roll|rolle)[\s_-]*(\d{1,2})\s*", str(getattr(roll, "device", "") or ""), re.I)
    n = int(m.group(1)) if m else 0
    return n if 1 <= n <= 99 else 0


def quoted(text: str) -> str:
    """An OJT string: in double quotes, backslash and quote escaped, Latin-1 as \\ddd, the rest as "?"."""
    out = []
    for ch in re.sub(r"[\x00-\x1f\x7f]", " ", str(text or ""))[:MAX_STRING]:
        if ch in '"\\':
            out.append("\\" + ch)
        elif ord(ch) < 0x80:
            out.append(ch)
        elif ord(ch) <= 0xFF:
            out.append(f"\\{ord(ch):03o}")
        else:
            out.append("?")
    return '"' + "".join(out) + '"'


def ticket(
    roll: int, copies: int = 1, title: str = "", user: str = "", form: str = "driver", gray: bool = False
) -> bytes:
    """The job ticket (without the separator lines) for one PDF on roll ``roll``, in ``form`` (see FORMS).
    ``gray``: "ColorMode monochrome" in the output block, as the ColorWave 3600 PS driver writes it (GRAY_LINE)."""
    if not 1 <= int(roll) <= 99:
        raise ValueError(f"roll {roll!r}")
    if form not in FORMS:
        raise ValueError(f"form {form!r}")
    copies = max(1, int(copies))
    if form == "manual":
        lines = ["BeginTicket 2.0"]
        if title:
            lines.append("JobName " + quoted(title))
        if user:
            lines.append("UserName " + quoted(user))
        lines += ["BeginOutput", f"MediaSource roll {int(roll)}", f"Copies {copies}"]
        lines += [GRAY_LINE] if gray else []
        lines += ["EndOutput", "EndTicket"]
        return b"".join(x.encode("ascii") + EOL for x in lines)
    rows = [(1, "BeginTicket 2.1")]
    if title:
        rows.append((2, "JobName " + quoted(title)))
    if user:
        rows.append((2, "UserName " + quoted(user)))
    rows += [
        (2, "BeginBlock 1"),
        (3, "segment 1"),
        (2, "EndBlock"),
        (2, "BeginOutput"),
        (3, "includeblock 1"),
        (3, f"MediaSource roll {int(roll)}"),
        (3, f"Copies {copies}"),
    ]
    rows += [(3, GRAY_LINE)] if gray else []
    rows += [(2, "EndOutput"), (1, "EndTicket")]
    return b"".join((TOKEN + "\t" * n + x).encode("ascii") + CRLF for n, x in rows)


def ticket_set(
    rolls: list,
    copies: int = 1,
    collate: bool = True,
    title: str = "",
    user: str = "",
    form: str = "driver",
    gray: bool = False,
):
    """One ticket for several plans in one job: block i = data segment i on roll rolls[i-1]; the output takes all
    blocks ``copies`` times, sorted by set (collate) or by page – the order of example 2 and "Collate" in the
    Océ Job Ticket Interface V2.0 Programmer's Manual (f1 f2 f1 f2)."""
    rolls = [int(r) for r in rolls]
    if not rolls or not all(1 <= r <= 99 for r in rolls):
        raise ValueError(f"rolls {rolls!r}")
    if form not in FORMS:
        raise ValueError(f"form {form!r}")
    copies = max(1, int(copies))
    blocks = " ".join(str(i) for i in range(1, len(rolls) + 1))
    seg = "segment" if form == "driver" else "InputSegment"
    rows = [(1, "BeginTicket 2.1" if form == "driver" else "BeginTicket 2.0")]
    if title:
        rows.append((2, "JobName " + quoted(title)))
    if user:
        rows.append((2, "UserName " + quoted(user)))
    for i, r in enumerate(rolls, 1):
        rows += [(2, f"BeginBlock {i}"), (3, f"{seg} {i}"), (3, f"MediaSource roll {r}"), (2, "EndBlock")]
    rows += [
        (2, "BeginOutput"),
        (3, f"includeblock {blocks}" if form == "driver" else f"IncludeBlock {blocks}"),
        (3, f"Copies {copies}"),
        (3, "Collate " + ("on" if collate else "off")),
    ]
    rows += [(3, GRAY_LINE)] if gray else []
    rows += [(2, "EndOutput"), (1, "EndTicket")]
    if form == "manual":
        return b"".join(x.encode("ascii") + EOL for _n, x in rows)
    return b"".join((TOKEN + "\t" * n + x).encode("ascii") + CRLF for n, x in rows)


def form_of(tkt: bytes) -> str:
    """Which form a ticket from ticket() has."""
    return "driver" if tkt.startswith(TOKEN.encode()) else "manual"


def layout(tkt: bytes, paths: list) -> list:
    """The stream as a list of bytes and ("file", path): begin, ticket, one data segment per PDF (data unchanged).

    driver: %!*OceJobBegin%!, ticket, %!*OceJobData%! before every PDF, nothing at the end (as the Océ drivers).
    manual: *OceJobBegin, ticket, *OceJobData before every PDF, *OceJobEnd. A separator after a PDF starts on a
    line of its own (a line end is added if the PDF has none)."""
    drv = form_of(tkt) == "driver"
    eol = CRLF if drv else EOL
    data_sep = (STREAM_TOKEN + b"*OceJobData" + STREAM_TOKEN if drv else b"*OceJobData") + eol
    begin = (STREAM_TOKEN + b"*OceJobBegin" + STREAM_TOKEN if drv else b"*OceJobBegin") + eol
    out, prev = [begin + tkt], None
    for p in paths:
        lead = b"" if prev is None or _ends_with_eol(prev) else eol
        out += [lead + data_sep, ("file", p)]
        prev = p
    if not drv:
        out.append((b"" if prev is None or _ends_with_eol(prev) else eol) + b"*OceJobEnd" + eol)
    return out


def stream(paths, tkt: bytes) -> bytes:
    """The whole stream in memory (for tests)."""
    paths = [paths] if isinstance(paths, str) else list(paths)
    out = b""
    for x in layout(tkt, paths):
        if isinstance(x, bytes):
            out += x
        else:
            with open(x[1], "rb") as f:
                out += f.read()
    return out


def _ends_with_eol(path: str) -> bool:
    with open(path, "rb") as f:
        f.seek(0, os.SEEK_END)
        if f.tell() == 0:
            return True
        f.seek(-1, os.SEEK_END)
        return f.read(1) in (b"\n", b"\r")


def _ack(s, what: str):
    try:
        b = s.recv(1)
    except OSError as e:
        raise LprError(f"{what}: {e}") from e
    if b != b"\x00":
        raise LprError(f"{what}: {'no answer' if not b else 'refused'}")


def _clean(text: str, n: int, allowed: str = r"[^A-Za-z0-9._-]") -> str:
    return re.sub(allowed, "", str(text or ""))[:n]


def send(host: str, queue: str, paths, tkt: bytes, title: str = "", user: str = "", progress=None, cancelled=None):
    """Receive-job to ``host``/``queue`` with ticket and PDF(s) as one data file -> job number (str).

    ``paths``: one PDF or a list (one data segment each, see ticket_set). One print line in the control file: the
    copies are in the ticket (twice would multiply them).
    LprError if it did not work; progress(f) with f in 0..1; cancelled() -> True stops before the end.
    """
    paths = [paths] if isinstance(paths, str) else list(paths)
    queue = (queue or "lp").strip() or "lp"
    me = _clean(socket.gethostname(), 31, r"[^A-Za-z0-9.-]") or "passermark"
    num = f"{int.from_bytes(os.urandom(2), 'big') % 1000:03d}"
    data_name = f"dfA{num}{me}"
    who = _clean(user, 31) or "passermark"
    name = re.sub(r"[\x00-\x1f]", " ", title or "Passermark")[:99]
    cf = f"H{me}\nP{who}\nJ{name}\nN{name}\nl{data_name}\nU{data_name}\n".encode("utf-8", "replace")
    items = layout(tkt, paths)
    size = sum(len(x) if isinstance(x, bytes) else os.path.getsize(x[1]) for x in items)
    sent = 0
    try:
        with socket.create_connection((host, PORT), timeout=CONNECT_TIMEOUT) as s:
            s.settimeout(SEND_TIMEOUT)
            s.sendall(b"\x02" + queue.encode("ascii", "replace") + b"\n")
            _ack(s, f"queue {queue}")
            s.sendall(f"\x02{len(cf)} cfA{num}{me}\n".encode())
            _ack(s, "control file")
            s.sendall(cf + b"\x00")
            _ack(s, "control file")
            s.sendall(f"\x03{size} {data_name}\n".encode())
            _ack(s, "data")
            for x in items:
                if isinstance(x, bytes):
                    s.sendall(x)
                    sent += len(x)
                    continue
                with open(x[1], "rb") as fh:
                    while True:
                        if cancelled is not None and cancelled():
                            raise LprError("cancelled")
                        chunk = fh.read(CHUNK)
                        if not chunk:
                            break
                        s.sendall(chunk)
                        sent += len(chunk)
                        if progress is not None:
                            progress(min(1.0, sent / max(1, size)))
            s.sendall(b"\x00")
            _ack(s, "data")
    except LprError:
        raise
    except OSError as e:
        raise LprError(f"LPR {host}: {e}") from e
    return num
