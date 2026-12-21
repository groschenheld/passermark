# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Test helpers: a stand-in for add-on API 1 (until the framework is on main), the add-on loader and a fake
Epson that speaks IPP over plain HTTP on localhost.

The stub follows docs of API 1 (ZUSATZINHALTE-SPEZ v1): ``pwg`` is the core's pwgraster, ``raster`` renders with
pypdfium2 in strips, ``Roll`` is the core's roll type. Only the tests import the core – the add-on never does.
"""

from __future__ import annotations

import http.server
import importlib.machinery
import importlib.util
import json
import os
import struct
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
ADDON = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(ADDON)))
PKG = "passermark_addons.epson-t7700"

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
    """Load the add-on folder as package passermark_addons.epson-t7700 (as the framework will) -> package."""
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
    """A module of the add-on (route, device, pwgjob …)."""
    load_addon()
    return importlib.import_module(f"{PKG}.{name}")


class Raster:
    """api.raster: render_bands with pypdfium2 (the framework does it in its own process)."""

    def render_bands(self, pdf_path, page, dpi, gray, crisp, band_rows, crop_mm=None, rotate=0):
        """Yield the page as numpy strips (rows, width, 1|3) uint8, top to bottom."""
        import pypdfium2 as pdfium

        doc = pdfium.PdfDocument(pdf_path)
        try:
            p = doc[page]
            W, H = p.get_size()
            scale = dpi / 72.0
            hpx = int(round(H * scale))
            for r0 in range(0, hpx, band_rows):
                r1 = min(hpx, r0 + band_rows)
                top, bottom = r0 / scale, min(H, r1 / scale)
                bm = p.render(
                    scale=scale,
                    crop=(0.0, max(0.0, H - bottom), 0.0, top),
                    grayscale=gray,
                    no_smoothpath=crisp,
                    no_smoothtext=crisp,
                )
                a = bm.to_numpy()
                yield a[..., None] if a.ndim == 2 else a[..., :3][..., ::-1]
            p.close()
        finally:
            doc.close()


class Api:
    """Stand-in for add-on API 1: records the hooks, keeps settings in memory, logs into a list."""

    def __init__(self, device_uri: str = "", settings: dict | None = None, lang: str = ""):
        self.version = "1.21.5"
        self.logs: list = []
        self._settings = dict(settings or {})
        self._uri = device_uri
        self.hooks: dict = {}
        self.routes: dict = {}
        self.settings_spec = None
        self.lang = lang
        self.pwg = core("pwgraster")
        self.raster = Raster()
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
        return dict(self._settings)

    def save_settings(self, d):
        """Store the add-on settings."""
        self._settings = dict(d)

    def device_uri(self, printer):
        """Device address as the core would find it."""
        return self._uri

    def on_rolls(self, fn):
        """Register the roll hook."""
        self.hooks["rolls"] = fn

    def on_plan_defaults(self, fn):
        """Register the plan defaults hook."""
        self.hooks["plan_defaults"] = fn

    def add_route(self, key, label, send, check=None, calibrate=False, **_more):
        """Register a print route (calibrate=True from 1.21.5: the core calibrates the strips)."""
        self.routes[key] = {"label": label, "send": send, "check": check, "calibrate": bool(calibrate)}

    def add_settings(self, spec):
        """Register the settings description."""
        self.settings_spec = spec


# --------------------------------------------------------------------------- #
# fake Epson (IPP over HTTP on localhost)
# --------------------------------------------------------------------------- #
def _attr(tag, name, value: bytes) -> bytes:
    n = name.encode()
    return struct.pack(">BH", tag, len(n)) + n + struct.pack(">H", len(value)) + value


def answer(status: int, request_id: int, groups: list) -> bytes:
    """IPP answer bytes: groups = [(group tag, [(value tag, name, bytes) | ("col", name, dict)])]."""
    ipp = submodule("ippclient")
    out = struct.pack(">BBHI", 2, 0, status, request_id)
    out += (
        bytes([0x01]) + _attr(0x47, "attributes-charset", b"utf-8") + _attr(0x48, "attributes-natural-language", b"de")
    )
    for gtag, attrs in groups:
        out += bytes([gtag])
        for item in attrs:
            out += ipp.encode(item[0], item[1]) if len(item) == 2 else _attr(item[0], item[1], item[2])
    return out + bytes([0x03])


def media_col(source: str, width_mm: float, media_type: str, margin: int = 300, info: str = "") -> dict:
    """One media-col-ready entry as the Epson reports it."""
    ipp = submodule("ippclient")
    col = {
        "media-size": {"x-dimension": int(round(width_mm * 100))},
        "media-source": ipp.Kw(source),
        "media-type": ipp.Kw(media_type),
        "media-left-margin": margin,
        "media-right-margin": margin,
        "media-top-margin": margin,
        "media-bottom-margin": margin,
    }
    if info:
        col["media-info"] = info
    return col


class FakeEpson:
    """Fake printer. ``rolls``: media-col entries; ``reject``: names Validate-Job rejects (monochrome, media-col);
    ``busy``: how many Print-Jobs answer busy first; ``job_states``: job-state values returned in turn."""

    def __init__(self, rolls=None, reject=(), busy=0, job_states=(9,), held_reason="job-hold-until-specified"):
        self.rolls = rolls if rolls is not None else [media_col("roll-1", 914.0, "stationery")]
        self.reject = set(reject)
        self.busy = busy
        self.job_states = list(job_states)
        self.held_reason = held_reason
        self.requests: list = []  # (operation, Answer of the request, document bytes)
        self.server = None

    def _printer_groups(self):
        ipp = submodule("ippclient")
        return [
            (
                0x04,
                [
                    ("printer-make-and-model", "EPSON SC-T7700D Series"),
                    ("document-format-supported", [ipp.Mime("application/pdf"), ipp.Mime("image/pwg-raster")]),
                    ("media-col-ready", list(self.rolls)),
                    (0x32, "pwg-raster-document-resolution-supported", struct.pack(">iib", 300, 300, 3)),
                    (0x32, "", struct.pack(">iib", 600, 600, 3)),
                ],
            )
        ]

    def handle(self, data: bytes) -> bytes:
        """Answer one IPP request."""
        ipp = submodule("ippclient")
        req = ipp.parse(data)
        op, rid = req.status, struct.unpack(">I", data[4:8])[0]
        self.requests.append((op, req, data[req.end :]))
        if op == ipp.OP_GET_PRINTER_ATTRIBUTES:
            return answer(0, rid, self._printer_groups())
        if op == ipp.OP_VALIDATE_JOB:
            job = req.group("job")
            bad = []
            if "monochrome" in self.reject and job.get("print-color-mode") == ["monochrome"]:
                bad.append((0x44, "print-color-mode", b"monochrome"))
            if "media-col" in self.reject:
                bad.append((0x34, "media-col", b""))
                bad.append((0x37, "", b""))
            if bad:
                return answer(0x040B if "media-col" in self.reject else 0x0001, rid, [(0x05, bad)])
            return answer(0, rid, [])
        if op == ipp.OP_PRINT_JOB:
            if self.busy > 0:
                self.busy -= 1
                return answer(0x0507, rid, [])
            return answer(0, rid, [(0x02, [("job-id", 42), ("job-state", ipp.Enum(3))])])
        if op == ipp.OP_GET_JOB_ATTRIBUTES:
            st = self.job_states.pop(0) if len(self.job_states) > 1 else self.job_states[0]
            reasons = self.held_reason if st == 4 else "none"
            return answer(0, rid, [(0x02, [("job-state", ipp.Enum(st)), ("job-state-reasons", ipp.Kw(reasons))])])
        return answer(0x0501, rid, [])

    def start(self) -> str:
        """Serve on a free port of localhost -> ipp:// URI."""
        fake = self

        class Handler(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *a):
                pass

            def do_POST(self):
                if self.headers.get("Transfer-Encoding", "").lower() == "chunked":
                    parts = []
                    while True:
                        n = int(self.rfile.readline().strip(), 16)
                        if n == 0:
                            self.rfile.readline()
                            break
                        parts.append(self.rfile.read(n))
                        self.rfile.readline()
                    body = b"".join(parts)
                else:
                    body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
                out = fake.handle(body)
                self.send_response(200)
                self.send_header("Content-Type", "application/ipp")
                self.send_header("Content-Length", str(len(out)))
                self.end_headers()
                self.wfile.write(out)

        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        return f"ipp://127.0.0.1:{self.server.server_port}/ipp/print"

    def stop(self):
        """Shut the server down."""
        if self.server:
            self.server.shutdown()
            self.server.server_close()

    def ops(self) -> list:
        """Operations received, in order."""
        return [op for op, _r, _d in self.requests]


def make_pdf(path: str, w_mm: float, h_mm: float, pages: int = 1, color=(0, 0, 0)) -> None:
    """Small test PDF: a filled rectangle 20 mm from the top left corner, 30 × 10 mm."""
    from reportlab.lib.units import mm
    from reportlab.pdfgen import canvas

    c = canvas.Canvas(path, pagesize=(w_mm * mm, h_mm * mm))
    for _ in range(pages):
        c.setFillColorRGB(*color)
        c.rect(20 * mm, (h_mm - 30) * mm, 30 * mm, 10 * mm, stroke=0, fill=1)
        c.showPage()
    c.save()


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
