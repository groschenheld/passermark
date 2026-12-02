# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Print route per printer: through the driver (default) or directly to the device – IPP, LPR or port 9100.

Switched on only by the administration, per printer (configuration ``printers.<name>.route``). Passermark never
looks for a route on its own and never falls back silently: if the direct route fails, the job fails with a clear
message. The address is the one the job is meant for – with an upstream RIP (Fiery, PRISMAsync …) that is the RIP,
never the engine behind it. "Verbindung prüfen" shows what answers and warns when it looks like the bare engine.

What is sent: the finished PDF unchanged (colours as Passermark prepared them), copies, and with IPP the media
size of the page (roll width × length) and the roll (media-source) if the device reported it. With LPR and port
9100 only the PDF – the device decides everything else.
"""

from __future__ import annotations

import getpass
import http.client
import os
import re
import socket
import ssl
import struct
import time
from dataclasses import asdict, dataclass, field

from .l10n import tr

SCHEMES = {"ipp": "ipp", "ipps": "ipp", "lpd": "lpr", "socket": "raw"}
KIND_TEXT = {"ipp": "IPP", "lpr": "LPR", "raw": "Port 9100"}
DEFAULT_PORT = {"ipp": 631, "ipps": 631, "lpd": 515, "socket": 9100}
URI_RX = re.compile(
    r"^(ipps?|lpd|socket)://(\[[0-9A-Fa-f:]+\]|[A-Za-z0-9._-]{1,253})(?::(\d{1,5}))?(/[A-Za-z0-9._~/%-]*)?$"
)
IPP_PATHS = ("/ipp/print", "/ipp", "/printers/print", "/")
CONNECT_TIMEOUT = 5.0
SEND_TIMEOUT = 600.0  # a big plan to a busy device: the answer may take a while
CHUNK = 1 << 20
# names of RIPs and print servers in a model/driver text (the target with an upstream RIP has to be the RIP)
RIP_RX = re.compile(
    r"fiery|\befi\b|prisma|publisher|caldera|onyx|ergosoft|wasatch|versaworks|harlequin|colorgate|\bgmg\b|"
    r"totalflow|creo|splash|command\s*work|imagepress\s*server|\brip\b|print\s*server|smartstream",
    re.I,
)


class RouteError(OSError):
    """The direct route did not work – the message says why (shown to the user)."""


@dataclass
class Route:
    """How jobs for one printer travel: ``uri`` empty = through the driver; otherwise directly to that address."""

    uri: str = ""
    by: str = ""  # who switched it on (administration)
    at: str = ""  # when (YYYY-MM-DD)
    answer: str = ""  # what answered at "Verbindung prüfen" (model)

    @property
    def scheme(self) -> str:
        """ipp, ipps, lpd, socket – "" for the driver."""
        return self.uri.split("://", 1)[0].lower() if "://" in self.uri else ""

    @property
    def kind(self) -> str:
        """driver | ipp | lpr | raw."""
        return SCHEMES.get(self.scheme, "driver")

    @property
    def direct(self) -> bool:
        """Jobs bypass the driver."""
        return self.kind != "driver"

    def to_dict(self) -> dict:
        """For the configuration (empty fields left out)."""
        return {k: v for k, v in asdict(self).items() if v}


def valid_uri(uri: str) -> bool:
    """ipp://, ipps://, lpd://host/queue, socket://host[:port] – nothing else (no file, no http)."""
    m = URI_RX.match(uri or "")
    return bool(m) and len(uri) <= 300 and (m.group(3) is None or 0 < int(m.group(3)) < 65536)


def parse(uri: str) -> tuple:
    """-> (scheme, host, port, path) – raises RouteError if the address is not usable."""
    m = URI_RX.match(uri or "")
    if not m or not valid_uri(uri):
        raise RouteError(tr("Ungültige Adresse für den Direktdruck: {0}").format(uri))
    scheme, host, port, path = m.group(1).lower(), m.group(2).strip("[]"), m.group(3), m.group(4) or ""
    return scheme, host, int(port) if port else DEFAULT_PORT[scheme], path


