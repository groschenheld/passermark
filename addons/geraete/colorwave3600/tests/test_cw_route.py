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


def _api(port: int, uri: str = "127.0.0.1", form: str = "") -> Api:
    load_addon()
    submodule("ojt").PORT = port
    api = Api(device_uri=uri, settings={"ticket_form": form} if form else {})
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


def test_ticket_driver_form():
    """As Océ's PS drivers (PPD *JCLBegin/*JCLToPSInterpreter of the VarioPrint 2090): token "%!*Oce" + tabs,
    CR LF, BeginTicket 2.1, data as block 1, MediaSource and Copies in the output block."""
    ojt = submodule("ojt")
    t = ojt.ticket(2, 3, 'Plan "EG"', "hias")
    assert t == (
        b"%!*Oce\tBeginTicket 2.1\r\n"
        b'%!*Oce\t\tJobName "Plan \\"EG\\""\r\n'
        b'%!*Oce\t\tUserName "hias"\r\n'
        b"%!*Oce\t\tBeginBlock 1\r\n"
        b"%!*Oce\t\t\tsegment 1\r\n"
        b"%!*Oce\t\tEndBlock\r\n"
        b"%!*Oce\t\tBeginOutput\r\n"
        b"%!*Oce\t\t\tincludeblock 1\r\n"
        b"%!*Oce\t\t\tMediaSource roll 2\r\n"
        b"%!*Oce\t\t\tCopies 3\r\n"
        b"%!*Oce\t\tEndOutput\r\n"
        b"%!*Oce\tEndTicket\r\n"
    )
    assert ojt.ticket(2, 3, 'Plan "EG"', "hias", "driver") == t
    assert all(len(x) <= 255 for x in ojt.ticket(1, 1, "x" * 1000, "y" * 1000).split(b"\r\n"))
    try:
        ojt.ticket(1, form="pjl")
    except ValueError:
        pass
    else:
        raise AssertionError("unknown form")


def test_ticket_format():
    """Manual form (OJT 2.0): job-level name and user, MediaSource and Copies in the output block, LF."""
    ojt = submodule("ojt")
    t = ojt.ticket(2, 3, 'Plan "EG" Süd\\Nord', "hias", "manual")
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
    assert all(len(x) <= 255 for x in ojt.ticket(1, 1, "x" * 1000, "y" * 1000, "manual").split(b"\n"))
    assert ojt.quoted("a\nb€") == '"a b?"'
    for bad in (0, 100, -1):
        try:
            ojt.ticket(bad)
        except ValueError:
            continue
        raise AssertionError(bad)


def test_stream_separators():
    """Driver form: %!*OceJobBegin%!, ticket, %!*OceJobData%!, the PDF unchanged, nothing after it (as the drivers).
    Manual form: *OceJobBegin, ticket, *OceJobData, the PDF unchanged, *OceJobEnd on its own line."""
    ojt = submodule("ojt")
    path = _pdf()
    try:
        t = ojt.ticket(4)
        assert ojt.stream(path, t) == b"%!*OceJobBegin%!\r\n" + t + b"%!*OceJobData%!\r\n" + PDF
    finally:
        os.remove(path)
    t = ojt.ticket(4, form="manual")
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


def test_ticket_set():
    """Several plans in one job: a block per data segment with its roll, the output takes all blocks as sets."""
    ojt = submodule("ojt")
    t = ojt.ticket_set([2, 2, 4], 2, True, "Satz")
    assert t == (
        b"%!*Oce\tBeginTicket 2.1\r\n"
        b'%!*Oce\t\tJobName "Satz"\r\n'
        b"%!*Oce\t\tBeginBlock 1\r\n%!*Oce\t\t\tsegment 1\r\n%!*Oce\t\t\tMediaSource roll 2\r\n%!*Oce\t\tEndBlock\r\n"
        b"%!*Oce\t\tBeginBlock 2\r\n%!*Oce\t\t\tsegment 2\r\n%!*Oce\t\t\tMediaSource roll 2\r\n%!*Oce\t\tEndBlock\r\n"
        b"%!*Oce\t\tBeginBlock 3\r\n%!*Oce\t\t\tsegment 3\r\n%!*Oce\t\t\tMediaSource roll 4\r\n%!*Oce\t\tEndBlock\r\n"
        b"%!*Oce\t\tBeginOutput\r\n"
        b"%!*Oce\t\t\tincludeblock 1 2 3\r\n"
        b"%!*Oce\t\t\tCopies 2\r\n"
        b"%!*Oce\t\t\tCollate on\r\n"
        b"%!*Oce\t\tEndOutput\r\n"
        b"%!*Oce\tEndTicket\r\n"
    )
    m = ojt.ticket_set([1, 3], 1, False, form="manual")
    assert b"\nInputSegment 2\nMediaSource roll 3\n" in m and b"\nIncludeBlock 1 2\nCopies 1\nCollate off\n" in m
    for bad in ([], [0], [1, 100]):
        try:
            ojt.ticket_set(bad)
        except ValueError:
            continue
        raise AssertionError(bad)


