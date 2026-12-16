# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Add-ons ("Addons" in the interface): device solutions that are installed only where they are needed – API 1.

An add-on is a folder ``addons/<kind>/<id>/`` in the repository with ``addon.json`` and, if it has code, an entry
module with ``register(api)``. It is never part of the setup or the AppImage. Passermark lists the add-ons of its
sources – the Passermark repository (branch ``main``, another branch for tests) and GitHub repositories of others
that the user or the administration added – with one GitHub API call for the commit and one for the file tree per
source (no token), installs one on request by fetching its files one by one and checking each against the git blob
checksum of the tree, and updates it from the same source when ``version`` in its ``addon.json`` goes up.
"Install from file" takes a ZIP (``tools/build_addon.py`` or any ZIP with addon.json in it) for computers without
internet. "Remove" leaves nothing behind (folder, settings, route choices, log).

Installed add-ons live in ``<settings folder>/addons/<id>/`` (per user) or ``<admin folder>/addons/<id>/`` (for
everyone, put there by the administration). An add-on is loaded the first time it is needed; every error while
loading it or in one of its hooks switches it off for the session – Passermark carries on without it.

Hooks (all optional): rolls of a printer, defaults for the plan/poster window, own print routes for plan/poster
(with a check before sending), a settings description. Description: docs/addons.md. No Qt in this module.
"""

from __future__ import annotations

import fnmatch
import hashlib
import importlib
import importlib.machinery
import importlib.util
import json
import os
import re
import shutil
import sys
import tempfile
import threading
import time
import types
import urllib.parse
import urllib.request
import zipfile
from dataclasses import dataclass, field
from typing import NamedTuple

from . import __version__
from .l10n import tr

FORMAT = "passermark-addon"
API_VERSION = 1
OFFICIAL_REPO = "groschenheld/passermark"
REPO = OFFICIAL_REPO
API_ROOT = "https://api.github.com/repos"
RAW_ROOT = "https://raw.githubusercontent.com"
API_BASE = f"{API_ROOT}/{OFFICIAL_REPO}"
RAW_BASE = f"{RAW_ROOT}/{OFFICIAL_REPO}"
DEFAULT_REF = "main"
DEFAULT_PATH = "addons"
ROOT = "addons/"  # folder of the add-ons in the official repository
USER_KEY = "addons"  # user settings: {"enabled", "auto", "data", "routes", "ref", "sources", "asked"}
SOURCE_FILE = ".source.json"  # in an installed add-on: where it came from (for updates)
REPO_RX = re.compile(r"^[A-Za-z0-9_.-]{1,100}/[A-Za-z0-9_.-]{1,100}$")
PKG = "passermark_addons"  # add-ons are imported as passermark_addons.<id>
ID_RX = re.compile(r"^[a-z0-9][a-z0-9-]{0,47}$")
REF_RX = re.compile(r"^[A-Za-z0-9._/-]{1,100}$")
FILE_RX = re.compile(r"^[A-Za-z0-9._-]+(/[A-Za-z0-9._-]+){0,5}$")
SKIP_PARTS = {"tests", "__pycache__"}  # not installed
MAX_FILES = 300
MAX_BYTES = 30 * 1024 * 1024
TIMEOUT = 15.0
LOG_LINES = 500


class AddonError(Exception):
    """An add-on cannot be read, installed or used – the text is meant for the user."""


class RouteResult(NamedTuple):
    """Answer of an add-on print route: printed or not, message for the user, job number at the device."""

    ok: bool
    message: str = ""
    job_id: object = None


class Notice(NamedTuple):
    """A note of an add-on's check before printing: level info | warning | error (error stops the print)."""

    level: str
    text: str


# --------------------------------------------------------------------------- #
# description (addon.json)
# --------------------------------------------------------------------------- #
@dataclass
class Manifest:
    """The checked content of addon.json."""

    id: str
    name: str
    version: str
    requires: str = "0"
    kind: str = "device"
    description: str = ""
    match: dict = field(default_factory=dict)
    entry: str = ""
    api: int = API_VERSION
    author: str = ""
    homepage: str = ""
    license: str = ""

    @classmethod
    def from_dict(cls, d) -> Manifest:
        """Check and convert; raises AddonError with a readable reason."""
        from . import updates

        if not isinstance(d, dict) or d.get("format") != FORMAT:
            raise AddonError(tr("addon.json ist keine Passermark-Addon-Beschreibung."))
        mid = str(d.get("id", ""))
        if not ID_RX.match(mid):
            raise AddonError(tr("Ungültige Kennung im Addon: {0}").format(mid or "–"))
        if d.get("api") != API_VERSION:
            raise AddonError(tr("Addon {0} braucht eine andere Schnittstelle (API {1}).").format(mid, d.get("api")))
        version = str(d.get("version", ""))
        if updates.parse_version(version) is None:
            raise AddonError(tr("Addon {0}: Version „{1}“ ist ungültig.").format(mid, version))
        requires = str(d.get("requires", "0") or "0")
        entry = str(d.get("entry", "") or "")
        if entry and (not entry.endswith(".py") or not FILE_RX.match(entry) or "/" in entry):
            raise AddonError(tr("Addon {0}: Einstieg „{1}“ ist ungültig.").format(mid, entry))
        match = d.get("match") or {}
        if not isinstance(match, dict) or any(
            k not in ("printer", "ipp_model") or not isinstance(v, list) or not all(isinstance(x, str) for x in v)
            for k, v in match.items()
        ):
            raise AddonError(tr("Addon {0}: „match“ ist ungültig.").format(mid))
        homepage = str(d.get("homepage", "") or "")[:200]
        if homepage and not homepage.startswith("https://"):
            homepage = ""
        return cls(
            mid,
            str(d.get("name", "") or mid)[:120],
            version,
            requires,
            str(d.get("kind", "device") or "device")[:40],
            str(d.get("description", "") or "")[:500],
            {k: [str(x)[:120] for x in v][:20] for k, v in match.items()},
            entry,
            API_VERSION,
            str(d.get("author", "") or "")[:120],
            homepage,
            str(d.get("license", "") or "")[:60],
        )

    def fits(self) -> bool:
        """Does this Passermark meet ``requires``?"""
        from . import updates

        return not updates.is_newer(self.requires, __version__)

    def matches(self, printer: str, model: str = "") -> bool:
        """Is the add-on meant for this printer (name or model, wildcards, case ignored)?"""
        name, model = (printer or "").casefold(), (model or "").casefold()
        for pat in self.match.get("printer", []):
            if name and fnmatch.fnmatchcase(name, pat.casefold()):
                return True
        for pat in self.match.get("ipp_model", []):
            if (model and fnmatch.fnmatchcase(model, pat.casefold())) or (
                name and fnmatch.fnmatchcase(name, pat.casefold())
            ):
                return True
        return False


