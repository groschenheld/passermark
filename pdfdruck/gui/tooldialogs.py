# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Small tool dialogs that make a new document: *Rastern …* and *RGB pflegen …* (Werkzeuge, menus).

Both run as a background job (core.JOBS "raster" / "rgbcare"); the result opens as a new, unsaved document – look
at it, check it, then print or save it.
"""

from __future__ import annotations

from PySide6.QtWidgets import QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFormLayout, QLabel, QVBoxLayout

from ..l10n import tr
from . import theme

RASTER_DPI = (150, 300, 600)


def _hint(text: str) -> QLabel:
    lbl = QLabel(text)
    lbl.setWordWrap(True)
    lbl.setStyleSheet(f"color: {theme.MUTED};")
    return lbl


def _buttons(dlg: QDialog, ok_text: str) -> QDialogButtonBox:
    bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
    bb.button(QDialogButtonBox.StandardButton.Ok).setText(ok_text)
    bb.accepted.connect(dlg.accept)
    bb.rejected.connect(dlg.reject)
    return bb


class RasterDialog(QDialog):
    """Tool *Rastern …*: every page becomes a picture – for devices that choke on many vectors."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("Rastern"))
        v = QVBoxLayout(self)
        v.addWidget(
            _hint(
                tr(
                    "Jede Seite wird zu einem Bild mit fester Auflösung – als neues Dokument zum Ansehen und Prüfen. "
                    "Hilft Druckern, die an CAD-Plänen mit zehntausenden Vektoren, Schraffuren oder Transparenzen "
                    "lange rechnen oder abbrechen. Text und Linien sind danach nicht mehr bearbeitbar, die Datei wird "
                    "größer, die Farben sind die der Bildschirmdarstellung."
                )
            )
        )
        f = QFormLayout()
        self.cmb_dpi = QComboBox()
        for d in RASTER_DPI:
            self.cmb_dpi.addItem(tr("{0} dpi").format(d), d)
        self.cmb_dpi.setCurrentIndex(1)
        f.addRow(tr("Auflösung:"), self.cmb_dpi)
        self.chk_gray = QCheckBox(tr("Nur Graustufen"))
        self.chk_crisp = QCheckBox(tr("Harte Kanten (ohne Glättung – für Pläne)"))
        f.addRow("", self.chk_gray)
        f.addRow("", self.chk_crisp)
        v.addLayout(f)
        v.addWidget(_buttons(self, tr("Rastern")))

    def settings(self) -> dict:
        """For core.JOBS["raster"]."""
        return {
            "dpi": int(self.cmb_dpi.currentData() or 300),
            "gray": self.chk_gray.isChecked(),
            "crisp": self.chk_crisp.isChecked(),
        }


class RgbCareDialog(QDialog):
    """Tool *RGB pflegen …*: RGB stays RGB – only what a RIP would otherwise guess or stumble over is made clear."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("RGB pflegen"))
        v = QVBoxLayout(self)
        v.addWidget(
            _hint(
                tr(
                    "Nichts wird nach CMYK umgerechnet – RGB bleibt RGB, wie es die meisten RIPs erwarten. Es wird nur "
                    "eindeutig gemacht, was der RIP sonst raten müsste. Ergebnis als neues Dokument."
                )
            )
        )
        self.chk_tag = QCheckBox(tr("RGB ohne Profil als sRGB kennzeichnen (Farbwerte bleiben gleich)"))
        self.chk_gray = QCheckBox(tr("Neutrales Grau und Schwarz aus RGB als echtes Grau (druckt nur mit Schwarz)"))
        self.chk_prof = QCheckBox(tr("Kaputte, doppelte und ICC-v4-Profile bereinigen"))
        for c in (self.chk_tag, self.chk_gray, self.chk_prof):
            c.setChecked(True)
            v.addWidget(c)
        v.addWidget(
            _hint(
                tr(
                    "Die Kennzeichnung wirkt dort, wo das PDF selbst beim Gerät ankommt (RIP, Hotfolder, Direktdruck). "
                    "Über den Windows-Treiber rastert Passermark selbst – dort zählt die RGB-Einstellung im Treiber."
                )
            )
        )
        v.addWidget(_buttons(self, tr("Ausführen")))

    def settings(self) -> dict:
        """For core.JOBS["rgbcare"]."""
        return {
            "tag": self.chk_tag.isChecked(),
            "gray": self.chk_gray.isChecked(),
            "profiles": self.chk_prof.isChecked(),
        }
