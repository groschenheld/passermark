# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""ArgyllCMS for the strip test charts (1.21.6): targen, printtarg, chartread.

* **Patch set:** Passermark's own structured part (grey wedge, ramps of the three channels, red/green/blue) plus an
  even spread from ``targen``, all in targen's .ti1 – so printtarg and chartread get a file they know.
* **Layout:** ``printtarg`` for the chosen instrument (patch size, strip length, strip labels, random order so the
  instrument finds the patch edges) as TIFF; Passermark wraps the pages into one PDF in device values (no profile,
  lossless).
* **Measuring:** ``chartread`` in a terminal window – it asks for keys and guides strip by strip. A small script
  writes its exit code into a file Passermark watches. Patch by patch (``-p``) for instruments without strip mode,
  resume (``-r``) after an interruption.
"""

from __future__ import annotations

import datetime
import glob
import math
import os
import re
import shlex
import shutil
import subprocess
import zlib

from .l10n import tr

BASE = "testsatz"
PAPERS = {"A4": (210.0, 297.0), "A3": (297.0, 420.0), "Letter": (215.9, 279.4)}
MAX_PIXELS = 60_000_000  # per page; large roll charts get a lower resolution (patches are ≥ 6 mm)

# structured part (device values 0–255) and targen's spread on top: quick ≈ 250 / full ≈ 950 patches (colour)
SIZES = {
    "quick": {"grey": range(0, 241, 15), "ramp": range(0, 241, 20), "sec": range(0, 193, 64), "fill": 180, "k": 50},
    "full": {"grey": range(0, 249, 8), "ramp": range(0, 249, 8), "sec": range(0, 225, 32), "fill": 800, "k": 100},
}

INSTRUMENTS = [  # when printtarg's help cannot be read
    ("i1", "i1Pro"),
    ("CM", "ColorMunki"),
    ("41", "DTP41"),
    ("51", "DTP51"),
    ("20", "DTP20"),
    ("22", "DTP22"),
    ("SS", "SpectroScan"),
]


# --------------------------------------------------------------------------- #
# programs
# --------------------------------------------------------------------------- #
SETTINGS_KEY = "argyll_dir"  # user setting: the folder chosen in the calibration window


def _exe(name: str) -> str:
    return name + (".exe" if os.name == "nt" else "")


def in_dir(folder: str, name: str) -> str | None:
    """The program in this folder or its "bin" subfolder, or None."""
    if not folder:
        return None
    for sub in ("", "bin"):
        p = os.path.join(folder, sub, _exe(name))
        if os.path.isfile(p):
            return p
    return None


def chosen_dir() -> str:
    """The ArgyllCMS folder chosen by hand ("" = search)."""
    try:
        from .l10n import load_settings

        return str(load_settings().get(SETTINGS_KEY, "") or "")
    except Exception:  # noqa: BLE001 – no settings: search
        return ""


def set_dir(folder: str, names=("targen", "printtarg", "chartread", "spotread")) -> list[str]:
    """Remember the ArgyllCMS folder (its "bin" is found too) -> the programs missing there (empty = fine).
    Nothing is saved if none of them is there. "" forgets the folder."""
    from .l10n import load_settings, save_settings

    miss = [n for n in names if not in_dir(folder, n)] if folder else []
    if folder and len(miss) == len(names):
        return miss
    st = dict(load_settings())
    if folder:
        st[SETTINGS_KEY] = folder
    else:
        st.pop(SETTINGS_KEY, None)
    save_settings(st)
    return miss


def tool(name: str) -> str | None:
    """Path of an ArgyllCMS program (targen, printtarg, chartread, spotread …) or None: the folder chosen by hand
    first, then the usual places and PATH."""
    from . import platform as _platform

    exe = _exe(name)
    env = os.environ.get("PASSERMARK_ARGYLL_BIN")
    if env:
        p = os.path.join(env, exe)
        return p if os.path.isfile(p) else None
    p = in_dir(chosen_dir(), name)
    if p:
        return p
    p = _platform.find_program([name], [rf"Argyll*\bin\{exe}", rf"ArgyllCMS\bin\{exe}"])
    if p:
        return p
    if _platform.IS_WIN:
        for root in ("C:\\", os.path.expanduser("~")):
            hits = sorted(glob.glob(os.path.join(root, "Argyll*", "bin", exe)), reverse=True)
            if hits:
                return hits[0]
    return shutil.which(name)


def where() -> str:
    """The folder ArgyllCMS is used from ("" = not found)."""
    p = tool("chartread") or tool("targen") or tool("spotread")
    return os.path.dirname(p) if p else ""


def missing(names=("targen", "printtarg", "chartread")) -> list[str]:
    """The programs of ArgyllCMS that are not found."""
    return [n for n in names if not tool(n)]


def _quiet() -> dict:
    """Windows: no console window flashing up for targen/printtarg."""
    return {"creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0)} if os.name == "nt" else {}


def parse_instruments(text: str) -> list[tuple[str, str]]:
    """Instrument codes from printtarg's help: [("i1", "i1Pro"), …] (the ``-i`` block: "20 = DTP20, …")."""
    out, inside = [], False
    for ln in (text or "").splitlines():
        s = ln.strip()
        if re.match(r"-i\b", s):
            inside = True
            continue
        if inside and s.startswith("-"):
            break
        if inside:
            for code, name in re.findall(r"\b([0-9A-Za-z]{1,4})\s*=\s*([^,]+?)\s*(?=,|$)", s):
                if code not in (c for c, _n in out):
                    out.append((code, name.strip()))
    return out