def newer(a: str, b: str) -> bool:
    """Is version ``a`` newer than ``b``?"""
    from . import updates

    return updates.is_newer(a, b)


def read_manifest(folder: str) -> Manifest:
    """addon.json of an add-on folder."""
    try:
        with open(os.path.join(folder, "addon.json"), encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        raise AddonError(tr("addon.json nicht lesbar: {0}").format(e)) from e
    return Manifest.from_dict(data)


# --------------------------------------------------------------------------- #
# where add-ons live, user state
# --------------------------------------------------------------------------- #
def user_dir() -> str:
    """Add-ons of the user: next to settings.json."""
    from . import l10n

    return os.path.join(os.path.dirname(l10n._settings_file()), "addons")


def admin_dir() -> str:
    """Add-ons for everyone: in the admin folder (written by the administration)."""
    from . import platform

    return os.path.join(platform.config_dir(), "addons")


# --------------------------------------------------------------------------- #
# sources (GitHub repositories with add-ons)
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class Source:
    """A GitHub repository with add-ons: owner/name, branch, folder of the add-ons; official = Passermark's."""

    repo: str
    ref: str = DEFAULT_REF
    path: str = DEFAULT_PATH
    official: bool = False
    by: str = "user"  # user | admin | passermark

    @property
    def key(self) -> str:
        """Identity of the source (repository, branch, folder)."""
        return f"{self.repo}@{self.ref}:{self.path}"

    @property
    def label(self) -> str:
        """Short text for lists."""
        name = "Passermark" if self.official else self.repo
        return name if self.ref == DEFAULT_REF else f"{name} ({self.ref})"

    def to_dict(self) -> dict:
        """For settings and .source.json."""
        return {"repo": self.repo, "ref": self.ref, "path": self.path}


def _check_ref(ref: str) -> str:
    ref = (ref or "").strip() or DEFAULT_REF
    if not REF_RX.match(ref) or ".." in ref or ref.startswith("/") or ref.endswith("/"):
        raise AddonError(tr("Ungültiger Branch: {0}").format(ref))
    return ref


def _check_path(path: str) -> str:
    path = (path or "").strip().strip("/")
    if path and not safe_name(path):
        raise AddonError(tr("Ungültiger Ordner: {0}").format(path))
    return path


def parse_source(text: str, ref: str = "", path: str | None = None) -> Source:
    """``owner/name`` or ``https://github.com/owner/name[/tree/<branch>[/<folder>]]`` -> Source."""
    t = (text or "").strip()
    url_ref, url_path = "", None
    m = re.match(r"^(?:https?://)?(?:www\.)?github\.com/([^/\s]+)/([^/\s#?]+?)(?:\.git)?(?:/tree/([^\s#?]+))?/?$", t)
    if m:
        repo = f"{m.group(1)}/{m.group(2)}"
        if m.group(3):  # branch/folder – branch names with "/" are ambiguous: the first part is the branch
            url_ref, _, rest = m.group(3).partition("/")
            url_path = rest or None
    else:
        repo = t
    if not REPO_RX.match(repo) or ".." in repo:
        raise AddonError(
            tr("Keine GitHub-Quelle: {0} (erwartet: besitzer/repository oder github.com-Adresse)").format(t)
        )
    ref = _check_ref(ref or url_ref)
    folder = _check_path(
        DEFAULT_PATH if path is None and url_path is None else (path if path is not None else url_path)
    )
    official = repo.lower() == OFFICIAL_REPO.lower() and folder == DEFAULT_PATH
    return Source(repo, ref, folder, official, "passermark" if official else "user")


def _source_from(d) -> Source | None:
    try:
        return parse_source(str(d.get("repo", "")), str(d.get("ref", "") or ""), str(d.get("path", DEFAULT_PATH)))
    except (AddonError, AttributeError):
        return None


def official_source() -> Source:
    """The Passermark repository, on the branch set for tests or main."""
    st = _state()
    try:
        ref = _check_ref(str(st.get("ref") or DEFAULT_REF))
    except AddonError:
        ref = DEFAULT_REF
    return Source(OFFICIAL_REPO, ref, DEFAULT_PATH, True, "passermark")


def source_ref() -> str:
    """Branch of the Passermark repository the add-ons are fetched from (main; a device branch for tests)."""
    return official_source().ref


def set_source_ref(ref: str):
    """Branch of the Passermark repository ("" = main)."""
    ref = _check_ref(ref)
    st = _state()
    st["ref"] = ref
    _save_state(st)


def user_sources_allowed(cfg: dict | None = None) -> bool:
    """May users add sources of their own (administration: addons.user_sources, default yes)?"""
    return admin_settings(cfg)["user_sources"]


def sources(cfg: dict | None = None) -> list:
    """All sources: Passermark's, the administration's (addons.sources), the user's (if allowed)."""
    out = [official_source()]
    seen = {out[0].key}
    adm = admin_settings(cfg)
    for d in adm["sources"]:
        src = _source_from(d)
        if src is not None and src.key not in seen:
            out.append(Source(src.repo, src.ref, src.path, src.official, "admin"))
            seen.add(src.key)
    if adm["user_sources"]:
        for d in _state().get("sources") or []:
            src = _source_from(d)
            if src is not None and src.key not in seen and not src.official:
                out.append(src)
                seen.add(src.key)
    return out


def add_source(src: Source):
    """Add a source of the user."""
    if src.official:
        raise AddonError(tr("Das ist die Passermark-Quelle – dort nur den Branch ändern."))
    if not user_sources_allowed():
        raise AddonError(tr("Eigene Quellen sind von der Verwaltung abgeschaltet."))
    st = _state()
    lst = [d for d in st.get("sources") or [] if (_source_from(d) or src).key != src.key]
    lst.append(src.to_dict())
    st["sources"] = lst
    _save_state(st)


def remove_source(src: Source):
    """Remove a source of the user (installed add-ons from it stay, they are just not updated any more)."""
    st = _state()
    st["sources"] = [d for d in st.get("sources") or [] if (_source_from(d) or src).key != src.key]
    _save_state(st)


# --------------------------------------------------------------------------- #
# installed add-ons, user state
# --------------------------------------------------------------------------- #
@dataclass
class Installed:
    """An installed add-on: description, folder, where (user | all), source (None = from a file)."""

    manifest: Manifest
    path: str
    where: str = "user"
    source: Source | None = None
    commit: str = ""


def _read_source(folder: str):
    try:
        with open(os.path.join(folder, SOURCE_FILE), encoding="utf-8") as f:
            d = json.load(f)
        return _source_from(d), str(d.get("commit", "") or "")
    except (OSError, ValueError, AttributeError):
        return None, ""


def installed() -> dict:
    """{id: Installed} – the user's copy wins over the administration's unless that one is newer."""
    out: dict = {}
    for where, base in (("all", admin_dir()), ("user", user_dir())):
        try:
            names = sorted(os.listdir(base))
        except OSError:
            continue
        for name in names:
            folder = os.path.join(base, name)
            if name.startswith(".") or not os.path.isdir(folder):
                continue
            try:
                m = read_manifest(folder)
            except AddonError:
                continue
            if m.id != name:
                continue
            old = out.get(m.id)
            if old is None or not newer(old.manifest.version, m.version):
                src, commit = _read_source(folder)
                out[m.id] = Installed(m, folder, where, src, commit)
    return out


def _state() -> dict:
    from . import l10n

    d = l10n.load_settings().get(USER_KEY)
    return dict(d) if isinstance(d, dict) else {}


def _save_state(st: dict):
    from . import l10n

    d = l10n.load_settings()
    d[USER_KEY] = st
    l10n.save_settings(d)


def _flag(name: str, mid: str, default: bool) -> bool:
    v = (_state().get(name) or {}).get(mid)
    return default if v is None else bool(v)


def _set_flag(name: str, mid: str, on: bool):
    st = _state()
    d = dict(st.get(name) or {})
    d[mid] = bool(on)
    st[name] = d
    _save_state(st)


def is_enabled(mid: str) -> bool:
    """Switched on (default: yes)."""
    return _flag("enabled", mid, True)


def set_enabled(mid: str, on: bool):
    """Switch an add-on on or off (takes effect at once)."""
    _set_flag("enabled", mid, on)
    reset()


def auto_update(mid: str) -> bool:
    """Updated without asking (default: no)."""
    return _flag("auto", mid, False)


def set_auto_update(mid: str, on: bool):
    """Update this add-on without asking."""
    _set_flag("auto", mid, on)


def settings_of(mid: str) -> dict:
    """The add-on's own settings (API: api.settings())."""
    d = (_state().get("data") or {}).get(mid)
    return json.loads(json.dumps(d)) if isinstance(d, dict) else {}


def save_settings_of(mid: str, d: dict):
    """Store the add-on's own settings (JSON only)."""
    st = _state()
    data = dict(st.get("data") or {})
    data[mid] = json.loads(json.dumps(d or {}))
    st["data"] = data
    _save_state(st)


def admin_settings(cfg: dict | None = None) -> dict:
    """Administration (key ``addons``): enabled (add-ons at all), online (lists/fetching), user_sources (users may
    add sources), sources (sources for everyone: [{"repo", "ref", "path"}])."""
    if cfg is None:
        from . import config

        cfg = config.load()
    a = cfg.get("addons") if isinstance(cfg.get("addons"), dict) else {}
    srcs = a.get("sources") if isinstance(a.get("sources"), list) else []
    return {
        "enabled": a.get("enabled", True) is not False,
        "online": a.get("online", True) is not False,
        "user_sources": a.get("user_sources", True) is not False,
        "sources": [d for d in srcs if isinstance(d, dict)],
    }


# --------------------------------------------------------------------------- #
# install, remove
# --------------------------------------------------------------------------- #
def safe_name(rel: str) -> bool:
    """A relative file name inside an add-on: no absolute path, no "..", only harmless characters."""
    return bool(FILE_RX.match(rel or "")) and not any(p in ("..", ".") for p in rel.split("/"))


def _skip(rel: str) -> bool:
    return (
        any(p in SKIP_PARTS for p in rel.split("/"))
        or rel.endswith((".pyc", ".pyo"))
        or rel.split("/")[-1] == SOURCE_FILE
    )


def _target_base(where: str) -> str:
    return admin_dir() if where == "all" else user_dir()


def install_folder(src: str, where: str = "user", source: Source | None = None, commit: str = "") -> Installed:
    """Copy a checked add-on folder into place (replacing an older copy; settings stay). ``source``: where it came
    from – updates are looked for there (None: installed from a file, no updates)."""
    m = read_manifest(src)
    if m.entry and not os.path.isfile(os.path.join(src, m.entry)):
        raise AddonError(tr("Addon {0}: Einstiegsdatei {1} fehlt.").format(m.id, m.entry))
    base = _target_base(where)
    os.makedirs(base, exist_ok=True)
    dst = os.path.join(base, m.id)
    tmp = tempfile.mkdtemp(prefix=f".{m.id}-", dir=base)
    try:
        count, size = 0, 0
        for root, dirs, files in os.walk(src):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_PARTS and not d.startswith("."))
            for fn in sorted(files):
                full = os.path.join(root, fn)
                rel = os.path.relpath(full, src).replace(os.sep, "/")
                if _skip(rel):
                    continue
                if os.path.islink(full) or not safe_name(rel):
                    raise AddonError(tr("Addon {0}: unzulässige Datei {1}").format(m.id, rel))
                count += 1
                size += os.path.getsize(full)
                if count > MAX_FILES or size > MAX_BYTES:
                    raise AddonError(tr("Addon {0} ist zu groß.").format(m.id))
                os.makedirs(os.path.join(tmp, os.path.dirname(rel)), exist_ok=True)
                shutil.copyfile(full, os.path.join(tmp, rel))
        if source is not None:
            with open(os.path.join(tmp, SOURCE_FILE), "w", encoding="utf-8") as f:
                json.dump(dict(source.to_dict(), commit=commit), f)
        _unload(m.id)
        _swap(tmp, dst)
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    reset()
    return Installed(m, dst, where, source, commit)


