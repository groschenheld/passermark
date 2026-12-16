# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
"""Imitation of ArgyllCMS targen, printtarg and chartread for the tests (python3 fake_argyll.py <tool> args …).

* targen: a .ti1 with white patches and an even spread (fixed seed), plus a second table as the real one writes.
* printtarg: .ti2 with SAMPLE_LOC (strips of 20: A1 … A20, B1 …) and TIFF pages with the patches in device values.
* chartread: reads the .ti2 and writes a .ti3 with XYZ of a simulated device (sRGB, darker by FAKE_GAMMA).
"""

import os
import random
import sys

FIELDS_RGB = ["RGB_R", "RGB_G", "RGB_B"]
PER_STRIP = 20
PER_PAGE = 120


def _table(text, n=0):
    fields, rows, mode, k = [], [], "", -1
    for line in text.splitlines():
        u = line.strip().upper()
        if u.startswith("BEGIN_DATA_FORMAT"):
            mode, k = "fmt", k + 1
        elif u.startswith("END_DATA_FORMAT"):
            mode = ""
        elif u.startswith("BEGIN_DATA"):
            mode = "data"
        elif u.startswith("END_DATA"):
            mode = ""
        elif k == n and mode == "fmt":
            fields += line.split()
        elif k == n and mode == "data" and line.strip():
            rows.append(line.split())
    return fields, rows


def _xyz(dev, gamma=1.0):
    rgb = dev * 3 if len(dev) == 1 else dev

    def lin(v):
        c = v / 100.0
        c = c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
        return c**gamma

    r, g, b = (lin(v) for v in rgb)
    m = ((0.4360747, 0.3850649, 0.1430804), (0.2225045, 0.7168786, 0.0606169), (0.0139322, 0.0971045, 0.7141733))
    return [100 * (a * r + b_ * g + c * b) for a, b_, c in m]


def targen(args):
    base = args[-1]
    gray = "-d0" in args
    fill = int(next(a[2:] for a in args if a.startswith("-f")))
    rnd = random.Random(7)
    fields = ["GRAY_G"] if gray else FIELDS_RGB
    rows = [[100.0] * len(fields) for _ in range(4)]
    while len(rows) < fill:
        rows.append([round(rnd.uniform(0, 100), 2) for _ in fields])
    out = ["CTI1   ", "", 'DESCRIPTOR "Argyll Calibration Target chart information 1"', 'ORIGINATOR "Argyll targen"']
    out += ['KEYWORD "COLOR_REP"', f'COLOR_REP "{"GRAY" if gray else "RGB"}"', ""]
    out += [f"NUMBER_OF_FIELDS {len(fields) + 4}", "BEGIN_DATA_FORMAT"]
    out += ["SAMPLE_ID " + " ".join(fields) + " XYZ_X XYZ_Y XYZ_Z ", "END_DATA_FORMAT", ""]
    out += [f"NUMBER_OF_SETS {len(rows)}", "BEGIN_DATA"]
    for i, r in enumerate(rows, 1):
        out.append(f"{i} " + " ".join(f"{v:.2f}" for v in r) + " " + " ".join(f"{v:.4f}" for v in _xyz(r)) + " ")
    out += ["END_DATA", "", "CTI1   ", "", 'DESCRIPTOR "Argyll Calibration Target chart information 1"']
    out += ['KEYWORD "DENSITY_EXTREME_VALUES"', 'DENSITY_EXTREME_VALUES "1"', "", "NUMBER_OF_FIELDS 2"]
    out += ["BEGIN_DATA_FORMAT", "INDEX " + fields[0], "END_DATA_FORMAT", "", "NUMBER_OF_SETS 1", "BEGIN_DATA"]
    out += ["0 100.00", "END_DATA", ""]
    with open(base + ".ti1", "w") as f:
        f.write("\n".join(out))


