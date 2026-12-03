# SPDX-License-Identifier: GPL-3.0-or-later
"""Help → Report a bug: form address with version/system, logs only as text for the clipboard."""

import os
import subprocess
import sys
import tempfile
import time
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pdfdruck import __version__, bugreport, crashlog  # noqa: E402


def test_issue_url():
    u = urlparse(bugreport.issue_url())
    q = parse_qs(u.query)
    assert u.netloc == "github.com" and u.path == "/groschenheld/passermark/issues/new"
    assert q["template"] == ["bug_report.yml"] and q["version"] == [__version__]
    assert q["os"][0] and " · " in q["os"][0] and q["printer"][0]
    assert "log" not in q
    assert "Zwischenablage" in parse_qs(urlparse(bugreport.issue_url(True)).query)["log"][0]
    assert len(bugreport.issue_url(True)) < 2000  # no log text in the address


def test_install_kind():
    old = os.environ.get("APPIMAGE")
    os.environ["APPIMAGE"] = "/tmp/Passermark.AppImage"
    try:
        if sys.platform != "win32":
            assert bugreport.install_kind() == "Linux AppImage"
    finally:
        if old is None:
            os.environ.pop("APPIMAGE")
        else:
            os.environ["APPIMAGE"] = old


def test_recent_logs():
    d = tempfile.mkdtemp()
    old = crashlog.log_dir
    crashlog.log_dir = lambda: d
    try:
        assert bugreport.recent_logs() == ""
        for i in range(5):
            p = os.path.join(d, f"passermark-{i}.log")
            with open(p, "w", encoding="utf-8") as f:
                f.write(f"Protokoll {i}\n")
            t = time.time() - 100 + i
            os.utime(p, (t, t))
        with open(os.path.join(d, "druck-windows.log"), "w", encoding="utf-8") as f:
            f.write("\n".join(f"job {i}" for i in range(50)))
        text = bugreport.recent_logs()
        assert "Protokoll 4" in text and "Protokoll 2" in text and "Protokoll 1" not in text  # the newest three
        if sys.platform == "win32":
            assert "job 49" in text and "job 29" not in text  # the end of the job log
        else:
            assert "job " not in text  # the Windows job log only on Windows
        short = bugreport.recent_logs(max_chars=60)
        assert short.startswith("… (gekürzt)") and len(short) <= 60 + len("… (gekürzt)\n")
    finally:
        crashlog.log_dir = old


def test_anonymize():
    home = os.path.expanduser("~")
    s = (
        'File "/opt/passermark/pdfdruck/layout.py", line 3\n'
        f"open {home}/Kunden/Mustermann GmbH/Rechnung_2026.pdf failed\n"
        "C:\\Users\\x\\Desktop\\Plan Huber.pdf und \\\\server\\share\\a.pdf ok\n"
        "C:\\Program Files\\Passermark\\passermark.exe\n"
        "Ordner /home/someone/Kunden/Huber AG\n"
        "printer 10.30.4.73 mail hias@example.com\n"
        "/tmp/abc/x.png, /usr/lib/python3/x.py"
    )
    a = bugreport.anonymize(s)
    for leak in ("Mustermann", "Rechnung", "Huber", "share", "10.30", "hias@", "abc/x.png", home):
        assert leak not in a, (leak, a)
    for keep in ("/opt/passermark/pdfdruck/layout.py", "passermark.exe", "/usr/lib/python3/x.py", " failed", " ok"):
        assert keep in a, (keep, a)
    assert "<pfad>/<datei>.pdf" in a and "<ip>" in a and "<mail>" in a


def test_settings_and_payload():
    assert bugreport.settings({}) == {"enabled": True, "url": bugreport.REPORT_URL}
    s = bugreport.settings({"bug_reports": {"enabled": False, "url": "https://x.example/report.php"}})
    assert s == {"enabled": False, "url": "https://x.example/report.php"}
    from pdfdruck import cfgvalidate

    for bad in ({"url": "http://x"}, {"enabled": "ja"}, {"x": 1}):
        try:
            cfgvalidate._check_bug_reports({"bug_reports": bad})
        except ValueError:
            continue
        raise AssertionError(bad)
    cfgvalidate._check_bug_reports({"bug_reports": {"enabled": True, "url": "https://x.example/r.php"}})
    rid = bugreport.new_id()
    assert len(rid) == 8 and rid == rid.upper()
    d = bugreport.payload(rid, "crash", "mail an a@b.at", "log")
    assert d["kind"] == "crash" and d["version"] == __version__ and "<mail>" in d["description"]
    assert bugreport.payload(rid, "egal", "", "")["kind"] == "manual"
    try:
        bugreport.send("http://x.example/r.php", d)
    except ValueError:
        pass
    else:
        raise AssertionError("http must be refused")


def test_proof_of_work():
    d = bugreport.payload("ABCD1234", "manual", "x", "y")
    pw = bugreport.proof(d, bits=12, now=1000)
    import hashlib

    h = hashlib.sha256((bugreport.stamp(d, 1000) + ":" + str(pw["nonce"])).encode()).digest()
    assert pw["ts"] == 1000 and bugreport._zero_bits(h, 12)
    assert bugreport.stamp(d, 1000) != bugreport.stamp(dict(d, logs="z"), 1000)  # bound to the content


def test_dialog_builds():
    """The dialog (Qt stub): built for every kind, anonymous button off without receiver."""
    here = os.path.dirname(os.path.abspath(__file__))
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([os.path.join(here, "_qtstub"), os.path.join(here, "..")]))
    code = (
        "from pdfdruck.gui import crashui\n"
        "for k in ('manual', 'error', 'crash'):\n"
        "    d = crashui.ReportDialog(None, k)\n"
        "    assert d.kind == k\n"
        "print('DIALOG-OK')\n"
    )
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env)
    assert "DIALOG-OK" in r.stdout, r.stdout + r.stderr


def test_issue_url_stays_short():
    """A long description (umlauts triple when encoded) is shortened: Windows/browsers fail on long addresses."""
    u = bugreport.issue_url(True, "Plan wird gedreht und abgeschnitten – Größe stimmt nicht. " * 80)
    assert len(u) <= bugreport.MAX_URL
    q = parse_qs(urlparse(u).query)
    assert q["actual"][0].startswith("Plan wird gedreht") and q["actual"][0].endswith("…")
    assert u.isascii()


def test_open_in_browser_appimage_env():
    """Linux/AppImage: xdg-open runs without the AppImage's library and Qt/Python paths."""
    if sys.platform == "win32":
        return
    calls = []

    class P:
        def __init__(self, args, env=None, **k):
            calls.append((args, env))

    old_popen, old_env = subprocess.Popen, dict(os.environ)
    subprocess.Popen = P
    os.environ.update({"LD_LIBRARY_PATH": "/tmp/.mount_x/usr/lib", "QT_PLUGIN_PATH": "/x", "APPIMAGE": "/a.AppImage"})
    try:
        assert bugreport.open_in_browser("https://github.com/x") is True
    finally:
        subprocess.Popen = old_popen
        os.environ.clear()
        os.environ.update(old_env)
    args, env = calls[0]
    assert args[-1] == "https://github.com/x"
    if sys.platform != "darwin":
        assert args[0] == "xdg-open" and not any(k.startswith(("LD_", "QT_", "APPIMAGE")) for k in env)


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print("ok", name)