def _swap(new: str, dst: str):
    """Replace ``dst`` by the folder ``new`` (the old one is removed only when the new one is in place)."""
    old = None
    if os.path.exists(dst):
        old = dst + f".old-{os.getpid()}-{int(time.time())}"
        os.replace(dst, old)
    try:
        os.replace(new, dst)
    except OSError:
        if old:
            os.replace(old, dst)
        raise
    if old:
        shutil.rmtree(old, ignore_errors=True)


def _unload(mid: str):
    """Forget the add-on's modules (before it is replaced or removed)."""
    name = f"{PKG}.{mid}"
    for k in [k for k in sys.modules if k == name or k.startswith(name + ".")]:
        del sys.modules[k]


def sha256_of(path: str) -> str:
    """sha256 of a file (hex)."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sidecar_sha256(path: str) -> str | None:
    """The checksum in ``<zip>.sha256`` next to the file, if there is one ("<hex>  <name>")."""
    try:
        with open(path + ".sha256", encoding="utf-8") as f:
            word = (f.read().split() or [""])[0].lower()
    except OSError:
        return None
    return word if re.fullmatch(r"[0-9a-f]{64}", word) else ""


def install_zip(path: str, where: str = "user", expected_sha256: str | None = None) -> list:
    """Install every add-on in a ZIP -> [Installed]. An add-on is a folder with addon.json at any depth (e.g. a
    delivery with ``addons/geraete/<id>/`` next to MD5SUMS and notes); files outside such folders are ignored.
    Checksum if given, safe names only."""
    if expected_sha256 is not None and sha256_of(path).lower() != expected_sha256.lower():
        raise AddonError(tr("Prüfsumme stimmt nicht – die Datei ist beschädigt oder verändert."))
    try:
        zf = zipfile.ZipFile(path)
    except (OSError, zipfile.BadZipFile) as e:
        raise AddonError(tr("Keine gültige ZIP-Datei: {0}").format(e)) from e
    tmp = tempfile.mkdtemp(prefix="passermark-addon-")
    try:
        with zf:
            infos = [i for i in zf.infolist() if not i.is_dir()]
            names = [i.filename.replace("\\", "/") for i in infos]
            tops = sorted(
                {n.rsplit("/", 1)[0] if "/" in n else "" for n in names if n.rsplit("/", 1)[-1] == "addon.json"}
            )
            tops = [t for t in tops if not any(_skip(p) for p in t.split("/") if p)]
            if not tops:
                raise AddonError(tr("Im ZIP fehlt addon.json – das ist kein Passermark-Addon."))
            # nested add-on folders: only the outermost count
            tops = [t for t in tops if not any(o != t and (o == "" or t.startswith(o + "/")) for o in tops)]
            wanted = [
                (i, n) for i, n in zip(infos, names, strict=True) if any(t == "" or n.startswith(t + "/") for t in tops)
            ]
            if len(wanted) > MAX_FILES * max(1, len(tops)) or sum(i.file_size for i, _n in wanted) > MAX_BYTES:
                raise AddonError(tr("Addon ist zu groß."))
            for i, n in wanted:
                if (i.external_attr >> 16) & 0o170000 == 0o120000 or not safe_name(n):
                    raise AddonError(tr("Unzulässige Datei im ZIP: {0}").format(i.filename))
                if _skip(n):
                    continue
                target = os.path.join(tmp, *n.split("/"))
                os.makedirs(os.path.dirname(target), exist_ok=True)
                with zf.open(i) as src, open(target, "wb") as dst:
                    shutil.copyfileobj(src, dst)
        return [install_folder(os.path.join(tmp, *t.split("/")) if t else tmp, where) for t in tops]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def remove(mid: str, keep_settings: bool = False) -> bool:
    """Remove an add-on of the user without a trace: folder, settings, switches, route choices, log (settings
    stay if asked). The administration's copy stays (it needs the administration). True if something was removed."""
    if not ID_RX.match(mid or ""):
        return False
    _unload(mid)
    folder = os.path.join(user_dir(), mid)
    done = False
    if os.path.isdir(folder):
        shutil.rmtree(folder)
        done = True
    st = _state()
    keys = ("enabled", "auto", "asked") if keep_settings else ("data", "enabled", "auto", "asked")
    for k in keys:
        d = dict(st.get(k) or {})
        if d.pop(mid, None) is not None:
            done = True
        st[k] = d
    routes = dict(st.get("routes") or {})
    for printer in [p for p, r in routes.items() if str(r).startswith(mid + ":")]:
        del routes[printer]
        done = True
    st["routes"] = routes
    _save_state(st)
    try:
        os.remove(log_path(mid))
        done = True
    except OSError:
        pass
    reset()
    return done


