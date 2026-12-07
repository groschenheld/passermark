# -*- mode: python ; coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# PyInstaller recipe for Passermark (Windows). Run via windows/build.ps1.
import os
from PyInstaller.utils.hooks import collect_data_files, collect_dynamic_libs, collect_submodules

root = os.path.abspath(os.path.join(SPECPATH, ".."))
datas = [(os.path.join(root, "pdfdruck", "gui", "passermark.svg"), "pdfdruck/gui"),
         (os.path.join(root, "LICENSE"), "."), (os.path.join(root, "README.md"), "."),
         (os.path.join(root, "pdfdruck", "docs"), "pdfdruck/docs"),
         (os.path.join(root, "pdfdruck", "gui", "svgicons"), "pdfdruck/gui/svgicons"),
         (os.path.join(root, "pdfdruck", "gui", "fonts"), "pdfdruck/gui/fonts")]
datas += collect_data_files("pypdfium2") + collect_data_files("pypdfium2_raw") + collect_data_files("reportlab")
binaries = collect_dynamic_libs("pypdfium2_raw") + collect_dynamic_libs("pikepdf")
RL = collect_submodules("reportlab.graphics.barcode") + ["reportlab.graphics.renderPDF"]  # Barcodes (loaded dynamically)
LANGS = ["pdfdruck.lang.en", "pdfdruck.lang.hu", "pdfdruck.lang.es", "pdfdruck.lang.fr"]

# add-ons (pdfdruck/addons.py) are not part of the build: the standard library modules they may use must be in it
ADDON_STDLIB = ["http.client", "ssl", "socket", "struct", "itertools", "getpass", "tempfile", "urllib.parse",
                "urllib.request", "json", "zipfile", "hashlib", "fnmatch", "csv", "datetime", "math", "statistics",
                "xml.etree.ElementTree", "concurrent.futures", "selectors", "base64", "binascii", "uuid"]
HIDDEN = ["win32print", "win32gui", "win32con", "win32event", "win32process", "pywintypes",
          "win32com", "win32com.client", "win32com.shell", "pythoncom", "winreg",
          "PySide6.QtSvg", "PySide6.QtNetwork", "pillow_heif", "img2pdf", "pikepdf", "numpy", "scipy", "contourpy", *RL, *LANGS,
          "pdfdruck.renderproc", "pdfdruck.gui.renderclient", "pdfdruck.editops", "pdfdruck.pagegeom",
          "pdfdruck.gui.stallwatch", "pdfdruck.fastipc", "pdfdruck.workflow", "pdfdruck.docinfo",
          "pdfdruck.printcli", "pdfdruck.session", "pdfdruck.watch", "pdfdruck.conditions", "pdfdruck.printlog", "pdfdruck.papersizes", "pdfdruck.colorlab", "pdfdruck.gui.softproofdialog", "pdfdruck.gui.measuredialog", "pdfdruck.gui.materialtab", "pdfdruck.usercolor", "pdfdruck.colorcheck", "pdfdruck.pressexport", "pdfdruck.gui.colorpanel", "pdfdruck.gui.pressdialog", "pdfdruck.gui.materialsdialog", "pdfdruck.fontlib", "pdfdruck.pdflayers", "pdfdruck.pdfutil", "pdfdruck.updates", "pdfdruck.addons", "pdfdruck.gui.addondialog", "pdfdruck.pwgraster", *ADDON_STDLIB]   # Render-/Analyse-Prozess (passermark-cli render-server), Ruckler-Protokoll
a = Analysis([os.path.join(SPECPATH, "launcher.py")], pathex=[root], binaries=binaries, datas=datas,
             hiddenimports=HIDDEN, excludes=["cups", "tkinter"], noarchive=False)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="passermark", console=False,
          icon=os.path.join(SPECPATH, "passermark.ico"), version=None)
# CLI: separate console EXE in the same folder (shared libraries)
b = Analysis([os.path.join(SPECPATH, "cli_launcher.py")], pathex=[root], binaries=binaries, datas=datas,
             hiddenimports=HIDDEN, excludes=["cups", "tkinter"],
             noarchive=False)
pyz_cli = PYZ(b.pure)
exe_cli = EXE(pyz_cli, b.scripts, [], exclude_binaries=True, name="passermark-cli", console=True,
              icon=os.path.join(SPECPATH, "passermark.ico"), version=None)
coll = COLLECT(exe, a.binaries, a.datas, exe_cli, b.binaries, b.datas, name="passermark")
