# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
"""Print route and hooks of the Epson add-on against a fake Epson on localhost: rolls from the device, attributes
exactly as found at the device (no media-size, margins 3 mm, no user paper type), grey fallback, stop on rejected
media, busy retry, held job reported, calibration per material."""

import os
import tempfile

from _stub import Api, FakeEpson, core, load_addon, make_pdf, media_col, run, submodule

addon = load_addon()
route = submodule("route")
device = submodule("device")
ipp = submodule("ippclient")
pwgraster = core("pwgraster")
TMP = tempfile.mkdtemp(prefix="pm-epson-route-")
PDF = os.path.join(TMP, "plan.pdf")
make_pdf(PDF, 841, 300)

route.BUSY_EVERY_S = 0.05
route.WATCH_EVERY_S = 0.05


def _setup(fake, settings=None):
    uri = fake.start()
    api = Api(device_uri=uri, settings=settings)
    addon.register(api)
    device._cache.clear()
    return api


def _job(api, source="roll-1", width=914.0, color="gray", media="Plain Paper", copies=1, kind="plan"):
    roll = api.Roll(width_mm=width, name="Rolle", media=media, origin="ipp", device=source)
    progress = []
    return {
        "pdf_path": PDF,
        "printer": "EPSON SC-T7700DPS Series",
        "roll": roll,
        "pieces": [],
        "copies": copies,
        "color": color,
        "kind": kind,
        "title": "Testplan",
        "material": None,
        "progress": progress.append,
        "cancelled": lambda: False,
    }


def _print_job(fake):
    hits = [(r, d) for op, r, d in fake.requests if op == ipp.OP_PRINT_JOB]
    assert hits, fake.ops()
    return hits[-1]


def test_register_hooks_and_settings():
    """register() announces rolls, defaults, the route and the settings; the route label is translated."""
    api = Api(lang="en")
    addon.register(api)
    assert set(api.hooks) == {"rolls", "plan_defaults"}
    assert api.routes["epson-ipp"]["label"] == "Epson IPP (add-on)"
    assert api.settings_spec["table"]["rows"] == "media"
    assert api.hooks["plan_defaults"]("EPSON SC-T7700DPS Series", "plan") == {"rotate": "short"}
    assert api.hooks["plan_defaults"]("EPSON SC-T7700DPS Series", "poster") is None


def test_rolls_from_device():
    """media-col-ready: rolls with width and paper; the borderless duplicate is dropped; user paper by its name."""
    fake = FakeEpson(
        rolls=[
            media_col("roll-1", 914.0, "stationery"),
            media_col("roll-1", 914.0, "stationery", margin=0),
            media_col("roll-2", 1117.6, "com.epson-usersetting", info="Plotter 80g"),
        ]
    )
    try:
        api = _setup(fake)
        rolls = api.hooks["rolls"]("EPSON SC-T7700DPS Series")
        assert [(r.device, r.width_mm, r.media) for r in rolls] == [
            ("roll-1", 914.0, "Plain Paper"),
            ("roll-2", 1117.6, "Plotter 80g"),
        ]
        assert rolls[0].origin == "ipp" and rolls[1].name == "Rolle 2"
    finally:
        fake.stop()


def test_papers_are_remembered_for_the_settings():
    """Papers read on the rolls become rows of the calibration table (kept after a restart); a row with values
    is never touched, and nothing is saved again when nothing is new."""
    fake = FakeEpson(
        rolls=[media_col("roll-1", 914.0, "stationery"), media_col("roll-2", 914.0, "com.epson-premium-glossy")]
    )
    try:
        api = _setup(fake, settings={"quality": "4", "table": {"Plain Paper": {"brightness": 12}}})
        api.hooks["rolls"]("EPSON SC-T7700DPS Series")
        st = api.settings()
        assert st["quality"] == "4"
        assert st["table"] == {"Plain Paper": {"brightness": 12}, "Premium Glossy": {}}, st
        saves = [m for m, _d in api.logs if m == "papers remembered"]
        api.hooks["rolls"]("EPSON SC-T7700DPS Series")
        assert [m for m, _d in api.logs if m == "papers remembered"] == saves
        assert route.calibration_of(api.settings(), "Premium Glossy")["brightness"] == 0
    finally:
        fake.stop()