# --------------------------------------------------------------------------- #
# from GitHub (Passermark's repository and other sources)
# --------------------------------------------------------------------------- #
def _get(url: str, accept: str = "*/*", timeout: float = TIMEOUT) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": f"Passermark/{__version__}", "Accept": accept})
    with urllib.request.urlopen(req, timeout=timeout) as r:  # fixed https addresses of GitHub
        return r.read(MAX_BYTES + 1)


def blob_sha(data: bytes) -> str:
    """Git blob checksum (SHA-1 of "blob <size>\\0" + content) – as in the file tree of GitHub."""
    return hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest()


@dataclass
class Remote:
    """An add-on as it is in a source: description, folder in the repository, files [(name in the add-on,
    blob sha, size)], commit, source."""

    manifest: Manifest
    folder: str
    files: list
    commit: str
    source: Source = None  # type: ignore[assignment]

    def __post_init__(self):
        if self.source is None:
            self.source = official_source()


def remote_list(ref_or_source=None, fetch=_get) -> list:
    """The add-ons of a source (default: Passermark's). Raises OSError/ValueError without connection.
    An add-on is a folder with addon.json one or two levels below the source's folder."""
    if isinstance(ref_or_source, Source):
        src = ref_or_source
    else:
        src = official_source()
        if ref_or_source:
            src = Source(src.repo, _check_ref(ref_or_source), src.path, True, "passermark")
    api = f"{API_ROOT}/{src.repo}"
    commit = fetch(f"{api}/commits/{urllib.parse.quote(src.ref, safe='/')}", "application/vnd.github.sha")
    commit = commit.decode("ascii", "replace").strip()
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError(f"no commit for {src.ref}")
    try:
        tree = json.loads(fetch(f"{api}/git/trees/{commit}?recursive=1", "application/vnd.github+json"))
    except json.JSONDecodeError as e:
        raise ValueError(f"GitHub answer not readable: {e}") from e
    prefix = src.path + "/" if src.path else ""
    blobs = [
        (str(e.get("path", "")), str(e.get("sha", "")), int(e.get("size", 0) or 0))
        for e in tree.get("tree") or []
        if e.get("type") == "blob" and str(e.get("path", "")).startswith(prefix)
    ]
    folders = sorted(
        {p[: -len("/addon.json")] for p, _s, _z in blobs if p.endswith("/addon.json")}
        | ({""} if prefix == "" and any(p == "addon.json" for p, _s, _z in blobs) else set())
    )
    folders = [
        f for f in folders if 1 <= len(f[len(prefix) :].split("/")) <= 2 and not any(_skip(x) for x in f.split("/"))
    ]
    out = []
    for folder in folders:
        inner = [o for o in folders if o != folder and o.startswith(folder + "/")]
        files = [
            (p[len(folder) + 1 :], sha, size)
            for p, sha, size in blobs
            if p.startswith(folder + "/") and not any(p.startswith(o + "/") for o in inner)
        ]
        meta = {rel: sha for rel, sha, _size in files}
        try:
            data = _fetch_file(src, folder, "addon.json", meta["addon.json"], commit, fetch)
            m = Manifest.from_dict(json.loads(data.decode("utf-8")))
        except (AddonError, OSError, ValueError, KeyError):
            continue
        if m.id != folder.rsplit("/", 1)[-1]:
            continue
        out.append(Remote(m, folder, [f for f in files if not _skip(f[0])], commit, src))
    return out