USER_KEY = "print_routes"  # user setting: {printer: {"uri", "by", "at", "answer"}} – "uri": "" = the driver


def _from(r) -> Route | None:
    if not isinstance(r, dict):
        return None
    uri = str(r.get("uri", "") or "")
    if not uri:
        return Route()
    if not valid_uri(uri):
        return None
    return Route(uri, str(r.get("by", "")), str(r.get("at", "")), str(r.get("answer", "")))


def admin_route(cfg: dict | None, printer: str) -> Route:
    """The route the administration set for ``printer`` (driver if nothing or nothing valid is set)."""
    pc = ((cfg or {}).get("printers") or {}).get(printer) or {}
    r = _from(pc.get("route") or {})
    return r if r is not None else Route()


def user_route(printer: str) -> Route | None:
    """The route chosen in a print window for ``printer`` (None = none chosen, the administration applies)."""
    from .l10n import load_settings

    return _from((load_settings().get(USER_KEY) or {}).get(printer))


def set_user_route(printer: str, route: Route | None):
    """Remember the route for ``printer`` (Route() = the driver, None = as in the administration)."""
    from .l10n import load_settings, save_settings

    d = load_settings()
    cur = dict(d.get(USER_KEY) or {})
    if route is None:
        cur.pop(printer, None)
    else:
        cur[printer] = {"uri": route.uri, **{k: v for k, v in route.to_dict().items() if k != "uri"}}
    d[USER_KEY] = cur
    save_settings(d)


def route_for(cfg: dict | None, printer: str) -> Route:
    """The route of ``printer``: the one chosen in the print windows, otherwise the administration's."""
    u = user_route(printer) if printer else None
    return u if u is not None else admin_route(cfg, printer)


def label(route: Route) -> str:
    """Short display: "Direkt (IPP)"; "" for the driver."""
    return tr("Direkt ({0})").format(tr(KIND_TEXT[route.kind])) if route.direct else ""


def badge(route: Route, windows: bool) -> str:
    """Label next to the printer name in the print windows – "" for the driver."""
    if not route.direct:
        return ""
    return label(route) + " – " + (tr("ohne Windows-Treiber") if windows else tr("ohne Druckertreiber"))


def badge_tip(route: Route) -> str:
    """Tool tip of the label: where the jobs go and who switched it on."""
    lines = [tr("Aufträge gehen direkt an {0} – Treibereinstellungen gelten hier nicht.").format(route.uri)]
    if route.answer:
        lines.append(tr("Antwortet als: {0}").format(route.answer))
    if route.by or route.at:
        lines.append(tr("Freigeschaltet in der Verwaltung: {0} {1}").format(route.by, route.at).strip())
    return "\n".join(lines)


def looks_like_rip(text: str) -> bool:
    """A model, driver or printer name that belongs to a RIP or print server."""
    return bool(RIP_RX.search(text or ""))


# --------------------------------------------------------------------------- #
# IPP
# --------------------------------------------------------------------------- #
def _http_target(uri: str) -> tuple:
    scheme, host, port, path = parse(uri)
    return scheme == "ipps", host, port, path or "/ipp/print"


def _connection(uri: str, timeout: float):
    tls, host, port, path = _http_target(uri)
    if tls:
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE  # printers in the LAN have self-signed certificates
        return http.client.HTTPSConnection(host, port, timeout=timeout, context=ctx), path
    return http.client.HTTPConnection(host, port, timeout=timeout), path


