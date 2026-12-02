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

from pdfdruck import cfgvalidate, ipp, printers, printjob, printroute  # noqa: E402
from pdfdruck.l10n import tr  # noqa: E402


def _pdf(path, w_mm=914.0, h_mm=1200.0):
    import pikepdf

    pdf = pikepdf.new()
    pdf.add_blank_page(page_size=(w_mm * 72 / 25.4, h_mm * 72 / 25.4))
    pdf.pages[0].Contents = pdf.make_stream(b"0 0 1 rg 20 20 200 200 re f 0 G 2 w 10 10 m 500 500 l S")
    pdf.save(path)
    return path


def _ipp_answer(status: int, attrs: list) -> bytes:
    out = bytes([2, 0]) + status.to_bytes(2, "big") + (1).to_bytes(4, "big") + bytes([1])
    out += printroute._a(ipp.T_CHARSET, "attributes-charset", b"utf-8")
    out += printroute._a(ipp.T_LANG, "attributes-natural-language", b"de")
    if attrs:
        out += bytes([2])
        for tag, name, val in attrs:
            out += printroute._a(tag, name, val)
    return out + bytes([3])


class _Ipp(BaseHTTPRequestHandler):
    log_message = lambda *a: None  # noqa: E731
    answers: list = []
    got: list = []

    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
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
    assert printers.preraster_default({"printers": {"CW": {"preraster": 300}}}, "CW") == 300
    assert printers.preraster_default({"printers": {"CW": {"preraster": 7}}}, "CW") == 0
    printers.set_preraster_user("CW", 0)  # own choice in a print window beats the administration
    assert printers.preraster_default({"printers": {"CW": {"preraster": 300}}}, "CW") == 0
    printers.set_preraster_user("CW", None)
    assert printers.preraster_default({"printers": {"CW": {"preraster": 300}}}, "CW") == 300


def test_rip_warning():
    assert printroute.looks_like_rip("Fiery imagePRESS Server") and printroute.looks_like_rip("PRISMAsync")
    assert not printroute.looks_like_rip("Canon ColorWave 3600")


def test_ipp_print_job_with_retry():
    srv = _server()
    try:
        uri = f"ipp://127.0.0.1:{srv.server_port}/ipp/print"
        # 1st answer: attributes not supported -> once more without print-scaling/media-col
        _Ipp.answers[:] = [
            _ipp_answer(0x040B, []),
            _ipp_answer(0x0001, [(ipp.T_INTEGER, "job-id", (42).to_bytes(4, "big"))]),
        ]
        _Ipp.got[:] = []
        with tempfile.TemporaryDirectory() as d:
            path = _pdf(os.path.join(d, "plan.pdf"))
            media = printroute.page_mm(path)
            assert media == (914.0, 1200.0), media
            res = printroute.send(printroute.Route(uri), path, "Plan UG2", 2, media, "main-roll")
            data = open(path, "rb").read()
        assert res["id"] == 42 and res["extras"] is False and len(_Ipp.got) == 2
        first, second = _Ipp.got
        assert first.endswith(data) and second.endswith(data)
        assert b"print-scaling" in first and b"media-col" in first and b"main-roll" in first
        assert (91400).to_bytes(4, "big") in first and (120000).to_bytes(4, "big") in first
        assert b"print-scaling" not in second and b"media-col" not in second
        assert b"application/pdf" in second and b"copies" in second
        # refused for good: clear error, no fallback
        _Ipp.answers[:] = [_ipp_answer(0x040A, [])]
        with tempfile.TemporaryDirectory() as d:
            try:
                printroute.send(printroute.Route(uri), _pdf(os.path.join(d, "p.pdf")), "x")
            except printroute.RouteError as e:
                assert "PDF" in str(e)
            else:
                raise AssertionError("no error")
    finally:
        srv.shutdown()


def test_ipp_check():
    srv = _server()
    try:
        uri = f"ipp://127.0.0.1:{srv.server_port}/ipp/print"
        _Ipp.answers[:] = [
            _ipp_answer(
                0,
                [
                    (ipp.T_TEXT, "printer-make-and-model", b"Canon ColorWave 3600"),
                    (ipp.T_MIME, "document-format-supported", b"application/pdf"),
                    (ipp.T_BOOLEAN, "printer-is-accepting-jobs", b"\x01"),
                ],
            )
        ]
        c = printroute.check(uri, "Fiery Plotter", "EFI Fiery PS")
        assert c.ok and c.pdf is True and c.model == "Canon ColorWave 3600" and not c.rip
        assert any("RIP" in w for w in c.warnings)  # Windows printer belongs to a RIP, the engine answered
        assert "ColorWave" in c.text()
    finally:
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


def test_send_prepared_takes_the_direct_route_and_prerasters():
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
                vals = {printers.PRERASTER_KEY: "150", printers.MEDIA_SOURCE_KEY: "roll-1"}
                jid = printjob.send_prepared(sess, "CW", _Caps(), path, "T", vals, 1, True, sent)
        finally:
            printers.submit = old
        assert jid == 7 and not submitted and sent["__route__"] == uri and sent[printers.PRERASTER_KEY] == "150"
        body = _Ipp.got[0]
        assert b"/Subtype /Image" in body or b"/Subtype/Image" in body  # the pre-rastered picture PDF
        assert b"roll-1" in body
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


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print("ok", name)
