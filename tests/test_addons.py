# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
"""Add-ons (pdfdruck/addons.py): description, install from folder/ZIP/GitHub, loading, hooks, routes, updates."""

import hashlib
import json
import os
import sys
import tempfile
import types
import zipfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ["XDG_CONFIG_HOME"] = tempfile.mkdtemp(prefix="pm-addons-cfg-")
os.environ["XDG_STATE_HOME"] = tempfile.mkdtemp(prefix="pm-addons-state-")
os.environ["PDFDRUCK_CONFIG_DIR"] = tempfile.mkdtemp(prefix="pm-addons-admin-")
os.environ.setdefault("PASSERMARK_LANG", "de")

from pdfdruck import addons, rolls  # noqa: E402
from pdfdruck import __version__ as VERSION  # noqa: E402

GOOD_CODE = """
from . import helper

def register(api):
    api.on_rolls(lambda printer: [api.Roll(width_mm=914.0, name="Rolle 1", media="Plain", origin="ipp", device="roll-1")])
    api.on_plan_defaults(lambda printer, kind: {"rotate": "short", "nonsense": 1} if kind == "plan" else None)
    api.add_route("direct", api.tr("Testweg"), lambda job: helper.send(api, job), lambda job: helper.check(api, job))
    api.add_settings({"title": "T", "fields": [{"key": "q", "label": "Q", "type": "int", "default": 0}]})
"""
HELPER = """
SENT = []

def check(api, job):
    if getattr(job, "title", "") == "bad":
        return [api.Notice("error", "Rolle passt nicht")]
    return [{"level": "info", "text": "ok"}]

def send(api, job):
    SENT.append(job)
    api.log("send", title=job.title)
    if job.title == "fail":
        return {"ok": False, "message": "abgelehnt"}
    return api.RouteResult(True, "gedruckt", 42)
"""


def manifest(mid="test-dev", version="0.1.0", requires="1.0.0", **kw):
    d = {
        "format": "passermark-addon",
        "api": 1,
        "id": mid,
        "name": "Test Gerät",
        "version": version,
        "requires": requires,
        "kind": "device",
        "description": "nur ein Test",
        "match": {"printer": ["TEST PLOTTER*"], "ipp_model": ["*T9*"]},
        "entry": "addon.py",
    }
    d.update(kw)
    return d


def make_addon(base, mid="test-dev", version="0.1.0", code=GOOD_CODE, extra=None, **kw):
    folder = os.path.join(base, mid)
    os.makedirs(os.path.join(folder, "lang"), exist_ok=True)
    os.makedirs(os.path.join(folder, "tests"), exist_ok=True)
    with open(os.path.join(folder, "addon.json"), "w", encoding="utf-8") as f:
        json.dump(manifest(mid, version, **kw), f)
    with open(os.path.join(folder, "addon.py"), "w", encoding="utf-8") as f:
        f.write(code)
    with open(os.path.join(folder, "helper.py"), "w", encoding="utf-8") as f:
        f.write(HELPER)
    with open(os.path.join(folder, "lang", "en.json"), "w", encoding="utf-8") as f:
        json.dump({"Testweg": "Test route"}, f)
    with open(os.path.join(folder, "tests", "test_x.py"), "w", encoding="utf-8") as f:
        f.write("# not installed\n")
    for rel, text in (extra or {}).items():
        with open(os.path.join(folder, rel), "w", encoding="utf-8") as f:
            f.write(text)
    return folder


def clean():
    import shutil

    from pdfdruck import l10n

    shutil.rmtree(addons.user_dir(), ignore_errors=True)
    shutil.rmtree(addons.admin_dir(), ignore_errors=True)
    st = l10n.load_settings()
    st.pop(addons.USER_KEY, None)
    l10n.save_settings(st)
    addons.reset()


def test_manifest():
    m = addons.Manifest.from_dict(manifest())
    assert m.id == "test-dev" and m.fits() and m.entry == "addon.py"
    assert m.matches("TEST PLOTTER 44") and m.matches("x", "Maker T9000") and not m.matches("Canon C3822i")
    for bad in (
        manifest(mid="Bad_ID"),
        manifest(api=2),
        manifest(version="neu"),
        manifest(entry="../x.py"),
        manifest(match={"printer": "nicht als Liste"}),
        dict(manifest(), format="other"),
    ):
        try:
            addons.Manifest.from_dict(bad)
        except addons.AddonError:
            continue
        raise AssertionError(f"accepted: {bad}")
    assert not addons.Manifest.from_dict(manifest(requires="99.0.0")).fits()
    assert addons.newer("0.1.1", "0.1.0") and not addons.newer("0.1.0", "0.1.0")


