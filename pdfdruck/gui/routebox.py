# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Print route and pre-rasterising of the chosen printer – the same box in the print, plan and poster window.

Remembered per printer (user setting, ``printroute.USER_KEY`` / ``printers.PRERASTER_SETTING``) and valid in every
window. A direct route is only taken over after a successful check; until then the previous route stays.
"""

from __future__ import annotations

import time

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
)

from .. import printers, printroute
from ..l10n import tr
from . import theme

KINDS = (
    ("", "Druckertreiber"),
    ("ipp", "Direkt per IPP – ohne Treiber"),
    ("lpd", "Direkt per LPR – ohne Treiber"),
    ("socket", "Direkt an Port 9100 – ohne Treiber"),
)
FORMATS = (("", "Automatisch"), ("pdf", "PDF"), ("pwg", "Raster (PWG, sRGB)"))
DEFAULT_URI = {"ipp": "ipp://{0}/ipp/print", "lpd": "lpd://{0}/lp", "socket": "socket://{0}:9100"}


class RouteBox(QGroupBox):
    """Group "Druckweg": driver or directly (IPP/LPR/9100) with address, *Automatisch*, *Prüfen*; pre-rasterise.
    on_change() is called whenever the route of the printer changed (label next to the printer)."""

    def __init__(self, session, on_change=None, parent=None):
        super().__init__(tr("Druckweg"), parent)
        self.session = session
        self.on_change = on_change
        self.printer = ""
        self.model = ""
        self._loading = False
        f = QFormLayout(self)
        self.cmb_kind = QComboBox()
        for k, t in KINDS:
            self.cmb_kind.addItem(tr(t), k)
        self.cmb_kind.setToolTip(
            tr(
                "Druckertreiber: wie bisher. Direkt: Passermark schickt das fertige PDF selbst an das Gerät – ohne "
                "Treiber und ohne Warteschlange. Hängt ein RIP davor (Fiery, PRISMAsync …), muss die Adresse die "
                "des RIP sein. Gilt für diesen Drucker in allen Druckfenstern."
            )
        )
        f.addRow(tr("Weg:"), self.cmb_kind)
        row = QHBoxLayout()
        self.ed_uri = QLineEdit()
        self.ed_uri.setPlaceholderText(tr("ipp://10.0.0.5/ipp/print"))
        row.addWidget(self.ed_uri, 1)
        self.btn_auto = QPushButton(tr("Automatisch"))
        self.btn_auto.setToolTip(
            tr("Adresse aus dem Port des Druckers ermitteln und prüfen (IPP, sonst LPR, sonst Port 9100)")
        )
        self.btn_check = QPushButton(tr("Prüfen"))
        self.btn_check.setToolTip(tr("Adresse abfragen – erst danach wird der direkte Weg übernommen"))
        row.addWidget(self.btn_auto)
        row.addWidget(self.btn_check)
        f.addRow(tr("Adresse:"), row)
        self.lbl_state = QLabel()
        self.lbl_state.setWordWrap(True)
        f.addRow(self.lbl_state)
        self.cmb_fmt = QComboBox()
        for k, t in FORMATS:
            self.cmb_fmt.addItem(tr(t), k)
        self.cmb_fmt.setToolTip(
            tr(
                "Nur IPP. Automatisch: PDF, wenn das Gerät es annimmt, sonst PWG-Raster. PWG-Raster: Passermark "
                "rastert selbst und schickt Bilder als sRGB – das Gerät gibt die Farben farbmetrisch wieder, Pläne "
                "kommen mit harten Linienkanten. Hilft bei Geräten ohne PostScript (z. B. Epson SC-T)."
            )
        )
        f.addRow(tr("Daten:"), self.cmb_fmt)
        self.cmb_raster = QComboBox()
        self.cmb_raster.setToolTip(
            tr(
                "Passermark rendert jede Seite vor dem Senden zum Bild – für Geräte, die an CAD-Plänen mit "
                "zehntausenden Vektoren ewig rechnen oder mit vollem Speicher abbrechen. Dauert am PC etwas, die "
                "Datei wird größer; Farben wie in der Bildschirmdarstellung."
            )
        )
        f.addRow(tr("Vorrastern:"), self.cmb_raster)
        self.cmb_kind.currentIndexChanged.connect(self._kind_changed)
        self.ed_uri.textEdited.connect(lambda _t: self._show_state())
        self.btn_check.clicked.connect(self._check)
        self.btn_auto.clicked.connect(self._auto)
        self.cmb_raster.currentIndexChanged.connect(self._raster_changed)
        self.cmb_fmt.currentIndexChanged.connect(self._fmt_changed)

    # ------------------------------------------------------------------ #
    def set_printer(self, printer: str, model: str = ""):
        """Show the route and pre-rasterising of ``printer`` ("" / PDF / folder: nothing to set)."""
        self.printer, self.model = printer or "", model or ""
        self._loading = True
        try:
            route = self._route()
            self.cmb_kind.setCurrentIndex(max(0, self.cmb_kind.findData(self._kind_of(route.uri))))
            self.ed_uri.setText(route.uri)
            self.cmb_fmt.setCurrentIndex(max(0, self.cmb_fmt.findData(route.fmt)))
            admin = printers.preraster_admin(self.session.cfg, self.printer)
            self.cmb_raster.clear()
            self.cmb_raster.addItem(
                tr("Wie in der Verwaltung ({0})").format(tr("{0} dpi").format(admin) if admin else tr("aus")), None
            )
            self.cmb_raster.addItem(tr("Aus"), 0)
            for d in printers.PRERASTER_DPI:
                self.cmb_raster.addItem(tr("{0} dpi").format(d), d)
            user = printers.preraster_user(self.printer) if self.printer else None
            self.cmb_raster.setCurrentIndex(max(0, self.cmb_raster.findData(user)) if user is not None else 0)
        finally:
            self._loading = False
        self.setEnabled(bool(self.printer))
        self._show_state()

    def _route(self) -> printroute.Route:
        return printroute.route_for(self.session.cfg, self.printer) if self.printer else printroute.Route()

    @staticmethod
    def _kind_of(uri: str) -> str:
        scheme = uri.split("://", 1)[0].lower() if "://" in uri else ""
        return "ipp" if scheme == "ipps" else scheme

    def _show_state(self):
        kind = self.cmb_kind.currentData() or ""
        self.ed_uri.setEnabled(bool(kind))
        self.btn_check.setEnabled(bool(kind))
        self.cmb_fmt.setEnabled(kind == "ipp")
        route = self._route()
        if not kind:
            txt, col = tr("Aufträge gehen über den Druckertreiber."), theme.MUTED
        elif route.direct and route.uri == self.ed_uri.text().strip():
            txt = tr("Geprüft und aktiv: {0}").format(route.uri) + (f" – {route.answer}" if route.answer else "")
            col = theme.OK
        else:
            now = tr("Treiber") if not route.direct else route.uri
            txt = tr("Noch nicht geprüft – bis „Prüfen“ gilt weiter: {0}").format(now)
            col = theme.WARN
        self.lbl_state.setText(txt)
        self.lbl_state.setStyleSheet(f"color: {col};")

    def _changed(self):
        self._show_state()
        if self.on_change is not None:
            self.on_change()

    def _kind_changed(self, *_a):
        if self._loading or not self.printer:
            return
        kind = self.cmb_kind.currentData() or ""
        if not kind:
            printroute.set_user_route(self.printer, printroute.Route())  # back to the driver: at once
            self._changed()
            return
        uri = self.ed_uri.text().strip()
        if self._kind_of(uri) != kind:
            self.ed_uri.setText(DEFAULT_URI[kind].format(self._host() or "…"))
        self._show_state()

    def _host(self) -> str:
        from .. import rolls

        try:
            return rolls.host_for(self.session, self.printer)
        except Exception:  # noqa: BLE001 – entered by hand then
            return ""

    def _store(self, c):
        import getpass

        try:
            who = getpass.getuser()
        except Exception:  # noqa: BLE001
            who = ""
        fmt = (self.cmb_fmt.currentData() or "") if self._kind_of(c.uri) == "ipp" else ""
        route = printroute.Route(c.uri, who[:60], time.strftime("%Y-%m-%d"), (c.model or "")[:200], fmt)
        printroute.set_user_route(self.printer, route)
        self._changed()

    def _result(self, c):
        if c.ok:
            self._store(c)
            box = QMessageBox.warning if c.warnings else QMessageBox.information
            box(
                self,
                tr("Druckweg"),
                c.text() + "\n\n" + tr("Gilt ab jetzt für „{0}“ in allen Druckfenstern.").format(self.printer),
            )
            return
        self._show_state()
        QMessageBox.warning(self, tr("Druckweg"), c.text())

    def _check(self):
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            c = printroute.check(self.ed_uri.text().strip(), self.printer, self.model)
        finally:
            QApplication.restoreOverrideCursor()
        self._result(c)

    def _auto(self):
        if not self.printer:
            return
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            c = printroute.auto(self._host(), self.printer, self.model, printroute.system_uri(self.printer))
        finally:
            QApplication.restoreOverrideCursor()
        if c.uri:
            self._loading = True
            try:
                self.ed_uri.setText(c.uri)
                self.cmb_kind.setCurrentIndex(max(0, self.cmb_kind.findData(self._kind_of(c.uri))))
            finally:
                self._loading = False
        self._result(c)

    def _fmt_changed(self, *_a):
        """Data format of the IPP route (no new check needed – the address stays)."""
        if self._loading or not self.printer:
            return
        route = self._route()
        if route.kind == "ipp":
            route.fmt = self.cmb_fmt.currentData() or ""
            printroute.set_user_route(self.printer, route)
            self._changed()

    def _raster_changed(self, *_a):
        if self._loading or not self.printer:
            return
        printers.set_preraster_user(self.printer, self.cmb_raster.currentData())
        self._changed()
