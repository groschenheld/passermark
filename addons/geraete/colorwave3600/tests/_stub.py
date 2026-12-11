# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Test helpers: a stand-in for add-on API 1, the add-on loader and a fake ColorWave that answers SNMP on localhost.

Only the tests import the core (for the Roll type and the real framework) – the add-on never does.
"""

from __future__ import annotations

import importlib
import importlib.machinery
import importlib.util
import json
import os
import socket
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
ADDON = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(ADDON)))
PKG = "passermark_addons.colorwave3600"

_ISOLATED = False  # own temporary settings folders, set once per test process


def core(name: str):
    """Import a core module (pdfdruck.<name>) for the stub."""
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)
    os.environ.setdefault("PASSERMARK_LANG", "de")
    global _ISOLATED
    if not _ISOLATED:  # never the real settings – also not when XDG_CONFIG_HOME is set (GitHub runners, desktops)
        import tempfile

        for var in ("XDG_CONFIG_HOME", "XDG_STATE_HOME", "PDFDRUCK_CONFIG_DIR", "APPDATA"):
            os.environ[var] = tempfile.mkdtemp(prefix="pm-addon-")
        _ISOLATED = True
    return importlib.import_module("pdfdruck." + name)


def load_addon():
    """Load the add-on folder as package passermark_addons.colorwave3600 (as the framework does) -> package."""
    if PKG in sys.modules:
        return sys.modules[PKG]
    if "passermark_addons" not in sys.modules:
        ns = importlib.util.module_from_spec(importlib.machinery.ModuleSpec("passermark_addons", None, is_package=True))
        ns.__path__ = []
        sys.modules["passermark_addons"] = ns
    spec = importlib.util.spec_from_file_location(
        PKG, os.path.join(ADDON, "addon.py"), submodule_search_locations=[ADDON]
    )
    mod = importlib.util.module_from_spec(spec)
    sys.modules[PKG] = mod
    spec.loader.exec_module(mod)
    return mod


def submodule(name: str):
    """A module of the add-on (snmp, device …)."""
    load_addon()
    return importlib.import_module(f"{PKG}.{name}")


class Api:
    """Stand-in for add-on API 1: records the hooks, keeps settings in memory, logs into a list."""

    def __init__(self, device_uri: str = "", settings: dict | None = None, lang: str = ""):
        self.version = "1.21.0"
        self.logs: list = []
        self._settings = dict(settings or {})
        self._uri = device_uri
        self.hooks: dict = {}
        self.routes: dict = {}
        self.settings_spec = None
        self.Roll = core("rolls").Roll
        self._texts = {}
        if lang:
            with open(os.path.join(ADDON, "lang", f"{lang}.json"), encoding="utf-8") as f:
                self._texts = json.load(f)

    def tr(self, text):
        """Translation from the add-on's lang/<code>.json (German without a language)."""
        return self._texts.get(text, text)

    def log(self, msg, **data):
        """Collect the log entries."""
        self.logs.append((msg, data))

    def settings(self):
        """The add-on settings."""
        return json.loads(json.dumps(self._settings))

    def save_settings(self, d):
        """Store the add-on settings."""
        self._settings = json.loads(json.dumps(d))

    def device_uri(self, printer):
        """Device address as the core would find it."""
        return self._uri

    def on_rolls(self, fn):
        """Register the roll hook."""
        self.hooks["rolls"] = fn

    def on_plan_defaults(self, fn):
        """Register the plan defaults hook."""
        self.hooks["plan_defaults"] = fn

    def add_route(self, key, label, send, check=None):
        """Register a print route."""
        self.routes[key] = {"label": label, "send": send, "check": check}

    def add_settings(self, spec):
        """Register the settings description."""
        self.settings_spec = spec

    def messages(self) -> list:
        """The log messages in order."""
        return [m for m, _d in self.logs]

    def entry(self, msg: str) -> dict:
        """Data of the last log entry with this message."""
        for m, d in reversed(self.logs):
            if m == msg:
                return d
        raise AssertionError((msg, self.messages()))


# --------------------------------------------------------------------------- #
# fake ColorWave (SNMP agent on localhost)
# --------------------------------------------------------------------------- #
ENTRY = "1.3.6.1.2.1.43.8.2.1"


def roll_row(n: int, width_mm: float, media: str, weight: int = -2, media_type: str = "", level_m: int = 50) -> dict:
    """One row of the input table as a ColorWave could report it: {column: value} (texts as bytes)."""
    return {
        2: 6,  # continuousRoll
        3: 4,  # micrometers
        4: -1,
        5: int(round(width_mm * 1000)),
        6: -1,
        7: int(round(width_mm * 1000)),
        8: 17,  # meters
        9: 50,
        10: level_m,
        11: 0,
        12: media.encode(),
        13: f"roll-{n}".encode(),
        18: f"Roll {n}".encode(),
        20: weight,
        21: media_type.encode(),
        22: b"white",
    }


def table(rows: list) -> dict:
    """{oid: value} of an input table with the rows numbered 1.1, 1.2 …"""
    out = {}
    for i, row in enumerate(rows, 1):
        for col, v in row.items():
            out[f"{ENTRY}.{col}.1.{i}"] = v
    return out