def test_install_folder_and_precedence():
    clean()
    with tempfile.TemporaryDirectory() as d:
        inst = addons.install_folder(make_addon(d))
        assert inst.where == "user" and os.path.isfile(os.path.join(inst.path, "helper.py"))
        assert not os.path.exists(os.path.join(inst.path, "tests")), "tests/ is not installed"
        assert addons.installed()["test-dev"].manifest.version == "0.1.0"
        # the administration has a newer one: it wins; the user's newer one wins over it
        addons.install_folder(make_addon(os.path.join(d, "a"), version="0.2.0"), where="all")
        assert addons.installed()["test-dev"].where == "all"
        addons.install_folder(make_addon(os.path.join(d, "b"), version="0.3.0"))
        got = addons.installed()["test-dev"]
        assert got.where == "user" and got.manifest.version == "0.3.0"
    clean()


def _zip(path, files: dict):
    with zipfile.ZipFile(path, "w") as zf:
        for name, data in files.items():
            zf.writestr(name, data)


def test_install_zip_safety():
    clean()
    with tempfile.TemporaryDirectory() as d:
        good = os.path.join(d, "good.zip")
        _zip(
            good,
            {
                "test-dev/addon.json": json.dumps(manifest()),
                "test-dev/addon.py": GOOD_CODE,
                "test-dev/helper.py": HELPER,
            },
        )
        sha = hashlib.sha256(open(good, "rb").read()).hexdigest()
        try:
            addons.install_zip(good, expected_sha256="0" * 64)
            raise AssertionError("wrong checksum accepted")
        except addons.AddonError:
            pass
        assert [i.manifest.id for i in addons.install_zip(good, expected_sha256=sha)] == ["test-dev"]
        for name, files in (
            ("evil.zip", {"addon.json": json.dumps(manifest()), "addon.py": GOOD_CODE, "../../x.py": "x"}),
            ("abs.zip", {"addon.json": json.dumps(manifest()), "addon.py": GOOD_CODE, "/etc/x": "x"}),
            ("nojson.zip", {"addon.py": GOOD_CODE}),
            ("noentry.zip", {"addon.json": json.dumps(manifest())}),
        ):
            p = os.path.join(d, name)
            _zip(p, files)
            try:
                addons.install_zip(p)
            except addons.AddonError:
                continue
            raise AssertionError(f"{name} accepted")
        with open(good + ".sha256", "w") as f:
            f.write(f"{sha}  good.zip\n")
        assert addons.sidecar_sha256(good) == sha and addons.sidecar_sha256(os.path.join(d, "x.zip")) is None
    clean()


def test_loading_hooks_and_routes():
    clean()
    with tempfile.TemporaryDirectory() as d:
        addons.install_folder(make_addon(d))
    man = addons.manager()
    man.load()
    lo = man.loaded["test-dev"]
    assert lo.active and set(lo.hooks) == {"rolls", "plan_defaults"} and "direct" in lo.routes and lo.settings_spec
    assert man.for_printer("Canon C3822i") == [] and man.for_printer("TEST PLOTTER 44") == [lo]
    found, by = man.rolls("TEST PLOTTER 44")
    assert by is lo and found[0].device == "roll-1" and lo.media == ["Plain"]
    assert man.plan_defaults("TEST PLOTTER 44", "plan") == {"rotate": "short"}  # unknown keys dropped
    assert man.plan_defaults("TEST PLOTTER 44", "poster") == {}
    # route: default = the add-on's; "" = driver; explicit choice
    assert man.chosen_route("TEST PLOTTER 44") == (lo, "direct")
    addons.set_route("TEST PLOTTER 44", "")
    assert man.chosen_route("TEST PLOTTER 44") is None
    addons.set_route("TEST PLOTTER 44", "test-dev:direct")
    assert man.chosen_route("TEST PLOTTER 44") == (lo, "direct")
    job = types.SimpleNamespace(title="Plan A", pdf_path="x.pdf", copies=1, color="gray", kind="plan", roll=None)
    res = man.run_route(lo, "direct", job)
    assert res.ok and res.job_id == 42 and res.message == "gedruckt"
    for title, text in (("bad", "Rolle passt nicht"), ("fail", "abgelehnt")):
        try:
            man.run_route(lo, "direct", types.SimpleNamespace(**dict(vars(job), title=title)))
            raise AssertionError("no error")
        except addons.AddonError as e:
            assert text in str(e)
    # roll detection of the core asks the add-on first – when printing and in the interface (one way: rolls.live)
    st = rolls.for_printer(None, "TEST PLOTTER 44", live=True)
    assert st.origin == "addon" and st.rolls[0].width_mm == 914.0
    lo.media = []
    st = rolls.live("TEST PLOTTER 44", "192.0.2.1")
    assert st.origin == "addon" and st.host == "192.0.2.1" and lo.media == ["Plain"]
    # "Rollen neu lesen" (plan window) and "Abfragen" (Rollen …) use that way, not rolls.query directly
    here = os.path.join(os.path.dirname(__file__), "..", "pdfdruck", "gui")
    for name in ("plandialog.py", "plansetup.py"):
        with open(os.path.join(here, name), encoding="utf-8") as f:
            src = f.read()
        assert "rl.live(printer, h)" in src and "rl.query_roland if" not in src, name
    clean()