def _post(uri: str, head: bytes, path_or_bytes, timeout: float = SEND_TIMEOUT) -> bytes:
    """POST an IPP request (head + document); the document is streamed from the file in chunks."""
    conn, path = _connection(uri, CONNECT_TIMEOUT)
    try:
        size = len(path_or_bytes) if isinstance(path_or_bytes, bytes) else os.path.getsize(path_or_bytes)
        conn.connect()
        conn.sock.settimeout(timeout)
        conn.putrequest("POST", path)
        conn.putheader("Content-Type", "application/ipp")
        conn.putheader("Content-Length", str(len(head) + size))
        conn.endheaders()
        conn.send(head)
        if isinstance(path_or_bytes, bytes):
            conn.send(path_or_bytes)
        else:
            with open(path_or_bytes, "rb") as fh:
                while True:
                    chunk = fh.read(CHUNK)
                    if not chunk:
                        break
                    conn.send(chunk)
        r = conn.getresponse()
        data = r.read()
        if r.status != 200:
            raise RouteError(tr("{0} antwortet mit HTTP {1} {2}").format(uri, r.status, r.reason))
        return data
    except (OSError, http.client.HTTPException) as e:
        if isinstance(e, RouteError):
            raise
        raise RouteError(tr("{0} nicht erreichbar: {1}").format(uri, e)) from e
    finally:
        conn.close()


def _a(tag: int, name: str, value: bytes) -> bytes:
    n = name.encode()
    return struct.pack(">BH", tag, len(n)) + n + struct.pack(">H", len(value)) + value


def _int(v: int) -> bytes:
    return struct.pack(">i", int(v))


def _member(name: str, tag: int, value: bytes) -> bytes:
    from . import ipp

    return _a(ipp.T_MEMBER, "", name.encode()) + _a(tag, "", value)


def media_col(w_mm: float | None, h_mm: float | None, source: str = "") -> bytes:
    """media-col collection: media-size in 1/100 mm and the source (roll) – parts that are unknown are left out."""
    from . import ipp

    body = b""
    if w_mm and h_mm:
        size = _member("x-dimension", ipp.T_INTEGER, _int(round(w_mm * 100))) + _member(
            "y-dimension", ipp.T_INTEGER, _int(round(h_mm * 100))
        )
        body += _a(ipp.T_MEMBER, "", b"media-size") + _a(ipp.T_BEGCOL, "", b"") + size + _a(ipp.T_ENDCOL, "", b"")
    if source:
        body += _member("media-source", ipp.T_KEYWORD, source.encode())
    if not body:
        return b""
    return _a(ipp.T_BEGCOL, "media-col", b"") + body + _a(ipp.T_ENDCOL, "", b"")


def print_job_request(
    uri: str,
    title: str,
    user: str = "",
    copies: int = 1,
    media_mm: tuple | None = None,
    source: str = "",
    extras: bool = True,
    request_id: int = 1,
) -> bytes:
    """IPP Print-Job (operation 0x0002) up to the document data. extras=False: only what every device knows."""
    from . import ipp

    out = struct.pack(">BBHI", 2, 0, 0x0002, request_id)
    out += bytes([ipp.T_OPERATION])
    out += _a(ipp.T_CHARSET, "attributes-charset", b"utf-8")
    out += _a(ipp.T_LANG, "attributes-natural-language", b"de")
    out += _a(ipp.T_URI, "printer-uri", uri.encode())
    out += _a(ipp.T_NAME, "requesting-user-name", (user or "passermark")[:127].encode())
    out += _a(ipp.T_NAME, "job-name", (title or "Passermark")[:200].encode())
    out += _a(ipp.T_MIME, "document-format", b"application/pdf")
    job = b""
    if copies > 1:
        job += _a(ipp.T_INTEGER, "copies", _int(copies))
    if extras:
        job += _a(ipp.T_KEYWORD, "print-scaling", b"none")  # the PDF is imposed exactly
        if media_mm or source:
            w, h = media_mm or (None, None)
            job += media_col(w, h, source)
    if job:
        out += bytes([0x02]) + job  # job-attributes-tag
    return out + bytes([ipp.T_END])


def _status_text(status: int, attrs: dict) -> str:
    msg = attrs.get("status-message") or attrs.get("detailed-status-message") or []
    return f"0x{status:04x}" + (f" ({msg[0]})" if msg and isinstance(msg[0], str) else "")


