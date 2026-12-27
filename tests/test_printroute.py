# SPDX-License-Identifier: GPL-3.0-or-later
"""Direct print route (IPP/LPR/port 9100) per printer and pre-rasterising: against small local test servers."""

import os
import socket
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ.setdefault("XDG_CONFIG_HOME", tempfile.mkdtemp(prefix="pm-route-cfg-"))

from pdfdruck import cfgvalidate, ipp, printers, printjob, printroute, progress  # noqa: E402
from pdfdruck.l10n import tr  # noqa: E402


def _pdf(path, w_mm=914.0, h_mm=1200.0):
    import pikepdf

    pdf = pikepdf.new()
    pdf.add_blank_page(page_size=(w_mm * 72 / 25.4, h_mm * 72 / 25.4))
    pdf.pages[0].Contents = pdf.make_stream(b"0 0 1 rg 20 20 200 200 re f 0 G 2 w 10 10 m 500 500 l S")
    pdf.save(path)
    return path


def _ipp_answer(status: int, attrs: list, group: int = 2, raw: bytes = b"") -> bytes:
    out = bytes([2, 0]) + status.to_bytes(2, "big") + (1).to_bytes(4, "big") + bytes([1])
    out += printroute._a(ipp.T_CHARSET, "attributes-charset", b"utf-8")
    out += printroute._a(ipp.T_LANG, "attributes-natural-language", b"de")
    if attrs or raw:
        out += bytes([group])
        for tag, name, val in attrs:
            out += printroute._a(tag, name, val)
        out += raw
    return out + bytes([3])


class _Ipp(BaseHTTPRequestHandler):
    log_message = lambda *a: None  # noqa: E731
    answers: list = []  # Print-Job answers
    validate: list = []  # Validate-Job answers
    printer = None  # Get-Printer-Attributes answer (None: ok without attributes)
    got: list = []  # Print-Job requests
    asked: list = []  # all requests

    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        op = int.from_bytes(body[2:4], "big")
        _Ipp.asked.append(body)
        if op == 0x000B:
            data = _Ipp.printer or _ipp_answer(0, [])
        elif op == 0x0004:
            data = _Ipp.validate.pop(0) if _Ipp.validate else _ipp_answer(0, [])
        else:
            _Ipp.got.append(body)
            data = _Ipp.answers.pop(0) if _Ipp.answers else _ipp_answer(0, [])
        self.send_response(200)
        self.send_header("Content-Type", "application/ipp")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def _server():
    srv = HTTPServer(("127.0.0.1", 0), _Ipp)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def test_uri_and_config():
    assert printroute.valid_uri("ipp://10.0.0.5/ipp/print")
    assert printroute.valid_uri("ipps://plotter.local:631/ipp/print")
    assert printroute.valid_uri("lpd://10.0.0.5/queue1") and printroute.valid_uri("socket://10.0.0.5:9100")
    for bad in ("http://x/", "file:///etc/passwd", "ipp://a b/", "socket://x:99999", "ipp://x/;rm"):
        assert not printroute.valid_uri(bad), bad
    cfg = {"printers": {"CW": {"route": {"uri": "ipp://10.0.0.5/ipp/print", "by": "hias", "at": "2026-12-01"}}}}
    r = printroute.route_for(cfg, "CW")
    assert r.direct and r.kind == "ipp" and printroute.route_for(cfg, "Andere").kind == "driver"
    assert tr("ohne Windows-Treiber") in printroute.badge(r, True) and printroute.badge(printroute.Route(), True) == ""
    cfgvalidate._check_printer("CW", dict(cfg["printers"]["CW"], preraster=300), set(), False)
    for bad in ({"route": {"uri": "http://x/"}}, {"route": {"uri": "ipp://x/", "evil": 1}}, {"preraster": 123}):
        try:
            cfgvalidate._check_printer("CW", bad, set(), False)
        except ValueError:
            continue
        raise AssertionError(bad)


def test_rip_warning():
    assert printroute.looks_like_rip("Fiery imagePRESS Server") and printroute.looks_like_rip("PRISMAsync")
    assert not printroute.looks_like_rip("Canon ColorWave 3600")