def test_broken_addon_is_switched_off():
    clean()
    with tempfile.TemporaryDirectory() as d:
        addons.install_folder(make_addon(d, "broken", code="def register(api):\n    raise RuntimeError('kaputt')\n"))
        bad_hook = (
            "def register(api):\n    api.on_rolls(lambda p: 1 / 0)\n    api.add_route('x', 'X', lambda job: None)\n"
        )
        addons.install_folder(make_addon(d, "badhook", code=bad_hook, match={"printer": ["TEST*"]}))
        addons.install_folder(make_addon(d, "toonew", requires="99.0.0"))
    man = addons.manager()
    man.load()
    assert "kaputt" in man.loaded["broken"].error and not man.loaded["broken"].active
    assert man.loaded["toonew"].error and man.loaded["toonew"].module is None
    lo = man.loaded["badhook"]
    assert lo.active
    found, _by = man.rolls("TEST PLOTTER")
    assert found is None and not lo.active and "division" in lo.error  # hook error: off for the session
    assert man.routes("TEST PLOTTER") == []
    # switched off by the user: not loaded at all
    addons.set_enabled("badhook", False)
    addons.manager().load()
    assert "badhook" not in addons.manager().loaded
    clean()


def _fake_github(files: dict, commit="c" * 40, repos: dict | None = None):
    """files: {repo path: bytes} of Passermark's repository; repos: {"owner/name": files} more repositories
    -> fetch(url, accept) like GitHub."""
    repos = dict(repos or {})
    repos.setdefault(addons.OFFICIAL_REPO, files)
    calls = []

    def fetch(url, accept="*/*"):
        from urllib.parse import unquote

        calls.append(url)
        for repo, fs in repos.items():
            api = f"{addons.API_ROOT}/{repo}"
            if url.startswith(api + "/commits/"):
                assert accept == "application/vnd.github.sha"
                return commit.encode()
            if url.startswith(api + "/git/trees/" + commit):
                tree = [{"path": p, "type": "blob", "sha": addons.blob_sha(b), "size": len(b)} for p, b in fs.items()]
                return json.dumps({"tree": tree + [{"path": "addons", "type": "tree", "sha": "x"}]}).encode()
            prefix = f"{addons.RAW_ROOT}/{repo}/{commit}/"
            if url.startswith(prefix):
                return fs[unquote(url[len(prefix) :])]
        raise OSError(f"404 {url}")

    return fetch, calls


def _repo_files(version="0.1.0", code=GOOD_CODE):
    base = "addons/geraete/test-dev/"
    return {
        base + "addon.json": json.dumps(manifest(version=version)).encode(),
        base + "addon.py": code.encode(),
        base + "helper.py": HELPER.encode(),
        base + "tests/test_x.py": b"# not fetched\n",
        "addons/geraete/kein-zusatz/README.md": b"no addon.json",
        "pdfdruck/core.py": b"not an add-on",
    }