def test_second_port_when_631_does_not_answer():
    """Address from the core: ipps on 631 first, then 443 (as the core's own query), then plain ipp on 631; the
    one that answered is tried first next time. A full URI is used as it is."""
    base = ["ipps://10.1.2.3:631/ipp/print", "ipps://10.1.2.3:443/ipp/print", "ipp://10.1.2.3:631/ipp/print"]
    assert device.candidates("socket://10.1.2.3:9100") == base
    assert device.candidates("lpd://10.1.2.3/queue") == base
    assert device.candidates("10.1.2.3") == base
    assert device.candidates("ipps://10.1.2.3:631/ipp/print") == ["ipps://10.1.2.3:631/ipp/print"]
    assert device.candidates("") == []
    asked = []

    def fake_attributes(uri, force=False, timeout=8.0):
        asked.append(uri)
        if ":631/" in uri:
            raise ipp.IppError("ConnectionRefusedError")
        return {"printer-make-and-model": ["EPSON SC-T7700D Series"]}

    real = device.attributes
    device.attributes = fake_attributes
    device._working.clear()
    try:
        uri, attrs = device.reach("10.1.2.3", force=True)
        assert uri == "ipps://10.1.2.3:443/ipp/print" and attrs and len(asked) == 2
        asked.clear()
        assert device.reach("10.1.2.3")[0] == uri and asked == [uri]
        device.attributes = lambda uri, force=False, timeout=8.0: (_ for _ in ()).throw(ipp.IppError("down"))
        try:
            device.reach("10.1.2.3")
            raise AssertionError("no error")
        except ipp.IppError as e:
            assert ":631/" in str(e) and ":443/" in str(e)
    finally:
        device.attributes = real
        device._working.clear()


def test_port_named_in_the_address_comes_first_raw_ports_never():
    """Machine fleet in ports mode: the IPP port in the address (6310 …) is tried first, as plain ipp unless the
    address says ipps. Ports of socket/LPD queues and the raw ports are never asked (IPP there prints as text)."""
    assert device.candidates("10.1.2.3:6310")[0] == "ipp://10.1.2.3:6310/ipp/print"
    assert device.candidates("ipp://10.1.2.3:6311")[0] == "ipp://10.1.2.3:6311/ipp/print"
    assert device.candidates("ipps://10.1.2.3:8443")[0] == "ipps://10.1.2.3:8443/ipp/print"
    assert len(device.candidates("10.1.2.3:631")) == 3  # no double entry
    for raw in ("10.1.2.3:9100", "socket://10.1.2.3:9100", "lpd://10.1.2.3:515/q", "10.1.2.3:515", "socket://h:6310"):
        cands = device.candidates(raw)
        assert len(cands) == 3 and not any(":9100" in c or ":515" in c or ":6310" in c for c in cands), cands


def test_fleet_plain_ipp_behind_a_socket_queue():
    """The queue is set up as socket:// (or LPD), the device speaks only plain ipp (machine fleet): the rolls are
    read over the ipp fallback, the papers are remembered, and the print goes the same way. The log names every
    address tried when nothing answers."""
    fake = FakeEpson(rolls=[media_col("roll-1", 914.0, "com.epson-premium-glossy")])
    old = device.PORT, device.PORT_ALT, device.REACH_TIMEOUT_S
    try:
        port = int(fake.start().split(":")[2].split("/")[0])
        device.PORT, device.PORT_ALT, device.REACH_TIMEOUT_S = port, 9, 2.0  # 9: nothing listens there
        api = Api(device_uri="socket://127.0.0.1:9100")
        addon.register(api)
        device._cache.clear()
        device._working.clear()
        rolls = api.hooks["rolls"]("EPSON SC-T7700DPS Series")
        assert [(r.device, r.media) for r in rolls] == [("roll-1", "Premium Glossy")]
        assert [d["media"] for m, d in api.logs if m == "papers remembered"] == [["Premium Glossy"]]
        res = api.routes["epson-ipp"]["send"](_job(api, media="com.epson-premium-glossy"))
        assert res["ok"], res
        assert [d["uri"] for m, d in api.logs if m == "send"] == [f"ipp://127.0.0.1:{port}/ipp/print"]
        fake.stop()
        device._cache.clear()
        assert api.hooks["rolls"]("EPSON SC-T7700DPS Series") is None
        err = [d["error"] for m, d in api.logs if m == "rolls: device not reachable"][-1]
        assert f"ipps://127.0.0.1:{port}/" in err and ":9/" in err and f"ipp://127.0.0.1:{port}/" in err, err
    finally:
        device.PORT, device.PORT_ALT, device.REACH_TIMEOUT_S = old
        device._working.clear()
        fake.stop()


def test_rolls_unreachable_lets_core_go_on():
    """No device answers -> None (the core's own roll detection takes over)."""
    api = Api(device_uri="ipp://127.0.0.1:9/ipp/print")
    addon.register(api)
    device._cache.clear()
    assert api.hooks["rolls"]("X") is None


