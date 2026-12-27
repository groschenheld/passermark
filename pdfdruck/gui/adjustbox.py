# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Quick adjustment for one print (1.21.5, calib.py): brightness, contrast, colour temperature.

Used in the print dialog and in plan/poster printing. The values add to the fine correction of the print condition
(device + material + colour/grey) and are reset after printing. "Für dieses Material speichern" keeps the sum as the
new fine correction. Only active where Passermark makes the pixels itself – otherwise the reason is shown.
"""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QGridLayout, QLabel, QPushButton, QSizePolicy, QSpinBox, QVBoxLayout, QWidget

from .. import calib
from ..l10n import tr


def short(v: dict, gray: bool = False) -> str:
    """ "H +5 · K −3 · T +10" – only what is not 0."""
    v = calib.values(v)
    names = (("brightness", tr("H")), ("contrast", tr("K"))) + (() if gray else (("temperature", tr("T")),))
    out = [f"{n} {v[k]:+g}".replace("-", "−") for k, n in names if abs(v[k]) > 1e-9]
    return " · ".join(out)


class AdjustBox(QWidget):
    """Three small number fields plus a save button and a line saying what applies."""

    changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.cond = None
        self.cfg = None
        self.possible = False
        self.printer = ""
        self.no_cond = ""
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        # grids, not rows: the print dialog lays rows (QHBoxLayout) and forms out anew by width (common.restack) –
        # this box keeps one width, otherwise both swing back and forth (window flickering, preview rendered again
        # and again; 1.21.6)
        g1 = QGridLayout()
        g1.setContentsMargins(0, 0, 0, 0)
        self.spins = {}
        for col, (key, text, tip) in enumerate(
            (
                ("brightness", tr("Helligkeit"), tr("+ heller, − dunkler (Papierweiß und Vollschwarz bleiben)")),
                ("contrast", tr("Kontrast"), tr("+ steiler, − flacher")),
                (
                    "temperature",
                    tr("Temperatur"),
                    tr("+ wärmer (mehr Rot), − kälter (mehr Blau); bei Graustufen ohne Wirkung"),
                ),
            )
        ):
            sp = QSpinBox()
            sp.setRange(-calib.LIMIT, calib.LIMIT)
            sp.setPrefix(text + " ")
            sp.setToolTip(tip)
            sp.valueChanged.connect(lambda _v: self._changed())
            g1.addWidget(sp, 0, col)
            g1.setColumnStretch(col, 1)
            self.spins[key] = sp
        v.addLayout(g1)
        g2 = QGridLayout()
        g2.setContentsMargins(0, 0, 0, 0)
        self.btn_save = QPushButton(tr("Für dieses Material speichern"))
        self.btn_save.setToolTip(
            tr(
                "Übernimmt die Werte als Feinkorrektur für Drucker + Material + Farbe/Graustufen – gilt dann bei "
                "jedem Druck darauf, auch für die anderen am Gerät."
            )
        )
        self.btn_save.clicked.connect(self._save)
        g2.addWidget(self.btn_save, 0, 0)
        self.btn_reset = QPushButton(tr("Feinkorrektur löschen"))
        self.btn_reset.clicked.connect(self._clear)
        g2.addWidget(self.btn_reset, 0, 1)
        self.btn_calib = QPushButton(tr("Kalibrieren …"))
        self.btn_calib.setToolTip(tr("Testsatz drucken und messen – für diese Druckbedingung (Farbe → Kalibrieren …)"))
        self.btn_calib.clicked.connect(self._calibrate)
        g2.addWidget(self.btn_calib, 1, 0)
        g2.setColumnStretch(0, 1)
        g2.setColumnStretch(1, 1)
        v.addLayout(g2)
        self.lbl = QLabel()
        self.lbl.setWordWrap(True)
        # the text never sets the width (long folder paths): it wraps to whatever the box has
        self.lbl.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.lbl.setMinimumWidth(1)
        v.addWidget(self.lbl)
        self.set_context(None, False, "")

    # ------------------------------------------------------------------ #
    def quick(self) -> dict:
        """The quick adjustment of this print (0 where nothing is set or it cannot work)."""
        if not self.possible:
            return calib.values({})
        return {k: float(sp.value()) for k, sp in self.spins.items()}

    def reset(self):
        """Back to 0 (after printing): the quick adjustment is never remembered."""
        for sp in self.spins.values():
            sp.blockSignals(True)
            sp.setValue(0)
            sp.blockSignals(False)
        self._show()

    def set_context(self, cond, possible: bool, reason: str, cfg=None, printer: str = "", no_cond: str = ""):
        """cond: calib.Condition or None (no material known); possible: Passermark makes the pixels on this way.
        printer: for "Kalibrieren …" without a known material; no_cond: why there is no print condition (1.21.7)."""
        self.cond, self.possible, self.reason, self.cfg = cond, bool(possible), reason, cfg
        self.printer, self.no_cond = printer or (cond.printer if cond is not None else ""), no_cond
        for sp in self.spins.values():
            sp.setEnabled(self.possible)
        self.spins["temperature"].setEnabled(self.possible and not (cond is not None and cond.mode == "gray"))
        self._show()

    # ------------------------------------------------------------------ #
    def _fine(self) -> dict:
        if self.cond is None:
            return calib.values({})
        try:
            return calib.load(self.cond, self.cfg)["fine"]
        except Exception:  # noqa: BLE001 – unreadable: as if nothing were saved
            return calib.values({})

    def _show(self):
        gray = self.cond is not None and self.cond.mode == "gray"
        fine = self._fine()
        has_fine = not calib.is_neutral(fine, gray)
        quick_set = not calib.is_neutral(self.quick(), gray)
        self.btn_save.setEnabled(self.possible and self.cond is not None and quick_set)
        self.btn_reset.setEnabled(self.cond is not None and has_fine)
        self.btn_calib.setEnabled(bool(getattr(self, "printer", "")) and self._main() is not None)
        lines = []
        if not self.possible:
            lines.append(self.reason or tr("Auf diesem Druckweg geht das PDF unverändert ans Gerät – keine Anpassung."))
        if self.cond is not None:
            from .. import calibchart

            lines.append(
                tr("Feinkorrektur {0}: {1}").format(self.cond.label(), short(fine, gray) if has_fine else tr("keine"))
            )
            try:
                lines.append(calibchart.badge(calib.load(self.cond, self.cfg)))
                applied = calib.status_text(calib.status(self.cond, self.cfg, self.quick()), self.possible, self.reason)
                if applied:  # what this print really gets (1.21.6)
                    lines.insert(0, applied)
            except Exception:  # noqa: BLE001 – unreadable: no badge
                pass
            self.lbl.setToolTip(calib.store_text(self.cfg))  # where it is kept: the path only as tooltip
        elif self.possible:
            lines.append(
                getattr(self, "no_cond", "") or tr("Rolle bzw. Material wählen, um eine Feinkorrektur zu speichern.")
            )
        self.lbl.setText("\n".join(lines))

    def _main(self):
        """The document window (it opens Farbe → Kalibrieren …). The plan and poster window has no parent window
        (1.21.7: the button was always greyed there) – then any open document window, the active one first."""
        w = self.window()
        w = w.parent() if w is not None and not hasattr(w, "calib_dialog") else w
        if w is not None and hasattr(w, "calib_dialog"):
            return w
        try:
            from PySide6.QtWidgets import QApplication

            wins = [x for x in QApplication.topLevelWidgets() if hasattr(x, "calib_dialog")]
        except Exception:  # noqa: BLE001 – no application (tests): no window
            return None
        wins.sort(key=lambda x: (not x.isActiveWindow(), not x.isVisible()))
        return wins[0] if wins else None

    def _calibrate(self):
        main = self._main()
        printer = self.cond.printer if self.cond is not None else getattr(self, "printer", "")
        if main is None or not printer:
            return
        media = self.cond.media if self.cond is not None else ""
        gray = self.cond is not None and self.cond.mode == "gray"
        dlg = main.calib_dialog(printer, media, gray, opener=self.window())
        for sig in (dlg.changed, dlg.finished):  # not modal: refresh the badge whenever it changes or closes
            sig.connect(lambda *_a: self._refresh())

    def _refresh(self):
        try:
            self._show()
        except RuntimeError:
            return  # print dialog already closed
        self.changed.emit()

    def _changed(self):
        self._show()
        self.changed.emit()

    def _save(self):
        from .objectsdialog import show_error

        if self.cond is None:
            return
        try:
            calib.save_fine(self.cond, calib.combine(self._fine(), self.quick()), self.cfg)
        except Exception as e:  # noqa: BLE001 – shown to the user
            show_error(self, tr("Kalibrierung"), e)
            return
        self.reset()
        self.changed.emit()

    def _clear(self):
        from .objectsdialog import show_error

        if self.cond is None:
            return
        try:
            calib.save_fine(self.cond, {}, self.cfg)
        except Exception as e:  # noqa: BLE001 – shown to the user
            show_error(self, tr("Kalibrierung"), e)
            return
        self._show()
        self.changed.emit()