def remote_all(fetch=_get) -> tuple:
    """Add-ons of all sources -> ([Remote], {source label: error text})."""
    found, errors = [], {}
    for src in sources():
        try:
            found.extend(remote_list(src, fetch=fetch))
        except (OSError, ValueError) as e:
            errors[src.label] = str(e) or type(e).__name__
    return found, errors


def _fetch_file(src: Source, folder: str, rel: str, sha: str, commit: str, fetch) -> bytes:
    url = f"{RAW_ROOT}/{src.repo}/{commit}/{urllib.parse.quote(folder + '/' + rel)}"
    data = fetch(url)
    if blob_sha(data) != sha:
        raise AddonError(tr("Prüfsumme von {0} stimmt nicht – nicht installiert.").format(rel))
    return data


def install_remote(remote: Remote, where: str = "user", fetch=_get, progress=None) -> Installed:
    """Fetch every file of the add-on at the listed commit, check it against the tree, install (the source is
    remembered for updates)."""
    if len(remote.files) > MAX_FILES or sum(f[2] for f in remote.files) > MAX_BYTES:
        raise AddonError(tr("Addon {0} ist zu groß.").format(remote.manifest.id))
    tmp = tempfile.mkdtemp(prefix="passermark-addon-")
    try:
        for k, (rel, sha, _size) in enumerate(remote.files):
            if not safe_name(rel):
                raise AddonError(tr("Addon {0}: unzulässige Datei {1}").format(remote.manifest.id, rel))
            data = _fetch_file(remote.source, remote.folder, rel, sha, remote.commit, fetch)
            target = os.path.join(tmp, *rel.split("/"))
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "wb") as f:
                f.write(data)
            if progress is not None:
                progress(k + 1, len(remote.files))
        if read_manifest(tmp).id != remote.manifest.id:
            raise AddonError(tr("addon.json hat sich beim Herunterladen geändert – bitte noch einmal."))
        return install_folder(tmp, where, remote.source, remote.commit)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _same_source(inst: Installed, rem: Remote) -> bool:
    src = inst.source or official_source()
    return src.repo.lower() == rem.source.repo.lower() and src.path == rem.source.path


