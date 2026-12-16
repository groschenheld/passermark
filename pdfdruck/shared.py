# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Shared print folder for Passermark and all add-on programs (Passermark-GUI, Passerlink, PassCount …).

    Linux:   /srv/passermark/{hotfolder,ausgabe,archiv}, only for the programs – not for everybody: group passermark,
             root:passermark 2770 (setgid), ACL + default ACL per program user (works without logging in again);
             services passermark*/passerlink*/passcount* are found and get a systemd drop-in (SupplementaryGroups,
             ReadWritePaths=/srv/passermark, UMask=0007) and a restart. Remote clients go through Passerlink.
    Windows: %ProgramData%\\Passermark\\{hotfolder,ausgabe,archiv,kalibrierung}, users may modify ONLY these subfolders –
             %ProgramData%\\Passermark itself stays read-only for users (admin defaults, profiles, workflows).

Setting up needs root (Linux: root helper passermark-admin shared-folder, via pkexec) or the installer (Windows).
This module only reads (status, paths, warnings) and starts the helper. No Qt.
"""

from __future__ import annotations

import os
import subprocess
import sys

from .platform import IS_WIN

SUBDIRS = ("hotfolder", "ausgabe", "archiv")
# also created by the helper/installer, but not required for "set up" (older setups lack it, calib.py then keeps
# the print conditions per user): kalibrierung = calibration of the print conditions (1.21.5)
EXTRA_SUBDIRS = ("kalibrierung",)
GROUP = "passermark"


def root() -> str:
    """Root of the shared print folder."""
    if IS_WIN:
        return os.path.join(os.environ.get("PROGRAMDATA", r"C:\ProgramData"), "Passermark")
    return "/srv/passermark"


def path(sub: str = "hotfolder") -> str:
    """Path of a subfolder of the shared print folder."""
    return os.path.join(root(), sub)


def hotfolder_dir() -> str:
    """Suggestion for new hot folders/drop folders: in the shared folder, otherwise (not set up yet) the home folder."""
    d = path("hotfolder")
    return d if os.path.isdir(d) else os.path.expanduser("~")


def in_home(p: str) -> bool:
    """Folder inside a home directory – usually blocked for services (users of their own)."""
    if not p:
        return False
    a = os.path.normcase(os.path.abspath(os.path.expanduser(p)))
    if IS_WIN:
        users = os.path.normcase(os.path.join(os.environ.get("SYSTEMDRIVE", "C:") + os.sep, "Users"))
        return a == users or a.startswith(users + os.sep)
    return a == "/home" or a.startswith("/home/") or a == "/root" or a.startswith("/root/")


def home_hint() -> str:
    """Warning text for folders inside a home directory."""
    from .l10n import tr

    return tr(
        "Ordner liegt in einem Home-Verzeichnis – Dienste anderer Benutzer (Watcher, Passerlink …) dürfen dort "
        "meist nicht schreiben. Besser unter {0}."
    ).format(path("hotfolder"))


def status() -> dict:
    """{root, exists, dirs: {name: {exists, writable}}, group (Linux: does the group exist), member (active user in
    the group – None on Windows), member_pending (in /etc/group but not logged in again yet), ok}.
    """
    r = root()
    dirs = {}
    for s in SUBDIRS:
        p = os.path.join(r, s)
        dirs[s] = {"path": p, "exists": os.path.isdir(p), "writable": os.path.isdir(p) and os.access(p, os.W_OK)}
    out = {"root": r, "exists": os.path.isdir(r), "dirs": dirs, "group": None, "member": None, "member_pending": False}
    if not IS_WIN:
        try:
            import grp
            import pwd

            g = grp.getgrnam(GROUP)
            out["group"] = True
            me = pwd.getpwuid(os.getuid()).pw_name
            active = g.gr_gid in os.getgroups() or g.gr_gid == os.getgid()
            listed = me in g.gr_mem or pwd.getpwnam(me).pw_gid == g.gr_gid
            out["member"] = active
            out["member_pending"] = listed and not active
        except (ImportError, KeyError):
            out["group"] = False
            out["member"] = False
    out["ok"] = bool(out["exists"] and all(d["writable"] for d in dirs.values()))
    return out


def status_text(st: dict | None = None) -> str:
    """State of the shared print folder as text for the user."""
    from .l10n import tr

    st = st or status()
    if st["ok"]:
        return tr("Gemeinsamer Druckordner {0}: eingerichtet, beschreibbar.").format(st["root"])
    if not st["exists"] or not all(d["exists"] for d in st["dirs"].values()):
        return tr("Gemeinsamer Druckordner {0}: noch nicht eingerichtet.").format(st["root"])
    if st.get("member_pending"):
        return tr(
            "Gemeinsamer Druckordner {0}: du bist in der Gruppe {1} – neu anmelden, dann ist er beschreibbar."
        ).format(st["root"], GROUP)
    if st.get("member") is False:
        return tr("Gemeinsamer Druckordner {0}: vorhanden, aber du bist nicht in der Gruppe {1}.").format(
            st["root"], GROUP
        )
    return tr("Gemeinsamer Druckordner {0}: vorhanden, aber nicht beschreibbar.").format(st["root"])


def helper_cmd() -> list:
    """Call the root helper: directly as root, otherwise via pkexec. Installed: /usr/libexec/passermark-admin;
    AppImage: the AppImage itself (--admin-helper); from the source folder: admin/passermark-admin.
    """
    from . import config

    appimage = os.environ.get("APPIMAGE")
    if os.path.exists(config.HELPER):
        cmd = [config.HELPER]
    elif appimage:
        cmd = ["env", "APPIMAGE_EXTRACT_AND_RUN=1", appimage, "--admin-helper"]
    else:
        src = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "admin", "passermark-admin"))
        cmd = [sys.executable, "-I", src]
    return cmd if os.geteuid() == 0 else ["pkexec"] + cmd


def setup(users: list | None = None) -> tuple[int, str]:
    """Linux: set up via the root helper (one password). users empty = the calling user.
    -> (return code, output). 126/127 = cancelled or pkexec missing.
    """
    if IS_WIN:
        from .l10n import tr

        return 1, tr("Unter Windows richtet das Setup den Ordner ein (Passermark neu installieren bzw. reparieren).")
    users = list(users or [])
    if not users and os.geteuid() != 0:
        try:
            import pwd

            users = [pwd.getpwuid(os.getuid()).pw_name]
        except (ImportError, KeyError):
            users = []
    try:
        r = subprocess.run(helper_cmd() + ["shared-folder"] + users, capture_output=True, text=True)
    except FileNotFoundError:
        from .l10n import tr

        return 127, tr("pkexec wurde nicht gefunden (Paket polkit).")
    return r.returncode, (r.stdout + ("\n" + r.stderr if r.stderr else "")).strip()