class FakeColorWave:
    """SNMP agent on a free UDP port of localhost. ``oids``: {oid: int | bytes}; ``v1_only``: v2c requests get no
    answer (as on a device set to "SNMP v1 only"); ``silent``: no answer at all."""

    def __init__(self, oids: dict | None = None, v1_only: bool = False, silent: bool = False):
        self.oids = {"1.3.6.1.2.1.1.1.0": b"Oce ColorWave 3600"}
        self.oids.update(oids or {})
        self.v1_only = v1_only
        self.silent = silent
        self.requests: list = []  # (version, pdu, oid)
        self.sock = None
        self.port = 0

    @staticmethod
    def _key(oid: str):
        return tuple(int(x) for x in oid.split("."))

    def _value(self, v) -> bytes:
        s = submodule("snmp")
        if isinstance(v, bytes):
            return s.tlv(0x04, v)
        return s.ber_int(int(v))

    def answer(self, data: bytes) -> bytes | None:
        """Answer one request packet (None = stay silent)."""
        s = submodule("snmp")
        _, msg, _ = s.read(data, 0)
        _, ver, p = s.read(msg, 0)
        _, com, p = s.read(msg, p)
        pdu_tag, pdu, _ = s.read(msg, p)
        _, rid, q = s.read(pdu, 0)
        _, _e, q = s.read(pdu, q)
        _, _i, q = s.read(pdu, q)
        _, binds, _ = s.read(pdu, q)
        _, vb, _ = s.read(binds, 0)
        _, oid_b, _ = s.read(vb, 0)
        version = int.from_bytes(ver, "big")
        oid = s.decode_oid(oid_b)
        self.requests.append((version, pdu_tag, oid))
        if self.silent or (self.v1_only and version != s.V1):
            return None
        err, out_oid, val = 0, oid, b"\x05\x00"
        if pdu_tag == s.GET:
            if oid in self.oids:
                val = self._value(self.oids[oid])
            elif version == s.V1:
                err = 2
            else:
                val = b"\x80\x00"  # noSuchObject
        else:
            later = sorted((k for k in self.oids if self._key(k) > self._key(oid)), key=self._key)
            if later:
                out_oid, val = later[0], self._value(self.oids[later[0]])
            elif version == s.V1:
                err = 2
            else:
                val = b"\x82\x00"  # endOfMibView
        vbs = s.tlv(0x30, s.tlv(0x30, s.ber_oid(out_oid) + val))
        body = s.tlv(0x02, rid) + s.ber_int(err) + s.ber_int(1 if err else 0) + vbs
        return s.tlv(0x30, s.ber_int(version) + s.tlv(0x04, com) + s.tlv(s.RESPONSE, body))

    def start(self) -> int:
        """Serve on a free UDP port of localhost -> port."""
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind(("127.0.0.1", 0))
        self.port = self.sock.getsockname()[1]

        def serve():
            while True:
                try:
                    data, addr = self.sock.recvfrom(65535)
                except OSError:
                    return
                out = self.answer(data)
                if out is not None:
                    self.sock.sendto(out, addr)

        threading.Thread(target=serve, daemon=True).start()
        return self.port

    def stop(self):
        """Close the socket."""
        if self.sock:
            self.sock.close()


class FakeLpd:
    """LPD on a free TCP port of localhost: acknowledges every step and keeps the jobs as
    {"queue", "control", "data"}. ``refuse``: answer the queue request with 1 (unknown queue)."""

    def __init__(self, refuse: bool = False):
        self.refuse = refuse
        self.jobs: list = []
        self.sock = None
        self.port = 0

    @staticmethod
    def _line(c) -> bytes:
        out = b""
        while not out.endswith(b"\n"):
            b = c.recv(1)
            if not b:
                raise EOFError
            out += b
        return out

    @staticmethod
    def _exact(c, n: int) -> bytes:
        out = b""
        while len(out) < n:
            b = c.recv(min(65536, n - len(out)))
            if not b:
                raise EOFError
            out += b
        return out

    def _serve_one(self, c):
        first = self._line(c)
        assert first[:1] == b"\x02", first
        job = {"queue": first[1:-1].decode(), "control": b"", "data": b""}
        if self.refuse:
            c.sendall(b"\x01")
            return
        c.sendall(b"\x00")
        while True:
            try:
                sub = self._line(c)
            except EOFError:
                break
            size = int(sub[1:].split(b" ")[0])
            c.sendall(b"\x00")
            body = self._exact(c, size + 1)
            assert body[-1:] == b"\x00", body[-5:]
            job["control" if sub[:1] == b"\x02" else "data"] = body[:-1]
            c.sendall(b"\x00")
        self.jobs.append(job)

    def start(self) -> int:
        """Listen on a free port of localhost -> port."""
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen(4)
        self.port = self.sock.getsockname()[1]

        def serve():
            while True:
                try:
                    c, _addr = self.sock.accept()
                except OSError:
                    return
                with c:
                    try:
                        self._serve_one(c)
                    except (EOFError, OSError):
                        pass

        threading.Thread(target=serve, daemon=True).start()
        return self.port

    def wait(self, n: int = 1, timeout: float = 3.0) -> list:
        """The jobs, once ``n`` have arrived (the server keeps a job when the client has closed)."""
        import time

        end = time.monotonic() + timeout
        while len(self.jobs) < n and time.monotonic() < end:
            time.sleep(0.01)
        return self.jobs

    def stop(self):
        """Close the socket."""
        if self.sock:
            self.sock.close()


def run(tests: dict) -> None:
    """Run the test functions of a module, print the result, exit 1 on a failure."""
    bad = 0
    for name, fn in tests.items():
        if not name.startswith("test_") or not callable(fn):
            continue
        try:
            fn()
            print("ok  ", name)
        except Exception:  # noqa: BLE001 – test runner: report every failure and go on
            import traceback

            bad += 1
            print("FAIL", name)
            traceback.print_exc()
    sys.exit(1 if bad else 0)