def updates_for(remotes: list, have: dict | None = None) -> list:
    """[(Installed, Remote)] where the add-on's own source has a newer version that this Passermark can run.
    Passermark's add-ons are compared on the branch set now (tests), others on their branch."""
    have = installed() if have is None else have
    out = []
    for r in remotes:
        inst = have.get(r.manifest.id)
        if (
            inst is not None
            and _same_source(inst, r)
            and newer(r.manifest.version, inst.manifest.version)
            and r.manifest.fits()
        ):
            out.append((inst, r))
    return out


def check_updates(fetch=_get) -> dict:
    """At the program's update check: install the updates of add-ons set to "automatic", report the others.
    Only the sources of installed add-ons are asked. -> {"installed": [Manifest], "available": [(Installed,
    Remote)], "error": ""}."""
    res: dict = {"installed": [], "available": [], "error": ""}
    have = installed()
    if not admin_settings()["enabled"] or not admin_settings()["online"] or not have:
        return res
    wanted = []
    for src in sources():
        if any(_same_source(i, Remote(i.manifest, "", [], "", src)) for i in have.values()):
            wanted.append(src)
    found = []
    for src in wanted:
        try:
            found.extend(remote_list(src, fetch=fetch))
        except (OSError, ValueError) as e:
            res["error"] = str(e) or type(e).__name__
    for inst, rem in updates_for(found, have):
        if inst.where == "user" and auto_update(inst.manifest.id):
            try:
                res["installed"].append(install_remote(rem, fetch=fetch).manifest)
                continue
            except (AddonError, OSError, ValueError) as e:
                res["error"] = str(e)
        res["available"].append((inst, rem))
    return res


# --------------------------------------------------------------------------- #
# the API given to an add-on
# --------------------------------------------------------------------------- #
class _Raster:
    """api.raster: the core's rendering in strips (pypdfium2)."""

    @staticmethod
    def render_bands(pdf_path, page, dpi, gray, crisp, band_rows, crop_mm=None, rotate=0):
        """Yield the page as uint8 numpy strips (rows, width, 1|3), top to bottom; width = page width at dpi.
        For a route with calibrate=True the core's calibration of this job is already applied (1.21.5)."""
        from . import calib, pwgraster

        lut = calib.current()
        for band in pwgraster.render_bands(pdf_path, int(page), int(dpi), bool(gray), bool(crisp), int(band_rows)):
            yield calib.apply(band, lut)