def send_ipp(uri: str, path: str, title: str, copies: int = 1, media_mm=None, source: str = "") -> dict:
    """Print-Job; the device does not know the extras (print-scaling, media-col): once more without them."""
    from . import ipp

    user = _user()
    tried = []
    for extras in (True, False):
        head = print_job_request(uri, title, user, copies, media_mm, source, extras)
        status, attrs = ipp.parse_response(_post(uri, head, path))
        tried.append(_status_text(status, attrs))
        if status < 0x0100:  # successful-ok, …-ignored-or-substituted-attributes, …
            jid = attrs.get("job-id") or [None]
            return {"id": jid[0], "status": tried[-1], "extras": extras, "tried": tried}
        if status in (0x040B, 0x0400) and extras:  # attributes not supported / bad request: without the extras
            continue
        break
    if status == 0x040A:
        raise RouteError(tr("{0} nimmt kein PDF an – für dieses Gerät bitte den Treiberweg verwenden").format(uri))
    if status in (0x0507, 0x0506):
        raise RouteError(tr("{0} ist beschäftigt oder nimmt gerade keine Aufträge an ({1})").format(uri, tried[-1]))
    raise RouteError(tr("{0} hat den Auftrag abgelehnt: {1}").format(uri, "; ".join(tried)))


def _user() -> str:
    try:
        return getpass.getuser()
    except Exception:  # noqa: BLE001 – no user name: a neutral one
        return "passermark"


# --------------------------------------------------------------------------- #
# LPR (RFC 1179) and port 9100
# --------------------------------------------------------------------------- #
def _ack(s: socket.socket, step: str):
    b = s.recv(1)
    if b != b"\x00":
        raise RouteError(tr("LPR: Gerät lehnt ab ({0})").format(step))


def send_lpr(uri: str, path: str, title: str, copies: int = 1) -> dict:
    """Receive-job to the queue in the address (lpd://host/queue; without a queue: "lp")."""
    _scheme, host, port, qpath = parse(uri)
    queue = qpath.strip("/") or "lp"
    me = re.sub(r"[^A-Za-z0-9.-]", "", socket.gethostname())[:31] or "passermark"
    num = f"{int(time.time()) % 1000:03d}"
    data_name = f"dfA{num}{me}"
    user = re.sub(r"[^A-Za-z0-9._-]", "", _user())[:31] or "passermark"
    title = re.sub(r"[\x00-\x1f]", " ", title or "Passermark")[:99]
    control = f"H{me}\nP{user}\nJ{title}\nN{title}\n" + f"l{data_name}\n" * max(1, copies) + f"U{data_name}\n"
    cf = control.encode("utf-8", "replace")
    size = os.path.getsize(path)
    try:
        with socket.create_connection((host, port), timeout=CONNECT_TIMEOUT) as s:
            s.settimeout(SEND_TIMEOUT)
            s.sendall(b"\x02" + queue.encode() + b"\n")
            _ack(s, tr("Warteschlange {0}").format(queue))
            s.sendall(f"\x02{len(cf)} cfA{num}{me}\n".encode())
            _ack(s, tr("Steuerdatei"))
            s.sendall(cf + b"\x00")
            _ack(s, tr("Steuerdatei"))
            s.sendall(f"\x03{size} {data_name}\n".encode())
            _ack(s, tr("Daten"))
            with open(path, "rb") as fh:
                while True:
                    chunk = fh.read(CHUNK)
                    if not chunk:
                        break
                    s.sendall(chunk)
            s.sendall(b"\x00")
            _ack(s, tr("Daten"))
    except OSError as e:
        if isinstance(e, RouteError):
            raise
        raise RouteError(tr("{0} nicht erreichbar: {1}").format(uri, e)) from e
    return {"id": num, "status": "ok", "queue": queue}


def send_raw(uri: str, path: str, copies: int = 1) -> dict:
    """The PDF as it is to port 9100 (as often as copies – the port knows no copy count)."""
    _scheme, host, port, _path = parse(uri)
    try:
        for _ in range(max(1, copies)):
            with socket.create_connection((host, port), timeout=CONNECT_TIMEOUT) as s:
                s.settimeout(SEND_TIMEOUT)
                with open(path, "rb") as fh:
                    while True:
                        chunk = fh.read(CHUNK)
                        if not chunk:
                            break
                        s.sendall(chunk)
                s.shutdown(socket.SHUT_WR)
    except OSError as e:
        raise RouteError(tr("{0} nicht erreichbar: {1}").format(uri, e)) from e
    return {"id": None, "status": "ok"}