def test_remote_list_install_update():
    clean()
    fetch, calls = _fake_github(_repo_files())
    rem = addons.remote_list("main", fetch=fetch)
    assert [r.manifest.id for r in rem] == ["test-dev"]
    assert sorted(f[0] for f in rem[0].files) == ["addon.json", "addon.py", "helper.py"]
    assert sum(1 for c in calls if c.startswith(addons.API_BASE)) == 2  # two API calls, no token
    inst = addons.install_remote(rem[0], fetch=fetch)
    assert inst.manifest.version == "0.1.0" and os.path.isfile(os.path.join(inst.path, "helper.py"))
    # tampered file: blob checksum differs -> nothing installed
    files = _repo_files("0.2.0")
    fetch2, _c = _fake_github(files)
    rem2 = addons.remote_list(fetch=fetch2)
    bad = dict(files)
    bad["addons/geraete/test-dev/helper.py"] = b"import os  # changed"

    def evil(url, accept="*/*"):
        if "helper.py" in url and url.startswith(addons.RAW_BASE):
            return bad["addons/geraete/test-dev/helper.py"]
        return fetch2(url, accept)

    try:
        addons.install_remote(rem2[0], fetch=evil)
        raise AssertionError("tampered file installed")
    except addons.AddonError:
        pass
    assert addons.installed()["test-dev"].manifest.version == "0.1.0"
    # update found; automatic update installs it
    ups = addons.updates_for(rem2)
    assert len(ups) == 1 and ups[0][1].manifest.version == "0.2.0"
    res = addons.check_updates(fetch=fetch2)
    assert res["available"] and not res["installed"]
    addons.set_auto_update("test-dev", True)
    res = addons.check_updates(fetch=fetch2)
    assert [m.version for m in res["installed"]] == ["0.2.0"] and not res["available"]
    assert addons.installed()["test-dev"].manifest.version == "0.2.0"
    # an update that needs a newer Passermark is not offered
    files3 = _repo_files("0.3.0")
    files3["addons/geraete/test-dev/addon.json"] = json.dumps(manifest(version="0.3.0", requires="99.0.0")).encode()
    fetch3, _c = _fake_github(files3)
    assert addons.updates_for(addons.remote_list(fetch=fetch3)) == []
    clean()


def test_settings_state_and_source():
    clean()
    addons.save_settings_of("test-dev", {"q": 3, "table": {"Plain": {"brightness": 5}}})
    assert addons.settings_of("test-dev")["table"]["Plain"]["brightness"] == 5
    assert addons.source_ref() == "main"
    addons.set_source_ref("geraet/epson-t7700")
    assert addons.source_ref() == "geraet/epson-t7700"
    for bad in ("../x", "a b", "x" * 200):
        try:
            addons.set_source_ref(bad)
            raise AssertionError(bad)
        except addons.AddonError:
            pass
    addons.set_source_ref("")
    assert addons.source_ref() == "main"
    assert addons.admin_settings({}) == {"enabled": True, "online": True, "user_sources": True, "sources": []}
    assert addons.admin_settings({"addons": {"online": False}})["online"] is False
    clean()


def test_api_texts_and_log():
    clean()
    from pdfdruck import crashlog, l10n

    with tempfile.TemporaryDirectory() as d:
        addons.install_folder(make_addon(d))
    lo = addons.manager().for_printer("TEST PLOTTER")[0]
    api = addons.Api(lo)
    old = l10n.current
    l10n.current = lambda: "en"
    try:
        assert api.tr("Testweg") == "Test route" and api.tr("unbekannt") == "unbekannt"
    finally:
        l10n.current = old
    if crashlog.enabled():
        api.log("hallo", n=1)
        with open(addons.log_path("test-dev"), encoding="utf-8") as f:
            assert '"n": 1' in f.read()
    assert api.version == VERSION and api.Roll is rolls.Roll
    head = api.pwg.header(100, 50, 300, True, (24, 12), 1, 40, 5, "")
    assert len(head) == 1796
    clean()


def test_plan_route_handoff():
    """planprint hands the print page to the add-on route with the roll, copies, colour and kind."""
    from pdfdruck import planprint as pp

    clean()
    with tempfile.TemporaryDirectory() as d:
        addons.install_folder(make_addon(d))
    via = pp.addon_route("TEST PLOTTER 44")
    assert via is not None and pp.addon_route("folder:Versa") is None and pp.addon_route("Canon") is None
    assert not pp.addon_sets(via)
    roll = rolls.Roll(914.0, device="roll-2")
    piece = types.SimpleNamespace(across=900.0, along=1200.0, rotated=False)
    run = types.SimpleNamespace(pieces=[(piece, 0, 0)], copies=3)
    s = pp.PlanSettings(color="gray", kind="plan")
    jid = pp._send_addon(via, [pp._part("/tmp/x.pdf", run, roll, "Plan B", {})], "TEST PLOTTER 44", 3, "Plan B", s)
    assert jid == 42
    helper = sys.modules["passermark_addons.test-dev.helper"]
    job = helper.SENT[-1]
    assert job.roll.device == "roll-2" and job.copies == 3 and job.color == "gray" and job.kind == "plan"
    assert job.pieces == [(900.0, 1200.0, False)] and job.cancelled() is False
    # a route without gray_pdf: grey stays the add-on's business, the PDF is untouched, no parts
    assert job.gray_pdf is False and job.pdf_path == "/tmp/x.pdf" and job.parts is None
    try:
        pp._send_addon(via, [pp._part("/tmp/x.pdf", run, roll, "fail", {})], "TEST PLOTTER 44", 1, "fail", s)
        raise AssertionError("no error")
    except RuntimeError as e:
        assert "abgelehnt" in str(e)
    clean()


