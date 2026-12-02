# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Printer integration via CUPS (pycups).

Strategy:
  * Queue with a PPD (vendor driver like escpr2 / Canon UFR II): read ALL PPD options
    generically -> full driver functionality without per-driver implementations.
  * Queue without a PPD (pure IPP / CUPS 3): *-supported attributes as options.

The queue defaults in CUPS are NEVER changed by this module. Options are sent
in full with every job.
"""

from __future__ import annotations

import os
import re
import sys
from dataclasses import dataclass, field

from . import i18n, papersizes
from .l10n import tr

try:
    import cups  # python3-cups / pycups
except ImportError:  # allows importing without CUPS (tests, documentation)
    cups = None

INSTALLABLE_GROUP = "InstallableOptions"

# options the program handles itself or that must never be sent along
SKIP_KEYS = {
    "PageRegion",
    "number-up",
    "fit-to-page",
    "print-scaling",
    "copies",
    "collate",
    "page-ranges",
    "orientation-requested",
}

# candidates for the "basic" fields (manufacturers name them differently)
ROLE_KEYS = {
    "pagesize": ["PageSize", "media"],
    "source": ["InputSlot", "MediaSource", "media-source", "CNInputSlot", "EPIJ_FdSo"],
    "mediatype": ["MediaType", "media-type", "CNMediaType", "EPIJ_MdTy"],
    "duplex": ["Duplex", "CNDuplex", "sides", "EPIJ_Dupl", "JCLDuplex"],
    "color": ["ColorModel", "CNColorMode", "print-color-mode", "ColorMode", "Ink", "EPIJ_Colo"],
    "quality": ["cupsPrintQuality", "print-quality", "Resolution", "EPIJ_Qual", "CNQuality"],
    "outputbin": ["OutputBin", "output-bin", "CNOutputPartition"],
}
ROLE_TEXT = {
    "source": re.compile(r"(papier(zufuhr|quelle|fach)|zufuhr|source|tray|kassette|cassette)", re.I),
    "mediatype": re.compile(r"(medien|papier)(typ|art)|media\s*type|paper\s*type", re.I),
    "duplex": re.compile(r"duplex|beidseitig|2-sided|two-sided", re.I),
    "color": re.compile(r"farb(modus|e)|colou?r\s*mode|grayscale|graustufen|\bink\b", re.I),
    "quality": re.compile(r"(druck|print)\s*-?\s*qualit|^qualit|quality$|auflösung|resolution", re.I),
}

# rank the print quality (production print = lowest, quality print = highest level of the driver)
_Q_LOW = re.compile(r"draft|entwurf|fast|schnell|speed|eco|spar|produ[ck]|quick|express|economy|niedrig|\blow\b", re.I)
_Q_HIGH = re.compile(
    r"best|beste|high|hoch|fine|fein|photo|foto|\bmax|super|ultra|premium|qualit|detail|enhanced|"
    r"pr[äa]zis|precis",
    re.I,
)
_Q_DPI = re.compile(r"(\d{2,4})\s*(?:x\s*(\d{2,4}))?\s*dpi", re.I)
_Q_EPSON = re.compile(r"([A-Z]+)_(HIGH|NORMAL|DRAFT)")


def quality_choice(opt: Option, mode: str, current: str = "") -> str:
    """Value of the quality option for mode "production" (lowest level) or "quality" (highest).
    "" = cannot be ranked (all the same) – the driver value then stays.
    """
    chs = list(opt.choices)
    m = _Q_EPSON.fullmatch(current or opt.default or "")
    if m:  # Epson: the quality depends on the media (PLAIN_HIGH …) – stay with the media
        chs = [c for c in chs if c.value.startswith(m.group(1) + "_")] or chs

    def rank(c):
        if opt.keyword == "print-quality" and c.value in ("3", "4", "5"):
            return int(c.value) - 4
        t = f"{c.value} {c.text}"
        if _Q_LOW.search(t):
            return -1
        return 1 if _Q_HIGH.search(t) else 0

    dpi = [_Q_DPI.search(f"{c.value} {c.text}") for c in chs]
    if chs and all(dpi):
        ranks = [int(d.group(1)) * int(d.group(2) or d.group(1)) for d in dpi]
    else:
        ranks = [rank(c) for c in chs]
    if not chs or min(ranks) == max(ranks):
        return ""
    want = min(ranks) if mode == "production" else max(ranks)
    return chs[ranks.index(want)].value


# fallback table (mm, portrait) for paper names if the driver provides no sizes – one table for the whole
# program (papersizes.py). prefix "T" or ".Borderless"/"FULL" = borderless (same size, no margin).
STD_SIZES_MM = papersizes.PAPER_MM


def std_size(name: str):
    """(w, h, borderless) in pt for a paper name like 'A3', 'TA4', 'A4.Borderless', 'DIN A4', 'Custom.85x55mm'
    or a display text with the size in it ("10 x 15 cm (4 x 6 in)") – or None."""
    raw = str(name or "")
    n = raw.upper().replace(" ", "")
    borderless = bool(re.search(r"borderless|randlos|full\s*bleed|sans\s*marges|sin\s*bordes", raw, re.I))
    for suf in (".BORDERLESS", ".FULLBLEED", ".FB", "_BORDERLESS"):
        if n.endswith(suf):
            n, borderless = n[: -len(suf)], True
    base = n.split(".")[0] if not n.startswith("CUSTOM.") else n
    if papersizes.lookup(base) is None and base.startswith("T") and papersizes.lookup(base[1:]) is not None:
        base, borderless = base[1:], True
    if base.endswith("FULL"):
        borderless = True
    mm = papersizes.lookup(base)
    if mm is None:
        mm = papersizes.lookup(re.sub(r"\(.*\)", "", raw).strip())  # "A4 (Borderless)", "JIS B4"
    if mm is not None:
        return mm[0] * 72 / 25.4, mm[1] * 72 / 25.4, borderless
    pt = papersizes.size_from_text(raw)
    if pt is None:
        return None
    return pt[0], pt[1], borderless


_PPD_ENTRY = re.compile(
    r'^\*(PaperDimension|ImageableArea|PageSize|PageRegion)\s+([^/:\s]+)(?:/([^:\n]*))?:\s*"([^"]*)"', re.M
)
_PS_PAGESIZE = re.compile(r"/PageSize\s*\[\s*([^\]]*?)\s*\]")


def _ppd_numbers(text: str, n: int, comma_ok: bool):
    """n numbers from a PPD value. Comma as decimal separator (\"636,75 905,6\") -> (numbers, True)."""
    toks = text.split()
    if len(toks) < n:
        return None, False
    comma = any("," in t for t in toks[:n])
    if comma and not comma_ok:
        return None, True
    try:
        return [float(t.replace(",", ".")) for t in toks[:n]], comma
    except ValueError:
        return None, comma


def parse_ppd_sizes(path: str) -> dict:
    """Paper sizes straight from the PPD file (more reliable than pycups), from every place a PPD states them:
    {"dims": {name: (w, h)} from *PaperDimension, "areas": {name: (l, b, r, t)} from *ImageableArea,
     "code": {name: (w, h)} from the PostScript code of *PageSize/*PageRegion (<</PageSize[w h]>>),
     "texts": {name: display text}, "problems": {name: [message, …]}} – sizes in pt."""
    out = {"dims": {}, "areas": {}, "code": {}, "texts": {}, "problems": {}}
    try:
        with open(path, "rb") as f:
            text = f.read().decode("latin-1")
    except OSError:
        return out

    def problem(name, msg):
        out["problems"].setdefault(name, [])
        if msg not in out["problems"][name]:
            out["problems"][name].append(msg)

    for m in _PPD_ENTRY.finditer(text):
        kind, name, label, val = m.group(1), m.group(2), (m.group(3) or "").strip(), m.group(4)
        if kind == "PaperDimension":
            nums, comma = _ppd_numbers(val, 2, True)
            if comma:
                problem(name, tr("*PaperDimension mit Komma statt Punkt"))
            if nums and nums[0] > 0 and nums[1] > 0:
                out["dims"][name] = (nums[0], nums[1])
        elif kind == "ImageableArea":
            nums, comma = _ppd_numbers(val, 4, True)
            if comma:
                problem(name, tr("*ImageableArea mit Komma statt Punkt"))
            if nums and nums[2] > nums[0] and nums[3] > nums[1]:
                out["areas"][name] = tuple(nums)
        else:
            if label and kind == "PageSize":
                out["texts"].setdefault(name, label)
            pm = _PS_PAGESIZE.search(val)
            if pm:
                nums, comma = _ppd_numbers(pm.group(1), 2, True)
                if comma:
                    problem(
                        name,
                        tr("*{0} mit Komma statt Punkt – PostScript braucht „{1}“").format(
                            kind, " ".join(f"{v:g}" for v in nums) if nums else "…"
                        ),
                    )
                if nums and nums[0] > 0 and nums[1] > 0:
                    out["code"].setdefault(name, (nums[0], nums[1]))
    return out


def parse_ppd_dimensions(path: str):
    """*PaperDimension / *ImageableArea from the PPD file -> (dims, areas)."""
    d = parse_ppd_sizes(path)
    return d["dims"], d["areas"]


def ppd_lines(name: str, w: float, h: float, area=None) -> str:
    """The PPD lines that make a paper size known (for the warning): pt with a decimal point."""
    left, b, r, t = area or (0.0, 0.0, w, h)
    f = lambda v: f"{v:.2f}".rstrip("0").rstrip(".")
    return f'*PaperDimension {name}/{name}: "{f(w)} {f(h)}"\n*ImageableArea {name}/{name}: "{f(left)} {f(b)} {f(r)} {f(t)}"'


IPP_QUALITY = {"3": "Entwurf", "4": "Normal", "5": "Hoch"}
IPP_FINISHINGS = {
    "3": "Keine",
    "4": "Heften",
    "5": "Lochen",
    "6": "Abdeckung",
    "7": "Binden",
    "8": "Sattelheftung",
    "9": "Kantenheftung",
    "20": "Heften oben links",
    "21": "Heften unten links",
    "22": "Heften oben rechts",
    "23": "Heften unten rechts",
    "28": "Doppelheftung links",
    "29": "Doppelheftung oben",
    "74": "Lochung (2) links",
    "75": "Lochung (2) oben",
    "80": "Lochung (4) links",
    "60": "Schneiden",
    "61": "Schneiden nach jeder Seite",
    "62": "Schneiden nach jedem Dokument",
    "63": "Schneiden nach jeder Kopie",
    "64": "Schneiden nach dem Auftrag",
}


@dataclass
class Choice:
    """One selectable value of a driver option: the driver's value and the text shown to the user."""

    value: str
    text: str


@dataclass
class Option:
    """One driver option (PPD keyword or IPP attribute) with its choices and default."""

    keyword: str
    text: str
    group: str
    choices: list[Choice]
    default: str
    installable: bool = False


@dataclass
class PrinterInfo:
    """A printer as listed by the system: name, description, location, model, state."""

    name: str
    info: str
    location: str
    model: str
    state: int
    state_message: str
    is_default: bool
    uri: str = ""  # device address (Linux: device-uri, Windows: port)

    @property
    def state_text(self) -> str:
        """Printer state as translated text."""
        return tr({3: "Bereit", 4: "Druckt", 5: "Angehalten"}.get(self.state, "Unbekannt"))


@dataclass
class PrinterCaps:
    """Capabilities of one printer: all driver options, paper sizes and which option serves which role."""

    name: str
    backend: str  # "ppd" | "ipp"
    options: dict[str, Option] = field(default_factory=dict)
    groups: list[tuple[str, str, list[str]]] = field(default_factory=list)
    page_sizes: dict[str, tuple[float, float]] = field(default_factory=dict)
    imageable: dict[str, tuple[float, float, float, float]] = field(default_factory=dict)
    roles: dict[str, str] = field(default_factory=dict)  # role -> keyword
    # where the measures per paper size come from: "driver" (PaperDimension/driver), "code" (PostScript code of the
    # PPD), "text" (in the name/display text), "table" (built-in table) – a size missing here has unknown measures
    size_source: dict[str, str] = field(default_factory=dict)
    size_problems: dict[str, list] = field(default_factory=dict)  # PPD errors per size (comma instead of point …)
    ipp_zero_margin: bool = False  # IPP without PPD: the device allows margin 0 (borderless via media-col)
    _ppd: object = None

    # ------------------------------------------------------------------ #
    def defaults(self) -> dict[str, str]:
        """Default value of every option (installable hardware options excluded)."""
        return {k: o.default for k, o in self.options.items() if not o.installable}

    def sheet_for(self, values: dict[str, str]):
        """(width, height, imageable) for the currently selected paper size."""
        w, h, ia, _exact = self.sheet_info(values)
        return w, h, ia

    def sheet_info(self, values: dict[str, str]):
        """Like sheet_for, plus whether the size is really known (False = fallback A4). Randlos: ganzes Blatt."""
        w, h, ia, exact = self._sheet_info(values)
        if ia is not None and self.is_borderless(values):
            ia = None
        return w, h, ia, exact

    # ------------------------------------------------------------------ #
    # Borderless: depending on the driver its own paper variant ("A4 (randlos)", "A4.Borderless", "TA4"), its own
    # option (Gutenprint StpFullBleed, Canon "Randtyp" …) or – IPP without PPD – margin 0 in media-col.
    def _bl_cache(self) -> dict:
        return self.__dict__.setdefault("_bl", {})

    def _choice_size(self, ch) -> tuple | None:
        if ch.value in self.page_sizes:
            return self.page_sizes[ch.value]
        std = std_size(ch.value) or std_size(ch.text)
        return (std[0], std[1]) if std else None

    def borderless_sizes(self) -> dict:
        """{normal paper: borderless variant} – same size, the name/text says borderless or the printable area
        is the whole sheet while the normal size has a margin.
        """
        c = self._bl_cache()
        if "sizes" in c:
            return c["sizes"]
        out = {}
        key = self.roles.get("pagesize")
        opt = self.options.get(key) if key else None
        groups = {}
        for ch in opt.choices if opt else []:
            sz = self._choice_size(ch)
            if sz:
                groups.setdefault((round(min(sz)), round(max(sz))), []).append(ch)
        for chs in groups.values():
            if len(chs) < 2:
                continue

            def full(ch):
                ia, sz = self.imageable.get(ch.value), self._choice_size(ch)
                return bool(
                    ia and sz and ia[0] <= 0.5 and ia[1] <= 0.5 and ia[2] >= sz[0] - 0.5 and ia[3] >= sz[1] - 0.5
                )

            named = [
                ch
                for ch in chs
                if _BL_RX.search(ch.value) or _BL_RX.search(ch.text) or (std_size(ch.value) or (0, 0, False))[2]
            ]
            if not named:
                fulls = [ch for ch in chs if full(ch)]
                named = fulls if len(fulls) == 1 and len(chs) > 1 else []
            bases = [ch for ch in chs if ch not in named]
            for b in bases:
                if not named:
                    break
                # matching variant: same start of the name ("A4" -> "A4.Borderless"), otherwise the first
                pick = next(
                    (v for v in named if v.value.upper().lstrip("T").startswith(b.value.upper().split(".")[0])),
                    named[0],
                )
                out[b.value] = pick.value
        c["sizes"] = out
        return out

    def borderless_option(self) -> tuple | None:
        """Driver option of its own for borderless -> (key, value on, value off) or None."""
        c = self._bl_cache()
        if "opt" in c:
            return c["opt"]
        res = None
        pkey = self.roles.get("pagesize")
        for k, o in self.options.items():
            if o.installable or k == pkey or len(o.choices) < 2:
                continue
            if _BL_EXP_RX.search(k) or _BL_EXP_RX.search(o.text):
                continue
            if not (_BL_OPT_RX.search(k) or _BL_OPT_RX.search(o.text)):
                continue
            on = next((ch.value for ch in o.choices if _BL_ON_RX.search(ch.value) or _BL_ON_RX.search(ch.text)), None)
            off = next(
                (
                    ch.value
                    for ch in o.choices
                    if ch.value != on and (_BL_OFF_RX.search(ch.value) or _BL_OFF_RX.search(ch.text))
                ),
                None,
            )
            if on and not off and len(o.choices) == 2:
                off = next(ch.value for ch in o.choices if ch.value != on)
            if on and off:
                res = (k, on, off)
                break
        c["opt"] = res
        return res

    def borderless_expand_key(self) -> str | None:
        """Driver option for the expansion (how far the image is drawn beyond the sheet edge) – or None."""
        c = self._bl_cache()
        if "exp" not in c:
            c["exp"] = next(
                (
                    k
                    for k, o in self.options.items()
                    if not o.installable and len(o.choices) >= 2 and (_BL_EXP_RX.search(k) or _BL_EXP_RX.search(o.text))
                ),
                None,
            )
        return c["exp"]

    def borderless_how(self, values: dict | None = None) -> str:
        """How borderless works: "size" (paper variant), "option", "ipp" or "" (not at all / not for this paper)."""
        values = values or {}
        sizes = self.borderless_sizes()
        pkey = self.roles.get("pagesize")
        cur = values.get(pkey, self.options[pkey].default if pkey in self.options else None) if pkey else None
        if sizes and (cur in sizes or cur in sizes.values()):
            return "size"
        if self.borderless_option():
            return "option"
        if self.backend == "ipp" and self.ipp_zero_margin:
            return "ipp"
        return ""

    def can_borderless(self) -> bool:
        """Can the device print borderless at all (with any paper)?"""
        return bool(
            self.borderless_sizes() or self.borderless_option() or (self.backend == "ipp" and self.ipp_zero_margin)
        )

    def is_borderless(self, values: dict) -> bool:
        """Whether ``values`` select borderless printing (by paper variant, driver option or IPP margins)."""
        pkey = self.roles.get("pagesize")
        if pkey and values.get(pkey) in set(self.borderless_sizes().values()):
            return True
        opt = self.borderless_option()
        if opt and values.get(opt[0], self.options[opt[0]].default) == opt[1]:
            return True
        return self.backend == "ipp" and values.get(BORDERLESS_KEY) == "1"

    def set_borderless(self, values: dict, on: bool) -> tuple[dict, bool]:
        """Switch borderless on/off -> (new values, succeeded). If it is not possible for the chosen paper,
        everything stays as it is and succeeded = False.
        """
        out = dict(values)
        how = self.borderless_how(out)
        pkey = self.roles.get("pagesize")
        if how == "size":
            sizes = self.borderless_sizes()
            back = {v: k for k, v in sizes.items()}
            cur = out.get(pkey, self.options[pkey].default)
            if on and cur in sizes:
                out[pkey] = sizes[cur]
            elif not on and cur in back:
                out[pkey] = back[cur]
            return out, True
        if how == "option":
            k, von, voff = self.borderless_option()
            out[k] = von if on else voff
            return out, True
        if how == "ipp":
            if on:
                out[BORDERLESS_KEY] = "1"
            else:
                out.pop(BORDERLESS_KEY, None)
            return out, True
        return out, not on

    def _sheet_info(self, values: dict[str, str]):
        key = self.roles.get("pagesize")
        val = values.get(key) if key else None
        if self.backend == "win" and val is not None and not str(val).startswith(CUSTOM_PREFIX):
            cache = self.__dict__.setdefault("_win_ia", {})
            if val not in cache:
                try:
                    from .printers_win import imageable_for

                    cache[val] = imageable_for(self.name, values)
                except Exception:  # noqa: BLE001 – optional module
                    cache[val] = None
            if cache[val]:
                ia, (w, h) = cache[val]
                return w, h, ia, True
        if val is not None and val in self.page_sizes:
            w, h = self.page_sizes[val]
            return w, h, self.imageable.get(val), True
        if val is not None:
            std = std_size(val)
            if std is None and key in self.options:  # try via the display text ("DIN A3")
                txt = next((c.text for c in self.options[key].choices if c.value == val), "")
                std = std_size(txt.replace("DIN", "").strip())
            if std:
                w, h, borderless = std
                return w, h, (None if borderless else (12.0, 12.0, w - 12.0, h - 12.0)), True
        return 595.28, 841.89, None, False

    def conflicts(self, values: dict[str, str]) -> list[str]:
        """List of the options that collide according to UIConstraints (PPD only)."""
        if self.backend != "ppd" or self._ppd is None:
            return []
        ppd = self._ppd
        ppd.markDefaults()
        for k, v in values.items():
            if k in self.options:
                ppd.markOption(k, v)
        if ppd.conflicts() == 0:
            return []
        bad = []
        for k in self.options:
            opt = ppd.findOption(k)
            if opt is not None and getattr(opt, "conflicted", False):
                bad.append(k)
        return bad

    def job_options(self, values: dict[str, str]) -> dict[str, str]:
        """Complete, deterministic set of options for the job.

        ALL driver options are sent (not only changed ones), so that
        neither ~/.cups/lpoptions nor later queue changes can interfere.
        """
        out = {}
        for k, opt in self.options.items():
            if opt.installable or k in SKIP_KEYS:
                continue
            v = values.get(k, opt.default)
            if v is not None and v != "":
                out[k] = str(v)
        if self.backend == "ipp" and values.get(BORDERLESS_KEY) == "1":
            sz = self.page_sizes.get(out.get("media", ""))
            if sz:  # borderless: size + margin 0 as media-col (replaces media …)
                parts = [
                    f"media-size={{x-dimension={round(sz[0] / 72 * 2540)} y-dimension={round(sz[1] / 72 * 2540)}}}"
                ]
                parts += [f"media-{e}-margin=0" for e in ("top", "bottom", "left", "right")]
                for k in ("media-source", "media-type"):
                    if out.get(k):
                        parts.append(f"{k}={out.pop(k)}")
                out.pop("media", None)
                out["media-col"] = "{" + " ".join(parts) + "}"
        return out


# --------------------------------------------------------------------------- #
BORDERLESS_KEY = "__borderless__"  # IPP without PPD: borderless (becomes media-col in job_options)
_BL_RX = re.compile(
    r"borderless|randlos|full\s*-?bleed|sans\s*marges?|sin\s*bordes|senza\s*bordi|keret\s*n[ée]lk|"
    r"ohne\s*rand|no\s*margins?|margin\s*-?less|\(bl\)|\.bl\b|_bl\b",
    re.I,
)
_BL_OPT_RX = re.compile(r"borderless|randlos|full\s*-?bleed|margin\s*-?type|randtyp|ohne\s*rand", re.I)
_BL_EXP_RX = re.compile(r"expan|extension|erweiterung|[üu]berstand|overspray|amount\s*of\s*ext|bleed\s*amount", re.I)
_BL_ON_RX = re.compile(r"^(true|on|yes|1)$|borderless|randlos|full\s*-?bleed|ohne\s*rand|no\s*margin", re.I)
_BL_OFF_RX = re.compile(r"^(false|off|no|0|none|normal|standard)$|bordered|with\s*margin|mit\s*rand|^border$", re.I)
COLOR_OFF_KEY = "__driver_color_off__"  # job value "1": switch the driver's own colour adjustment off (this job)
FEED_SWAP_KEY = "__feed_swap__"  # job value "1" (Windows): hand a roll page over as landscape (width ↔ length)
FEED_SWAP_SETTING = "win_feed_swap"  # user setting: printers whose device lays the portrait roll page wrong
PRERASTER_KEY = "__preraster__"  # job value "<dpi>" / "0": render the pages to pictures before sending
MEDIA_SOURCE_KEY = "__media_source__"  # job value: IPP media-source of the roll (direct route only)
PLAN_KIND_KEY = "__plan_kind__"  # job value: plan | poster (direct route: plans rastered without smoothing)
PRERASTER_DPI = (150, 300, 600)
PRERASTER_SETTING = "print_preraster"  # user setting: {printer: dpi} (0 = off) – set in the print windows


def _dpi(v) -> int | None:
    return int(v) if isinstance(v, int) and not isinstance(v, bool) and (v == 0 or v in PRERASTER_DPI) else None


GRAY_RX = re.compile(r"gray|grey|grau|mono|black|schwarz|^k$|kgray", re.I)


def wants_gray(caps, values: dict) -> bool:
    """Does the job ask for greyscale (the driver's colour option set to a grey/mono choice)?"""
    key = (getattr(caps, "roles", None) or {}).get("color")
    if not key or key not in (values or {}):
        return False
    v = str(values[key])
    opt = (getattr(caps, "options", None) or {}).get(key)
    texts = [v]
    if opt is not None:
        texts += [c.text for c in getattr(opt, "choices", []) if str(c.value) == v]
    return any(GRAY_RX.search(t or "") for t in texts)


def preraster_admin(cfg: dict | None, printer: str) -> int:
    """Administration: resolution jobs for this printer are pre-rasterised with (0 = off)."""
    return _dpi((((cfg or {}).get("printers") or {}).get(printer) or {}).get("preraster", 0)) or 0


def preraster_user(printer: str) -> int | None:
    """The choice made in a print window for this printer (None = none, the administration applies)."""
    from .l10n import load_settings

    return _dpi((load_settings().get(PRERASTER_SETTING) or {}).get(printer))


def set_preraster_user(printer: str, dpi: int | None):
    """Remember the pre-rasterising for this printer (None: back to the administration's setting)."""
    from .l10n import load_settings, save_settings

    d = load_settings()
    cur = dict(d.get(PRERASTER_SETTING) or {})
    if dpi is None:
        cur.pop(printer, None)
    else:
        cur[printer] = int(dpi)
    d[PRERASTER_SETTING] = cur
    save_settings(d)


def preraster_default(cfg: dict | None, printer: str) -> int:
    """Resolution jobs for this printer are pre-rasterised with (0 = off): print window choice, else administration."""
    u = preraster_user(printer)
    return u if u is not None else preraster_admin(cfg, printer)


def feed_swap(printer: str) -> bool:
    """Windows: does this printer get roll pages as landscape (its device turned the portrait page the wrong way)?"""
    from .l10n import load_settings

    return printer in (load_settings().get(FEED_SWAP_SETTING) or [])


def set_feed_swap(printer: str, on: bool):
    """Remember per printer whether roll pages go to the driver as landscape."""
    from .l10n import load_settings, save_settings

    d = load_settings()
    cur = [p for p in (d.get(FEED_SWAP_SETTING) or []) if p != printer]
    if on:
        cur.append(printer)
    d[FEED_SWAP_SETTING] = sorted(cur)
    save_settings(d)


_CO_KEY_RX = re.compile(
    r"colou?r\s*-?(correct|match|adjust|manag|enhanc)|farb(anpass|korrektur|management|abgleich)|^(icm|cms)\b|"
    r"colormanagement|colorcorrection|colormatching",
    re.I,
)
_CO_VAL_RX = re.compile(  # clearly "off" (first choice)
    r"^(off|aus|disabled?)$|uncorrected|\braw\b|no\s*colou?r\s*(adjust|correct|match)|keine\s*farb|ohne\s*farb|"
    r"application|anwendung|^app\b",
    re.I,
)
_CO_WEAK_RX = re.compile(r"^(none|no|false|keine?)$", re.I)  # only if the text does not say "default"
_CO_DEFAULT_RX = re.compile(r"default|standard|auto", re.I)


def color_off_option(caps) -> tuple[str, str] | None:
    """How the driver's own colour adjustment is switched off for one job: (keyword, value) of the driver option,
    ("ICM", "none") on Windows (DEVMODE dmICMMethod) – None if the driver has no such option."""
    if caps is None or caps.backend == "pdf":
        return None
    if caps.backend == "win":
        return ("ICM", "none")
    for k, opt in caps.options.items():
        if opt.installable or "model" in k.lower() or k.lower() in ("print-color-mode", "colormodel"):
            continue
        if not (_CO_KEY_RX.search(k) or _CO_KEY_RX.search(opt.text or "")):
            continue
        for ch in opt.choices:
            if _CO_VAL_RX.search(ch.value) or _CO_VAL_RX.search(ch.text or ""):
                return (k, ch.value)
        for ch in opt.choices:
            if _CO_WEAK_RX.search(ch.value) and not _CO_DEFAULT_RX.search(ch.text or ""):
                return (k, ch.value)
    return None


PDF_TARGET = "__pdf__"
PDF_DOC_SIZE = "DOC"  # "Save as PDF": sheet = size of the first selected page
PDF_SIZES = ["A0", "A1", "A2", "A3", "A4", "A5", "A6", "A3+", "SRA4", "SRA3", "SRA2", "LETTER", "LEGAL", "TABLOID"]


def pdf_target_info() -> PrinterInfo:
    """The pseudo printer "Save as PDF"."""
    return PrinterInfo(
        name=PDF_TARGET,
        info=tr("Als PDF speichern (Farben unverändert)"),
        location="",
        model="Passermark",
        state=3,
        state_message="",
        is_default=False,
    )


def pdf_caps() -> PrinterCaps:
    """Virtual printer: the imposed result as a PDF file – without colour conversion, as vectors."""
    caps = PrinterCaps(name=PDF_TARGET, backend="pdf")
    choices = [Choice(PDF_DOC_SIZE, tr("Wie Dokument (erste gewählte Seite)"))]
    for n in PDF_SIZES:
        w, h, _b = std_size(n)
        label = {"LETTER": "Letter", "LEGAL": "Legal", "TABLOID": "Tabloid"}.get(n, n)
        choices.append(Choice(n, f"{label} ({w / 72 * 25.4:.0f} × {h / 72 * 25.4:.0f} mm)"))
        caps.page_sizes[n] = (w, h)
        caps.imageable[n] = (0.0, 0.0, w, h)  # no printer margin
    caps.options["PageSize"] = Option("PageSize", tr("Papierformat"), tr("Allgemein"), choices, PDF_DOC_SIZE)
    caps.groups.append(("pdf", tr("Allgemein"), ["PageSize"]))
    caps.roles["pagesize"] = "PageSize"
    return caps


# --------------------------------------------------------------------------- #
# custom sizes (created by the user, stored permanently)
# --------------------------------------------------------------------------- #
CUSTOM_PREFIX = "Custom."
_MMPT = 72.0 / 25.4


def custom_value(w_mm: float, h_mm: float) -> str:
    """Paper value as in CUPS/PPD: Custom.85x55mm (width × height)."""
    return f"{CUSTOM_PREFIX}{w_mm:g}x{h_mm:g}mm"


def parse_custom(val) -> tuple[float, float] | None:
    """Parse a custom size value ``Custom.WxHmm`` into ``(width, height)`` in mm; None if it is not one."""
    m = re.fullmatch(r"Custom\.([0-9.]+)x([0-9.]+)mm", str(val or ""))
    if not m:
        return None
    try:
        w, h = float(m.group(1)), float(m.group(2))
    except ValueError:
        return None
    return (w, h) if w > 0 and h > 0 else None


def load_custom_sizes() -> list[dict]:
    """[{"name": …, "w": mm, "h": mm}] from the user settings."""
    from . import l10n

    out = []
    for e in l10n.load_settings().get("custom_sizes", []) or []:
        try:
            w, h = float(e["w"]), float(e["h"])
            if w > 0 and h > 0:
                out.append({"name": str(e.get("name") or "").strip() or f"{w:g} × {h:g} mm", "w": w, "h": h})
        except (KeyError, TypeError, ValueError):
            continue
    return out


def save_custom_sizes(sizes: list[dict]) -> None:
    """Store the user's custom paper sizes."""
    from . import l10n

    st = l10n.load_settings()
    st["custom_sizes"] = [{"name": e["name"], "w": float(e["w"]), "h": float(e["h"])} for e in sizes]
    l10n.save_settings(st)


def apply_custom_sizes(caps: PrinterCaps, sizes: list[dict] | None = None) -> None:
    """Hook custom sizes into "Save as PDF" (replacing previous ones).
    Custom paper sizes are for PDF export only – devices reject them
    (no fallback to a standard size on some printers, e.g. Canon).
    """
    if caps.backend != "pdf":
        return  # devices get no ★ sizes
    sizes = load_custom_sizes() if sizes is None else sizes
    key = caps.roles.get("pagesize")
    if not key or key not in caps.options:
        return
    opt = caps.options[key]
    opt.choices = [c for c in opt.choices if not str(c.value).startswith(CUSTOM_PREFIX)]
    for k in [k for k in caps.page_sizes if str(k).startswith(CUSTOM_PREFIX)]:
        caps.page_sizes.pop(k, None)
        caps.imageable.pop(k, None)
    # take the printer margins from the standard size (the driver often does not know custom sizes in advance)
    margins = None
    if caps.backend != "pdf":
        ref = opt.default if opt.default in caps.imageable else next(iter(caps.imageable), None)
        if ref is not None and ref in caps.page_sizes:
            W, H = caps.page_sizes[ref]
            left, b, r, t = caps.imageable[ref]
            margins = (left, b, W - r, H - t)
        else:
            margins = (12.0, 12.0, 12.0, 12.0)
    for e in sizes:
        v = custom_value(e["w"], e["h"])
        w, h = e["w"] * _MMPT, e["h"] * _MMPT
        opt.choices.append(Choice(v, f"★ {e['name']} ({e['w']:g} × {e['h']:g} mm)"))
        caps.page_sizes[v] = (w, h)
        if margins is None:
            caps.imageable[v] = (0.0, 0.0, w, h)
        else:
            ml, mb, mr, mt = margins
            caps.imageable[v] = (ml, mb, w - mr, h - mt)


def _conn():
    if cups is None:
        raise RuntimeError(tr("pycups ist nicht installiert (Paket python3-cups)."))
    return cups.Connection()


def list_printers() -> list[PrinterInfo]:
    """All printers known to CUPS, sorted by name."""
    c = _conn()
    default = c.getDefault()
    out = []
    for name, a in sorted(c.getPrinters().items()):
        out.append(
            PrinterInfo(
                name=name,
                info=a.get("printer-info", "") or name,
                location=a.get("printer-location", ""),
                model=a.get("printer-make-and-model", ""),
                state=int(a.get("printer-state", 0)),
                state_message=a.get("printer-state-message", ""),
                is_default=(name == default),
                uri=a.get("device-uri", ""),
            )
        )
    return out


def load_caps(name: str) -> PrinterCaps:
    """Read the capabilities of printer ``name`` from its PPD, or over IPP if it has none (driverless)."""
    c = _conn()
    try:
        ppd_file = c.getPPD(name)
    except Exception:  # noqa: BLE001 – printer/driver query: works without the value
        ppd_file = None
    if ppd_file:
        try:
            return _caps_from_ppd(name, ppd_file)
        finally:
            try:
                os.unlink(ppd_file)
            except OSError:
                pass
    return _caps_from_ipp(name, c)


# --------------------------------------------------------------------------- #
# PPD
# --------------------------------------------------------------------------- #
def fill_page_sizes(
    caps: PrinterCaps, opt: Option, dims: dict, areas: dict, code: dict | None = None, problems: dict | None = None
) -> None:
    """Measures for every paper size of the driver – always from the printer itself first:
    1. driver (*PaperDimension or what the backend reports)         -> "driver"
    2. PostScript code of the PPD (<</PageSize[w h]>>)               -> "code"
    3. in the name or display text ("10 x 15 cm", "Custom.225x320mm") -> "text"
    4. built-in table (SRA4, DIN A4, JIS B4 …)                       -> "table"
    Printable area: from the driver; for measures not from the driver: borderless = whole sheet, otherwise the
    margins the printer has for its other sizes (median), otherwise 12 pt.
    """
    code, problems = code or {}, problems or {}
    margins = []
    for v, (left, b, r, t) in areas.items():
        if v in dims:
            w, h = dims[v]
            margins.append((left, b, w - r, h - t))
    med = None
    if margins:
        med = tuple(sorted(m[i] for m in margins)[len(margins) // 2] for i in range(4))
    for ch in opt.choices:
        v = ch.value
        if problems.get(v):
            caps.size_problems[v] = list(problems[v])
        size, src = dims.get(v), "driver"
        if size is None and v in code:
            size, src = code[v], "code"
        std = None
        if size is None:
            pt = papersizes.size_from_text(v) or papersizes.size_from_text(ch.text)
            if pt:
                size, src = pt, "text"
        if size is None:
            std = std_size(v) or std_size(ch.text)
            if std:
                size, src = (std[0], std[1]), "table"
        if size is None:
            continue
        w, h = size
        caps.page_sizes[v] = (w, h)
        caps.size_source[v] = src
        if v in areas:
            caps.imageable[v] = areas[v]
            continue
        if src == "driver":  # the driver names the size but no area: open as before
            continue
        borderless = (std or std_size(v) or std_size(ch.text) or (0, 0, False))[2] or bool(
            re.search(r"borderless|randlos|full\s*bleed", ch.text, re.I)
        )
        if borderless:
            caps.imageable[v] = (0.0, 0.0, w, h)
        else:
            left, b, r, t = med or (12.0, 12.0, 12.0, 12.0)
            if w - left - r > 36 and h - b - t > 36:
                caps.imageable[v] = (left, b, w - r, h - t)


def find_paper(caps: PrinterCaps, w: float, h: float, tol: float = 2 * 72 / 25.4) -> str | None:
    """Paper size of the driver for w × h pt (both orientations, tolerance 2 mm) – sizes without borderless/special
    variants preferred, otherwise the shortest name. None = none.
    """
    key = caps.roles.get("pagesize")
    if not key or key not in caps.options:
        return None
    vals = {c.value for c in caps.options[key].choices}
    hits = [
        v
        for v, (pw, ph) in caps.page_sizes.items()
        if v in vals and ((abs(pw - w) <= tol and abs(ph - h) <= tol) or (abs(pw - h) <= tol and abs(ph - w) <= tol))
    ]
    if not hits:
        return None
    plain = [
        v
        for v in hits
        if not re.search(r"borderless|fullbleed|full.bleed|randlos|\.", v, re.I)
        and not (v[:1] == "T" and v[1:] in hits)
    ]
    return sorted(plain or hits, key=lambda v: (len(v), v))[0]


def size_note(caps: PrinterCaps, values: dict, label: str = "") -> str:
    """Warning for the print dialog if the measures of the chosen paper size are missing, imprecise or the PPD
    has errors – with the PPD lines that fix it (pt, decimal point). "" = all fine.
    "Save as PDF" with "as document" deliberately has no fixed size – no warning.
    """
    key = caps.roles.get("pagesize")
    value = values.get(key) if key else None
    if value is None or (caps.backend == "pdf" and value == PDF_DOC_SIZE):
        return ""
    label = label or str(value)
    probs = caps.size_problems.get(value) or []
    src = caps.size_source.get(value)
    if not caps.sheet_info(values)[3]:
        msg = tr("⚠ Maße für Papierformat „{0}“ unbekannt – A4 angenommen. Bitte Treiber/PPD prüfen.").format(label)
        if caps.backend == "ppd":
            msg += "\n" + tr("In der PPD fehlt z. B.: {0}").format(
                f'*PaperDimension {value}/{value}: "<{tr("Breite")}> <{tr("Höhe")}>" (pt)'
            )
        return msg
    if not probs and src not in ("text", "table"):
        return ""
    w, h, _ia, _ok = caps.sheet_info(values)
    parts = list(probs)
    if src in ("text", "table"):
        parts.append(
            tr("Maße für „{0}“ ({1:.1f} × {2:.1f} mm) nicht vom Treiber, sondern aus {3}").format(
                label,
                w / papersizes.PT,
                h / papersizes.PT,
                tr("dem Namen") if src == "text" else tr("der eingebauten Formattabelle"),
            )
        )
    msg = "⚠ " + "; ".join(parts) + "."
    if caps.backend == "ppd":
        msg += "\n" + tr("Für die PPD:") + "\n" + ppd_lines(value, w, h, caps.imageable.get(value))
    return msg


def _walk_groups(groups, prefix=""):
    for g in groups:
        yield g, prefix
        yield from _walk_groups(getattr(g, "subgroups", []) or [], prefix + g.text + " / ")


def _caps_from_ppd(name: str, ppd_file: str) -> PrinterCaps:
    ppd = cups.PPD(ppd_file)
    try:
        ppd.localize()
    except Exception:  # noqa: BLE001 – printer/driver query: works without the value
        pass
    caps = PrinterCaps(name=name, backend="ppd", _ppd=ppd)
    for g, prefix in _walk_groups(ppd.optionGroups):
        keys = []
        installable = g.name == INSTALLABLE_GROUP
        for o in g.options:
            if o.keyword in SKIP_KEYS:
                continue
            choices = [
                Choice(ch["choice"], i18n.choice_text(o.keyword, ch["choice"], ch.get("text") or "", o.text or ""))
                for ch in o.choices
            ]
            if not choices:
                continue
            default = o.defchoice or choices[0].value
            caps.options[o.keyword] = Option(
                o.keyword,
                i18n.option_text(o.keyword, o.text or o.keyword),
                prefix + (i18n.option_text(g.name, g.text) if g.text else g.name),
                choices,
                default,
                installable,
            )
            keys.append(o.keyword)
        if keys:
            caps.groups.append((g.name, prefix + (g.text or g.name), keys))

    info = parse_ppd_sizes(ppd_file)
    dims, areas = dict(info["dims"]), dict(info["areas"])
    ps = caps.options.get("PageSize")
    if ps:
        for ch in ps.choices:  # pycups sometimes knows more (included files)
            if ch.value not in dims:
                try:
                    dim = ppd.findAttr("PaperDimension", ch.value)
                    w, h = (float(v) for v in dim.value.replace(",", ".").split()[:2])
                    dims[ch.value] = (w, h)
                except Exception:  # noqa: BLE001 – printer/driver query: works without the value
                    pass
            if ch.value not in areas:
                try:
                    ia = ppd.findAttr("ImageableArea", ch.value)
                    areas[ch.value] = tuple(float(v) for v in ia.value.replace(",", ".").split()[:4])
                except Exception:  # noqa: BLE001 – printer/driver query: works without the value
                    pass
        fill_page_sizes(caps, ps, dims, areas, info["code"], info["problems"])
    _assign_roles(caps)
    return caps


# --------------------------------------------------------------------------- #
# IPP (without PPD)
# --------------------------------------------------------------------------- #
_MEDIA_RE = re.compile(r"_(\d+(?:\.\d+)?)x(\d+(?:\.\d+)?)(mm|in)$")


def _media_size(name: str):
    m = _MEDIA_RE.search(name)
    if not m:
        return None
    w, h, unit = float(m.group(1)), float(m.group(2)), m.group(3)
    f = 72.0 if unit == "in" else 72.0 / 25.4
    return w * f, h * f


def _as_list(v):
    if v is None:
        return []
    return list(v) if isinstance(v, (list, tuple)) else [v]


def _caps_from_ipp(name: str, c) -> PrinterCaps:
    want = [
        "media-supported",
        "media-default",
        "media-source-supported",
        "media-source-default",
        "media-type-supported",
        "media-type-default",
        "sides-supported",
        "sides-default",
        "print-color-mode-supported",
        "print-color-mode-default",
        "print-quality-supported",
        "print-quality-default",
        "output-bin-supported",
        "output-bin-default",
        "finishings-supported",
        "finishings-default",
        "media-bottom-margin-supported",
        "media-left-margin-supported",
        "media-right-margin-supported",
        "media-top-margin-supported",
    ]
    a = c.getPrinterAttributes(name, requested_attributes=want)
    caps = PrinterCaps(name=name, backend="ipp")

    def add(key, text, labels=None):
        sup = [str(v) for v in _as_list(a.get(f"{key}-supported"))]
        if not sup:
            return
        dflt = _as_list(a.get(f"{key}-default"))
        dflt = str(dflt[0]) if dflt else sup[0]
        choices = [Choice(v, (labels or {}).get(v, v)) for v in sup]
        caps.options[key] = Option(key, text, tr("Allgemein"), choices, dflt)

    add("media", tr("Papierformat"))
    add("media-source", tr("Papierzufuhr"))
    add("media-type", tr("Medientyp"))
    add(
        "sides",
        tr("Beidseitig"),
        {
            "one-sided": tr("Einseitig"),
            "two-sided-long-edge": tr("Beidseitig, lange Kante"),
            "two-sided-short-edge": tr("Beidseitig, kurze Kante"),
        },
    )
    add(
        "print-color-mode",
        tr("Farbmodus"),
        {"color": tr("Farbe"), "monochrome": tr("Graustufen"), "auto": tr("Automatisch")},
    )
    add("print-quality", tr("Qualität"), {k: tr(v) for k, v in IPP_QUALITY.items()})
    add("output-bin", tr("Ausgabefach"))
    add("finishings", tr("Endverarbeitung"), {k: tr(v) for k, v in IPP_FINISHINGS.items()})
    caps.groups.append(("ipp", tr("Allgemein"), list(caps.options)))

    def margin(k):
        vals = [int(v) for v in _as_list(a.get(f"media-{k}-margin-supported"))]
        return min(vals) * 72.0 / 2540.0 if vals else 0.0

    mb, ml, mr, mt = margin("bottom"), margin("left"), margin("right"), margin("top")
    caps.ipp_zero_margin = all(
        0 in [int(v) for v in _as_list(a.get(f"media-{k}-margin-supported"))]
        for k in ("bottom", "left", "right", "top")
    )
    for ch in caps.options.get("media", Option("", "", "", [], "")).choices:
        sz, src = _media_size(ch.value), "driver"  # PWG name: iso_a4_210x297mm
        if not sz:  # otherwise: name/text ("Custom.225x320mm", "A4" …)
            sz, src = papersizes.size_from_text(ch.value) or papersizes.size_from_text(ch.text), "text"
        if not sz:
            std = std_size(ch.value) or std_size(ch.text)
            sz, src = ((std[0], std[1]) if std else None), "table"
        if sz:
            w, h = sz
            caps.page_sizes[ch.value] = (w, h)
            caps.size_source[ch.value] = src
            caps.imageable[ch.value] = (ml, mb, w - mr, h - mt)
    _assign_roles(caps)
    return caps


# --------------------------------------------------------------------------- #
# finishing: (role, pattern) – the order matters (saddle stitch before stapling)
FINISH_ROLES = [
    ("saddle", re.compile(r"saddle|sattel|booklet|broschür", re.I)),
    ("staple", re.compile(r"stapl|heft", re.I)),
    ("punch", re.compile(r"punch|loch", re.I)),
    ("fold", re.compile(r"fold|falz", re.I)),
    ("trim", re.compile(r"trim|beschnitt|schneid", re.I)),
    ("stacker", re.compile(r"stacker|stapler|offset|versatz", re.I)),
]


def _assign_roles(caps: PrinterCaps):
    for role, cands in ROLE_KEYS.items():
        for k in cands:
            if k in caps.options and not caps.options[k].installable:
                caps.roles[role] = k
                break
        else:
            rx = ROLE_TEXT.get(role)
            if rx:
                for k, o in caps.options.items():
                    if not o.installable and k not in caps.roles.values() and rx.search(o.text):
                        caps.roles[role] = k
                        break
    for role, rx in FINISH_ROLES:
        for k, o in caps.options.items():
            if o.installable or k in caps.roles.values() or len(o.choices) < 2:
                continue
            if rx.search(k) or rx.search(o.text):
                caps.roles[role] = k
                break


def submit(printer: str, path: str, title: str, options: dict[str, str]) -> int:
    """Send the job. Afterwards the file is spooled by CUPS and can be removed."""
    return _conn().printFile(printer, path, title, options)


# --------------------------------------------------------------------------- #
# Windows: same interface, different backend (see printers_win.py)
# --------------------------------------------------------------------------- #
if sys.platform == "win32":
    from . import printers_win as _win  # noqa: E402

    list_printers = _win.list_printers  # type: ignore[assignment]  # noqa: F811
    load_caps = _win.load_caps  # type: ignore[assignment]  # noqa: F811