def instruments() -> list[tuple[str, str]]:
    """Instruments printtarg can lay out a chart for (from its help), i1Pro first."""
    exe = tool("printtarg")
    found = []
    if exe:
        try:
            r = subprocess.run([exe], capture_output=True, text=True, timeout=15, errors="replace", **_quiet())
            found = parse_instruments(r.stdout + r.stderr)
        except (OSError, subprocess.SubprocessError):
            found = []
    found = found or list(INSTRUMENTS)
    return sorted(found, key=lambda x: (x[0] != "i1", x[0] != "CM"))


def _run(args: list, cwd: str, what: str, timeout: int = 900):
    try:
        r = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=timeout, errors="replace", **_quiet())
    except (OSError, subprocess.SubprocessError) as e:
        raise RuntimeError(tr("{0} ließ sich nicht ausführen: {1}").format(what, e)) from e
    if r.returncode != 0:
        tail = "\n".join((r.stderr or r.stdout or "").strip().splitlines()[-6:])
        raise RuntimeError(tr("{0} meldet einen Fehler:\n{1}").format(what, tail))
    return r


# --------------------------------------------------------------------------- #
# patch set (.ti1)
# --------------------------------------------------------------------------- #
def structured(gray: bool, size: str = "quick") -> list[tuple]:
    """Passermark's own patches (device values 0–255): grey wedge, channel ramps, red/green/blue."""
    s = SIZES.get(size, SIZES["quick"])
    if gray:
        n = s["k"]
        return [(v,) for v in sorted({round(i * 252 / (n - 1)) for i in range(n)})]
    out = [(v, v, v) for v in s["grey"]]
    for v in s["ramp"]:
        out += [(v, 255, 255), (255, v, 255), (255, 255, v)]
    for v in s["sec"]:
        out += [(255, v, v), (v, 255, v), (v, v, 255)]
    return list(dict.fromkeys(out))


_M = ((0.4360747, 0.3850649, 0.1430804), (0.2225045, 0.7168786, 0.0606169), (0.0139322, 0.0971045, 0.7141733))


def estimate_xyz(dev) -> tuple:
    """Rough XYZ (D50, Y 0–100) of device values as sRGB – only chartread's plausibility check uses it."""
    rgb = dev * 3 if len(dev) == 1 else dev

    def lin(v):
        c = v / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (lin(v) for v in rgb)
    return tuple(round(100 * (m[0] * r + m[1] * g + m[2] * b), 4) for m in _M)


def first_table(text: str) -> tuple[list, list]:
    """Fields and rows of the first CGATS table."""
    fields, rows, mode = [], [], ""
    for raw in (text or "").splitlines():
        line = raw.strip()
        u = line.upper()
        if u.startswith("BEGIN_DATA_FORMAT"):
            mode = "fmt"
        elif u.startswith("END_DATA_FORMAT"):
            mode = ""
        elif u.startswith("BEGIN_DATA"):
            mode = "data"
        elif u.startswith("END_DATA"):
            break
        elif mode == "fmt":
            fields += [p.strip('"').upper() for p in line.split()]
        elif mode == "data" and line and not line.startswith("#"):
            rows.append([p.strip('"') for p in re.findall(r'"[^"]*"|\S+', line)])
    return fields, rows


def device_fields(fields: list) -> list:
    """The fields that carry device values (RGB_R …, GRAY_… ) – not ids, places or measurements."""
    skip = ("XYZ_", "LAB_", "SPEC_", "STDEV", "D_", "XYY_")
    return [f for f in fields if f not in ("SAMPLE_ID", "SAMPLE_LOC", "SAMPLE_NAME") and not f.startswith(skip)]


