# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Small IPP/2.0 client for the Epson add-on (standard library only).

Why an own client instead of ``api.ipp``: the add-on needs the answer split by groups (operation, job, printer,
unsupported attributes) and a document body streamed in chunks from a generator (a 600 dpi plan of several metres
is hundreds of MB). Both are not fixed in API 1 yet – this module keeps the add-on independent of that.

Encoding of Python values: ``Kw`` keyword, ``Enum`` enum, ``bool`` boolean, ``int`` integer, ``dict``
collection, ``list`` several values, ``Mime`` mimeMediaType, everything else name.
"""

from __future__ import annotations

import http.client
import itertools
import ssl
import struct
import urllib.parse

# delimiter tags (RFC 8010)
G_OPERATION, G_JOB, G_END, G_PRINTER, G_UNSUPPORTED = 0x01, 0x02, 0x03, 0x04, 0x05
GROUP_NAMES = {G_OPERATION: "operation", G_JOB: "job", G_PRINTER: "printer", G_UNSUPPORTED: "unsupported"}
# value tags
T_UNSUPPORTED, T_UNKNOWN, T_NOVALUE = 0x10, 0x12, 0x13
T_INTEGER, T_BOOLEAN, T_ENUM = 0x21, 0x22, 0x23
T_OCTET, T_DATETIME, T_RESOLUTION, T_RANGE = 0x30, 0x31, 0x32, 0x33
T_BEGCOL, T_TEXTLANG, T_NAMELANG, T_ENDCOL = 0x34, 0x35, 0x36, 0x37
T_TEXT, T_NAME, T_KEYWORD, T_URI, T_CHARSET, T_LANG, T_MIME, T_MEMBER = 0x41, 0x42, 0x44, 0x45, 0x47, 0x48, 0x49, 0x4A

# operations
OP_PRINT_JOB, OP_VALIDATE_JOB, OP_GET_JOB_ATTRIBUTES, OP_GET_PRINTER_ATTRIBUTES = 0x0002, 0x0004, 0x0009, 0x000B
BUSY = (0x0506, 0x0507)  # server-error-not-accepting-jobs / server-error-busy

_ids = itertools.count(1)


class Kw(str):
    """An IPP keyword value."""


class Mime(str):
    """An IPP mimeMediaType value (document-format)."""


class Enum(int):
    """An IPP enum value (print-quality, job-state …)."""


class IppError(Exception):
    """The device could not be reached or answered with something that is not IPP. ``status`` if it answered."""

    def __init__(self, text: str, status: int | None = None):
        super().__init__(text)
        self.status = status


class Answer:
    """Decoded IPP answer: status code and the attributes per group ({group: [ {name: [values]} ]})."""

    def __init__(self, status: int, groups: list, end: int = 0):
        self.status = status
        self.groups = groups
        self.end = end  # offset after the end-of-attributes tag (where a document would start)

    @property
    def ok(self) -> bool:
        """Status successful-ok … successful-ok-conflicting (< 0x0100)."""
        return self.status < 0x0100

    def group(self, name: str) -> dict:
        """All attributes of the groups with this name merged ({} if none)."""
        out: dict = {}
        for g, attrs in self.groups:
            if g == name:
                for k, v in attrs.items():
                    out.setdefault(k, []).extend(v)
        return out

    def first(self, group: str, name: str, default=None):
        """First value of attribute ``name`` in ``group``."""
        v = self.group(group).get(name)
        return v[0] if v else default

    def unsupported(self) -> list:
        """Names of the attributes the device rejects (unsupported-attributes group)."""
        return list(self.group("unsupported"))

    def message(self) -> str:
        """status-message / detailed-status-message of the operation group, if any."""
        for k in ("status-message", "detailed-status-message"):
            v = self.first("operation", k)
            if isinstance(v, str) and v:
                return v
        return ""


# --------------------------------------------------------------------------- #
# encode
# --------------------------------------------------------------------------- #
def _attr(tag: int, name: str, value: bytes) -> bytes:
    n = name.encode("utf-8")
    return struct.pack(">BH", tag, len(n)) + n + struct.pack(">H", len(value)) + value


def encode(name: str, value) -> bytes:
    """One attribute with its value(s) in IPP binary form."""
    vals = value if isinstance(value, list) else [value]
    out = b""
    for i, v in enumerate(vals):
        nm = name if i == 0 else ""
        if isinstance(v, bool):
            out += _attr(T_BOOLEAN, nm, b"\x01" if v else b"\x00")
        elif isinstance(v, Enum):
            out += _attr(T_ENUM, nm, struct.pack(">i", int(v)))
        elif isinstance(v, int):
            out += _attr(T_INTEGER, nm, struct.pack(">i", v))
        elif isinstance(v, dict):
            out += _attr(T_BEGCOL, nm, b"")
            for k, mv in v.items():
                out += _attr(T_MEMBER, "", k.encode("utf-8")) + encode("", mv)
            out += _attr(T_ENDCOL, "", b"")
        elif isinstance(v, Kw):
            out += _attr(T_KEYWORD, nm, v.encode("utf-8"))
        elif isinstance(v, Mime):
            out += _attr(T_MIME, nm, v.encode("utf-8"))
        else:
            out += _attr(T_NAME, nm, str(v).encode("utf-8"))
    return out


def build(op: int, uri: str, op_attr: dict | None = None, job_attr: dict | None = None, request_id=None) -> bytes:
    """IPP/2.0 request up to the end-of-attributes tag (the document follows it)."""
    rid = next(_ids) if request_id is None else request_id
    out = struct.pack(">BBHI", 2, 0, op, rid) + bytes([G_OPERATION])
    out += _attr(T_CHARSET, "attributes-charset", b"utf-8")
    out += _attr(T_LANG, "attributes-natural-language", b"de")
    out += _attr(T_URI, "printer-uri", uri.encode("utf-8"))
    for k, v in (op_attr or {}).items():
        if k == "requested-attributes":
            v = [Kw(x) for x in v]
        out += encode(k, v)
    if job_attr:
        out += bytes([G_JOB]) + b"".join(encode(k, v) for k, v in job_attr.items())
    return out + bytes([G_END])


# --------------------------------------------------------------------------- #
# decode
# --------------------------------------------------------------------------- #
def _value(tag: int, raw: bytes):
    if tag in (T_INTEGER, T_ENUM) and len(raw) == 4:
        return struct.unpack(">i", raw)[0]
    if tag == T_BOOLEAN and len(raw) == 1:
        return bool(raw[0])
    if tag == T_RANGE and len(raw) == 8:
        return struct.unpack(">ii", raw)
    if tag == T_RESOLUTION and len(raw) == 9:
        return struct.unpack(">iib", raw)
    if tag in (T_UNSUPPORTED, T_UNKNOWN, T_NOVALUE):
        return None
    if tag in (T_TEXTLANG, T_NAMELANG) and len(raw) >= 4:
        ll = struct.unpack(">H", raw[:2])[0]
        tl = struct.unpack(">H", raw[2 + ll : 4 + ll])[0]
        return raw[4 + ll : 4 + ll + tl].decode("utf-8", "replace")
    if tag in (T_OCTET, T_DATETIME):
        return raw
    return raw.decode("utf-8", "replace")


def parse(data: bytes) -> Answer:
    """Decode an IPP answer (or request: then ``status`` is the operation); collections become dicts."""
    if len(data) < 8:
        raise IppError("IPP answer too short")
    status = struct.unpack(">H", data[2:4])[0]
    pos, groups = 8, []
    current: dict | None = None
    name = ""
    stack: list = []  # open collections: [dict, current member name]
    while pos < len(data):
        tag = data[pos]
        pos += 1
        if tag == G_END:
            return Answer(status, groups, pos)
        if tag < 0x10:
            current = {}
            groups.append((GROUP_NAMES.get(tag, f"group-{tag:02x}"), current))
            continue
        if pos + 2 > len(data):
            break
        nl = struct.unpack(">H", data[pos : pos + 2])[0]
        n = data[pos + 2 : pos + 2 + nl].decode("utf-8", "replace")
        pos += 2 + nl
        vl = struct.unpack(">H", data[pos : pos + 2])[0]
        raw = data[pos + 2 : pos + 2 + vl]
        pos += 2 + vl
        if current is None:
            current = {}
            groups.append(("operation", current))
        if n and not stack:
            name = n
        if tag == T_BEGCOL:
            col: dict = {}
            if stack:
                stack[-1][0].setdefault(stack[-1][1], []).append(col)
            else:
                current.setdefault(name, []).append(col)
            stack.append([col, ""])
        elif tag == T_ENDCOL:
            if stack:
                stack.pop()
        elif tag == T_MEMBER:
            if stack:
                stack[-1][1] = raw.decode("utf-8", "replace")
        elif stack:
            stack[-1][0].setdefault(stack[-1][1], []).append(_value(tag, raw))
        else:
            current.setdefault(name, []).append(_value(tag, raw))
    return Answer(status, groups, pos)


# --------------------------------------------------------------------------- #
# transport
# --------------------------------------------------------------------------- #
def split_uri(uri: str) -> tuple:
    """ipps://host:631/ipp/print -> (tls, host, port, path). ipp:// is plain HTTP (used by the tests)."""
    u = urllib.parse.urlsplit(uri)
    tls = u.scheme.lower() in ("ipps", "https")
    return tls, u.hostname or "", u.port or 631, u.path or "/ipp/print"