SETS_CODE = """
from . import helper

def register(api):
    api.add_route("sets", "Sätze", lambda job: helper.send(api, job), sets=True, gray_pdf=True, from_the_future=1)
"""


def test_plan_route_sets_and_grey_pdf():
    """1.21.3: a route with sets=True gets one set in ONE call (job.parts, copies/collate for the device);
    gray_pdf=True gets PDFs already made grey (job.gray_pdf). Unknown options of newer cores are ignored."""
    from pdfdruck import colorconv, printlog
    from pdfdruck import planprint as pp

    clean()
    with tempfile.TemporaryDirectory() as d:
        addons.install_folder(make_addon(d, code=SETS_CODE))
    via = pp.addon_route("TEST PLOTTER 44")
    assert via is not None and via[1] == "sets" and pp.addon_sets(via)
    helper = sys.modules["passermark_addons.test-dev.helper"]
    helper.SENT.clear()

    roll = rolls.Roll(914.0, device="roll-1")
    seen = {}

    def mk_run(label, copies):
        item = types.SimpleNamespace(label=label, page=0, source="")
        piece = types.SimpleNamespace(across=594.0, along=841.0, rotated=False, label=label, item=item)
        return pp.Run(0, 914.0, 594.0, 841.0, [(piece, 0.0, 0.0)], copies)

    def fake_build(items, rl, st, copies=None):
        seen["copies"] = copies
        return [mk_run("Plan 1", 1), mk_run("Plan 2", 2)]

    def fake_write(run, st, path, copies=1):
        with open(path, "wb") as f:
            f.write(b"%PDF " + run.pieces[0][0].label.encode() + b" x%d" % copies)

    converted = []

    def fake_gray(src, dst):
        converted.append(src)
        with open(src, "rb") as a, open(dst, "wb") as b:
            b.write(a.read() + b" grey")

    names = ("build_runs", "write_run", "run_values", "summary", "_job_info", "values_for")
    saved = {n: getattr(pp, n) for n in names}
    saved_gray, saved_enabled = colorconv.to_gray, printlog.enabled
    try:
        pp.build_runs, pp.write_run = fake_build, fake_write
        pp.run_values = lambda *a, **k: ({}, {})
        pp.summary = lambda *a, **k: {}
        pp._job_info = lambda run, rl, st: {"plan": run.label}
        colorconv.to_gray = fake_gray
        printlog.enabled = lambda cfg=None: False
        sess = types.SimpleNamespace(caps_for=lambda p: None, cfg={}, values_for=lambda p: {})
        pp.values_for = lambda *a, **k: {}
        st = pp.PlanSettings(color="gray", copies=3, collate=True)
        bodies = []
        helper.send = lambda api, job: (
            helper.SENT.append(job),
            bodies.extend(open(p.pdf_path, "rb").read() for p in job.parts),
            {"ok": True, "message": "", "job_id": 7},
        )[-1]
        info = pp._print_items(sess, "TEST PLOTTER 44", [], [roll], st)
    finally:
        for n, f in saved.items():
            setattr(pp, n, f)
        colorconv.to_gray, printlog.enabled = saved_gray, saved_enabled
    assert seen["copies"] == 1  # one set – the device makes the copies
    assert len(helper.SENT) == 1  # ONE call for the whole set
    job = helper.SENT[0]
    assert job.copies == 3 and job.collate is True and job.gray_pdf is True and job.color == "gray"
    assert [p.title for p in job.parts] == ["Plan 1", "Plan 2"] and [p.copies for p in job.parts] == [1, 2]
    assert job.parts[0].roll.device == "roll-1" and job.pdf_path == job.parts[0].pdf_path
    assert bodies == [b"%PDF Plan 1 x1 grey", b"%PDF Plan 2 x2 grey"] and len(converted) == 2
    assert [r["job_id"] for r in info["jobs"]] == [7, 7] and info["set"]["copies"] == 3
    clean()


