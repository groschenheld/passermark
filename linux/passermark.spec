# -*- mode: python ; coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# PyInstaller recipe for Passermark (Linux / AppImage). Run via linux/build-appimage.sh.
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

# root helper + validation rules as plain files (used by "--admin-helper" when running as AppImage)
datas += [(os.path.join(root, "admin", "passermark-admin"), "admin"),
          (os.path.join(root, "pdfdruck", "cfgvalidate.py"), "pdfdruck")]
# add-ons (pdfdruck/addons.py) are not part of the build: the standard library modules they may use must be in it
ADDON_STDLIB = ["http.client", "ssl", "socket", "struct", "itertools", "getpass", "tempfile", "urllib.parse",
                "urllib.request", "json", "zipfile", "hashlib", "fnmatch", "csv", "datetime", "math", "statistics",
                "xml.etree.ElementTree", "concurrent.futures", "selectors", "base64", "binascii", "uuid"]
a = Analysis([os.path.join(root, "windows", "launcher.py")], pathex=[root], binaries=binaries, datas=datas,
             hiddenimports=["cups", "PySide6.QtSvg", "PySide6.QtNetwork", "PySide6.QtDBus", "pillow_heif", "img2pdf",
                            "pikepdf", "numpy", "scipy", "contourpy", *RL, *LANGS,
                            "pdfdruck.renderproc", "pdfdruck.gui.renderclient", "pdfdruck.editops",
                            "pdfdruck.pagegeom", "pdfdruck.gui.stallwatch", "pdfdruck.fastipc",
                            "pdfdruck.workflow", "pdfdruck.docinfo", "pdfdruck.printcli",
                            "pdfdruck.session", "pdfdruck.watch", "pdfdruck.conditions", "pdfdruck.printlog", "pdfdruck.papersizes", "pdfdruck.colorlab", "pdfdruck.gui.softproofdialog", "pdfdruck.gui.measuredialog", "pdfdruck.gui.materialtab", "pdfdruck.usercolor", "pdfdruck.colorcheck", "pdfdruck.pressexport", "pdfdruck.gui.colorpanel", "pdfdruck.gui.pressdialog", "pdfdruck.gui.materialsdialog", "pdfdruck.fontlib", "pdfdruck.pdflayers", "pdfdruck.pdfutil", "pdfdruck.updates", "pdfdruck.addons", "pdfdruck.gui.addondialog", "pdfdruck.pwgraster", *ADDON_STDLIB],     # Render-/Analyse-Prozess, Ruckler-Protokoll
             excludes=["tkinter", "win32print", "win32gui"], noarchive=False)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="passermark", console=False)
coll = COLLECT(exe, a.binaries, a.datas, name="passermark")