def dev_of(pcts) -> tuple:
    """Device values in % (Argyll) -> 0–255."""
    return tuple(max(0, min(255, round(float(v) * 2.55))) for v in pcts)


def extend_ti1(text: str, extra: list) -> str:
    """targen's .ti1 with Passermark's patches added to the first table (those not in it already)."""
    lines = text.splitlines()
    fields, rows = first_table(text)
    if "SAMPLE_ID" not in fields:
        raise RuntimeError(tr("targen hat keine brauchbare Datei geschrieben."))
    devf = device_fields(fields)
    di = [fields.index(f) for f in devf]
    have = {dev_of(r[i] for i in di) for r in rows if len(r) >= len(fields)}
    try:
        next_id = max(int(float(r[fields.index("SAMPLE_ID")])) for r in rows) + 1
    except ValueError:
        next_id = len(rows) + 1
    new = []
    for dev in extra:
        if tuple(dev) in have or len(dev) != len(devf):
            continue
        have.add(tuple(dev))
        xyz = estimate_xyz(dev)
        vals = []
        for f in fields:
            if f == "SAMPLE_ID":
                vals.append(str(next_id))
            elif f in devf:
                vals.append(f"{dev[devf.index(f)] / 2.55:.4f}")
            elif f.startswith("XYZ_"):
                vals.append(f"{xyz['XYZ'.index(f[-1])]:.4f}")
            else:
                vals.append("0")
        new.append(" ".join(vals))
        next_id += 1
    out, mode, done = [], "", False
    count = len(rows) + len(new)
    for ln in lines:
        u = ln.strip().upper()
        if not done and u.startswith("NUMBER_OF_SETS"):
            ln = f"NUMBER_OF_SETS {count}"
        if not done and u.startswith("BEGIN_DATA") and not u.startswith("BEGIN_DATA_FORMAT"):
            mode = "data"
        elif mode == "data" and u.startswith("END_DATA"):
            out += new
            mode, done = "", True
        out.append(ln)
    return "\n".join(out) + "\n"


def make_patch_set(workdir: str, gray: bool, size: str = "quick") -> str:
    """targen's even spread plus Passermark's structured patches -> text of workdir/testsatz.ti1."""
    exe = tool("targen")
    if not exe:
        raise RuntimeError(tr("ArgyllCMS (targen) nicht gefunden."))
    s = SIZES.get(size, SIZES["quick"])
    # -d2 print RGB / -d0 print grey; grey: no wedge of targen's own (-s0), Passermark's comes on top
    args = ["-d0", "-e4", "-s0", "-f0"] if gray else ["-d2", "-e4", f"-f{s['fill']}"]
    _run([exe, *args, BASE], workdir, "targen")
    path = os.path.join(workdir, BASE + ".ti1")
    with open(path, encoding="utf-8", errors="replace") as f:
        text = extend_ti1(f.read(), structured(gray, size))
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return text


# --------------------------------------------------------------------------- #
# layout (printtarg) and the PDF
# --------------------------------------------------------------------------- #
def paper_mm(paper: str) -> tuple[float, float]:
    """Paper size in mm: A4, A3, Letter or "WIDTHxLENGTH" (mm)."""
    if paper in PAPERS:
        return PAPERS[paper]
    m = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*x\s*(\d+(?:\.\d+)?)\s*", str(paper or ""))
    if not m:
        raise ValueError(tr("Papiergröße „{0}“ unbekannt.").format(paper))
    return float(m.group(1)), float(m.group(2))


def resolution(paper: str) -> int:
    """TIFF resolution for printtarg: 300 dpi, less for large roll charts (pixels per page ≤ MAX_PIXELS)."""
    w, h = paper_mm(paper)
    dpi = math.sqrt(MAX_PIXELS / ((w / 25.4) * (h / 25.4)))
    return int(max(100, min(300, dpi)))