class Api:
    """What an add-on gets: services of the core and the registration of its hooks (API 1)."""

    RouteResult = RouteResult
    Notice = Notice

    def __init__(self, loaded: Loaded):
        from . import pwgraster, rolls

        self._l = loaded
        self.version = __version__
        self.id = loaded.manifest.id
        self.raster = _Raster()
        self.pwg = types.SimpleNamespace(header=pwgraster.header, encode_rows=pwgraster.encode_rows)
        self.Roll = rolls.Roll
        self.ipp = None  # optional in API 1 – add-ons bring their own client
        self._texts: dict | None = None

    def tr(self, text: str) -> str:
        """Translation from the add-on's lang/<code>.json (the German text if there is none)."""
        if self._texts is None:
            from . import l10n

            self._texts = {}
            try:
                with open(os.path.join(self._l.path, "lang", f"{l10n.current()}.json"), encoding="utf-8") as f:
                    d = json.load(f)
                self._texts = d if isinstance(d, dict) else {}
            except (OSError, ValueError):
                pass
        return str(self._texts.get(text, text))

    def log(self, msg: str, **data):
        """One line in addon-<id>.log (log folder, the last 500) – nothing if the error logs are off."""
        write_log(self.id, msg, data)

    def settings(self) -> dict:
        """The add-on's settings (a copy)."""
        return settings_of(self.id)

    def save_settings(self, d: dict):
        """Store the add-on's settings."""
        save_settings_of(self.id, d)

    def device_uri(self, printer: str) -> str:
        """Device address as the core finds it (own entry, administration, port/queue) – host or URI."""
        from . import config, rolls

        return rolls.host_for(types.SimpleNamespace(cfg=config.load()), printer)

    def on_rolls(self, fn):
        """Hook: fn(printer) -> [Roll] | None – rolls read from the device."""
        self._l.hooks["rolls"] = fn

    def on_plan_defaults(self, fn):
        """Hook: fn(printer, kind) -> dict | None – defaults for the plan/poster window."""
        self._l.hooks["plan_defaults"] = fn

    def add_route(
        self,
        key: str,
        label: str,
        send,
        check=None,
        sets: bool = False,
        gray_pdf: bool = False,
        calibrate: bool = False,
        **_more,
    ):
        """Own print route for plan and poster: send(job) -> RouteResult, check(job) -> [Notice].
        sets=True (1.21.3): all plans of one set in ONE call (job.parts), copies/collate done by the device.
        gray_pdf=True (1.21.3): for greyscale the core hands over PDFs already made grey (job.gray_pdf = True).
        calibrate=True (1.21.5): the core applies its calibration (fine correction of the print condition + quick
        adjustment of this print) to every strip of api.raster.render_bands; job.calibrated = True. The add-on then
        must not apply its own curves.
        Unknown keywords are ignored – an add-on may name options of newer cores."""
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,40}", str(key)):
            raise AddonError(f"route key {key!r}")
        self._l.routes[str(key)] = {
            "label": str(label),
            "send": send,
            "check": check,
            "sets": bool(sets),
            "gray_pdf": bool(gray_pdf),
            "calibrate": bool(calibrate),
        }

    def add_settings(self, spec: dict):
        """Description of the add-on's settings (the core builds the window)."""
        self._l.settings_spec = spec if isinstance(spec, dict) else None


_log_lock = threading.Lock()


def log_path(mid: str) -> str:
    """addon-<id>.log in the log folder."""
    from . import crashlog

    return os.path.join(crashlog.log_dir(), f"addon-{mid}.log")