def _media(source: str, margin: int, mtype: str) -> dict:
    return {
        "media-source": printroute.Kw(source),
        "media-left-margin": margin,
        "media-right-margin": margin,
        "media-top-margin": margin,
        "media-bottom-margin": margin,
        "media-type": printroute.Kw(mtype),
        "media-size": {"x-dimension": 91440, "y-dimension": 0},
    }


def _epson_like():
    """Like an Epson SC-T: PDF and PWG, rolls with and without margins, a user paper type."""
    raw = printroute.encode(
        "document-format-supported",
        [printroute.Kw("application/pdf"), printroute.Kw("image/pwg-raster")],
    )
    raw += printroute.encode(
        "media-col-ready",
        [
            _media("roll-1", 0, "com.epson-usersetting"),
            _media("roll-1", 300, "com.epson-usersetting"),
            _media("roll-2", 300, "stationery"),
        ],
    )
    return _ipp_answer(0, [], group=4, raw=raw)


def test_ipp_print_job():
    """Validate-Job first (other rejected attributes are left out), roll via media-source with the reported margins and
    type – never a media-size, never the vendor "user setting" type; PDF or PWG raster."""
    srv = _server()
    try:
        uri = f"ipp://127.0.0.1:{srv.server_port}/ipp/print"
        _Ipp.printer = _epson_like()
        unsup = printroute.encode("print-scaling", printroute.Kw("none"))
        _Ipp.validate[:] = [_ipp_answer(0x0001, [], group=5, raw=unsup)]
        _Ipp.answers[:] = [_ipp_answer(0x0001, [(ipp.T_INTEGER, "job-id", (42).to_bytes(4, "big"))])]
        _Ipp.got[:] = []
        with tempfile.TemporaryDirectory() as d:
            path = _pdf(os.path.join(d, "plan.pdf"))
            assert printroute.page_mm(path) == (914.0, 1200.0)
            res = printroute.send(printroute.Route(uri), path, "Plan UG2", 2, (914, 1200), "roll-2")
            data = open(path, "rb").read()
            assert res["id"] == 42 and res["format"] == "pdf" and "print-scaling" not in res["job"]
            body = _Ipp.got[0]
            assert body.endswith(data) and b"application/pdf" in body and b"copies" in body
            assert b"roll-2" in body and b"stationery" in body and (300).to_bytes(4, "big") in body
            assert b"media-size" not in body and b"print-scaling" not in body
            # roll-1: margins of the entry with margins, the user paper type is not sent back
            _Ipp.got[:] = []
            printroute.send(printroute.Route(uri), path, "x", 1, None, "roll-1")
            assert b"roll-1" in _Ipp.got[0] and b"usersetting" not in _Ipp.got[0]
            # PWG raster: a picture, sGray for grey, print-quality, copies as pages, MediaPosition of the roll
            from pdfdruck import pwgraster

            _Ipp.got[:] = []
            r = printroute.Route(uri, fmt="pwg")
            res = printroute.send(r, path, "x", 2, None, "roll-2", gray=True, crisp=True, dpi=72)
            body = _Ipp.got[0]
            assert res["format"] == "pwg" and b"image/pwg-raster" in body and b"print-quality" in body
            assert b"monochrome" in body and b"copies" not in body
            pages = pwgraster.read(body[body.index(b"RaS2") :])
            assert len(pages) == 2 and pages[0][0]["color_space"] == 18 and pages[0][0]["position"] == 41
            assert pages[0][0]["page_pt"][0] == int(914 * 72 / 25.4)  # rounded down: never wider than the roll
        # refused for good: clear error, no fallback
        _Ipp.answers[:] = [_ipp_answer(0x040A, [])]
        with tempfile.TemporaryDirectory() as d:
            try:
                printroute.send(printroute.Route(uri), _pdf(os.path.join(d, "p.pdf")), "x")
            except printroute.RouteError as e:
                assert "0x040a" in str(e)
            else:
                raise AssertionError("no error")
        # monochrome refused (photo paper): process-monochrome
        _Ipp.validate[:] = [
            _ipp_answer(0x0001, [], group=5, raw=printroute.encode("print-color-mode", printroute.Kw("monochrome")))
        ]
        _Ipp.got[:] = []
        with tempfile.TemporaryDirectory() as d:
            res = printroute.send(printroute.Route(uri), _pdf(os.path.join(d, "p.pdf")), "x", gray=True)
        assert b"process-monochrome" in _Ipp.got[0]
    finally:
        _Ipp.printer = None
        _Ipp.validate[:] = []
        srv.shutdown()


