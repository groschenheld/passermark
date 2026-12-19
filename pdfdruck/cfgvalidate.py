# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Validation of the admin configuration – shared by the Linux helper (pkexec) and the
Windows helper (UAC). Raises ValueError for anything that is not exactly as expected.

Deliberately without dependencies beyond the standard library.
"""

from __future__ import annotations

import base64
import os
import re

RX_ID = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
RX_QUEUE_UNIX = re.compile(r"^[A-Za-z0-9_.@-]{1,127}$")
RX_QUEUE_WIN = re.compile(r'^[^\x00-\x1f"<>|*?]{1,220}$')  # Windows: spaces, \\server\printer …
RX_KEY = re.compile(r"^[A-Za-z0-9_.-]{1,64}$")
RX_VAL = re.compile(r"^[A-Za-z0-9_.,:+/@ -]{0,128}$")
RX_NAME = re.compile(r"^[^\x00-\x1f]{1,64}$")
MAX_DEVMODE = 96 * 1024

LAYOUT = {
    "mode": ("fit", "actual", "shrink", "custom"),
    "order": ("horizontal", "horizontal_rev", "vertical", "vertical_rev"),
    "tile_mode": ("fit", "actual", "custom"),
    "orientation": ("auto", "portrait", "landscape"),
    "handling": ("size", "multiple", "booklet", "poster"),
    "booklet_sides": ("both", "front", "back"),
    "booklet_binding": ("left", "right"),
    "poster_mode": ("scale", "sheets", "target"),
    "poster_target": ("A0", "A1", "A2", "A3", "A4", "B1", "B2", "B3", "custom"),
    "sr_mode": ("auto", "grid"),
    "sr_orientation": ("auto", "portrait", "landscape"),
    "sr_rotate": ("auto", "0", "90"),
    "sr_join": ("edge", "bleed", "gap"),
    "custom_by": ("percent", "short", "long"),
    "sr_by": ("percent", "short", "long"),
    "bleed_mode": ("mirror", "stretch"),
}
NUMS = {
    "custom_percent": (1, 1000),
    "custom_mm": (1, 5000),
    "sr_mm": (1, 5000),
    "nup": (1, 64),
    "cols": (0, 16),
    "rows": (0, 16),
    "tile_percent": (1, 1000),
    "gap_mm": (0, 50),
    "booklet_gutter_mm": (0, 50),
    "poster_percent": (1, 5000),
    "poster_cols": (1, 20),
    "poster_rows": (1, 20),
    "poster_target_w_mm": (10, 5000),
    "poster_target_h_mm": (10, 5000),
    "poster_overlap_mm": (0, 50),
    "sr_cols": (1, 50),
    "sr_rows": (1, 50),
    "sr_gap_mm": (0, 50),
    "sr_percent": (1, 1000),
    "bleed_mm": (0, 20),
}
BOOLS = (
    "borders",
    "autorotate",
    "center",
    "use_margins",
    "poster_marks",
    "poster_labels",
    "poster_large_only",
    "mirror_h",
    "mirror_v",
    "step_repeat",
    "crop_marks",
    "doc_bleed",
    "bleed_fill",
)
STRS = {"booklet_sheets": re.compile(r"^[0-9 ,;-]{0,64}$")}
INTENTS = ("perceptual", "relative", "saturation", "absolute")
CONVERTERS = ("auto", "libreoffice", "onlyoffice", "eurooffice", "msoffice")


def _queue_ok(name: str, windows: bool) -> bool:
    return bool((RX_QUEUE_WIN if windows else RX_QUEUE_UNIX).match(str(name)))


def check_opts(d, where):
    """Check a dict of driver options (keys and values must be plain option tokens); raises ValueError."""
    if not isinstance(d, dict):
        raise ValueError(f"{where}: Objekt erwartet")
    for k, v in d.items():
        if not RX_KEY.match(str(k)) or not RX_VAL.match(str(v)):
            raise ValueError(f"{where}: ungültige Option {k!r}={v!r}")


def check_dirs(dirs, windows: bool):
    """Further workflow folders: absolute paths (Windows also \\\\server\\share), at most 20."""
    import ntpath
    import posixpath

    if not isinstance(dirs, list) or len(dirs) > 20:
        raise ValueError("workflow_dirs: Liste mit höchstens 20 Ordnern erwartet")
    for d in dirs:
        if not isinstance(d, str) or not 1 <= len(d) <= 1024 or re.search(r"[\x00-\x1f]", d):
            raise ValueError(f"workflow_dirs: ungültiger Ordner {d!r}")
        if not (ntpath if windows else posixpath).isabs(d):
            raise ValueError(f"workflow_dirs: Ordner muss absolut angegeben sein: {d!r}")


def check_devmode(s, where):
    """Windows driver settings (DEVMODE) as Base64 – only check size and encoding."""
    if s in (None, ""):
        return
    if not isinstance(s, str) or len(s) > MAX_DEVMODE * 4 // 3 + 8:
        raise ValueError(f"{where}: Treiberdaten zu groß")
    try:
        base64.b64decode(s, validate=True)
    except Exception as e:
        raise ValueError(f"{where}: Treiberdaten ungültig") from e


SURFACES = ("", "coated", "uncoated", "matte", "glossy", "silk", "recycled", "special")
RX_TEXT = re.compile(r"^[^\x00-\x08\x0b-\x1f]*$")


def _num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def check_materials(mats, profile_ids: set, windows: bool):
    """Materials (papers): at most 200, Lab values within range, profiles only from the administration."""
    if not isinstance(mats, list) or len(mats) > 200:
        raise ValueError("materials: Liste mit höchstens 200 Einträgen erwartet")
    seen = set()
    for m in mats:
        if not isinstance(m, dict) or not RX_ID.match(str(m.get("id", ""))):
            raise ValueError("Material: id ungültig")
        if m["id"] in seen:
            raise ValueError(f"Material {m['id']}: doppelt")
        seen.add(m["id"])
        extra = set(m) - {"id", "name", "weight", "surface", "white", "white_source", "profiles", "intent", "notes"}
        if extra:
            raise ValueError(f"Material {m['id']}: unbekannte Felder {sorted(extra)}")
        if not isinstance(m.get("name", ""), str) or not RX_NAME.match(m.get("name") or m["id"]):
            raise ValueError(f"Material {m['id']}: Name ungültig")
        w = m.get("weight", 0)
        if not isinstance(w, int) or isinstance(w, bool) or not 0 <= w <= 2000:
            raise ValueError(f"Material {m['id']}: Grammatur ungültig")
        if m.get("surface", "") not in SURFACES:
            raise ValueError(f"Material {m['id']}: Oberfläche ungültig")
        wh = m.get("white")
        if wh is not None and (
            not isinstance(wh, list)
            or len(wh) != 3
            or not all(_num(x) for x in wh)
            or not 0 <= wh[0] <= 100
            or not all(-128 <= x <= 128 for x in wh[1:])
        ):
            raise ValueError(f"Material {m['id']}: Papierweiß (Lab) ungültig")
        for k, lim in (("white_source", 200), ("notes", 2000)):
            t = m.get(k, "")
            if not isinstance(t, str) or len(t) > lim or not RX_TEXT.match(t):
                raise ValueError(f"Material {m['id']}: {k} ungültig")
        if m.get("intent", "") not in ("",) + INTENTS:
            raise ValueError(f"Material {m['id']}: Intent ungültig")
        prof = m.get("profiles", {})
        if not isinstance(prof, dict) or len(prof) > 100:
            raise ValueError(f"Material {m['id']}: Profile ungültig")
        for q, pid in prof.items():
            if q != "*" and not _queue_ok(q, windows):
                raise ValueError(f"Material {m['id']}: Druckername ungültig")
            if pid not in profile_ids:
                raise ValueError(f"Material {m['id']}: unbekanntes Profil {pid!r}")


def _check_general(cfg: dict, windows: bool):
    """Resolution, language, converter, workflow folders."""
    dpi = cfg.get("image_default_dpi", 96)
    if not isinstance(dpi, (int, float)) or not 10 <= dpi <= 2400:
        raise ValueError("image_default_dpi außerhalb 10–2400")
    if cfg.get("language", "") not in ("", "de", "en", "hu", "es", "fr"):
        raise ValueError("language ungültig")
    if cfg.get("office_converter", "auto") not in CONVERTERS:
        raise ValueError("office_converter ungültig")
    check_dirs(cfg.get("workflow_dirs", []), windows)


def _check_updates(cfg: dict):
    """The update block: {"enabled": bool, "channel": "stable"|"test"} (pdfdruck/updates.py)."""
    u = cfg.get("updates", {})
    if not isinstance(u, dict) or set(u) - {"enabled", "channel"}:
        raise ValueError("updates ungültig")
    if not isinstance(u.get("enabled", True), bool):
        raise ValueError("updates.enabled muss bool sein")
    if u.get("channel", "stable") not in ("stable", "test"):
        raise ValueError("updates.channel muss stable oder test sein")


def _check_addons(cfg: dict):
    """Add-ons: {"enabled", "online", "user_sources": bool, "sources": [{"repo", "ref", "path"}]} (addons.py)."""
    a = cfg.get("addons", {})
    if not isinstance(a, dict) or set(a) - {"enabled", "online", "user_sources", "sources"}:
        raise ValueError("addons ungültig")
    for k in ("enabled", "online", "user_sources"):
        if not isinstance(a.get(k, True), bool):
            raise ValueError(f"addons.{k} muss bool sein")
    srcs = a.get("sources", [])
    if not isinstance(srcs, list) or len(srcs) > 20:
        raise ValueError("addons.sources muss eine Liste sein")
    for d in srcs:
        if not isinstance(d, dict) or set(d) - {"repo", "ref", "path"} or not isinstance(d.get("repo"), str):
            raise ValueError("addons.sources: Einträge {repo, ref, path}")


def _check_bug_reports(cfg: dict):
    """Anonymous bug reports: {"enabled": bool, "url": "https://…"} (pdfdruck/bugreport.py)."""
    b = cfg.get("bug_reports", {})
    if not isinstance(b, dict) or set(b) - {"enabled", "url"}:
        raise ValueError("bug_reports ungültig")
    if not isinstance(b.get("enabled", True), bool):
        raise ValueError("bug_reports.enabled muss bool sein")
    url = b.get("url", "")
    if not isinstance(url, str) or (url and not url.startswith("https://")) or len(url) > 300:
        raise ValueError("bug_reports.url muss leer oder eine https-Adresse sein")


def _check_calibration_dir(cfg: dict, windows: bool):
    """Folder for the calibration of the print conditions (calib.py): empty or an absolute path / UNC share."""
    d = cfg.get("calibration_dir", "")
    if not isinstance(d, str) or len(d) > 400 or any(ord(c) < 32 for c in d):
        raise ValueError("calibration_dir ungültig")
    if d and not (os.path.isabs(d) or (windows and d.startswith("\\\\"))):
        raise ValueError("calibration_dir muss ein absoluter Pfad sein")


def _check_print_log(cfg: dict, windows: bool):
    """The print log block."""
    pl = cfg.get("print_log", {})
    if not isinstance(pl, dict) or set(pl) - {"force", "dir", "keep_days"}:
        raise ValueError("print_log ungültig")
    if not isinstance(pl.get("force", False), bool):
        raise ValueError("print_log.force muss bool sein")
    kd = pl.get("keep_days", 0)
    if not isinstance(kd, int) or isinstance(kd, bool) or not 0 <= kd <= 36500:
        raise ValueError("print_log.keep_days außerhalb 0–36500")
    if pl.get("dir"):
        check_dirs([pl["dir"]], windows)


def _check_layout(cfg: dict):
    """Defaults of the print dialog: only known keys with values of the right kind and range."""
    lay = cfg.get("layout", {})
    if not isinstance(lay, dict):
        raise ValueError("layout ungültig")
    for k, v in lay.items():
        if k in LAYOUT:
            if v not in LAYOUT[k]:
                raise ValueError(f"layout.{k} ungültig")
        elif k in NUMS:
            if not isinstance(v, (int, float)) or isinstance(v, bool) or not NUMS[k][0] <= v <= NUMS[k][1]:
                raise ValueError(f"layout.{k} außerhalb des Bereichs")
        elif k in BOOLS:
            if not isinstance(v, bool):
                raise ValueError(f"layout.{k} muss bool sein")
        elif k in STRS:
            if not isinstance(v, str) or not STRS[k].match(v):
                raise ValueError(f"layout.{k} ungültig")
        else:
            raise ValueError(f"layout.{k} unbekannt")


def _list(v, what: str) -> list:
    """v must be a list (JSON array) – otherwise ValueError instead of a TypeError further down."""
    if not isinstance(v, list):
        raise ValueError(f"{what}: Liste erwartet")
    return v


def _check_profiles(cfg: dict, icc_dir: str, windows: bool) -> set:
    """Colour profiles; the file must lie in icc_dir under the name of its id. -> the ids"""
    ids = set()
    for p in _list(cfg.get("color_profiles", []), "color_profiles"):
        if not isinstance(p, dict) or not isinstance(p.get("id"), str) or not RX_ID.match(p["id"]):
            raise ValueError("Farbprofil: id ungültig")
        ids.add(p["id"])
        if os.path.normcase(str(p.get("file", ""))) != os.path.normcase(os.path.join(icc_dir, p["id"] + ".icc")):
            raise ValueError(f"Farbprofil {p['id']}: Datei muss in {icc_dir} liegen")
        if not isinstance(p.get("name", ""), str) or len(p.get("name", "")) > 128:
            raise ValueError("Farbprofil: Name ungültig")
        for q in _list(p.get("printers", []), f"Farbprofil {p['id']}: printers"):
            if not _queue_ok(q, windows):
                raise ValueError("Farbprofil: Druckername ungültig")
        if any(not isinstance(i, str) or i not in INTENTS for i in _list(p.get("intents", []), "Farbprofil: intents")):
            raise ValueError("Farbprofil: Intent ungültig")
        check_opts(p.get("driver_options", {}), f"Profil {p['id']}")
    return ids


def _check_trays(q: str, pc: dict):
    """Tray assignment of printer q."""
    trays = pc.get("trays", [])
    if not isinstance(trays, list) or len(trays) > 40:
        raise ValueError(f"Drucker {q}: Fächerbelegung ungültig")
    for t in trays:
        if not isinstance(t, dict) or set(t) - {"slot", "size", "weight", "media", "ipp"}:
            raise ValueError(f"Drucker {q}: Fachzeile ungültig")
        check_opts(
            {
                "slot": t.get("slot", ""),
                "size": t.get("size", ""),
                "media": t.get("media", ""),
                "ipp": t.get("ipp", ""),
            },
            f"Drucker {q}, Fach",
        )
        w = t.get("weight", 0)
        if not isinstance(w, int) or isinstance(w, bool) or not 0 <= w <= 2000:
            raise ValueError(f"Drucker {q}: Grammatur ungültig")
    for k in ("tray_auto", "tray_live"):
        if not isinstance(pc.get(k, False), bool):
            raise ValueError(f"Drucker {q}: {k} muss bool sein")
    if not re.match(r"^[A-Za-z0-9.:_\[\]-]{0,253}$", str(pc.get("tray_host", ""))):
        raise ValueError(f"Drucker {q}: Geräteadresse ungültig")


def _check_presets(q: str, pc: dict):
    """Print presets of printer q."""
    presets = pc.get("presets", [])
    if not isinstance(presets, list) or len(presets) > 50:
        raise ValueError(f"Drucker {q}: Vorlagen ungültig")
    for pr in presets:
        if not isinstance(pr, dict) or not RX_NAME.match(str(pr.get("name", ""))):
            raise ValueError(f"Drucker {q}: Vorlagenname ungültig")
        if set(pr) - {"name", "options", "devmode", "booklet"}:
            raise ValueError(f"Drucker {q}: Vorlage mit unbekannten Feldern")
        check_opts(pr.get("options", {}), f"Vorlage {pr['name']}")
        check_devmode(pr.get("devmode"), f"Vorlage {pr['name']}")
        if not isinstance(pr.get("booklet", False), bool):
            raise ValueError(f"Vorlage {pr['name']}: booklet muss bool sein")


def _check_printer(q: str, pc, ids: set, windows: bool):
    """One printer: known keys, driver options, profile, intent, trays, presets."""
    if not _queue_ok(q, windows) or not isinstance(pc, dict):
        raise ValueError(f"Drucker {q!r} ungültig")
    unknown = set(pc) - {
        "options",
        "color_profile",
        "intent",
        "devmode",
        "presets",
        "trays",
        "tray_auto",
        "tray_live",
        "tray_host",
        "route",
        "preraster",
    }
    if unknown:
        raise ValueError(f"Drucker {q}: unbekannte Schlüssel {sorted(unknown)}")
    check_opts(pc.get("options", {}), f"Drucker {q}")
    check_devmode(pc.get("devmode"), f"Drucker {q}")
    prof = pc.get("color_profile", "")
    if prof and (not isinstance(prof, str) or prof not in ids):
        raise ValueError(f"Drucker {q}: unbekanntes Profil {prof!r}")
    intent = pc.get("intent", "relative")
    if not isinstance(intent, str) or intent not in INTENTS:
        raise ValueError(f"Drucker {q}: Intent ungültig")
    _check_trays(q, pc)
    _check_presets(q, pc)
    _check_route(q, pc)


def _check_route(q: str, pc: dict):
    """Direct print route (IPP/LPR/port 9100) and pre-rasterising of printer q."""
    from .printroute import valid_uri

    r = pc.get("route")
    if r is not None:
        if not isinstance(r, dict) or set(r) - {"uri", "by", "at", "answer", "fmt"}:
            raise ValueError(f"Drucker {q}: Druckweg ungültig")
        if not valid_uri(str(r.get("uri", ""))):
            raise ValueError(f"Drucker {q}: Adresse für den Direktdruck ungültig")
        if r.get("fmt", "") not in ("", "pdf", "pwg"):
            raise ValueError(f"Drucker {q}: Druckweg fmt ungültig")
        for k in ("by", "at", "answer"):
            v = r.get(k, "")
            if not isinstance(v, str) or len(v) > 200 or re.search(r"[\x00-\x1f]", v):
                raise ValueError(f"Drucker {q}: Druckweg {k} ungültig")
    pr = pc.get("preraster", 0)
    if isinstance(pr, bool) or not isinstance(pr, int) or pr not in (0, 150, 300, 600):
        raise ValueError(f"Drucker {q}: Vorrastern ungültig")


def validate(cfg, icc_dir: str, windows: bool = False):
    """Validate the admin configuration before the root helper writes it; raises ValueError with the reason."""
    try:
        _validate(cfg, icc_dir, windows)
    except (TypeError, AttributeError, KeyError) as e:  # a value of the wrong type in a place not checked by name
        raise ValueError(f"Konfiguration ungültig: falscher Typ ({e})") from e


def _validate(cfg, icc_dir: str, windows: bool):
    if not isinstance(cfg, dict):
        raise ValueError("Konfiguration muss ein Objekt sein")
    allowed = {
        "version",
        "default_printer",
        "layout",
        "printers",
        "color_profiles",
        "allow_user_profile_choice",
        "image_default_dpi",
        "office_converter",
        "language",
        "workflow_dirs",
        "print_log",
        "materials",
        "updates",
        "bug_reports",
        "addons",
        "calibration_dir",
    }
    extra = set(cfg) - allowed
    if extra:
        raise ValueError(f"Unbekannte Schlüssel: {sorted(extra)}")
    _check_general(cfg, windows)
    _check_print_log(cfg, windows)
    _check_updates(cfg)
    _check_bug_reports(cfg)
    _check_addons(cfg)
    _check_calibration_dir(cfg, windows)
    dp = cfg.get("default_printer", "")
    if dp and not _queue_ok(dp, windows):
        raise ValueError("default_printer ungültig")
    _check_layout(cfg)
    ids = _check_profiles(cfg, icc_dir, windows)
    check_materials(cfg.get("materials", []), ids, windows)
    printers = cfg.get("printers", {})
    if not isinstance(printers, dict):
        raise ValueError("printers ungültig")
    for q, pc in printers.items():
        _check_printer(q, pc, ids, windows)
