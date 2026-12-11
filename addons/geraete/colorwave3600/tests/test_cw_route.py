# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
"""The print route "LPR mit Rollenwahl (Job-Ticket)": ticket format after the Océ Job Ticket Interface V2.0,
the stream an LPD receives, and the checks before printing (greyscale, address, roll number)."""

import os
import tempfile
import types

from _stub import Api, FakeLpd, load_addon, run, submodule

PDF = b"%PDF-1.7\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n"


def _pdf(data: bytes = PDF) -> str:
    fd, path = tempfile.mkstemp(suffix=".pdf")
    with os.fdopen(fd, "wb") as f:
        f.write(data)
    return path


def _roll(device: str, width: float = 914.0, weight: int = 80):
    return Api().Roll(width_mm=width, name="Rolle", weight=weight, device=device, origin="snmp")


def _job(path: str, roll, color: str = "color", copies: int = 1, title: str = "Plan EG"):
    seen = []
    return types.SimpleNamespace(
        pdf_path=path,
        printer="Colorwave 3600-PS",
        roll=roll,
        pieces=[],
        copies=copies,
        color=color,
        kind="plan",
        title=title,
        material=None,
        progress=seen.append,
        cancelled=lambda: False,
        seen=seen,
    )


def _api(port: int, uri: str = "127.0.0.1") -> Api:
    load_addon()
    submodule("ojt").PORT = port
    api = Api(device_uri=uri)
    load_addon().register(api)
    return api


def test_roll_number():
    """The number at the device from the source name the add-on read ("Roll 4" on the 3600, "roll-4" fallback)."""
    ojt = submodule("ojt")
    for dev, n in (("Roll 1", 1), ("Roll 4", 4), ("roll-2", 2), ("ROLLE 3", 3), (" roll_12 ", 12)):
        assert ojt.roll_number(_roll(dev)) == n, dev
    for dev in ("", "Tray 1", "4", "Roll", "Roll 0", "Roll 4a", "manual"):
        assert ojt.roll_number(_roll(dev)) == 0, dev
    assert ojt.roll_number(None) == 0


def test_ticket_format():
    """OJT 2.0: job-level name and user, MediaSource and Copies in the output block, one setting per line."""
    ojt = submodule("ojt")
    t = ojt.ticket(2, 3, 'Plan "EG" Süd\\Nord', "hias")
    assert t == (
        b"BeginTicket 2.0\n"
        b'JobName "Plan \\"EG\\" S\\374d\\\\Nord"\n'
        b'UserName "hias"\n'
        b"BeginOutput\n"
        b"MediaSource roll 2\n"
        b"Copies 3\n"
        b"EndOutput\n"
        b"EndTicket\n"
    )
    assert all(len(x) <= 255 for x in ojt.ticket(1, 1, "x" * 1000, "y" * 1000).split(b"\n"))
    assert ojt.quoted("a\nb€") == '"a b?"'
    for bad in (0, 100, -1):
        try:
            ojt.ticket(bad)
        except ValueError:
            continue
        raise AssertionError(bad)


def test_stream_separators():
    """*OceJobBegin, ticket, *OceJobData, the PDF unchanged, *OceJobEnd on its own line."""
    ojt = submodule("ojt")
    t = ojt.ticket(4)
    path = _pdf()
    try:
        s = ojt.stream(path, t)
        assert s == b"*OceJobBegin\n" + t + b"*OceJobData\n" + PDF + b"*OceJobEnd\n"
    finally:
        os.remove(path)
    path = _pdf(PDF.rstrip(b"\n"))
    try:  # no line end after %%EOF: one is added so *OceJobEnd starts a line
        assert ojt.stream(path, t).endswith(b"%%EOF\n*OceJobEnd\n")
    finally:
        os.remove(path)


def test_route_registered():
    """The add-on offers one route with send and check."""
    api = _api(1)
    assert list(api.routes) == ["lpr-ticket"]
    r = api.routes["lpr-ticket"]
    assert r["label"] == "LPR mit Rollenwahl (Job-Ticket)" and callable(r["send"]) and callable(r["check"])