def test_ipp_check():
    srv = _server()
    try:
        uri = f"ipp://127.0.0.1:{srv.server_port}/ipp/print"
        _Ipp.printer = _ipp_answer(
            0,
            [
                (ipp.T_TEXT, "printer-make-and-model", b"Canon ColorWave 3600"),
                (ipp.T_MIME, "document-format-supported", b"application/pdf"),
                (ipp.T_BOOLEAN, "printer-is-accepting-jobs", b"\x01"),
            ],
            group=4,
        )
        c = printroute.check(uri, "Fiery Plotter", "EFI Fiery PS")
        assert c.ok and c.pdf is True and c.model == "Canon ColorWave 3600" and not c.rip
        assert any("RIP" in w for w in c.warnings)  # Windows printer belongs to a RIP, the engine answered
        assert "ColorWave" in c.text()
    finally:
        _Ipp.printer = None
        srv.shutdown()
    c = printroute.check("ipp://127.0.0.1:1/ipp/print")
    assert not c.ok and c.error


def _lpd_server(store: dict):
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    s.listen(1)

    def run():
        conn, _ = s.accept()
        f = conn.makefile("rb")
        line = f.readline()
        store["queue"] = line[1:-1].decode()
        conn.sendall(b"\x00")
        while True:
            head = f.readline()
            if not head:
                break
            n, name = head[1:-1].split(b" ", 1)
            conn.sendall(b"\x00")
            body = f.read(int(n))
            f.read(1)
            store[chr(head[0])] = (name.decode(), body)
            conn.sendall(b"\x00")
            if head[0] == 3:
                break
        conn.close()
        s.close()

    threading.Thread(target=run, daemon=True).start()
    return s.getsockname()[1]


def test_lpr_and_raw():
    store = {}
    port = _lpd_server(store)
    with tempfile.TemporaryDirectory() as d:
        path = _pdf(os.path.join(d, "p.pdf"))
        data = open(path, "rb").read()
        printroute.send(printroute.Route(f"lpd://127.0.0.1:{port}/plan"), path, "Plan 1", 2)
        assert store["queue"] == "plan"
        cname, control = store["\x02"]
        dname, body = store["\x03"]
        assert body == data and control.count(b"l" + dname.encode()) == 2 and b"JPlan 1" in control
        # port 9100: just the bytes
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        s.listen(1)
        got = []

        def run():
            c, _ = s.accept()
            buf = b""
            while True:
                b = c.recv(65536)
                if not b:
                    break
                buf += b
            got.append(buf)
            c.close()

        t = threading.Thread(target=run, daemon=True)
        t.start()
        printroute.send(printroute.Route(f"socket://127.0.0.1:{s.getsockname()[1]}"), path, "x", 1)
        t.join(5)
        s.close()
        assert got == [data]


class _Caps:
    backend = "cups"
    options: dict = {}

    def job_options(self, values):
        return {}


class _Session:
    def __init__(self, cfg):
        self.cfg = cfg
        self.color = {}

    def color_for(self, printer):
        return ("", "")