def test_config_check():
    from pdfdruck import cfgvalidate

    base = {"version": 1}
    for ok in (
        {},
        {"addons": {"enabled": False}},
        {"addons": {"online": True, "enabled": True}},
        {"addons": {"user_sources": False, "sources": [{"repo": "firma/addons", "ref": "stable", "path": "addons"}]}},
    ):
        cfgvalidate.validate(dict(base, **ok), tempfile.gettempdir(), windows=False)
    for bad in (
        {"addons": {"enabled": "ja"}},
        {"addons": {"url": "x"}},
        {"addons": []},
        {"addons": {"sources": "firma/addons"}},
        {"addons": {"sources": [{"repo": "a/b", "token": "x"}]}},
    ):
        try:
            cfgvalidate.validate(dict(base, **bad), tempfile.gettempdir(), windows=False)
            raise AssertionError(bad)
        except ValueError:
            pass


def test_build_tool():
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
    import build_addon

    clean()
    with tempfile.TemporaryDirectory() as d:
        path = build_addon.build(make_addon(os.path.join(d, "src")), os.path.join(d, "out"))
        assert os.path.basename(path) == "passermark-addon-test-dev-0.1.0.zip"
        names = zipfile.ZipFile(path).namelist()
        assert "addon.json" in names and not any(n.startswith("tests/") for n in names)
        sha = addons.sidecar_sha256(path)
        assert addons.install_zip(path, expected_sha256=sha)[0].manifest.id == "test-dev"
        # same content -> same ZIP
        path2 = build_addon.build(make_addon(os.path.join(d, "src")), os.path.join(d, "out2"))
        with open(path, "rb") as a, open(path2, "rb") as b:
            assert a.read() == b.read()
    clean()


def test_delivery_zip_and_complete_removal():
    """A delivery ZIP (addons/<kind>/<id>/ next to MD5SUMS and notes, several add-ons) installs; removal leaves
    nothing behind."""
    clean()
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "lieferung.zip")
        _zip(
            p,
            {
                "MD5SUMS": "x",
                "SCHNIPSEL-1.md": "notes",
                "addons/geraete/test-dev/addon.json": json.dumps(manifest()),
                "addons/geraete/test-dev/addon.py": GOOD_CODE,
                "addons/geraete/test-dev/helper.py": HELPER,
                "addons/geraete/test-dev/tests/test_x.py": "x",
                "addons/geraete/second/addon.json": json.dumps(manifest("second", entry="")),
            },
        )
        got = addons.install_zip(p)
        assert sorted(i.manifest.id for i in got) == ["second", "test-dev"]
        inst = addons.installed()["test-dev"]
        assert inst.source is None and not os.path.exists(os.path.join(inst.path, "tests"))
        assert not os.path.exists(os.path.join(addons.user_dir(), "MD5SUMS"))
        none = os.path.join(d, "kein.zip")
        _zip(none, {"README.md": "x", "MD5SUMS": "y"})
        try:
            addons.install_zip(none)
            raise AssertionError("ZIP without addon.json accepted")
        except addons.AddonError as e:
            assert "addon.json" in str(e)
    man = addons.manager()
    man.load()
    assert man.chosen_route("TEST PLOTTER") is not None
    addons.set_route("TEST PLOTTER", "test-dev:direct")
    addons.save_settings_of("test-dev", {"q": 1})
    addons.set_auto_update("test-dev", True)
    addons.write_log("test-dev", "x")
    assert "passermark_addons.test-dev" in sys.modules
    assert addons.remove("test-dev")
    st = addons._state()
    assert "test-dev" not in addons.installed() and "test-dev" not in (st.get("data") or {})
    assert "test-dev" not in (st.get("auto") or {}) and "TEST PLOTTER" not in (st.get("routes") or {})
    assert not os.path.exists(addons.log_path("test-dev"))
    assert not any(k.startswith("passermark_addons.test-dev") for k in sys.modules)
    # keep the settings if asked
    addons.save_settings_of("second", {"k": 1})
    addons.remove("second", keep_settings=True)
    assert addons.settings_of("second") == {"k": 1} and "second" not in addons.installed()
    clean()