def test_grey_plan_attributes_as_at_the_device():
    """Validate-Job then Print-Job; attributes: roll, 4 × 3 mm, media type, monochrome, quality 5, no scaling,
    copies 1, PWG; no media-size anywhere; the data: RaS2, sGray, roll width, MediaPosition 40."""
    fake = FakeEpson()
    try:
        api = _setup(fake)
        res = api.routes["epson-ipp"]["send"](_job(api))
        assert res["ok"], res
        assert res["job_id"] == 42
        assert fake.ops() == [0x000B, 0x0004, 0x0002, 0x0009], fake.ops()  # attributes, validate, print, state
        req, doc = _print_job(fake)
        job = req.group("job")
        col = job["media-col"][0]
        assert col["media-source"] == ["roll-1"] and col["media-type"] == ["stationery"]
        for k in ("media-top-margin", "media-bottom-margin", "media-left-margin", "media-right-margin"):
            assert col[k] == [300], (k, col)
        assert "media-size" not in col and "media-size" not in job
        assert job["print-color-mode"] == ["monochrome"]
        assert job["print-quality"] == [5] and job["print-scaling"] == ["none"] and job["copies"] == [1]
        assert req.first("operation", "document-format") == "image/pwg-raster"
        assert req.first("operation", "job-name") == "Testplan"
        ((hd, img),) = pwgraster.read(doc)
        assert hd["color_space"] == 18 and hd["position"] == 40 and hd["page_pt"][0] == 2590 and hd["dpi"] == 600
    finally:
        fake.stop()


def test_colour_poster_and_copies():
    """Colour: print-color-mode color, sRGB; copies as repeated pages (copies stays 1)."""
    fake = FakeEpson()
    try:
        api = _setup(fake)
        res = api.routes["epson-ipp"]["send"](_job(api, color="color", copies=2, kind="poster"))
        assert res["ok"], res
        req, doc = _print_job(fake)
        assert req.group("job")["print-color-mode"] == ["color"] and req.group("job")["copies"] == [1]
        pages = pwgraster.read(doc)
        assert len(pages) == 2 and all(h["color_space"] == 19 and h["pages"] == 2 for h, _i in pages)
    finally:
        fake.stop()


def test_monochrome_refused_falls_back_to_process_monochrome():
    """Pure black refused (photo paper) -> process-monochrome with a note; never colour."""
    fake = FakeEpson(reject={"monochrome"})
    try:
        api = _setup(fake)
        res = api.routes["epson-ipp"]["send"](_job(api))
        assert res["ok"], res
        req, _doc = _print_job(fake)
        assert req.group("job")["print-color-mode"] == ["process-monochrome"]
        assert "allen Tinten" in res["message"]
    finally:
        fake.stop()


def test_user_paper_sends_no_media_type():
    """com.epson-usersetting is never sent as media-type."""
    fake = FakeEpson(rolls=[media_col("roll-1", 914.0, "com.epson-usersetting")])
    try:
        api = _setup(fake)
        res = api.routes["epson-ipp"]["send"](_job(api, media="User Paper"))
        assert res["ok"], res
        req, doc = _print_job(fake)
        assert "media-type" not in req.group("job")["media-col"][0]
    finally:
        fake.stop()


def test_rejected_media_stops_before_printing():
    """Validate-Job rejects media-col -> clear message, no Print-Job (instead of a job held at the device)."""
    fake = FakeEpson(reject={"media-col"})
    try:
        api = _setup(fake)
        notes = api.routes["epson-ipp"]["check"](_job(api))
        assert notes and notes[0]["level"] == "error" and "media-col" in notes[0]["text"], notes
        res = api.routes["epson-ipp"]["send"](_job(api))
        assert not res["ok"] and ipp.OP_PRINT_JOB not in fake.ops()
    finally:
        fake.stop()


def test_roll_not_loaded_or_changed():
    """The chosen roll is not loaded, or now has another width -> stop with a message."""
    fake = FakeEpson()
    try:
        api = _setup(fake)
        res = api.routes["epson-ipp"]["send"](_job(api, source="roll-2"))
        assert not res["ok"] and "roll-2" in res["message"]
        res = api.routes["epson-ipp"]["send"](_job(api, width=1117.6))
        assert not res["ok"] and "neu lesen" in res["message"]
        assert ipp.OP_PRINT_JOB not in fake.ops()
    finally:
        fake.stop()


