# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
"""Report a bug – two ways, both only on the user's click:

* anonymously to Hias' receiver (https://issue.passwright.eu/): version, system, the user's description and,
  if wanted, the error logs – cleaned of user/computer names, document paths, e-mail and IP addresses; the user
  sees (and can edit) exactly the text that is sent;
* the GitHub form (.github/ISSUE_TEMPLATE/bug_report.yml) with version and system filled in.

The administrator can switch the anonymous way off (admin configuration "bug_reports").
"""

from __future__ import annotations

import getpass
import hashlib
import json
import os
import platform as _pyplatform
import re
import secrets
import socket
import sys
import time
import urllib.request
from urllib.parse import urlencode

ISSUES_NEW = "https://github.com/groschenheld/passermark/issues/new"
# receiver of the anonymous reports – empty until it is set up (then also settable in the admin configuration)
REPORT_URL = "https://issue.passwright.eu/"
TIMEOUT = 20
MAX_TEXT = 8000  # the user's description
MAX_SEND_LOGS = 60000
POW_BITS = 20  # small proof of work against mass sending: about a second here, costly for thousands
TEMPLATE = "bug_report.yml"
MAX_LOG_CHARS = 20000  # pasted into the form: the newest logs, cut from the front
MAX_JOB_LINES = 20  # last lines of the Windows job log


def install_kind() -> str:
    """How this Passermark was installed – in the words of the form's drop-down."""
    if sys.platform == "win32":
        return "Windows-Setup" if getattr(sys, "frozen", False) else "Aus dem Quellcode / from source"
    if os.environ.get("APPIMAGE"):
        return "Linux AppImage"
    here = os.path.abspath(os.path.dirname(__file__))
    if here.startswith(("/opt/", "/usr/")):
        return "Linux install.sh (Debian/Ubuntu)"
    return "Aus dem Quellcode / from source"


def os_text() -> str:
    """Operating system as one line, e.g. "Windows 11 (10.0.22631)" or "Ubuntu 24.04.1 LTS"."""
    if sys.platform == "win32":
        rel, ver = _pyplatform.release(), _pyplatform.version()
        try:  # Windows 11 still reports release "10": build 22000 and later is 11
            if rel == "10" and int(ver.split(".")[2]) >= 22000:
                rel = "11"
        except (IndexError, ValueError):
            pass
        return f"Windows {rel} ({ver})"
    try:
        with open("/etc/os-release", encoding="utf-8") as f:
            info = dict(line.rstrip("\n").split("=", 1) for line in f if "=" in line)
        name = info.get("PRETTY_NAME", "").strip('"')
        if name:
            return f"{name} ({_pyplatform.machine()})"
    except OSError:
        pass
    return _pyplatform.platform()


def print_path() -> str:
    """How Passermark prints here (no printer names – those stay with the user)."""
    from . import cmyk

    way = "Windows-Treiber (GDI)" if sys.platform == "win32" else "CUPS"
    try:
        gs = "Ghostscript: ja" if cmyk.ghostscript() else "Ghostscript: nein"
    except Exception:  # noqa: BLE001 – only an extra
        gs = ""
    try:  # direct route (IPP/LPR/9100) chosen for how many printers – the kinds only, no names or addresses
        from . import l10n, printroute

        kinds = sorted(
            {
                printroute.Route(str(r.get("uri", ""))).kind
                for r in (l10n.load_settings().get(printroute.USER_KEY) or {}).values()
                if isinstance(r, dict) and r.get("uri")
            }
        )
        direct = ("Direktdruck: " + ", ".join(k.upper() for k in kinds)) if kinds else ""
    except Exception:  # noqa: BLE001 – only an extra
        direct = ""
    return " · ".join(p for p in (way, direct, gs) if p)


def _newest(d: str, n: int) -> list[str]:
    try:
        jobs = ("druck-windows.log", "druck-direkt.log", "druck-vorschau.log")
        files = [os.path.join(d, f) for f in os.listdir(d) if f.endswith(".log") and f not in jobs]
    except OSError:
        return []
    return sorted(files, key=lambda p: os.path.getmtime(p), reverse=True)[:n]