def test_send_prepared_takes_the_direct_route():
    srv = _server()
    try:
        uri = f"ipp://127.0.0.1:{srv.server_port}/ipp/print"
        _Ipp.answers[:] = [_ipp_answer(0, [(ipp.T_INTEGER, "job-id", (7).to_bytes(4, "big"))])]
        _Ipp.got[:] = []
        sess = _Session({"printers": {"CW": {"route": {"uri": uri}}}})
        submitted = []
        old = printers.submit
        printers.submit = lambda *a: submitted.append(a) or 1
        try:
            with tempfile.TemporaryDirectory() as d:
                path = _pdf(os.path.join(d, "p.pdf"), 210, 297)
                sent = {}
                jid = printjob.send_prepared(sess, "CW", _Caps(), path, "T", {}, 1, True, sent)
                data = open(path, "rb").read()
        finally:
            printers.submit = old
        assert jid == 7 and not submitted and sent["__route__"] == uri
        assert _Ipp.got[0].endswith(data)  # the PDF as it is – no pre-rasterising in the print path
        # failing direct route: error, never silently through the driver
        sess.cfg["printers"]["CW"]["route"]["uri"] = "ipp://127.0.0.1:1/ipp/print"
        printers.submit = lambda *a: submitted.append(a) or 1
        try:
            with tempfile.TemporaryDirectory() as d:
                printjob.send_prepared(sess, "CW", _Caps(), _pdf(os.path.join(d, "p.pdf")), "T", {}, 1)
        except RuntimeError as e:
            assert str(e).startswith(tr("Direktdruck an {0} fehlgeschlagen: {1}").split("{0}")[0])
        else:
            raise AssertionError("no error")
        finally:
            printers.submit = old
        assert not submitted
    finally:
        srv.shutdown()


def test_preraster_strips():
    import pikepdf

    from pdfdruck import preraster

    with tempfile.TemporaryDirectory() as d:
        src = _pdf(os.path.join(d, "p.pdf"), 300, 500)
        dst = os.path.join(d, "r.pdf")
        info = preraster.raster_pdf(src, dst, 150, workers=1)
        assert info["pages"] == 1 and info["strips"] == 3  # 500 mm at 150 dpi = 2953 rows -> 3 strips
        with pikepdf.open(dst) as pdf:
            pg = pdf.pages[0]
            assert [round(float(v)) for v in pg.MediaBox] == [0, 0, 850, 1417]
            imgs = list(pg.Resources.XObject.values())
            assert len(imgs) == 3 and all(i.Subtype == "/Image" for i in imgs)
            assert sum(int(i.Height) for i in imgs) >= 2953
            assert any(i.ColorSpace == "/DeviceRGB" for i in imgs)  # the blue square


def test_refused_roll_or_grey_stops():
    """1.21: a refused roll/paper or a refused grey mode is never left out – the job stops with the reason
    (otherwise the device holds it or prints in colour)."""
    srv = _server()
    try:
        uri = f"ipp://127.0.0.1:{srv.server_port}/ipp/print"
        _Ipp.printer = _epson_like()
        col = printroute.encode("media-col", {"media-source": printroute.Kw("roll-9")})
        grey = printroute.encode("print-color-mode", printroute.Kw("monochrome"))
        grey2 = printroute.encode("print-color-mode", printroute.Kw("process-monochrome"))
        for answers, gray, word in (
            ([_ipp_answer(0x0001, [], group=5, raw=col)], False, "media-col"),
            ([_ipp_answer(0x0001, [], group=5, raw=grey), _ipp_answer(0x0001, [], group=5, raw=grey2)], True, "color"),
        ):
            _Ipp.validate[:] = answers
            _Ipp.got[:] = []
            with tempfile.TemporaryDirectory() as d:
                try:
                    printroute.send(printroute.Route(uri), _pdf(os.path.join(d, "p.pdf")), "x", 1, None, "roll-1", gray)
                except printroute.RouteError as e:
                    assert word in str(e)
                else:
                    raise AssertionError("sent anyway")
            assert _Ipp.got == []  # nothing printed
    finally:
        _Ipp.printer = None
        _Ipp.validate[:] = []
        srv.shutdown()