def printtarg(args):
    from PIL import Image, ImageDraw

    base = args[-1]
    assert any(a.startswith("-i") for a in args) and any(a.startswith("-p") for a in args), args
    dpi = int(next(a[2:] for a in args if a.startswith("-t")))
    with open(base + ".ti1") as f:
        fields, rows = _table(f.read())
    devf = [x for x in fields if x not in ("SAMPLE_ID",) and not x.startswith("XYZ_")]
    di = [fields.index(x) for x in devf]
    order = list(range(len(rows)))
    random.Random(3).shuffle(order)  # printtarg mixes the patches
    loc, out = {}, []
    for n, i in enumerate(order):
        loc[i] = f"{chr(ord('A') + n // PER_STRIP)}{n % PER_STRIP + 1}"
    out = ["CTI2   ", "", 'DESCRIPTOR "Argyll Calibration Target chart information 2"', 'KEYWORD "STEPS_IN_PASS"']
    out += [f'STEPS_IN_PASS "{PER_STRIP}"', "", f"NUMBER_OF_FIELDS {len(devf) + 5}", "BEGIN_DATA_FORMAT"]
    out += ["SAMPLE_ID SAMPLE_LOC " + " ".join(devf) + " XYZ_X XYZ_Y XYZ_Z", "END_DATA_FORMAT", ""]
    out += [f"NUMBER_OF_SETS {len(rows)}", "BEGIN_DATA"]
    for i, r in enumerate(rows):
        out.append(f'{r[0]} "{loc[i]}" ' + " ".join(r[k] for k in di) + " " + " ".join(r[-3:]))
    out += ["END_DATA", ""]
    with open(base + ".ti2", "w") as f:
        f.write("\n".join(out))
    px = round(10 / 25.4 * dpi)  # 10 mm patches
    pages = [order[k : k + PER_PAGE] for k in range(0, len(order), PER_PAGE)]
    for p, idx in enumerate(pages, 1):
        im = Image.new("RGB" if len(devf) == 3 else "L", (round(210 / 25.4 * dpi), round(297 / 25.4 * dpi)), "white")
        d = ImageDraw.Draw(im)
        for n, i in enumerate(idx):
            col, row = divmod(n, PER_STRIP)
            vals = tuple(round(float(rows[i][k]) * 2.55) for k in di)
            x, y = px + col * px * 2, px + row * px
            d.rectangle([x, y, x + px - 1, y + px - 1], fill=vals if len(vals) == 3 else vals[0])
        name = f"{base}.tif" if len(pages) == 1 else f"{base}_{p:02d}.tif"
        im.save(name, dpi=(dpi, dpi))


def chartread(args):
    base = args[-1]
    gamma = float(os.environ.get("FAKE_GAMMA", "1.0"))
    with open(base + ".ti2") as f:
        fields, rows = _table(f.read())
    devf = [x for x in fields if x not in ("SAMPLE_ID", "SAMPLE_LOC") and not x.startswith("XYZ_")]
    di = [fields.index(x) for x in devf]
    print("Ready to read strip pass A")
    out = ["CTI3   ", "", 'DESCRIPTOR "Argyll Calibration Target chart information 3"', "NUMBER_OF_FIELDS 7"]
    out += ["BEGIN_DATA_FORMAT", "SAMPLE_ID SAMPLE_LOC " + " ".join(devf) + " XYZ_X XYZ_Y XYZ_Z", "END_DATA_FORMAT"]
    out += [f"NUMBER_OF_SETS {len(rows)}", "BEGIN_DATA"]
    for r in rows:
        dev = [float(r[k]) for k in di]
        out.append(
            f"{r[0]} {r[1]} " + " ".join(r[k] for k in di) + " " + " ".join(f"{v:.4f}" for v in _xyz(dev, gamma))
        )
    out += ["END_DATA", ""]
    with open(base + ".ti3", "w") as f:
        f.write("\n".join(out))


if __name__ == "__main__":
    {"targen": targen, "printtarg": printtarg, "chartread": chartread}[sys.argv[1]](sys.argv[2:])