def send(route: Route, path: str, title: str, copies: int = 1, media_mm=None, source: str = "") -> dict:
    """Send the finished PDF the direct route. -> {"id", "status", …}; RouteError if it did not work."""
    if route.kind == "ipp":
        return send_ipp(route.uri, path, title, copies, media_mm, source)
    if route.kind == "lpr":
        return send_lpr(route.uri, path, title, copies)
    if route.kind == "raw":
        return send_raw(route.uri, path, copies)
    raise RouteError(tr("Kein direkter Druckweg eingestellt"))


def page_mm(path: str) -> tuple | None:
    """Size of the first page (mm) – the media size for IPP."""
    try:
        import pikepdf

        with pikepdf.open(path) as pdf:
            if not pdf.pages:
                return None
            box = [float(v) for v in (pdf.pages[0].obj.get("/CropBox") or pdf.pages[0].MediaBox)]
            w, h = abs(box[2] - box[0]) * 25.4 / 72, abs(box[3] - box[1]) * 25.4 / 72
            rot = int(pdf.pages[0].obj.get("/Rotate", 0) or 0) % 180
            return (round(h, 1), round(w, 1)) if rot else (round(w, 1), round(h, 1))
    except Exception:  # noqa: BLE001 – without a size the device takes the page as it is
        return None


# --------------------------------------------------------------------------- #
# check and automatic address
# --------------------------------------------------------------------------- #
CHECK_ATTRS = [
    "printer-make-and-model",
    "printer-info",
    "printer-name",
    "printer-device-id",
    "document-format-supported",
    "printer-state",
    "printer-is-accepting-jobs",
    "media-col-ready",
    "media-ready",
]


@dataclass
class Check:
    """Result of "Verbindung prüfen": whether the address works and what answered."""

    uri: str
    ok: bool = False
    model: str = ""
    pdf: bool | None = None  # accepts PDF (IPP: document-format-supported); None = unknown
    accepting: bool | None = None
    rip: bool = False  # the answer looks like a RIP / print server
    error: str = ""
    warnings: list = field(default_factory=list)

    def text(self) -> str:
        """For the message box."""
        if not self.ok:
            return tr("Keine Verbindung: {0}").format(self.error)
        lines = [tr("Antwort von {0}").format(self.uri)]
        if self.model:
            lines.append(tr("Gerät: {0}").format(self.model))
        if self.pdf is True:
            lines.append(tr("Nimmt PDF an."))
        lines += ["⚠ " + w for w in self.warnings]
        return "\n".join(lines)


def _ipp_attrs(uri: str, timeout: float = CONNECT_TIMEOUT) -> tuple:
    from . import ipp

    body = ipp.build_request(uri, CHECK_ATTRS)
    conn, path = _connection(uri, timeout)
    try:
        conn.request("POST", path, body=body, headers={"Content-Type": "application/ipp"})
        r = conn.getresponse()
        data = r.read()
        if r.status != 200:
            raise RouteError(tr("HTTP {0} {1}").format(r.status, r.reason))
        return ipp.parse_response(data)
    except (OSError, http.client.HTTPException, ValueError) as e:
        if isinstance(e, RouteError):
            raise
        raise RouteError(str(e)) from e
    finally:
        conn.close()


