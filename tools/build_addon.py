#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Pack an add-on folder as an installable ZIP for "Zusatzinhalte … → Aus Datei installieren …".

    python3 tools/build_addon.py addons/geraete/epson-t7700 [--out dist]

Writes ``passermark-addon-<id>-<version>.zip`` (the folder with addon.json at the top, without tests/ and caches)
and ``….zip.sha256`` next to it. The description is checked as Passermark checks it when installing. Not needed
for the normal way: Passermark fetches add-ons from the branch main itself (pdfdruck/addons.py).
"""

from __future__ import annotations

import argparse
import hashlib
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def build(folder: str, out_dir: str) -> str:
    """Pack ``folder`` -> path of the ZIP (sha256 file next to it)."""
    sys.path.insert(0, ROOT)
    from pdfdruck import addons

    m = addons.read_manifest(folder)
    if os.path.basename(os.path.normpath(folder)) != m.id:
        raise addons.AddonError(f"folder name must be the id ({m.id})")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, f"passermark-addon-{m.id}-{m.version}.zip")
    files = []
    for root, dirs, names in os.walk(folder):
        dirs[:] = sorted(d for d in dirs if d not in addons.SKIP_PARTS and not d.startswith("."))
        for n in sorted(names):
            full = os.path.join(root, n)
            rel = os.path.relpath(full, folder).replace(os.sep, "/")
            if addons._skip(rel):
                continue
            if os.path.islink(full) or not addons.safe_name(rel):
                raise addons.AddonError(f"file not allowed in an add-on: {rel}")
            files.append((full, rel))
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        for full, rel in files:
            info = zipfile.ZipInfo(rel, date_time=(2026, 1, 1, 0, 0, 0))  # same content -> same ZIP
            info.compress_type = zipfile.ZIP_DEFLATED
            with open(full, "rb") as f:
                zf.writestr(info, f.read())
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    with open(path + ".sha256", "w", encoding="utf-8") as f:
        f.write(f"{h.hexdigest()}  {os.path.basename(path)}\n")
    return path


def main(argv=None) -> int:
    """Command line."""
    ap = argparse.ArgumentParser(description="Pack a Passermark add-on folder as ZIP + .sha256")
    ap.add_argument("folder")
    ap.add_argument("--out", default=os.path.join(ROOT, "dist"))
    a = ap.parse_args(argv)
    try:
        path = build(a.folder, a.out)
    except Exception as e:  # noqa: BLE001 – one clear line for the command line
        print(f"error: {e}", file=sys.stderr)
        return 1
    print(path)
    print(path + ".sha256")
    return 0


if __name__ == "__main__":
    sys.exit(main())