def test_gray_is_guaranteed():
    """Greyscale asked for (driver colour option on a grey choice): IPP gets print-color-mode monochrome, pre-rastered
    pictures are grey, every direct job lands in druck-direkt.log."""
    import pikepdf

    from pdfdruck import crashlog, preraster

    opt = printers.Option(
        "ColorModel", "Farbmodus", "", [printers.Choice("2", "Farbe"), printers.Choice("1", "Graustufen")], "2"
    )

    class Caps(_Caps):
        roles = {"color": "ColorModel"}
        options = {"ColorModel": opt}

    assert printers.wants_gray(Caps(), {"ColorModel": "1"}) and not printers.wants_gray(Caps(), {"ColorModel": "2"})
    assert not printers.wants_gray(Caps(), {}) and not printers.wants_gray(_Caps(), {"ColorModel": "1"})
    job = printroute.job_attributes("pdf", 1, True, "", {})
    head = printroute.request(0x0002, "ipp://x/ipp/print", "t", "", printroute.PDF_MIME, job)
    assert b"print-color-mode" in head and b"monochrome" in head
    with tempfile.TemporaryDirectory() as d:
        src = _pdf(os.path.join(d, "p.pdf"), 200, 100)
        preraster.raster_pdf(src, os.path.join(d, "g.pdf"), 150, workers=1, gray=True)
        with pikepdf.open(os.path.join(d, "g.pdf")) as pdf:
            assert all(i.ColorSpace == "/DeviceGray" for i in pdf.pages[0].Resources.XObject.values())
    srv = _server()
    old_dir, old_en = crashlog.log_dir, crashlog.enabled
    logs = tempfile.mkdtemp(prefix="pm-direct-log-")
    crashlog.log_dir, crashlog.enabled = (lambda: logs), (lambda: True)
    try:
        uri = f"ipp://127.0.0.1:{srv.server_port}/ipp/print"
        _Ipp.answers[:] = [_ipp_answer(0, [(ipp.T_INTEGER, "job-id", (9).to_bytes(4, "big"))])]
        _Ipp.got[:] = []
        sess = _Session({"printers": {"CW": {"route": {"uri": uri}}}})
        with tempfile.TemporaryDirectory() as d:
            printjob.send_prepared(
                sess, "CW", Caps(), _pdf(os.path.join(d, "p.pdf"), 210, 297), "T", {"ColorModel": "1"}, 1
            )
        assert b"monochrome" in _Ipp.got[0]
        text = open(os.path.join(logs, "druck-direkt.log"), encoding="utf-8").read()
        assert '"gray": true' in text and uri in text
    finally:
        crashlog.log_dir, crashlog.enabled = old_dir, old_en
        srv.shutdown()


def test_route_the_system_uses():
    """ "Automatisch" also knows how the system itself sends: Windows standard TCP/IP port (RAW/LPR with queue from the
    registry), CUPS device URI – that way is known to reach the device."""
    import types

    from pdfdruck import printers_win as pw

    fake = types.ModuleType("winreg")
    fake.HKEY_LOCAL_MACHINE = "HKLM"
    old_mod, old_reg = sys.modules.get("winreg"), pw._reg_values
    sys.modules["winreg"] = fake
    regs = {
        "CW_Port": {"HostName": "10.30.4.80", "Protocol": 2, "Queue": "PS Queue", "PortNumber": 515},
        "EP_Port": {"IPAddress": "10.30.4.81", "Protocol": 1, "PortNumber": 9100},
    }
    pw._reg_values = lambda root, path: regs.get(path.rsplit("\\", 1)[-1], {})
    try:
        assert pw.port_route("CW_Port") == "lpd://10.30.4.80/PS%20Queue"
        assert pw.port_route("EP_Port") == "socket://10.30.4.81:9100"
        assert pw.port_route("http://10.0.0.7:631/ipp/print") == "ipp://10.0.0.7:631/ipp/print"
        assert pw.port_route("WSD-1234") == ""
    finally:
        pw._reg_values = old_reg
        if old_mod is None:
            sys.modules.pop("winreg", None)
        else:
            sys.modules["winreg"] = old_mod
    assert printroute.valid_uri("lpd://10.30.4.80/PS%20Queue")
    old_list = printers.list_printers
    printers.list_printers = lambda: [
        printers.PrinterInfo("CW", "", "", "", 3, "", False, "lpd://10.30.4.80/print?reserve=none")
    ]
    try:
        if sys.platform != "win32":
            assert printroute.system_uri("CW") == "lpd://10.30.4.80/print" and printroute.system_uri("X") == ""
    finally:
        printers.list_printers = old_list
    # the system's way answers, IPP does not: it is taken (and said so)
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    s.listen(5)
    port = s.getsockname()[1]
    try:
        c = printroute.auto("", "CW", "", f"socket://127.0.0.1:{port}")
        assert c.ok and c.uri == f"socket://127.0.0.1:{port}" and len(c.warnings) >= 2
    finally:
        s.close()
    assert not printroute.auto("", "CW").ok