def _port_open(host: str, port: int, timeout: float = 3.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def check(uri: str, printer: str = "", driver: str = "") -> Check:
    """Ask the address: for IPP the device's attributes, for LPR/9100 only whether the port answers (and the model
    over IPP if the device also speaks it). Warns when the Windows/CUPS printer belongs to a RIP but the answer
    comes from a bare engine – the target has to be the RIP."""
    try:
        scheme, host, port, _path = parse(uri)
    except RouteError as e:
        return Check(uri, error=str(e))
    c = Check(uri)
    if SCHEMES[scheme] == "ipp":
        try:
            status, attrs = _ipp_attrs(uri)
        except RouteError as e:
            c.error = str(e)
            return c
        if status >= 0x0400:
            c.error = tr("IPP-Status {0}").format(_status_text(status, attrs))
            return c
        c.ok = True
        fm = [str(x).lower() for x in attrs.get("document-format-supported", [])]
        c.pdf = True if "application/pdf" in fm else (None if not fm else False)
        if c.pdf is False:
            c.warnings.append(
                tr("Das Gerät meldet kein PDF unter den angenommenen Formaten ({0}).").format(", ".join(fm[:6]))
            )
        acc = attrs.get("printer-is-accepting-jobs")
        c.accepting = bool(acc[0]) if acc else None
        if c.accepting is False:
            c.warnings.append(tr("Das Gerät nimmt gerade keine Aufträge an."))
        info = [str((attrs.get(k) or [""])[0]) for k in ("printer-make-and-model", "printer-info", "printer-name")]
        c.model = re.sub(r"[\x00-\x1f]+", " ", " · ".join(dict.fromkeys(x for x in info if x)))[:200]
        dev = str((attrs.get("printer-device-id") or [""])[0])
        c.rip = looks_like_rip(c.model + " " + dev)
    else:
        if not _port_open(host, port):
            c.error = tr("Port {0} auf {1} antwortet nicht").format(port, host)
            return c
        c.ok = True
        for cand in ipp_candidates(host)[:2]:  # model text if the device also speaks IPP (only for the display)
            try:
                st, attrs = _ipp_attrs(cand, 2.0)
            except RouteError:
                continue
            if st < 0x0400:
                c.model = re.sub(r"[\x00-\x1f]+", " ", str((attrs.get("printer-make-and-model") or [""])[0]))[:200]
                c.rip = looks_like_rip(c.model)
                break
        c.warnings.append(
            tr("{0} überträgt nur das PDF – Rolle, Format und Kopienzahl entscheidet das Gerät.").format(
                tr(KIND_TEXT[SCHEMES[scheme]])
            )
        )
    if looks_like_rip(printer + " " + driver) and not c.rip:
        c.warnings.append(
            tr(
                "Der Drucker „{0}“ läuft offenbar über einen RIP oder Druckserver, geantwortet hat aber "
                "{1}. Das Ziel muss der RIP sein, nicht die Maschine dahinter."
            ).format(printer, c.model or host)
        )
    return c


def ipp_candidates(host: str) -> list:
    """IPP addresses worth trying for a host: IPPS first, then plain IPP, the usual paths."""
    h = f"[{host}]" if ":" in host and not host.startswith("[") else host
    out = []
    for scheme, port in (("ipps", 443), ("ipps", 631), ("ipp", 631)):
        for path in IPP_PATHS[:2]:
            out.append(f"{scheme}://{h}:{port}{path}")
    return out


def auto(host: str, printer: str = "", driver: str = "") -> Check:
    """ "Automatisch": the address from the printer's port – IPP (with PDF) first, then LPR, then port 9100.
    Returns the check of the first address that answers (ok=False with the reasons if none does)."""
    if not host:
        return Check("", error=tr("Keine Geräteadresse am Druckerport gefunden – bitte von Hand eintragen."))
    open_ports = {p for p in (631, 443, 515, 9100) if _port_open(host, p, 1.5)}
    if not open_ports:
        return Check("", error=tr("{0} antwortet auf keinem Druckport (631, 443, 515, 9100)").format(host))
    errors = []
    for uri in ipp_candidates(host):
        if parse(uri)[2] not in open_ports:
            continue
        c = check(uri, printer, driver)
        if c.ok and c.pdf is not False:
            return c
        errors.append(f"{uri}: {c.error or tr('kein PDF')}")
    h = f"[{host}]" if ":" in host else host
    for uri, port in ((f"lpd://{h}/lp", 515), (f"socket://{h}:9100", 9100)):
        if port not in open_ports:
            continue
        c = check(uri, printer, driver)
        if c.ok:
            return c
        errors.append(f"{uri}: {c.error}")
    return Check("", error="; ".join(errors[-3:]) or tr("Keine passende Adresse gefunden"))