def test_sources():
    clean()
    p = addons.parse_source
    assert p("groschenheld/passermark").official and p("https://github.com/groschenheld/passermark").official
    s = p("https://github.com/acme/plotter-addons/tree/dev/extra")
    assert (s.repo, s.ref, s.path, s.official) == ("acme/plotter-addons", "dev", "extra", False)
    assert p("acme/x.git", "", "").path == "" and p("github.com/acme/x").ref == "main"
    for bad in ("acme", "https://gitlab.com/a/b", "a/b/c", "../x/y"):
        try:
            p(bad)
            raise AssertionError(bad)
        except addons.AddonError:
            pass
    addons.add_source(p("acme/plotter-addons"))
    addons.add_source(p("acme/plotter-addons"))  # twice = once
    keys = [x.key for x in addons.sources()]
    assert keys == ["groschenheld/passermark@main:addons", "acme/plotter-addons@main:addons"]
    try:
        addons.add_source(p("groschenheld/passermark"))
        raise AssertionError("official added twice")
    except addons.AddonError:
        pass
    addons.set_source_ref("geraet/epson-t7700")
    assert addons.sources()[0].ref == "geraet/epson-t7700" and addons.sources()[0].official
    # administration: own sources for everyone, user sources off
    cfg = {"addons": {"user_sources": False, "sources": [{"repo": "firma/addons", "ref": "stable"}]}}
    got = addons.sources(cfg)
    assert [x.repo for x in got] == ["groschenheld/passermark", "firma/addons"] and got[1].by == "admin"
    addons.remove_source(p("acme/plotter-addons"))
    assert [x.repo for x in addons.sources()] == ["groschenheld/passermark"]
    clean()


def test_other_source_list_install_update():
    """A repository of someone else: add-on folders one level below "addons", updates only from there."""
    clean()
    other = {
        "addons/acme-cutter/addon.json": json.dumps(manifest("acme-cutter", author="ACME", license="MIT")).encode(),
        "addons/acme-cutter/addon.py": GOOD_CODE.encode(),
        "addons/acme-cutter/helper.py": HELPER.encode(),
        "addons/deep/a/b/addon.json": json.dumps(manifest("b")).encode(),  # too deep: ignored
        "README.md": b"x",
    }
    fetch, _c = _fake_github(_repo_files(), repos={"acme/plotter-addons": other})
    addons.add_source(addons.parse_source("acme/plotter-addons"))
    found, errors = addons.remote_all(fetch=fetch)
    assert errors == {}
    ids = sorted((r.manifest.id, r.source.repo) for r in found)
    assert ids == [("acme-cutter", "acme/plotter-addons"), ("test-dev", "groschenheld/passermark")]
    rem = next(r for r in found if r.manifest.id == "acme-cutter")
    assert rem.manifest.author == "ACME" and rem.manifest.license == "MIT"
    inst = addons.install_remote(rem, fetch=fetch)
    assert inst.source.repo == "acme/plotter-addons"
    got = addons.installed()["acme-cutter"]
    assert got.source.repo == "acme/plotter-addons" and got.commit == "c" * 40
    assert not os.path.exists(os.path.join(got.path, "README.md"))
    # newer version in the other source -> update; the same id in Passermark's repository is no update for it
    other2 = dict(other)
    other2["addons/acme-cutter/addon.json"] = json.dumps(manifest("acme-cutter", version="0.2.0")).encode()
    files = _repo_files()
    files["addons/geraete/acme-cutter/addon.json"] = json.dumps(manifest("acme-cutter", version="9.0.0")).encode()
    files["addons/geraete/acme-cutter/addon.py"] = GOOD_CODE.encode()
    fetch2, calls = _fake_github(files, repos={"acme/plotter-addons": other2})
    res = addons.check_updates(fetch=fetch2)
    assert [(i.manifest.id, r.manifest.version, r.source.repo) for i, r in res["available"]] == [
        ("acme-cutter", "0.2.0", "acme/plotter-addons")
    ]
    # a source that cannot be reached is reported, the others still listed
    addons.add_source(addons.parse_source("gone/away"))
    found, errors = addons.remote_all(fetch=fetch2)
    assert "gone/away" in errors and any(r.manifest.id == "acme-cutter" for r in found)
    clean()


