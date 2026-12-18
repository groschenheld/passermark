# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Farbe → Kalibrieren … (1.21.6): calibration of one print condition with a strip chart (argyll.py, calibchart.py).

1. Print condition: printer, material, colour/grey – state, interval.
2. Test chart: quick (about 250 patches) or full (about 950), laid out by ArgyllCMS for the instrument, kept with
   the condition. Printed like any job – print dialog or plan printing – but in original size and without any
   correction (window flag ``_calib_chart`` / calib.is_chart), driver colour adjustment off.
3. Measure: strip by strip with chartread in a terminal window (patch by patch for instruments without strip mode,
   resumable), or a CGATS file.
4. Result: ΔE against the reference; save as reference, switch the correction on (only where Passermark makes the
   pixels) or calibrate the device.
"""

from __future__ import annotations

import datetime
import os
import shutil
import threading

from PySide6.QtCore import QTimer, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFormLayout,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from .. import argyll, calib, calibchart, colorlab
from ..l10n import tr
from . import lastdir


def _lab(v) -> str:
    return "–" if v is None else colorlab.fmt_lab(v)


class CalibDialog(QDialog):
    """Calibration of one print condition with a strip chart."""

    changed = Signal()

    def __init__(self, win, session, printer: str = "", media: str = "", gray: bool = False, opener=None):
        """win: the document window (prints the chart); opener: the print or plan window it was opened from – the
        dialog belongs to that one (same screen; not modal: window managers that attach modal dialogs to their parent
        would fix it there and move both together)."""
        super().__init__(opener or win)
        self.win, self.session, self.in_dialog = win, session, opener is not None
        self.setModal(False)
        self.labs = {}  # measured now: {sample id: Lab}
        self._labs_key = None
        self._pts, self._pts_key = [], None
        self._job = None  # chart being built (thread)
        self._done = None  # chartread's "fertig" file while it runs
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._poll)
        self.setWindowTitle(tr("Kalibrieren – Passermark"))
        outer = QVBoxLayout(self)
        area = QScrollArea()  # small or second screens: scroll instead of a window larger than the screen
        area.setWidgetResizable(True)
        area.setFrameShape(QFrame.Shape.NoFrame)
        body = QWidget()
        v = QVBoxLayout(body)
        self._build_condition(v, printer, media, gray)
        self._build_chart(v)
        self._build_measure(v)
        self._build_result(v)
        area.setWidget(body)
        outer.addWidget(area, 1)
        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        bb.rejected.connect(self.reject)
        outer.addWidget(bb)
        self._condition_changed()
        self._place(opener or win)
        self._read_loaded()

    def _place(self, near):
        """780 × 760, at most what the screen of ``near`` offers, centred over it and fully on that screen."""
        from PySide6.QtGui import QGuiApplication

        scr = None
        if near is not None:
            scr = near.screen()
        scr = scr or QGuiApplication.primaryScreen()
        if scr is None:
            self.resize(780, 760)
            return
        av = scr.availableGeometry()
        w, h = min(780, int(av.width() * 0.96)), min(760, int(av.height() * 0.9))
        self.resize(w, h)
        c = near.frameGeometry().center() if near is not None else av.center()
        x = max(av.left(), min(c.x() - w // 2, av.right() - w))
        y = max(av.top(), min(c.y() - h // 2, av.bottom() - h))
        self.move(x, y)

    # ------------------------------------------------------------------ #
    def _build_condition(self, v, printer, media, gray):
        g = QGroupBox(tr("1 · Druckbedingung"))
        f = QFormLayout(g)
        self.cmb_printer = QComboBox()
        names = []
        try:
            from .. import printers

            names = [p.name for p in printers.list_printers()]
        except Exception:  # noqa: BLE001 – no printer list: the given one only
            names = []
        if printer and printer not in names:
            names.insert(0, printer)
        for n in names:
            self.cmb_printer.addItem(n, n)
        self.cmb_printer.setCurrentIndex(max(0, self.cmb_printer.findData(printer)))
        f.addRow(tr("Drucker:"), self.cmb_printer)
        self.cmb_media = QComboBox()
        self.cmb_media.setEditable(True)
        self.cmb_media.setToolTip(
            tr("Material bzw. Medientyp, wie es das Gerät oder der Treiber nennt – dieselbe Angabe wie beim Drucken.")
        )
        self.cmb_media.setEditText(media)
        mrow = QHBoxLayout()
        mrow.addWidget(self.cmb_media, 1)
        self.btn_loaded = QPushButton(tr("Vom Gerät lesen"))
        self.btn_loaded.setToolTip(
            tr(
                "Fragt ab, was eingelegt ist: Rollen über das Add-on bzw. IPP/SNMP, Fächer über IPP (auch Fiery, PRISMAsync)."
            )
        )
        self.btn_loaded.clicked.connect(self._read_loaded)
        mrow.addWidget(self.btn_loaded)
        f.addRow(tr("Material:"), mrow)
        self.lbl_loaded = QLabel()
        self.lbl_loaded.setWordWrap(True)
        f.addRow("", self.lbl_loaded)
        self._media_wanted = media  # given by the print/plan window: stays chosen while the list fills
        self._loaded_job = None  # device query running (thread)
        self.cmb_mode = QComboBox()
        self.cmb_mode.addItem(tr("Farbe"), "color")
        self.cmb_mode.addItem(tr("Graustufen"), "gray")
        self.cmb_mode.setCurrentIndex(1 if gray else 0)
        f.addRow(tr("Druck:"), self.cmb_mode)
        self.spn_days = QSpinBox()
        self.spn_days.setRange(0, 365)
        self.spn_days.setSuffix(tr(" Tage"))
        self.spn_days.setSpecialValueText(tr("keine Erinnerung"))
        self.spn_days.setToolTip(
            tr("Nach so vielen Tagen zeigt der Druckdialog „Prüfung fällig“ (Laser eher 7, Tinte 30).")
        )
        f.addRow(tr("Prüfen alle:"), self.spn_days)
        self.lbl_state = QLabel()
        self.lbl_state.setWordWrap(True)
        f.addRow(tr("Stand:"), self.lbl_state)
        self.lbl_where = QLabel()
        self.lbl_where.setWordWrap(True)
        f.addRow("", self.lbl_where)
        self.cmb_mode.currentIndexChanged.connect(lambda _i: self._condition_changed())
        self.cmb_printer.currentIndexChanged.connect(lambda _i: self._printer_changed())
        self.cmb_media.editTextChanged.connect(lambda _t: self._condition_changed())
        self.spn_days.valueChanged.connect(self._save_days)
        v.addWidget(g)

    def _build_chart(self, v):
        g = QGroupBox(tr("2 · Testsatz"))
        lay = QVBoxLayout(g)
        f = QFormLayout()
        self.cmb_size = QComboBox()
        self.cmb_size.addItem(tr("Schnell – rund 250 Felder (Graustufen 50)"), "quick")
        self.cmb_size.addItem(tr("Voll – rund 950 Felder (Graustufen 100)"), "full")
        self.cmb_size.setToolTip(
            tr("Schnell: regelmäßig prüfen und nachziehen. Voll: einmal je Druckbedingung, Grundlage für ein Profil.")
        )
        f.addRow(tr("Umfang:"), self.cmb_size)
        self.cmb_inst = QComboBox()
        for code, name in argyll.instruments():
            self.cmb_inst.addItem(name, code)
        self.cmb_inst.setToolTip(
            tr("Das Messgerät bestimmt Feldgröße und Streifenlänge – mit genau diesem Gerät dann auch messen.")
        )
        f.addRow(tr("Messgerät:"), self.cmb_inst)
        prow = QHBoxLayout()
        self.cmb_paper = QComboBox()
        for name in argyll.PAPERS:
            self.cmb_paper.addItem(name, name)
        self.cmb_paper.addItem(tr("Eigene Größe (Rolle)"), "custom")
        prow.addWidget(self.cmb_paper)
        self.spn_w, self.spn_h = QDoubleSpinBox(), QDoubleSpinBox()
        for sp, val in ((self.spn_w, 610.0), (self.spn_h, 900.0)):
            sp.setRange(100.0, 5000.0)
            sp.setDecimals(0)
            sp.setSuffix(" mm")
            sp.setValue(val)
            prow.addWidget(sp)
        self.spn_w.setToolTip(tr("Breite (Rollenbreite)"))
        self.spn_h.setToolTip(tr("Länge"))
        prow.addStretch(1)
        self.cmb_paper.currentIndexChanged.connect(lambda _i: self._paper_changed())
        f.addRow(tr("Papier:"), prow)
        lay.addLayout(f)
        self.lbl_chart = QLabel()
        self.lbl_chart.setWordWrap(True)
        lay.addWidget(self.lbl_chart)
        row = QHBoxLayout()
        self.btn_make = QPushButton(tr("Testsatz anlegen"))
        self.btn_make.clicked.connect(self._make_chart)
        row.addWidget(self.btn_make)
        self.btn_print = QPushButton(tr("Drucken …"))
        self.btn_print.setToolTip(tr("Im Druckdialog: Originalgröße, ohne Korrektur und ohne Anpassung."))
        self.btn_print.clicked.connect(lambda: self._print_chart(False))
        row.addWidget(self.btn_print)
        self.btn_plan = QPushButton(tr("Über Plandruck …"))
        self.btn_plan.setToolTip(
            tr("Für Rollengeräte: im Plandruck-Fenster, ohne Korrektur und ohne Anpassung.")
            if not self.in_dialog
            else tr("Plandruck geht nur, wenn dieses Fenster über Farbe → Kalibrieren … geöffnet wurde.")
        )
        self.btn_plan.clicked.connect(lambda: self._print_chart(True))
        row.addWidget(self.btn_plan)
        self.btn_save = QPushButton(tr("Als PDF speichern …"))
        self.btn_save.clicked.connect(self._save_chart)
        row.addWidget(self.btn_save)
        row.addStretch(1)
        lay.addLayout(row)
        hint = QLabel(
            tr(
                "Drucken wie einen Auftrag: gleicher Drucker, gleiches Material, gleicher Druckweg, in Originalgröße. "
                "Passermark druckt den Testsatz ohne Korrektur und ohne Anpassung; die Farbanpassung des Treibers "
                "bitte ausschalten."
            )
        )
        hint.setWordWrap(True)
        lay.addWidget(hint)
        self._paper_changed()
        v.addWidget(g)

    def _build_measure(self, v):
        g = QGroupBox(tr("3 · Messen"))
        lay = QVBoxLayout(g)
        arow = QHBoxLayout()
        self.lbl_argyll = QLabel()
        self.lbl_argyll.setWordWrap(True)
        arow.addWidget(self.lbl_argyll, 1)
        b = QPushButton(tr("ArgyllCMS-Ordner …"))
        b.setToolTip(tr("Wo ArgyllCMS liegt (der Ordner mit chartread, targen … oder sein Ordner „bin“)."))
        b.clicked.connect(self._choose_argyll)
        arow.addWidget(b)
        lay.addLayout(arow)
        self._show_argyll()
        row = QHBoxLayout()
        self.spn_port = QSpinBox()
        self.spn_port.setRange(1, 20)
        self.spn_port.setPrefix(tr("Anschluss "))
        self.spn_port.setToolTip(tr("Nummer des Messgeräts, falls mehrere angesteckt sind (meist 1)."))
        row.addWidget(self.spn_port)
        self.chk_patch = QCheckBox(tr("Feld für Feld"))
        self.chk_patch.setToolTip(tr("Für Messgeräte ohne Streifenmodus: jedes Feld einzeln."))
        row.addWidget(self.chk_patch)
        self.chk_resume = QCheckBox(tr("Unterbrochene Messung fortsetzen"))
        row.addWidget(self.chk_resume)
        row.addStretch(1)
        lay.addLayout(row)
        row = QHBoxLayout()
        self.btn_measure = QPushButton(tr("Streifen messen …"))
        self.btn_measure.setToolTip(
            tr("Startet ArgyllCMS chartread in einem Terminalfenster: dort Streifen für Streifen drüberfahren.")
        )
        self.btn_measure.clicked.connect(self._measure)
        row.addWidget(self.btn_measure)
        b = QPushButton(tr("Messdatei laden …"))
        b.setToolTip(tr("CGATS-Datei (chartread .ti3, i1Profiler …) zu diesem Testsatz"))
        b.clicked.connect(self._load_file)
        row.addWidget(b)
        row.addStretch(1)
        lay.addLayout(row)
        self.lbl_measure = QLabel()
        self.lbl_measure.setWordWrap(True)
        lay.addWidget(self.lbl_measure)
        v.addWidget(g)

    def _build_result(self, v):
        g = QGroupBox(tr("4 · Ergebnis"))
        lay = QVBoxLayout(g)
        self.lbl_result = QLabel(tr("Noch nichts gemessen."))
        self.lbl_result.setWordWrap(True)
        lay.addWidget(self.lbl_result)
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels([tr("Feld"), tr("Referenz"), tr("Gemessen"), tr("ΔE")])
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        lay.addWidget(self.table, 1)
        row = QHBoxLayout()
        self.btn_ref = QPushButton(tr("Als Referenz speichern"))
        self.btn_ref.setToolTip(
            tr("Dieser Stand ist der gewünschte – spätere Messungen werden damit verglichen. Korrektur wird gelöscht.")
        )
        self.btn_ref.clicked.connect(self._save_reference)
        row.addWidget(self.btn_ref)
        self.btn_fix = QPushButton(tr("Korrektur übernehmen"))
        self.btn_fix.setToolTip(
            tr("Kurven je Kanal, die das Gerät zurück auf die Referenz bringen – gilt ab dem nächsten Druck.")
        )
        self.btn_fix.clicked.connect(self._apply_correction)
        row.addWidget(self.btn_fix)
        self.btn_off = QPushButton(tr("Korrektur aus"))
        self.btn_off.clicked.connect(self._correction_off)
        row.addWidget(self.btn_off)
        row.addStretch(1)
        lay.addLayout(row)
        v.addWidget(g, 1)

    # ------------------------------------------------------------------ #
    def cond(self):
        """The print condition chosen above."""
        return calib.condition(
            self.printer(),
            self.media(),
            self.cmb_mode.currentData() == "gray",
        )

    def printer(self) -> str:
        """The printer chosen above."""
        return self.cmb_printer.currentData() or self.cmb_printer.currentText()

    def media(self) -> str:
        """The material: the value of a chosen entry (a roll's media, the driver's media type) or the text typed."""
        t = self.cmb_media.currentText()
        i = self.cmb_media.findText(t)
        if i >= 0 and self.cmb_media.itemData(i):
            return str(self.cmb_media.itemData(i))
        return t.strip()

    # ------------------------------------------------------------------ #
    # what is loaded
    # ------------------------------------------------------------------ #
    def _printer_changed(self):
        self._media_wanted = self.media() if self.cmb_media.count() == 0 else ""
        self._fill_media([], [])
        self.lbl_loaded.setText("")
        self._condition_changed()
        self._read_loaded()

    def _fill_media(self, rolls: list, driver: list):
        """Material list: rolls of the device (plan/poster printing goes by their media), then the driver's media
        types (the print dialog goes by these). What was chosen or given stays chosen."""
        keep = self._media_wanted or self.media()
        cmb = self.cmb_media
        cmb.blockSignals(True)
        cmb.clear()
        for val, text in rolls:
            cmb.addItem(text, val)
        for val, text in driver:
            if cmb.findData(val) < 0:
                cmb.addItem(tr("Treiber – {0}").format(text), val)
        i = cmb.findData(keep) if keep else -1
        if i >= 0:
            cmb.setCurrentIndex(i)
        elif keep:
            cmb.setEditText(keep)
        elif rolls:
            cmb.setCurrentIndex(0)  # a plotter: the first roll
        else:
            cmb.setEditText("")
        cmb.blockSignals(False)

    def _driver_media(self) -> list:
        try:
            return calib.driver_media(self.session.caps_for(self.printer()))
        except Exception:  # noqa: BLE001 – printer not reachable: no driver list
            return []

    def _read_loaded(self):
        """Ask the device what is loaded – in the background (network); the driver's list comes at once."""
        name = self.printer()
        if not name:
            return
        self._fill_media([], self._driver_media())
        if self._loaded_job is not None:
            return
        job = {"printer": name, "done": False}

        def run():
            try:
                job["result"] = calib.loaded_media(self.session, name)
            except Exception as ex:  # noqa: BLE001 – shown in the line
                job["result"] = {"rolls": [], "trays": [], "note": str(ex)}
            job["done"] = True

        self._loaded_job = job
        self.btn_loaded.setEnabled(False)
        self.lbl_loaded.setText(tr("Frage das Gerät, was eingelegt ist …"))
        threading.Thread(target=run, daemon=True).start()
        self._timer.start(300)

    def _loaded_read(self, job):
        self.btn_loaded.setEnabled(True)
        if job["printer"] != self.printer():
            self._read_loaded()  # printer changed meanwhile
            return
        res = job.get("result") or {}
        self._fill_media(res.get("rolls") or [], self._driver_media())
        self._media_wanted = ""
        lines = []
        if res.get("rolls"):
            lines.append(tr("Rollen laut Gerät: {0}").format(len(res["rolls"])))
        if res.get("trays"):
            lines.append(tr("Eingelegt laut Gerät:") + "\n" + "\n".join(res["trays"]))
            lines.append(tr("Für den Druckdialog die Papiersorte des Treibers wählen, die dazu passt."))
        if res.get("note") and not res.get("rolls"):
            lines.append(tr("Gerät: {0}").format(res["note"]))
        self.lbl_loaded.setText("\n".join(lines))
        self._condition_changed()

    def gray(self) -> bool:
        """Grey mode chosen?"""
        return self.cmb_mode.currentData() == "gray"

    def entry(self) -> dict:
        """The saved entry of the chosen condition."""
        return calib.load(self.cond(), self.session.cfg)

    def pts(self) -> list:
        """The patches of the condition's chart (empty without a chart)."""
        e = self.entry()
        key = (self.cond().key(), e.get("rev"))
        if key != self._pts_key:
            self._pts, self._pts_key = calibchart.patches(e.get("chart")), key
        return self._pts

    def paper(self) -> str:
        """Paper for printtarg: A4, A3, Letter or WIDTHxLENGTH (mm)."""
        if self.cmb_paper.currentData() == "custom":
            return f"{self.spn_w.value():.0f}x{self.spn_h.value():.0f}"
        return self.cmb_paper.currentData() or "A4"

    def _paper_changed(self):
        custom = self.cmb_paper.currentData() == "custom"
        self.spn_w.setVisible(custom)
        self.spn_h.setVisible(custom)

    def _possible(self) -> tuple[bool, str]:
        """Can a correction curve work on this printer's way (normal printing or its add-on route)?"""
        from .. import planprint, printjob

        name = self.cond().printer
        try:
            caps = self.session.caps_for(name)
        except Exception:  # noqa: BLE001 – unknown printer: no curve
            return False, tr("Drucker nicht verfügbar.")
        ok, why = printjob.adjust_possible(self.session, name, caps)
        if ok:
            return ok, why
        ok2, why2 = planprint.adjust_possible(self.session, name, caps)
        return (True, "") if ok2 else (False, why)

    def _condition_changed(self):
        e = self.entry()
        if self._labs_key != self.cond().key():  # measurements belong to one condition's chart
            self.labs, self._labs_key = {}, self.cond().key()
            self.table.setRowCount(0)
            self.lbl_result.setText(tr("Noch nichts gemessen."))
        self.spn_days.blockSignals(True)
        self.spn_days.setValue(int(e.get("interval_days") or 0))
        self.spn_days.blockSignals(False)
        self.lbl_state.setText(calibchart.badge(e))
        ok, why = self._possible()
        self.lbl_where.setText(
            calib.store_text(self.session.cfg)
            + ("" if ok else "\n" + why + " " + tr("Hier misst und prüft Passermark nur – korrigiert wird am Gerät."))
        )
        chart = e.get("chart") or {}
        for cmb, val in ((self.cmb_size, chart.get("size")), (self.cmb_inst, chart.get("instrument"))):
            i = cmb.findData(val) if val else -1
            if i >= 0:
                cmb.setCurrentIndex(i)
        paper = str(chart.get("paper") or "")
        if paper in argyll.PAPERS:
            self.cmb_paper.setCurrentIndex(max(0, self.cmb_paper.findData(paper)))
        elif paper:
            try:
                w, h = argyll.paper_mm(paper)
                self.cmb_paper.setCurrentIndex(max(0, self.cmb_paper.findData("custom")))
                self.spn_w.setValue(w)
                self.spn_h.setValue(h)
            except ValueError:
                pass
        self.lbl_chart.setText(calibchart.describe(chart or None))
        if self.labs:
            self._show_result()
        self._buttons()

    def _buttons(self):
        e = self.entry()
        ok, _why = self._possible()
        busy = self._job is not None or self._done is not None
        has_chart = bool(e.get("chart"))
        complete = calibchart.complete(self.pts(), self.labs)
        self.btn_make.setText(tr("Neu anlegen …") if has_chart else tr("Testsatz anlegen"))
        self.btn_make.setEnabled(not busy)
        for b in (self.btn_print, self.btn_save):
            b.setEnabled(has_chart and not busy)
        self.btn_plan.setEnabled(has_chart and not busy and not self.in_dialog)
        self.btn_measure.setEnabled(has_chart and not busy)
        self.chk_resume.setEnabled(
            has_chart and os.path.exists(os.path.join(calib.work_dir(self.cond()), argyll.BASE + ".ti3"))
        )
        self.btn_ref.setEnabled(complete and not busy)
        self.btn_fix.setEnabled(complete and ok and bool(e.get("reference")) and not busy)
        self.btn_off.setEnabled(bool(e.get("correct")))

    def _save_days(self, days):
        e = self.entry()
        e["interval_days"] = int(days)
        try:
            calib.save(self.cond(), e, self.session.cfg, expect_rev=e["rev"])
        except Exception as ex:  # noqa: BLE001 – shown to the user
            QMessageBox.warning(self, tr("Kalibrierung"), str(ex))
        self.lbl_state.setText(calibchart.badge(self.entry()))
        self.changed.emit()

    def _show_argyll(self):
        where = argyll.where()
        self.lbl_argyll.setText(
            tr("ArgyllCMS: {0}").format(where) if where else tr("ArgyllCMS nicht gefunden – Ordner angeben.")
        )

    def _choose_argyll(self) -> bool:
        """Ask for the ArgyllCMS folder and remember it -> found everything needed?"""
        from PySide6.QtWidgets import QFileDialog

        start = argyll.chosen_dir() or argyll.where() or ("C:\\" if os.name == "nt" else os.path.expanduser("~"))
        folder = QFileDialog.getExistingDirectory(self, tr("Ordner von ArgyllCMS wählen"), start)
        if not folder:
            return False
        try:
            miss = argyll.set_dir(folder)
        except OSError as e:
            QMessageBox.warning(self, tr("Kalibrierung"), str(e))
            return False
        self._show_argyll()
        if miss and len(miss) == 4:
            QMessageBox.warning(
                self, tr("Kalibrierung"), tr("In „{0}“ (und „bin“ darunter) liegt kein ArgyllCMS.").format(folder)
            )
            return False
        if miss:
            QMessageBox.information(
                self, tr("Kalibrierung"), tr("Gemerkt – dort fehlen aber: {0}.").format(", ".join(miss))
            )
        return not miss

    def _install_hint(self, names) -> bool:
        """ArgyllCMS missing: say so, offer to point to its folder (with the install help) -> True if still missing."""
        miss = argyll.missing(names)
        if not miss:
            return False
        from .measuredialog import install_help

        box = QMessageBox(self)
        box.setWindowTitle(tr("Kalibrierung"))
        box.setText(
            tr("ArgyllCMS nicht gefunden ({0}). Wenn es installiert ist: Ordner angeben.").format(", ".join(miss))
            + "<br><br>"
            + install_help()
        )
        b_dir = box.addButton(tr("Ordner wählen …"), QMessageBox.ButtonRole.AcceptRole)
        box.addButton(QMessageBox.StandardButton.Close)
        box.exec()
        if box.clickedButton() is b_dir:
            self._choose_argyll()
            return bool(argyll.missing(names))
        return True

    # ------------------------------------------------------------------ #
    # the chart
    # ------------------------------------------------------------------ #
    def _make_chart(self):
        if self._install_hint(("targen", "printtarg")):
            return
        e = self.entry()
        if e.get("chart") and (
            QMessageBox.question(
                self,
                tr("Testsatz"),
                tr(
                    "Neuer Testsatz für diese Druckbedingung: Referenz und Korrektur werden gelöscht, "
                    "danach neu drucken und messen. Weiter?"
                ),
            )
            != QMessageBox.StandardButton.Yes
        ):
            return
        c, cfg = self.cond(), self.session.cfg
        wd = calib.work_dir(c)
        out = os.path.join(wd, argyll.BASE + ".pdf")
        gray, size, inst, paper = self.gray(), self.cmb_size.currentData(), self.cmb_inst.currentData(), self.paper()
        job = {"cond": c, "cfg": cfg, "out": out, "done": False}

        def run():
            try:
                job["chart"] = argyll.make_chart(wd, gray, size, inst, paper, out)
            except Exception as ex:  # noqa: BLE001 – shown to the user
                job["error"] = str(ex)
            job["done"] = True

        self._job = job
        self.lbl_chart.setText(tr("Testsatz wird angelegt (ArgyllCMS targen, printtarg) – das dauert etwas …"))
        self._buttons()
        threading.Thread(target=run, daemon=True).start()
        self._timer.start(300)

    def _chart_built(self, job):
        if job.get("error"):
            QMessageBox.critical(self, tr("Testsatz"), job["error"])
            return
        c, cfg = job["cond"], job["cfg"]
        try:
            calib.keep_chart(c, job["out"], cfg)
            e = calib.load(c, cfg)
            for k in ("reference", "curves", "last", "last_mean", "last_max", "measured"):
                e.pop(k, None)
            e.update(chart=job["chart"], correct=False, state="chart")
            calib.save(c, e, cfg, expect_rev=e["rev"])
        except Exception as ex:  # noqa: BLE001 – shown to the user
            QMessageBox.critical(self, tr("Testsatz"), str(ex))
            return
        self.labs, self._labs_key = {}, c.key()
        self.changed.emit()

    def _chart_copy(self) -> str | None:
        """A copy of the kept chart to print from (marked: printed without any correction)."""
        src = calib.chart_pdf(self.cond(), self.session.cfg)
        if not os.path.isfile(src):
            QMessageBox.warning(self, tr("Testsatz"), tr("Der Testsatz fehlt – bitte neu anlegen."))
            return None
        dst = self.win.ctl.cache_file(f"Testsatz_{self.cond().key()}.pdf")
        shutil.copyfile(src, dst)
        calib.mark_chart(dst)
        return dst

    def _print_chart(self, plan: bool):
        path = self._chart_copy()
        if not path:
            return
        if plan:
            from .plandialog import open_window

            open_window(self.session, self.win.ctl, "plan", files=[path])
            return
        from .fileopen import load_pdf

        doc = load_pdf(self.win, path)
        if doc is None:
            return
        w = self.win.ctl.new_window(tab_of=self.win)
        w._set_doc(doc, None, os.path.basename(path), False)
        w._temp_path = path
        w._calib_chart = True  # printed in original size, without any correction (printdialog)
        w.print_dialog()

    def _save_chart(self):
        src = calib.chart_pdf(self.cond(), self.session.cfg)
        out, _f = lastdir.getSaveFileName(self, tr("Testsatz speichern"), "Testsatz.pdf", "PDF (*.pdf)")
        if not out:
            return
        try:
            shutil.copyfile(src, out)
        except OSError as e:
            QMessageBox.critical(self, tr("Testsatz"), str(e))

    # ------------------------------------------------------------------ #
    # measuring
    # ------------------------------------------------------------------ #
    def _measure(self):
        chart = self.entry().get("chart")
        if not chart or self._install_hint(("chartread",)):
            return
        wd = calib.work_dir(self.cond())
        try:
            self._done = argyll.start_measuring(
                wd,
                chart.get("ti2") or "",
                self.spn_port.value(),
                self.chk_patch.isChecked(),
                self.chk_resume.isChecked() and self.chk_resume.isEnabled(),
            )
        except Exception as ex:  # noqa: BLE001 – shown to the user
            self._done = None
            QMessageBox.warning(self, tr("Messen"), str(ex))
            return
        self._measure_dir = wd
        self.lbl_measure.setText(
            tr(
                "Messung läuft im Terminalfenster: Anweisungen dort folgen – zuerst das Messgerät kalibrieren, "
                "dann Streifen für Streifen drüberfahren ({0} Streifen). Das Ergebnis kommt hierher, sobald "
                "chartread fertig ist."
            ).format(chart.get("strips", "?"))
        )
        self._buttons()
        self._timer.start(1000)

    def _measured(self, code: int):
        text = argyll.measured(self._measure_dir)
        self._done = None
        if not text:
            self.lbl_measure.setText(
                tr(
                    "chartread hat ohne Ergebnis aufgehört (Code {0}). Mit „Unterbrochene Messung fortsetzen“ geht es dort weiter."
                ).format(code)
            )
            return
        self.lbl_measure.setText(tr("Messung übernommen."))
        self._use(text)

    def _poll(self):
        if self._loaded_job is not None and self._loaded_job["done"]:
            job, self._loaded_job = self._loaded_job, None
            self._loaded_read(job)
        if self._job is not None and self._job["done"]:
            job, self._job = self._job, None
            self._chart_built(job)
            self._condition_changed()
        if self._done is not None:
            code = argyll.finished(self._done)
            if code is not None:
                self._measured(code)
                self._buttons()
        if self._job is None and self._done is None and self._loaded_job is None:
            self._timer.stop()

    def _load_file(self):
        if not self.pts():
            QMessageBox.information(self, tr("Messdatei"), tr("Zuerst einen Testsatz anlegen."))
            return
        path, _f = lastdir.getOpenFileName(
            self, tr("Messdatei laden"), "", tr("Messdaten (*.ti3 *.txt *.cgats *.csv);;Alle (*)")
        )
        if not path:
            return
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                self._use(fh.read(50_000_000))
        except OSError as e:
            QMessageBox.critical(self, tr("Messdatei"), str(e))

    def _use(self, text: str):
        """Measurements (CGATS) to the chart and show them."""
        pts = self.pts()
        labs = calibchart.match(pts, colorlab.parse_cgats(text))
        if not calibchart.complete(pts, labs):
            QMessageBox.warning(
                self,
                tr("Messdatei"),
                tr(
                    "Nur {0} von {1} Feldern zugeordnet – passt die Messung zu diesem Testsatz (Farbe/Graustufen)?"
                ).format(len(labs), len(pts)),
            )
            if not labs:
                return
        self.labs, self._labs_key = labs, self.cond().key()
        self._show_result()

    # ------------------------------------------------------------------ #
    # result
    # ------------------------------------------------------------------ #
    def _show_result(self):
        e = self.entry()
        ref = e.get("reference") or {}
        pts = self.pts()
        if not ref:
            self.lbl_result.setText(
                tr(
                    "{0} Felder gemessen. Noch keine Referenz – „Als Referenz speichern“, wenn der Druck so passt."
                ).format(len(self.labs))
            )
            rows = [(p["id"], None, self.labs.get(p["id"]), None) for p in pts if p["id"] in self.labs]
        else:
            r = calibchart.compare(pts, self.labs, ref)
            ok, _why = self._possible()
            advice = (
                "" if r["level"] in ("ok", "none") or ok else " " + tr("Auf diesem Druckweg: am Gerät kalibrieren.")
            )
            self.lbl_result.setText(
                tr("ΔE gegen die Referenz: Mittel {0}, höchstens {1}, Grau {2} – {3}").format(
                    r["mean"], r["max"], r["grey"] if r["grey"] is not None else "–", r["verdict"]
                )
                + advice
            )
            rows = sorted(r["rows"], key=lambda x: -x[3])  # the worst patches first
            self._remember(r)
        locs = {p["id"]: p.get("loc") or "" for p in pts}
        self.table.setRowCount(len(rows))
        for i, (pid, a, b, de) in enumerate(rows):
            name = f"{locs.get(pid)} ({pid})" if locs.get(pid) else str(pid)
            for c, val in enumerate((name, _lab(a), _lab(b), "" if de is None else f"{de:.1f}")):
                self.table.setItem(i, c, QTableWidgetItem(val))
        self._buttons()

    def _remember(self, r):
        """Keep date and result of this check with the condition (badge in the print dialog)."""
        e = self.entry()
        e["measured"] = datetime.date.today().isoformat()
        e["last_mean"] = r["mean"]
        e["last_max"] = r["max"]
        e["last"] = {k: list(v) for k, v in self.labs.items()}
        try:
            calib.save(self.cond(), e, self.session.cfg, expect_rev=e["rev"])
        except Exception:  # noqa: BLE001 – shown at the next save
            return
        self.lbl_state.setText(calibchart.badge(self.entry()))
        self.changed.emit()

    def _save(self, change):
        e = self.entry()
        change(e)
        try:
            calib.save(self.cond(), e, self.session.cfg, expect_rev=e["rev"])
        except Exception as ex:  # noqa: BLE001 – shown to the user
            QMessageBox.warning(self, tr("Kalibrierung"), str(ex))
            return False
        self.lbl_state.setText(calibchart.badge(self.entry()))
        self._buttons()
        self.changed.emit()
        return True

    def _save_reference(self):
        size = (self.entry().get("chart") or {}).get("size") or "quick"

        def change(e):
            e["reference"] = {k: list(v) for k, v in self.labs.items()}
            e["state"] = size
            e["measured"] = datetime.date.today().isoformat()
            e["last_mean"] = 0.0
            e.pop("curves", None)
            e["correct"] = False

        if self._save(change):
            self._show_result()

    def _apply_correction(self):
        e = self.entry()
        cur = calibchart.correction(self.pts(), self.labs, e.get("reference") or {}, self.gray())
        if cur is None:
            QMessageBox.warning(self, tr("Kalibrierung"), tr("Messung unvollständig – keine Korrektur berechnet."))
            return

        def change(x):
            x["curves"] = cur
            x["correct"] = True

        if self._save(change):
            self.lbl_result.setText(
                self.lbl_result.text()
                + "\n"
                + tr(
                    "Korrektur übernommen – gilt ab dem nächsten Druck. Zur Kontrolle "
                    "den Testsatz noch einmal drucken und messen: Passermark druckt ihn ohne Korrektur, verglichen "
                    "wird dann wieder der rohe Zustand des Geräts."
                )
            )

    def _correction_off(self):
        def change(e):
            e["correct"] = False

        self._save(change)