def recent_logs(max_chars: int = MAX_LOG_CHARS) -> str:
    """The newest error logs (and the end of the Windows job log) as text to paste into the form."""
    from . import crashlog

    d = crashlog.log_dir()
    parts = []
    for p in _newest(d, 3):
        try:
            with open(p, encoding="utf-8", errors="replace") as f:
                parts.append(f"===== {os.path.basename(p)} =====\n{f.read().strip()}")
        except OSError:
            pass
    job = os.path.join(d, "druck-windows.log")
    if sys.platform == "win32" and os.path.exists(job):  # the Windows job log; elsewhere only test leftovers
        try:
            with open(job, encoding="utf-8", errors="replace") as f:
                lines = f.read().splitlines()[-MAX_JOB_LINES:]
            parts.append("===== druck-windows.log (Ende) =====\n" + "\n".join(lines))
        except OSError:
            pass
    direct = os.path.join(d, "druck-direkt.log")
    if os.path.exists(direct):  # direct route (IPP/LPR/9100)
        try:
            with open(direct, encoding="utf-8", errors="replace") as f:
                lines = f.read().splitlines()[-MAX_JOB_LINES:]
            parts.append("===== druck-direkt.log (Ende) =====\n" + "\n".join(lines))
        except OSError:
            pass
    pv = os.path.join(d, "druck-vorschau.log")
    if os.path.exists(pv):  # print dialog: where the time went (gui/printdiag.py)
        try:
            with open(pv, encoding="utf-8", errors="replace") as f:
                lines = f.read().splitlines()[-MAX_JOB_LINES:]
            parts.append("===== druck-vorschau.log (Ende) =====\n" + "\n".join(lines))  # last: kept when cut
        except OSError:
            pass
    text = "\n\n".join(parts)
    if len(text) > max_chars:
        text = "… (gekürzt)\n" + text[-max_chars:]
    return text


MAX_URL = 1800  # Windows (ShellExecute) and some browsers fail on longer addresses