def test_gray_over_lpr_and_9100_is_a_grey_pdf():
    """LPR and port 9100 know no grey mode: the PDF itself goes out grey (Ghostscript, vectors stay). Without
    Ghostscript the job stops – grey never prints in colour (1.21.2, ColorWave over LPR printed in colour)."""
    from pdfdruck import colorconv
    from pdfdruck import platform as pm_platform

    opt = printers.Option(
        "ColorModel", "Farbmodus", "", [printers.Choice("2", "Farbe"), printers.Choice("1", "Graustufen")], "2"
    )

    class Caps(_Caps):
        roles = {"color": "ColorModel"}
        options = {"ColorModel": opt}

    old_gs, old_run = pm_platform.ghostscript, progress.subprocess.run
    calls = []

    def fake_run(cmd, **kw):
        calls.append(cmd)
        with open(cmd[cmd.index("-o") + 1], "wb") as f:
            f.write(b"%PDF-1.7 grey")
        return progress.subprocess.CompletedProcess(cmd, 0, "", "")

    try:
        # with Ghostscript: the grey file is what the device gets
        pm_platform.ghostscript, progress.subprocess.run = (lambda: "gs"), fake_run
        store = {}
        port = _lpd_server(store)
        sess = _Session({"printers": {"CW": {"route": {"uri": f"lpd://127.0.0.1:{port}/lp"}}}})
        with tempfile.TemporaryDirectory() as d:
            printjob.send_prepared(sess, "CW", Caps(), _pdf(os.path.join(d, "p.pdf")), "T", {"ColorModel": "1"}, 1)
        assert store["\x03"][1] == b"%PDF-1.7 grey"
        assert "-sColorConversionStrategy=Gray" in calls[0] and "-sProcessColorModel=DeviceGray" in calls[0]
        # colour stays untouched – no conversion at all
        calls.clear()
        store = {}
        port = _lpd_server(store)
        sess.cfg["printers"]["CW"]["route"]["uri"] = f"lpd://127.0.0.1:{port}/lp"
        with tempfile.TemporaryDirectory() as d:
            path = _pdf(os.path.join(d, "p.pdf"))
            printjob.send_prepared(sess, "CW", Caps(), path, "T", {"ColorModel": "2"}, 1)
            assert store["\x03"][1] == open(path, "rb").read() and not calls
        # without Ghostscript: stop, nothing sent
        pm_platform.ghostscript = lambda: None
        store = {}
        port = _lpd_server(store)
        sess.cfg["printers"]["CW"]["route"]["uri"] = f"lpd://127.0.0.1:{port}/lp"
        with tempfile.TemporaryDirectory() as d:
            try:
                printjob.send_prepared(sess, "CW", Caps(), _pdf(os.path.join(d, "p.pdf")), "T", {"ColorModel": "1"}, 1)
            except RuntimeError as e:
                assert "nicht gesendet" in str(e) or "not sent" in str(e)
            else:
                raise AssertionError("grey without Ghostscript went out")
        assert "\x03" not in store
    finally:
        pm_platform.ghostscript, progress.subprocess.run = old_gs, old_run
    # with a real Ghostscript: no colour left in the page
    if pm_platform.ghostscript():
        import pypdfium2 as pdfium

        with tempfile.TemporaryDirectory() as d:
            src = _pdf(os.path.join(d, "p.pdf"), 100, 100)
            colorconv.to_gray(src, os.path.join(d, "g.pdf"))
            doc = pdfium.PdfDocument(os.path.join(d, "g.pdf"))
            img = doc[0].render(scale=0.5).to_pil().convert("RGB")
            assert all(r == g == b for r, g, b in img.getdata())
            doc.close()


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print("ok", name)