def write_log(mid: str, msg: str, data: dict | None = None):
    """Append one line (the last LOG_LINES are kept); silent if the error logs are switched off."""
    import datetime

    from . import crashlog

    try:
        if not crashlog.enabled():
            return
        p = log_path(mid)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        stamp = datetime.datetime.now().isoformat(timespec="seconds")
        line = f"{stamp} {msg}"
        if data:
            line += " " + json.dumps(data, ensure_ascii=False, default=str)
        with _log_lock:
            lines = []
            if os.path.exists(p):
                with open(p, encoding="utf-8", errors="replace") as f:
                    lines = f.read().splitlines()[-(LOG_LINES - 1) :]
            lines.append(line.replace("\n", " ")[:4000])
            with open(p, "w", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
    except Exception:  # noqa: BLE001 – logging must never break printing
        pass


# --------------------------------------------------------------------------- #
# loaded add-ons and the hooks
# --------------------------------------------------------------------------- #
@dataclass
class Loaded:
    """An add-on in this session: description, folder, module, hooks, routes, settings description, error."""

    manifest: Manifest
    path: str
    where: str = "user"
    module: object = None
    hooks: dict = field(default_factory=dict)
    routes: dict = field(default_factory=dict)
    settings_spec: dict | None = None
    error: str = ""
    media: list = field(default_factory=list)  # media names seen at on_rolls (rows of the settings table)

    @property
    def active(self) -> bool:
        """Loaded without error (and not switched off since)."""
        return not self.error


def _import(loaded: Loaded):
    m = loaded.manifest
    if PKG not in sys.modules:
        ns = importlib.util.module_from_spec(importlib.machinery.ModuleSpec(PKG, None, is_package=True))
        ns.__path__ = []
        sys.modules[PKG] = ns
    name = f"{PKG}.{m.id}"
    _unload(m.id)
    spec = importlib.util.spec_from_file_location(
        name, os.path.join(loaded.path, m.entry), submodule_search_locations=[loaded.path]
    )
    if spec is None or spec.loader is None:
        raise AddonError(tr("Addon {0}: Einstieg nicht ladbar.").format(m.id))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    reg = getattr(mod, "register", None)
    if not callable(reg):
        raise AddonError(tr("Addon {0}: register(api) fehlt.").format(m.id))
    loaded.module = mod
    reg(Api(loaded))


class Manager:
    """The add-ons of this session: loaded on first use; a failing add-on is switched off and noted."""

    def __init__(self):
        self.loaded: dict = {}
        self.problems: list = []  # (id, text) – shown in the add-ons window
        self._lock = threading.RLock()
        self._done = False

    def load(self):
        """Load every installed, switched-on add-on that fits this Passermark (once)."""
        with self._lock:
            if self._done:
                return
            self._done = True
            if not admin_settings()["enabled"]:
                return
            for mid, inst in sorted(installed().items()):
                if not is_enabled(mid):
                    continue
                lo = Loaded(inst.manifest, inst.path, inst.where)
                self.loaded[mid] = lo
                if not inst.manifest.fits():
                    lo.error = tr("braucht Passermark {0}").format(inst.manifest.requires)
                    continue
                if not inst.manifest.entry:
                    continue
                try:
                    _import(lo)
                    write_log(mid, "loaded", {"version": inst.manifest.version, "where": inst.where})
                except Exception as e:  # noqa: BLE001 – a broken add-on must not stop Passermark
                    self._fail(lo, "load", e)

    def _fail(self, lo: Loaded, what: str, e: BaseException):
        lo.error = tr("Fehler ({0}): {1}").format(what, e)
        self.problems.append((lo.manifest.id, lo.error))
        write_log(lo.manifest.id, f"error in {what} – switched off for this session", {"error": repr(e)})

    def call(self, lo: Loaded, what: str, fn, *args):
        """Call a hook; an exception switches the add-on off and returns None."""
        if not lo.active:
            return None
        try:
            return fn(*args)
        except Exception as e:  # noqa: BLE001 – see _fail
            self._fail(lo, what, e)
            return None

    def for_printer(self, printer: str, model: str = "") -> list:
        """Active add-ons meant for the printer."""
        self.load()
        if not printer:
            return []
        model = model or _model_of(printer)
        return [lo for lo in self.loaded.values() if lo.active and lo.manifest.matches(printer, model)]

    def rolls(self, printer: str):
        """Rolls from the first add-on that answers -> (rolls, Loaded) or (None, None)."""
        for lo in self.for_printer(printer):
            fn = lo.hooks.get("rolls")
            if fn is None:
                continue
            res = self.call(lo, "rolls", fn, printer)
            if res:
                out = [r for r in res if hasattr(r, "width_mm")]
                lo.media = sorted({*lo.media, *(str(getattr(r, "media", "") or "") for r in out)} - {""})
                return out, lo
        return None, None

    def plan_defaults(self, printer: str, kind: str) -> dict:
        """Defaults of the add-ons for the plan/poster window (only known PlanSettings fields)."""
        from . import planprint

        allowed = {f for f in planprint.PlanSettings.__dataclass_fields__} - {"printer", "rolls", "options"}
        out: dict = {}
        for lo in self.for_printer(printer):
            fn = lo.hooks.get("plan_defaults")
            res = self.call(lo, "plan_defaults", fn, printer, kind) if fn else None
            if isinstance(res, dict):
                out.update({k: v for k, v in res.items() if k in allowed})
        return out

    def routes(self, printer: str) -> list:
        """[(Loaded, key, label)] of the add-ons meant for the printer."""
        return [(lo, k, r["label"]) for lo in self.for_printer(printer) for k, r in lo.routes.items()]

    def chosen_route(self, printer: str):
        """(Loaded, key) of the route used for plan/poster on this printer, or None (driver/as set).
        Not chosen yet: the first route of a matching add-on – installing it was the user's choice."""
        found = self.routes(printer)
        if not found:
            return None
        want = (_state().get("routes") or {}).get(printer)
        if want == "":
            return None
        for lo, key, _label in found:
            if want is None or want == f"{lo.manifest.id}:{key}":
                return lo, key
        return None

    def route_option(self, lo: Loaded, key: str, name: str) -> bool:
        """Option of an add-on route given with add_route (sets, gray_pdf); False if unknown."""
        return bool((lo.routes.get(key) or {}).get(name))

    def run_route(self, lo: Loaded, key: str, job) -> RouteResult:
        """Check, then send over the add-on route. Raises AddonError with the message if it did not print."""
        r = lo.routes.get(key)
        if r is None or not lo.active:
            raise AddonError(tr("Druckweg des Addons {0} ist nicht verfügbar.").format(lo.manifest.name))
        if r.get("check"):
            notes = self.call(lo, "check", r["check"], job)
            if notes is None and not lo.active:
                raise AddonError(lo.error)
            errors = [_text(n) for n in notes or [] if _level(n) == "error"]
            if errors:
                raise AddonError("\n".join(errors))
        res = self.call(lo, "send", r["send"], job)
        if res is None:
            raise AddonError(lo.error or tr("Addon {0}: keine Antwort.").format(lo.manifest.name))
        ok = bool(res.get("ok")) if isinstance(res, dict) else bool(getattr(res, "ok", False))
        msg = str((res.get("message") if isinstance(res, dict) else getattr(res, "message", "")) or "")
        jid = res.get("job_id") if isinstance(res, dict) else getattr(res, "job_id", None)
        if not ok:
            raise AddonError(msg or tr("Addon {0}: nicht gedruckt.").format(lo.manifest.name))
        return RouteResult(True, msg, jid)


def _level(n) -> str:
    return str(n.get("level", "") if isinstance(n, dict) else getattr(n, "level", ""))


def _text(n) -> str:
    return str(n.get("text", "") if isinstance(n, dict) else getattr(n, "text", ""))


def _model_of(printer: str) -> str:
    try:
        from . import printers

        for p in printers.list_printers():
            if p.name == printer:
                return getattr(p, "model", "") or ""
    except Exception:  # noqa: BLE001 – printer list not available: match by name only
        pass
    return ""


def set_route(printer: str, value: str | None):
    """Route for plan/poster on this printer: "<id>:<key>", "" = driver/as set, None = default."""
    st = _state()
    d = dict(st.get("routes") or {})
    if value is None:
        d.pop(printer, None)
    else:
        d[printer] = value
    st["routes"] = d
    _save_state(st)


def route_choice(printer: str) -> str | None:
    """The stored route choice for the printer ("<id>:<key>", "" or None = not chosen)."""
    return (_state().get("routes") or {}).get(printer)


_manager: Manager | None = None
_mlock = threading.Lock()


def manager() -> Manager:
    """The add-ons of this session."""
    global _manager
    with _mlock:
        if _manager is None:
            _manager = Manager()
        return _manager


def reset():
    """Forget the loaded add-ons (after installing, removing, switching) – loaded again on next use."""
    global _manager
    with _mlock:
        _manager = None