def tiffs_to_pdf(paths: list, out: str, dpi: int) -> int:
    """The TIFF pages as one PDF: device values (DeviceRGB/Gray/CMYK), Flate – nothing converted. -> pages."""
    import pikepdf
    from PIL import Image

    pdf = pikepdf.new()
    for p in paths:
        with Image.open(p) as im:
            if im.mode not in ("RGB", "L", "CMYK"):
                im = im.convert("L" if im.mode in ("1", "I;16", "I") else "RGB")
            space = {"RGB": "/DeviceRGB", "L": "/DeviceGray", "CMYK": "/DeviceCMYK"}[im.mode]
            res = im.info.get("dpi") or (dpi, dpi)
            rx = float(res[0] or dpi) if isinstance(res, tuple) else float(dpi)
            ry = float(res[1] or dpi) if isinstance(res, tuple) else float(dpi)
            w, h = im.size
            data = zlib.compress(im.tobytes(), 6)
        img = pikepdf.Stream(pdf, data)
        img.Type, img.Subtype = pikepdf.Name.XObject, pikepdf.Name.Image
        img.Width, img.Height, img.BitsPerComponent = w, h, 8
        img.ColorSpace = pikepdf.Name(space)
        img.Filter = pikepdf.Name.FlateDecode
        img.Interpolate = False
        pw, ph = w * 72.0 / rx, h * 72.0 / ry
        page = pikepdf.Dictionary(
            Type=pikepdf.Name.Page,
            MediaBox=[0, 0, round(pw, 3), round(ph, 3)],
            Resources=pikepdf.Dictionary(XObject=pikepdf.Dictionary(Im0=img)),
            Contents=pikepdf.Stream(pdf, f"q {pw:.3f} 0 0 {ph:.3f} 0 0 cm /Im0 Do Q".encode()),
        )
        pdf.pages.append(pikepdf.Page(page))
    pdf.docinfo["/Title"] = tr("Passermark-Testsatz")
    pdf.save(out)
    return len(paths)


def locations(ti2: str) -> dict:
    """{SAMPLE_ID: SAMPLE_LOC} from printtarg's .ti2 ("A1", "B12" … = strip and patch)."""
    fields, rows = first_table(ti2)
    if "SAMPLE_ID" not in fields or "SAMPLE_LOC" not in fields:
        return {}
    i, j = fields.index("SAMPLE_ID"), fields.index("SAMPLE_LOC")
    return {r[i]: r[j] for r in rows if len(r) > max(i, j)}


def strips(ti2: str) -> int:
    """Number of strips (passes) on the chart."""
    return len({re.match(r"[A-Za-z]*", loc).group(0) for loc in locations(ti2).values()})


def layout(workdir: str, instrument: str, paper: str, pdf_out: str) -> dict:
    """printtarg for this instrument and paper -> {"ti2", "pages", "dpi"}; the chart as PDF in ``pdf_out``."""
    exe = tool("printtarg")
    if not exe:
        raise RuntimeError(tr("ArgyllCMS (printtarg) nicht gefunden."))
    w, h = paper_mm(paper)
    page = paper if paper in PAPERS else f"{w:g}x{h:g}"
    dpi = resolution(paper)
    for old in glob.glob(os.path.join(workdir, BASE + "*.tif")):
        os.remove(old)
    _run([exe, f"-i{instrument}", f"-p{page}", f"-t{dpi}", BASE], workdir, "printtarg")
    tifs = sorted(glob.glob(os.path.join(workdir, BASE + "*.tif")))
    if not tifs:
        raise RuntimeError(tr("printtarg hat kein Bild geschrieben."))
    with open(os.path.join(workdir, BASE + ".ti2"), encoding="utf-8", errors="replace") as f:
        ti2 = f.read()
    pages = tiffs_to_pdf(tifs, pdf_out, dpi)
    return {"ti2": ti2, "pages": pages, "dpi": dpi}


def make_chart(workdir: str, gray: bool, size: str, instrument: str, paper: str, pdf_out: str) -> dict:
    """Patch set + layout -> the chart entry kept with the print condition (without the PDF itself)."""
    os.makedirs(workdir, exist_ok=True)
    for old in glob.glob(os.path.join(workdir, BASE + ".*")):
        os.remove(old)
    ti1 = make_patch_set(workdir, gray, size)
    lay = layout(workdir, instrument, paper, pdf_out)
    return {
        "ti1": ti1,
        "ti2": lay["ti2"],
        "size": size,
        "instrument": instrument,
        "paper": paper,
        "pages": lay["pages"],
        "strips": strips(lay["ti2"]),
        "patches": len(first_table(ti1)[1]),
        "created": datetime.date.today().isoformat(),
    }


# --------------------------------------------------------------------------- #
# measuring (chartread in a terminal window)
# --------------------------------------------------------------------------- #
_TERMINALS = (  # program, arguments before the command
    ("konsole", ["-e"]),
    ("gnome-terminal", ["--"]),
    ("xfce4-terminal", ["-x"]),
    ("mate-terminal", ["-x"]),
    ("kitty", []),
    ("alacritty", ["-e"]),
    ("foot", []),
    ("wezterm", ["start", "--"]),
    ("xterm", ["-e"]),
    ("x-terminal-emulator", ["-e"]),
)


