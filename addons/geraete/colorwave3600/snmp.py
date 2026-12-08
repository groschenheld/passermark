# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Small SNMP v1/v2c client (read only) for the ColorWave add-on – standard library only.

Why an own client: API 1 does not offer SNMP, and the add-on must never import the core. The add-on needs the raw
rows of the input table (RFC 3805, prtInputTable) to log them and to read the grammage itself.
Nothing is ever written to the device: only GetRequest and GetNextRequest.
"""

from __future__ import annotations

import os
import socket

PORT = 161
TIMEOUT_S = 1.5
SYS_DESCR = "1.3.6.1.2.1.1.1.0"
PRT_INPUT_ENTRY = "1.3.6.1.2.1.43.8.2.1"
# columns of prtInputEntry (RFC 3805) that are read
COLUMNS = {
    2: "type",
    3: "dimunit",
    4: "feed_declared",
    5: "xfeed_declared",
    6: "feed_chosen",
    7: "xfeed_chosen",
    8: "capunit",
    9: "maxcapacity",
    10: "level",
    11: "status",
    12: "media_name",
    13: "name",
    18: "description",
    20: "weight",
    21: "media_type",
    22: "media_color",
}
MAX_ROWS = 64

GET, GETNEXT, RESPONSE = 0xA0, 0xA1, 0xA2
V1, V2C = 0, 1


class SnmpError(OSError):
    """The device did not answer or answered with an error."""


# --------------------------------------------------------------------------- #
# BER
# --------------------------------------------------------------------------- #
def _len(n: int) -> bytes:
    if n < 0x80:
        return bytes([n])
    b = n.to_bytes((n.bit_length() + 7) // 8, "big")
    return bytes([0x80 | len(b)]) + b


def tlv(tag: int, body: bytes) -> bytes:
    """One BER element: tag, length, body."""
    return bytes([tag]) + _len(len(body)) + body


def ber_int(v: int) -> bytes:
    """BER INTEGER."""
    n = max(1, (v.bit_length() + 8) // 8)
    return tlv(0x02, v.to_bytes(n, "big", signed=True))


def ber_oid(oid: str) -> bytes:
    """BER OBJECT IDENTIFIER from "1.3.6…"."""
    parts = [int(x) for x in oid.strip(".").split(".")]
    body = bytes([40 * parts[0] + parts[1]])
    for p in parts[2:]:
        chunk = [p & 0x7F]
        p >>= 7
        while p:
            chunk.append(0x80 | (p & 0x7F))
            p >>= 7
        body += bytes(reversed(chunk))
    return tlv(0x06, body)


def decode_oid(b: bytes) -> str:
    """OBJECT IDENTIFIER body -> "1.3.6…"."""
    if not b:
        return ""
    out = [b[0] // 40, b[0] % 40]
    v = 0
    for x in b[1:]:
        v = (v << 7) | (x & 0x7F)
        if not x & 0x80:
            out.append(v)
            v = 0
    return ".".join(str(x) for x in out)


def read(data: bytes, pos: int):
    """One BER element at ``pos`` -> (tag, body, position after it)."""
    tag = data[pos]
    n = data[pos + 1]
    pos += 2
    if n & 0x80:
        k = n & 0x7F
        n = int.from_bytes(data[pos : pos + k], "big")
        pos += k
    if pos + n > len(data):
        raise ValueError("BER element longer than the packet")
    return tag, data[pos : pos + n], pos + n


def request(community: str, oids: list, req_id: int, pdu: int = GETNEXT, version: int = V2C) -> bytes:
    """GetRequest / GetNextRequest packet."""
    binds = b"".join(tlv(0x30, ber_oid(o) + b"\x05\x00") for o in oids)
    body = ber_int(req_id) + ber_int(0) + ber_int(0) + tlv(0x30, binds)
    return tlv(0x30, ber_int(version) + tlv(0x04, community.encode()) + tlv(pdu, body))


def parse(data: bytes) -> tuple:
    """Response packet -> (req_id, error_status, [(oid, value)]). value: int, bytes, str (OID) or None (end)."""
    tag, msg, _ = read(data, 0)
    if tag != 0x30:
        raise SnmpError("no SNMP message")
    _, _ver, p = read(msg, 0)
    _, _com, p = read(msg, p)
    tag, pdu, _ = read(msg, p)
    if tag != RESPONSE:
        raise SnmpError("no SNMP response")
    _, rid, p = read(pdu, 0)
    _, err, p = read(pdu, p)
    _, _idx, p = read(pdu, p)
    _, binds, _ = read(pdu, p)
    out, q = [], 0
    while q < len(binds):
        _, vb, q = read(binds, q)
        _, oid, r = read(vb, 0)
        vtag, val, _ = read(vb, r)
        if vtag in (0x02, 0x41, 0x42, 0x43, 0x46):
            v = int.from_bytes(val, "big", signed=(vtag == 0x02)) if val else 0
        elif vtag == 0x04:
            v = bytes(val)
        elif vtag == 0x06:
            v = decode_oid(val)
        else:  # NULL, noSuchObject, noSuchInstance, endOfMibView
            v = None
        out.append((decode_oid(oid), v))
    return int.from_bytes(rid, "big", signed=True), int.from_bytes(err, "big"), out


# --------------------------------------------------------------------------- #
# queries
# --------------------------------------------------------------------------- #
class Client:
    """SNMP client for one device (UDP, v1 or v2c)."""

    def __init__(self, host: str, community: str = "public", version: int = V2C, port: int = 0, timeout: float = 0):
        self.addr = (host, port or PORT)
        self.community = community or "public"
        self.version = version
        self.timeout = timeout or TIMEOUT_S
        self.retries = 1
        self.req = int.from_bytes(os.urandom(3), "big")

    def _ask(self, oids: list, pdu: int) -> list:
        self.req = (self.req + 1) & 0x7FFFFFFF
        pkt = request(self.community, oids, self.req, pdu, self.version)
        last = None
        for _ in range(self.retries + 1):
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                    s.settimeout(self.timeout)
                    s.sendto(pkt, self.addr)
                    while True:
                        data, _a = s.recvfrom(65535)
                        rid, err, binds = parse(data)
                        if rid != self.req:
                            continue  # late answer to an earlier request
                        if err == 2 and pdu == GETNEXT:
                            return [("", None)]  # SNMP v1: noSuchName = end of the table
                        if err:
                            raise SnmpError(f"SNMP error {err}")
                        return binds
            except TimeoutError as e:
                last = e
            except (IndexError, ValueError) as e:
                raise SnmpError(f"SNMP: {e}") from e
        raise SnmpError(f"SNMP: no answer from {self.addr[0]} ({last})")

    def get(self, oid: str):
        """Value of one OID."""
        return self._ask([oid], GET)[0][1]

    def walk(self, prefix: str, limit: int = MAX_ROWS) -> list:
        """All values below ``prefix``: [(oid, value)]."""
        out, cur = [], prefix
        for _ in range(limit):
            oid, val = self._ask([cur], GETNEXT)[0]
            if val is None or not oid.startswith(prefix + "."):
                break
            out.append((oid, val))
            cur = oid
        return out


def connect(host: str, community: str = "public", port: int = 0, timeout: float = 0) -> Client:
    """Client that answers: SNMP v2c first, otherwise v1. Raises SnmpError if the device does not answer at all."""
    last = None
    for ver in (V2C, V1):
        c = Client(host, community, ver, port, timeout)
        try:
            c.get(SYS_DESCR)
            return c
        except SnmpError as e:
            last = e
    raise last or SnmpError("SNMP: no answer")


def text(v) -> str:
    """A value as text (OCTET STRING decoded, padding stripped)."""
    if isinstance(v, bytes):
        try:
            s = v.decode("utf-8")
        except UnicodeDecodeError:
            s = v.decode("latin-1")
        return s.strip("\x00 ").strip()
    return "" if v is None else str(v)


def input_table(host: str, community: str = "public", port: int = 0, timeout: float = 0) -> tuple:
    """Raw rows of prtInputTable -> (sysDescr, [{"index": "1.1", "type": 6, "xfeed_chosen": 914000, …}]).
    Raises SnmpError if the device does not answer or reports no input table."""
    c = connect(host, community, port, timeout)
    descr = text(c.get(SYS_DESCR))
    rows: dict = {}
    for col, key in COLUMNS.items():
        prefix = f"{PRT_INPUT_ENTRY}.{col}"
        try:
            vals = c.walk(prefix)
        except SnmpError:
            if col == 2:
                raise  # not even the tray types: no Printer MIB
            continue
        for oid, v in vals:
            idx = oid[len(prefix) + 1 :]
            rows.setdefault(idx, {"index": idx})[key] = v
    return descr, list(rows.values())