def test_send_puts_the_ticket_before_the_pdf():
    """LPD receives one job: one print line in the control file, the data = ticket stream with the chosen roll."""
    lpd = FakeLpd()
    api = _api(lpd.start(), "lpd://127.0.0.1/plotter")
    path = _pdf()
    try:
        job = _job(path, _roll("Roll 2"), copies=2)
        assert api.routes["lpr-ticket"]["check"](job) == []
        res = api.routes["lpr-ticket"]["send"](job)
        assert res["ok"], res
        assert res["message"] == "An Rolle 2 gesendet." and res["job_id"]
        (got,) = lpd.wait()
        assert got["queue"] == "plotter"
        ctl = got["control"].decode().splitlines()
        assert [x[0] for x in ctl] == ["H", "P", "J", "N", "l", "U"]  # copies only in the ticket
        assert "JPlan EG" in ctl
        data = got["data"]
        assert data.startswith(b"*OceJobBegin\nBeginTicket 2.0\n")
        assert b"\nMediaSource roll 2\nCopies 2\n" in data
        assert data.endswith(b"EndTicket\n*OceJobData\n" + PDF + b"*OceJobEnd\n")
        assert job.seen and job.seen[-1] <= 1.0
        sent = api.entry("route: send")
        assert sent["roll"] == 2 and sent["roll_device"] == "Roll 2" and "MediaSource roll 2" in sent["ticket"]
    finally:
        lpd.stop()
        os.remove(path)


def test_default_queue():
    """Address without a queue (host only, as the core usually finds it): queue "lp"."""
    lpd = FakeLpd()
    api = _api(lpd.start(), "127.0.0.1")
    path = _pdf()
    try:
        assert api.routes["lpr-ticket"]["send"](_job(path, _roll("Roll 4")))["ok"]
        assert lpd.wait()[0]["queue"] == "lp"
    finally:
        lpd.stop()
        os.remove(path)


def test_gray_is_refused():
    """Greyscale stops the print: the ticket knows no colour mode and the device would print in colour."""
    api = _api(1)
    path = _pdf()
    try:
        notes = api.routes["lpr-ticket"]["check"](_job(path, _roll("Roll 2"), color="gray"))
        assert [n["level"] for n in notes] == ["error"]
        assert "Graustufen" in notes[0]["text"]
    finally:
        os.remove(path)


def test_unknown_roll_or_address_is_refused():
    """No roll number (roll not read from the device) or no address: error, nothing is sent."""
    api = _api(1)
    path = _pdf()
    try:
        notes = api.routes["lpr-ticket"]["check"](_job(path, _roll("")))
        assert [n["level"] for n in notes] == ["error"] and "Rolle am Gerät unbekannt" in notes[0]["text"]
        notes = api.routes["lpr-ticket"]["check"](_job(path, None))
        assert [n["level"] for n in notes] == ["error"]
        api2 = _api(1, "")
        notes = api2.routes["lpr-ticket"]["check"](_job(path, _roll("Roll 1")))
        assert [n["level"] for n in notes] == ["error"] and "Geräteadresse" in notes[0]["text"]
    finally:
        os.remove(path)


def test_failures_are_answers_not_exceptions():
    """Refused queue, closed port, cancel: send answers ok=False with a message (an exception would switch the
    add-on off)."""
    lpd = FakeLpd(refuse=True)
    api = _api(lpd.start())
    path = _pdf()
    try:
        res = api.routes["lpr-ticket"]["send"](_job(path, _roll("Roll 2")))
        assert not res["ok"] and "nicht angenommen" in res["message"] and "refused" in res["message"]
        lpd.stop()
        res = api.routes["lpr-ticket"]["send"](_job(path, _roll("Roll 2")))
        assert not res["ok"] and res["message"]
        lpd2 = FakeLpd()
        api2 = _api(lpd2.start())
        job = _job(path, _roll("Roll 2"))
        job.cancelled = lambda: True
        res = api2.routes["lpr-ticket"]["send"](job)
        assert res == {"ok": False, "message": "Abgebrochen."}
        lpd2.stop()
    finally:
        os.remove(path)


if __name__ == "__main__":
    run(dict(globals()))
