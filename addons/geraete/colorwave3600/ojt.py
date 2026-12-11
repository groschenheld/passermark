# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Print over LPR with an Océ Job Ticket in front of the PDF, so the ColorWave takes the roll Passermark chose.

Why: over LPR without a job ticket the device uses its own defaults (WebTools Express; manual ColorWave 3600, LPR)
– "Materialquelle: Automatisch" takes the first roll of the fitting width, the 160 g roll in roll 1.

Format (Océ Job Ticket Interface V2.0, Programmer's Manual, chapters "Syntax and grammar", "Job tickets in a
stream", setting MediaSource): one job in the stream, "ticket and one data segment" as the manual recommends::

    *OceJobBegin
    BeginTicket 2.0
    JobName "…"
    UserName "…"
    BeginOutput
    MediaSource roll <n>
    Copies <n>
    EndOutput
    EndTicket
    *OceJobData
    <PDF>
    *OceJobEnd

The manual describes the older Océ devices; that the 3600 maps "roll <n>" to its roll n is not confirmed yet.
OJT 2.0 has no colour mode – the ticket cannot ask for greyscale.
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


def ticket(roll: int, copies: int = 1, title: str = "", user: str = "") -> bytes:
    """The job ticket (without the separator lines) for one PDF on roll ``roll``."""
    if not 1 <= int(roll) <= 99:
        raise ValueError(f"roll {roll!r}")
    lines = ["BeginTicket 2.0"]
    if title:
        lines.append("JobName " + quoted(title))
    if user:
        lines.append("UserName " + quoted(user))
    lines += [
        "BeginOutput",
        f"MediaSource roll {int(roll)}",
        f"Copies {max(1, int(copies))}",
        "EndOutput",
        "EndTicket",
    ]
    return b"".join(x.encode("ascii") + EOL for x in lines)


def head_and_tail(tkt: bytes, data_ends_with_eol: bool) -> tuple:
    """The bytes before and after the PDF: separators around ticket and data (data unchanged)."""
    head = b"*OceJobBegin" + EOL + tkt + b"*OceJobData" + EOL
    tail = (b"" if data_ends_with_eol else EOL) + b"*OceJobEnd" + EOL
    return head, tail


def stream(path: str, tkt: bytes) -> bytes:
    """The whole stream in memory (for tests and the log of small files)."""
    with open(path, "rb") as f:
        data = f.read()
    head, tail = head_and_tail(tkt, data.endswith((b"\n", b"\r")))
    return head + data + tail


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


def send(host: str, queue: str, path: str, tkt: bytes, title: str = "", user: str = "", progress=None, cancelled=None):
    """Receive-job to ``host``/``queue`` with ticket and PDF as one data file -> job number (str).

    One print line in the control file: the copies are in the ticket (twice would multiply them).
    LprError if it did not work; progress(f) with f in 0..1; cancelled() -> True stops before the end.
    """
    queue = (queue or "lp").strip() or "lp"
    me = _clean(socket.gethostname(), 31, r"[^A-Za-z0-9.-]") or "passermark"
    num = f"{int.from_bytes(os.urandom(2), 'big') % 1000:03d}"
    data_name = f"dfA{num}{me}"
    who = _clean(user, 31) or "passermark"
    name = re.sub(r"[\x00-\x1f]", " ", title or "Passermark")[:99]
    cf = f"H{me}\nP{who}\nJ{name}\nN{name}\nl{data_name}\nU{data_name}\n".encode("utf-8", "replace")
    head, tail = head_and_tail(tkt, _ends_with_eol(path))
    size = len(head) + os.path.getsize(path) + len(tail)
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
            s.sendall(head)
            with open(path, "rb") as fh:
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
            s.sendall(tail + b"\x00")
            _ack(s, "data")
    except LprError:
        raise
    except OSError as e:
        raise LprError(f"LPR {host}: {e}") from e
    return num