def test_stream_with_several_pdfs():
    """One data segment per PDF; a separator after a PDF without line end starts on a new line."""
    ojt = submodule("ojt")
    a, b = _pdf(), _pdf(PDF.rstrip(b"\n"))
    try:
        t = ojt.ticket_set([2, 4])
        assert ojt.stream([b, a], t) == (
            b"%!*OceJobBegin%!\r\n" + t + b"%!*OceJobData%!\r\n" + PDF.rstrip(b"\n") + b"\r\n%!*OceJobData%!\r\n" + PDF
        )
        m = ojt.ticket_set([2, 4], form="manual")
        assert ojt.stream([a, b], m) == (
            b"*OceJobBegin\n" + m + b"*OceJobData\n" + PDF + b"*OceJobData\n" + PDF.rstrip(b"\n") + b"\n*OceJobEnd\n"
        )
    finally:
        os.remove(a)
        os.remove(b)


def test_route_on_unless_switched_off():
    """The route is there unless the setting is switched off (then the core prints as without the add-on)."""
    for st, on in (({}, True), ({"ticket_route": True}, True), ({"ticket_route": False}, False)):
        api = Api(settings=st)
        load_addon().register(api)
        assert (list(api.routes) == ["lpr-ticket"]) is on, st
        assert api.entry("registered")["ticket_route"] is on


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
        assert data.startswith(b"%!*OceJobBegin%!\r\n%!*Oce\tBeginTicket 2.1\r\n")
        assert b"\tMediaSource roll 2\r\n%!*Oce\t\t\tCopies 2\r\n" in data
        assert data.endswith(b"%!*Oce\tEndTicket\r\n%!*OceJobData%!\r\n" + PDF)
        assert job.seen and job.seen[-1] <= 1.0
        sent = api.entry("route: send")
        assert sent["form"] == "driver"
        assert (
            sent["roll"] == 2
            and sent["roll_device"] == ["Roll 2"]
            and "%!*Oce\t\t\tMediaSource roll 2" in sent["ticket"]
        )
    finally:
        lpd.stop()
        os.remove(path)


def test_manual_form_from_the_settings():
    """Setting "Form des Job-Tickets" = manual: the 0.2.0 stream; an unknown value falls back to the driver form."""
    lpd = FakeLpd()
    path = _pdf()
    try:
        api = _api(lpd.start(), form="manual")
        assert api.routes["lpr-ticket"]["send"](_job(path, _roll("Roll 3")))["ok"]
        data = lpd.wait()[0]["data"]
        assert data.startswith(b"*OceJobBegin\nBeginTicket 2.0\n") and b"\nMediaSource roll 3\n" in data
        assert data.endswith(b"EndTicket\n*OceJobData\n" + PDF + b"*OceJobEnd\n")
        api = _api(lpd.port, form="pjl")
        assert api.routes["lpr-ticket"]["send"](_job(path, _roll("Roll 3")))["ok"]
        assert lpd.wait(2)[1]["data"].startswith(b"%!*OceJobBegin%!\r\n")
    finally:
        lpd.stop()
        os.remove(path)


def test_parts_go_as_one_job_with_sets():
    """job.parts (proposal for the core: several plans as one job): one LPR job, one segment per plan, each on its
    roll, copies as sets. A part without a roll number stops the print."""
    lpd = FakeLpd()
    api = _api(lpd.start())
    a, b = _pdf(), _pdf(b"%PDF-1.7\n%zwei\n%%EOF\n")
    try:
        job = _job(a, _roll("Roll 2"), copies=2)
        job.parts = [
            types.SimpleNamespace(pdf_path=a, roll=_roll("Roll 2")),
            types.SimpleNamespace(pdf_path=b, roll=_roll("Roll 4", 594)),
        ]
        assert api.routes["lpr-ticket"]["check"](job) == []
        res = api.routes["lpr-ticket"]["send"](job)
        assert res["ok"] and res["message"] == "An Rolle 2, 4 gesendet.", res
        (got,) = lpd.wait()
        data = got["data"]
        assert [x[0] for x in got["control"].decode().splitlines()] == ["H", "P", "J", "N", "l", "U"]
        assert data.count(b"%!*OceJobData%!\r\n") == 2 and data.endswith(b"%zwei\n%%EOF\n")
        assert b"\tincludeblock 1 2\r\n%!*Oce\t\t\tCopies 2\r\n%!*Oce\t\t\tCollate on\r\n" in data
        assert api.entry("route: send")["roll"] == [2, 4]
        job.parts[1].roll = _roll("")
        notes = api.routes["lpr-ticket"]["check"](job)
        assert [n["level"] for n in notes] == ["error"]
    finally:
        lpd.stop()
        os.remove(a)
        os.remove(b)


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


def test_gray_passes_when_the_core_made_the_pdf_grey():
    """job.gray_pdf True (proposal: the core converts as for LPR since 1.21.2): greyscale passes and is sent."""
    lpd = FakeLpd()
    api = _api(lpd.start())
    path = _pdf()
    try:
        job = _job(path, _roll("Roll 2"), color="gray")
        job.gray_pdf = True
        assert api.routes["lpr-ticket"]["check"](job) == []
        assert api.routes["lpr-ticket"]["send"](job)["ok"]
        assert lpd.wait()[0]["data"].endswith(PDF)
        assert api.entry("route: send")["gray_pdf"] is True
        job.gray_pdf = "ja"
        assert [n["level"] for n in api.routes["lpr-ticket"]["check"](job)] == ["error"]
    finally:
        lpd.stop()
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