CAL_CODE = """
from . import helper

def register(api):
    def send(job):
        band = next(api.raster.render_bands(job.pdf_path, 0, 36, False, True, 8))
        helper.SENT.append((job, int(band[0, 0, 0])))
        return api.RouteResult(True, "ok", 1)
    api.add_route("cal", "Kalibriert", send, calibrate=True)
"""


def test_plan_route_calibrate():
    """1.21.5: a route with calibrate=True gets the core's calibration on every strip of api.raster.render_bands
    (fine correction of the print condition + quick adjustment); the add-on's old table is taken over once."""
    import io

    from reportlab.pdfgen import canvas

    from pdfdruck import calib
    from pdfdruck import planprint as pp

    clean()
    with tempfile.TemporaryDirectory() as d:
        addons.install_folder(make_addon(d, code=CAL_CODE))
    via = pp.addon_route("TEST PLOTTER 44")
    assert via is not None and addons.manager().route_option(via[0], via[1], "calibrate")
    helper = sys.modules["passermark_addons.test-dev.helper"]
    helper.SENT.clear()
    addons.save_settings_of(
        "test-dev",
        {"table": {"Plain": {"brightness": 0, "contrast": 0, "temperature": 0}, "Photo": {"brightness": 30}}},
    )
    with tempfile.TemporaryDirectory() as tmp:
        pdf = os.path.join(tmp, "p.pdf")
        buf = io.BytesIO()
        c = canvas.Canvas(buf, pagesize=(72, 72))
        c.setFillColorRGB(0.5, 0.5, 0.5)
        c.rect(0, 0, 72, 72, fill=1, stroke=0)
        c.showPage()
        c.save()
        open(pdf, "wb").write(buf.getvalue())
        sess = types.SimpleNamespace(cfg={"calibration_dir": tmp})
        piece = types.SimpleNamespace(across=10.0, along=10.0, rotated=False)
        run = types.SimpleNamespace(pieces=[(piece, 0, 0)], copies=1)
        plain = rolls.Roll(914.0, media="Plain")
        st = pp.PlanSettings(color="color")
        pp._send_addon(via, [pp._part(pdf, run, plain, "t", {})], "TEST PLOTTER 44", 1, "t", st, None, False, sess)
        job, v0 = helper.SENT[-1]
        assert job.calibrated is False and 120 <= v0 <= 136  # nothing set: untouched
        st = pp.PlanSettings(color="color", adj_brightness=25)
        pp._send_addon(via, [pp._part(pdf, run, plain, "t", {})], "TEST PLOTTER 44", 1, "t", st, None, False, sess)
        job, v1 = helper.SENT[-1]
        assert job.calibrated is True and v1 > v0 + 10  # quick adjustment: lighter
        assert calib.current() is None  # only within the job
        photo = rolls.Roll(914.0, media="Photo")
        st = pp.PlanSettings(color="color")
        pp._send_addon(via, [pp._part(pdf, run, photo, "t", {})], "TEST PLOTTER 44", 1, "t", st, None, False, sess)
        _job, v2 = helper.SENT[-1]
        assert v2 > v0 + 10  # the add-on's table for "Photo" became the fine correction
        cond = pp.print_condition("TEST PLOTTER 44", photo, st)
        assert calib.load(cond, sess.cfg)["fine"]["brightness"] == 30
        assert pp.adjust_possible(sess, "TEST PLOTTER 44", None) == (True, "")
        from pdfdruck import crashlog

        if crashlog.enabled():  # the add-on's log says what the core's calibration did (1.21.6)
            with open(addons.log_path(via[0].manifest.id), encoding="utf-8") as f:
                lines = [ln for ln in f.read().splitlines() if " core-calibration " in ln]
            assert len(lines) >= 3 and '"applied": true' in lines[-1] and '"fine": true' in lines[-1]
            first = lines[-3]  # nothing set: route takes it, nothing applied
            assert '"applied": false' in first and '"route_takes_it": true' in first
    clean()


TESTS = [
    test_manifest,
    test_install_folder_and_precedence,
    test_install_zip_safety,
    test_loading_hooks_and_routes,
    test_broken_addon_is_switched_off,
    test_remote_list_install_update,
    test_settings_state_and_source,
    test_api_texts_and_log,
    test_plan_route_handoff,
    test_plan_route_sets_and_grey_pdf,
    test_plan_route_calibrate,
    test_config_check,
    test_build_tool,
    test_delivery_zip_and_complete_removal,
    test_sources,
    test_other_source_list_install_update,
]

if __name__ == "__main__":
    for t in TESTS:
        t()
        print("ok", t.__name__)