def issue_url(logs_copied: bool = False, description: str = "") -> str:
    """Address of the bug form with version, system, print path (and the cleaned description) filled in –
    at most MAX_URL characters: a long description is shortened."""
    from . import __version__

    q = {
        "template": TEMPLATE,
        "version": __version__,
        "os": f"{os_text()} · {install_kind()}",
        "printer": print_path(),
    }
    if logs_copied:
        q["log"] = "(Protokolle sind in der Zwischenablage – hier einfügen / logs are on the clipboard – paste here)"
    desc = anonymize(description.strip())
    while True:
        if desc:
            q["actual"] = desc
        url = ISSUES_NEW + "?" + urlencode(q)
        if len(url) <= MAX_URL or not desc:
            return url
        desc = desc[: max(0, len(desc) - max(20, (len(url) - MAX_URL) // 3))].rstrip() + " …"
        if len(desc) < 25:
            desc = ""
            q.pop("actual", None)


def open_in_browser(url: str) -> bool:
    """Open a web address in the default browser, also from the AppImage (whose library path breaks xdg-open
    and the browser it starts). True if a browser could be started."""
    import subprocess

    try:
        if sys.platform == "win32":
            os.startfile(url)  # noqa: S606 – a fixed https address of GitHub
            return True
        if sys.platform == "darwin":
            subprocess.Popen(["open", url])
            return True
        env = {k: v for k, v in os.environ.items() if not k.startswith(("LD_", "PYTHON", "QT_", "APPIMAGE", "APPDIR"))}
        for orig in ("LD_LIBRARY_PATH_ORIG", "PYTHONPATH_ORIG"):  # set by some AppImage runtimes
            if orig in os.environ and os.environ[orig]:
                env[orig[:-5]] = os.environ[orig]
        subprocess.Popen(["xdg-open", url], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except (OSError, ValueError):
        import webbrowser

        try:
            return bool(webbrowser.open(url))
        except Exception:  # noqa: BLE001 – no browser at all
            return False


# ---- anonymous report ---- #
_KEEP_EXT = (".py", ".pyc", ".pyd", ".dll", ".so", ".exe")  # program files: their paths help, they name no customer
# a path starts with a drive, a network share, ~ or a user/temp folder and may contain blanks; it ends at a quote,
# a line end or – if it has one – right after the first file extension (the rest of the line is checked again)
_PATH = re.compile(
    r"(?:(?<![\w])[A-Za-z]:\\|\\\\[^\s\\]+\\|(?<![\w.:/~])~[\\/]"
    r"|(?<![\w.:/~])/(?:home|Users|tmp|media|mnt|srv|run/user|var/tmp)/)[^\"'<>|*?\r\n]*"
)
_EXT = re.compile(r"\.[A-Za-z0-9]{1,5}(?=[\s,;:)\]]|$)")
_MAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
_IPV4 = re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])")


def _path_repl(m: re.Match) -> str:
    s = m.group(0)
    e = _EXT.search(s)
    path, rest = (s[: e.end()], s[e.end() :]) if e else (s.rstrip(), s[len(s.rstrip()) :])
    rest = _PATH.sub(_path_repl, rest)
    if path.lower().endswith(_KEEP_EXT):
        return path + rest
    ext = e.group(0) if e else ""
    return "<pfad>" + (f"/<datei>{ext}" if ext else "") + rest


def anonymize(text: str) -> str:
    """Remove what points to the user or the customers: home folder, user and computer name, document paths
    (program files stay), e-mail and IPv4 addresses."""
    if not text:
        return ""
    home = os.path.expanduser("~")
    if home and len(home) > 3:
        text = re.sub(re.escape(home), "~", text, flags=re.IGNORECASE)
    text = _PATH.sub(_path_repl, text)
    text = _MAIL.sub("<mail>", text)
    text = _IPV4.sub("<ip>", text)
    for name, repl in ((_user(), "<benutzer>"), (_host(), "<rechner>")):
        if name and len(name) >= 3:
            text = re.sub(r"(?<![\w])" + re.escape(name) + r"(?![\w])", repl, text, flags=re.IGNORECASE)
    return text


def _user() -> str:
    try:
        return getpass.getuser()
    except Exception:  # noqa: BLE001 – no user name, nothing to remove
        return ""


def _host() -> str:
    try:
        return socket.gethostname().split(".")[0]
    except OSError:
        return ""


def settings(cfg: dict) -> dict:
    """The admin block "bug_reports": {"enabled": bool, "url": str} – url empty: REPORT_URL."""
    b = cfg.get("bug_reports") if isinstance(cfg.get("bug_reports"), dict) else {}
    url = str(b.get("url") or REPORT_URL).strip()
    return {"enabled": b.get("enabled", True) is not False, "url": url}


def new_id() -> str:
    """Random number of a report (no link to the computer) – the user can name it on GitHub."""
    return secrets.token_hex(4).upper()


def payload(rid: str, kind: str, description: str, logs: str) -> dict:
    """What goes to the receiver. Logs are expected already cleaned (and seen by the user)."""
    from . import __version__

    return {
        "id": rid,
        "kind": kind if kind in ("manual", "error", "crash") else "manual",
        "version": __version__,
        "os": os_text(),
        "install": install_kind(),
        "print_path": print_path(),
        "description": anonymize(description or "")[:MAX_TEXT],
        "logs": (logs or "")[-MAX_SEND_LOGS:],
    }


def stamp(data: dict, ts: int) -> str:
    """What the proof of work is bound to: the report's content and the time (the receiver computes the same)."""
    parts = [str(data.get(k, "")) for k in ("id", "version", "kind", "description", "logs")] + [str(ts)]
    return hashlib.sha256("\n".join(parts).encode("utf-8")).hexdigest()


def _zero_bits(digest: bytes, bits: int) -> bool:
    full, rest = divmod(bits, 8)
    return digest[:full] == b"\0" * full and (rest == 0 or digest[full] >> (8 - rest) == 0)


def proof(data: dict, bits: int = POW_BITS, now: float | None = None) -> dict:
    """Find a number so that sha256(stamp:number) starts with `bits` zero bits."""
    ts = int(time.time() if now is None else now)
    base = (stamp(data, ts) + ":").encode("ascii")
    n = 0
    while not _zero_bits(hashlib.sha256(base + str(n).encode("ascii")).digest(), bits):
        n += 1
    return {"ts": ts, "nonce": n, "bits": bits}


def send(url: str, data: dict, opener=urllib.request.urlopen) -> str:
    """POST the report as JSON (with proof of work); returns the report number the receiver confirms.
    Raises on any failure."""
    from . import __version__

    if not url.lower().startswith("https://"):
        raise ValueError("Empfänger muss https sein")
    data = dict(data)
    data.setdefault("pow", proof(data))
    body = json.dumps(data, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": f"Passermark/{__version__}"},
    )
    with opener(req, timeout=TIMEOUT) as r:
        answer = json.loads(r.read().decode("utf-8") or "{}")
    if not answer.get("ok"):
        raise ValueError(str(answer.get("error") or "Empfänger hat abgelehnt"))
    return str(answer.get("id") or data["id"])