def _connection(uri: str, timeout: float):
    tls, host, port, path = split_uri(uri)
    if tls:
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE  # the printer has a self-signed certificate
        return http.client.HTTPSConnection(host, port, timeout=timeout, context=ctx), path
    return http.client.HTTPConnection(host, port, timeout=timeout), path


def post(uri: str, head: bytes, body=None, timeout: float = 20.0) -> Answer:
    """Send one IPP request. ``body``: None, bytes or an iterable of byte chunks (sent chunked, streamed)."""
    conn, path = _connection(uri, timeout)
    try:
        if body is None or isinstance(body, (bytes, bytearray)):
            conn.request("POST", path, body=head + bytes(body or b""), headers={"Content-Type": "application/ipp"})
        else:

            def stream():
                yield head
                yield from body

            conn.request("POST", path, body=stream(), encode_chunked=True, headers={"Content-Type": "application/ipp"})
        r = conn.getresponse()
        data = r.read()
        if r.status != 200:
            raise IppError(f"HTTP {r.status} {r.reason}")
        return parse(data)
    except TimeoutError as e:
        raise IppError("timeout") from e
    except (OSError, http.client.HTTPException) as e:
        raise IppError(f"{type(e).__name__}: {e}") from e
    finally:
        conn.close()


def call(uri: str, op: int, op_attr=None, job_attr=None, body=None, timeout: float = 20.0) -> Answer:
    """Build and send a request in one step."""
    return post(uri, build(op, uri, op_attr, job_attr), body, timeout)