def terminal(cmd: list, which=shutil.which) -> list | None:
    """The command in a terminal window (Linux): $TERMINAL if known, else the first one found."""
    order = list(_TERMINALS)
    want = os.path.basename(os.environ.get("TERMINAL", ""))
    order.sort(key=lambda t: t[0] != want)
    for name, pre in order:
        exe = which(name)
        if exe:
            return [exe, *pre, *cmd]
    return None


def chartread_args(port: int = 1, patch_mode: bool = False, resume: bool = False) -> list:
    """chartread's arguments: instrument port, patch by patch, resume; then the chart's base name."""
    return [f"-c{int(port)}"] + (["-p"] if patch_mode else []) + (["-r"] if resume else []) + [BASE]


def _host_env() -> dict:
    return {k: v for k, v in os.environ.items() if not k.startswith(("LD_", "PYTHON", "QT_", "APPIMAGE", "APPDIR"))}


def script(workdir: str, exe: str, args: list, win: bool = False) -> str:
    """The script the terminal runs: chartread, then its exit code into ``fertig`` (atomically), wait for a key."""
    head = tr("Passermark – Testsatz messen (ArgyllCMS chartread)")
    tail = tr("Fertig – Taste drücken schließt das Fenster.")
    if win:
        return "\r\n".join(
            [
                "@echo off",
                "chcp 65001 >nul",
                f'cd /d "{workdir}"',
                f"echo {head}",
                "echo.",
                subprocess.list2cmdline([exe, *args]),
                '>"fertig.tmp" echo %errorlevel%',
                'move /y "fertig.tmp" "fertig" >nul',
                "echo.",
                f"echo {tail}",
                "pause >nul",
                "",
            ]
        )
    q = shlex.quote
    return "\n".join(
        [
            "#!/bin/sh",
            f"cd {q(workdir)} || exit 1",
            f"echo {q(head)}",
            "echo",
            " ".join(q(a) for a in [exe, *args]),
            "echo $? > fertig.tmp && mv fertig.tmp fertig",
            "echo",
            f"printf '%s ' {q(tail)}",
            "read _x",
            "",
        ]
    )


def start_measuring(workdir: str, ti2: str, port: int = 1, patch_mode: bool = False, resume: bool = False) -> str:
    """Write the chart's .ti2 and start chartread in a terminal window -> path of the file it writes when done."""
    from . import platform as _platform

    exe = tool("chartread")
    if not exe:
        raise RuntimeError(tr("ArgyllCMS (chartread) nicht gefunden."))
    os.makedirs(workdir, exist_ok=True)
    with open(os.path.join(workdir, BASE + ".ti2"), "w", encoding="utf-8", newline="\n") as f:
        f.write(ti2)
    ti3 = os.path.join(workdir, BASE + ".ti3")
    resume = resume and os.path.exists(ti3)
    if not resume and os.path.exists(ti3):
        os.remove(ti3)
    done = os.path.join(workdir, "fertig")
    for p in (done, done + ".tmp"):
        if os.path.exists(p):
            os.remove(p)
    args = chartread_args(port, patch_mode, resume)
    if _platform.IS_WIN:
        bat = os.path.join(workdir, "messen.cmd")
        with open(bat, "w", encoding="utf-8", newline="") as f:
            f.write(script(workdir, exe, args, win=True))
        subprocess.Popen(  # noqa: S603 – own script, own folder
            ["cmd", "/c", bat], cwd=workdir, creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0)
        )
        return done
    sh = os.path.join(workdir, "messen.sh")
    with open(sh, "w", encoding="utf-8", newline="\n") as f:
        f.write(script(workdir, exe, args))
    cmd = terminal(["sh", sh])
    if not cmd:
        raise RuntimeError(
            tr("Kein Terminalprogramm gefunden. Selbst ausführen, dann die Messdatei laden:\n{0}").format(
                f"cd {shlex.quote(workdir)} && " + " ".join(shlex.quote(a) for a in [exe, *args])
            )
        )
    subprocess.Popen(cmd, cwd=workdir, env=_host_env(), start_new_session=True)  # noqa: S603
    return done


def finished(done: str) -> int | None:
    """chartread's exit code once it has ended, None while it runs."""
    try:
        with open(done, encoding="utf-8", errors="replace") as f:
            return int((f.read().strip() or "1").split()[0])
    except FileNotFoundError:
        return None
    except (OSError, ValueError):
        return 1


def measured(workdir: str) -> str | None:
    """Text of chartread's result (.ti3) or None."""
    try:
        with open(os.path.join(workdir, BASE + ".ti3"), encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return None