def test_wide_top_bottom_margin_warns():
    """Device reports 15 mm top/bottom (menu „Ränder oben/unten“) -> warning, still printed; 3 mm -> no warning."""
    col = media_col("roll-1", 914.0, "stationery")
    col["media-top-margin"] = col["media-bottom-margin"] = 1500
    fake = FakeEpson(rolls=[col])
    try:
        api = _setup(fake)
        notes = api.routes["epson-ipp"]["check"](_job(api))
        warn = [n for n in notes if n["level"] == "warning"]
        assert warn and "15 mm" in warn[0]["text"] and "roll-1" in warn[0]["text"], notes
        res = api.routes["epson-ipp"]["send"](_job(api))
        assert res["ok"] and "15 mm" in res["message"], res
        assert [d["margins_tb_mm"] for m, d in api.logs if m == "send"] == [15.0]
    finally:
        fake.stop()
    fake = FakeEpson()
    try:
        api = _setup(fake)
        notes = api.routes["epson-ipp"]["check"](_job(api))
        assert not [n for n in notes if n["level"] == "warning"], notes
    finally:
        fake.stop()


def test_busy_is_retried():
    """Busy (0x0507) twice -> sent again, then printed."""
    fake = FakeEpson(busy=2)
    try:
        api = _setup(fake)
        res = api.routes["epson-ipp"]["send"](_job(api))
        assert res["ok"], res
        assert fake.ops().count(ipp.OP_PRINT_JOB) == 3
    finally:
        fake.stop()


def test_held_job_is_reported():
    """Job held at the device (paper mismatch) -> not ok, message names the reason."""
    fake = FakeEpson(job_states=[4], held_reason="job-held-for-review")
    try:
        api = _setup(fake)
        res = api.routes["epson-ipp"]["send"](_job(api))
        assert not res["ok"] and "job-held-for-review" in res["message"], res
        assert res["job_id"] == 42
    finally:
        fake.stop()


def test_calibration_per_material_and_quality():
    """The calibration row of the roll's material is applied (colour), quality 4 from the settings."""
    st = {"quality": "4", "table": {"Plain Paper": {"brightness": 40}}}
    fake = FakeEpson()
    try:
        api = _setup(fake, settings=st)
        make_pdf(os.path.join(TMP, "g.pdf"), 841, 300, color=(0.5, 0.5, 0.5))
        job = _job(api, color="color")
        job["pdf_path"] = os.path.join(TMP, "g.pdf")
        res = api.routes["epson-ipp"]["send"](job)
        assert res["ok"], res
        req, doc = _print_job(fake)
        assert req.group("job")["print-quality"] == [4]
        ((_hd, img),) = pwgraster.read(doc)
        y, x = int(25 / 25.4 * 600), int(35 / 25.4 * 600)
        assert img[y, x, 0] > 140, img[y, x]  # 50 % grey lightened
        assert (img[int(250 / 25.4 * 600)] == 255).all()
        logged = [d for m, d in api.logs if m == "send"]
        assert logged and logged[0]["calibration"]["brightness"] == 40
    finally:
        fake.stop()


def test_calibration_key_is_the_device_paper_name():
    """Rolls read by the core itself carry the raw media type ("stationery"): the calibration row "Plain Paper"
    still applies, and the paper is remembered as a row before the print."""
    st = {"table": {"Plain Paper": {"brightness": 40}}}
    fake = FakeEpson(
        rolls=[media_col("roll-1", 914.0, "stationery"), media_col("roll-2", 914.0, "com.epson-premium-glossy")]
    )
    try:
        api = _setup(fake, settings=st)
        res = api.routes["epson-ipp"]["send"](_job(api, color="color", media="stationery"))
        assert res["ok"], res
        logged = [d for m, d in api.logs if m == "send"]
        assert logged[0]["media"] == "Plain Paper" and logged[0]["roll_media"] == "stationery"
        assert logged[0]["calibration"]["brightness"] == 40
        api.routes["epson-ipp"]["check"](_job(api, source="roll-2", media="com.epson-premium-glossy"))
        assert set(api.settings()["table"]) == {"Plain Paper", "Premium Glossy"}
    finally:
        fake.stop()


def test_address_from_core():
    """Device URIs as the core may give them -> ipps on 631."""
    assert device.uri_for("socket://10.1.2.3:9100") == "ipps://10.1.2.3:631/ipp/print"
    assert device.uri_for("IP_10.1.2.3") == "ipps://10.1.2.3:631/ipp/print"
    assert device.uri_for("lpd://drucker.firma.local/queue") == "ipps://drucker.firma.local:631/ipp/print"
    assert device.uri_for("ipps://10.1.2.3:631/ipp/print") == "ipps://10.1.2.3:631/ipp/print"
    assert device.uri_for("") == "" and device.uri_for("WSD-1234") == ""


def test_no_address():
    """No address from the core -> a clear message, nothing sent."""
    api = Api(device_uri="")
    addon.register(api)
    res = api.routes["epson-ipp"]["send"](_job(api))
    assert not res["ok"] and "Druckweg" in res["message"]


if __name__ == "__main__":
    run(dict(globals()))
