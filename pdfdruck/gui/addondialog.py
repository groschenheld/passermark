# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Add-ons in the interface: the window *Addons …* (installed, available from GitHub, install, update,
switch, settings, remove), the settings window built from an add-on's description, the badge in the plan/poster
window and the note about add-on updates after the update check. Logic: pdfdruck/addons.py."""

from __future__ import annotations

import threading

from PySide6.QtCore import QObject, Qt, QUrl, Signal
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMenu,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from .. import addons
from ..l10n import tr
from . import theme

WHERE_TEXT = {"user": "für mich", "all": "für alle (Verwaltung)"}


def _hint(text: str) -> QLabel:
    lbl = QLabel(text)
    lbl.setWordWrap(True)
    lbl.setStyleSheet(f"color: {theme.MUTED};")
    return lbl


def _cell(text: str, tip: str = "") -> QTableWidgetItem:
    it = QTableWidgetItem(text)
    it.setFlags(it.flags() & ~Qt.ItemFlag.ItemIsEditable)
    if tip:
        it.setToolTip(tip)
    return it


def _table(headers: list) -> QTableWidget:
    t = QTableWidget(0, len(headers))
    t.setHorizontalHeaderLabels(headers)
    t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    t.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    t.verticalHeader().setVisible(False)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
    t.horizontalHeader().setStretchLastSection(True)
    return t


def _printers_text(m: addons.Manifest) -> str:
    pats = list(m.match.get("printer", [])) + list(m.match.get("ipp_model", []))
    return ", ".join(pats) or "–"


def _about(m: addons.Manifest) -> str:
    parts = [m.description]
    if m.author:
        parts.append(tr("Von: {0}").format(m.author))
    if m.license:
        parts.append(tr("Lizenz: {0}").format(m.license))
    if m.homepage:
        parts.append(m.homepage)
    return "\n".join(p for p in parts if p)


class _Bridge(QObject):
    """Results of the worker threads back into the main thread."""

    listed = Signal(object, str)  # (remotes or None, error)
    done = Signal(object, str)  # (manifest or None, error)


class AddonsDialog(QDialog):
    """*Addons …*: what is installed, what the repository offers, and what to do with it."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("Addons"))
        self.resize(820, 560)
        self.remotes: list = []
        self._bridge = _Bridge()
        self._bridge.listed.connect(self._listed, Qt.ConnectionType.QueuedConnection)
        self._bridge.done.connect(self._installed, Qt.ConnectionType.QueuedConnection)
        v = QVBoxLayout(self)
        v.addWidget(
            _hint(
                tr(
                    "Addons sind Lösungen für einzelne Geräte (z. B. eigener Druckweg, Rollen vom Gerät, "
                    "Kalibrierung je Material). Sie gehören nicht zum Programm und werden nur dort installiert, wo "
                    "man sie braucht. Passermark holt sie aus dem Passermark-Repository auf GitHub und prüft jede "
                    "Datei gegen ihre Prüfsumme."
                )
            )
        )
        v.addWidget(QLabel("<b>" + tr("Installiert") + "</b>"))
        self.tbl_inst = _table(
            [tr("Addon"), tr("Version"), tr("Zustand"), tr("Installiert"), tr("Quelle"), tr("Für Drucker")]
        )
        self.tbl_inst.itemSelectionChanged.connect(self._sel_changed)
        v.addWidget(self.tbl_inst, 2)
        row = QHBoxLayout()
        self.btn_toggle = QPushButton(tr("Ausschalten"))
        self.btn_toggle.clicked.connect(self._toggle)
        self.chk_auto = QCheckBox(tr("Automatisch aktualisieren"))
        self.chk_auto.setToolTip(tr("Neue Versionen ohne Nachfrage installieren (bei der Update-Prüfung)"))
        self.chk_auto.toggled.connect(self._auto)
        self.btn_settings = QPushButton(tr("Einstellungen …"))
        self.btn_settings.clicked.connect(self._settings)
        self.btn_log = QPushButton(tr("Protokoll"))
        self.btn_log.setToolTip(tr("addon-<Kennung>.log im Ordner der Fehlerprotokolle öffnen"))
        self.btn_log.clicked.connect(self._open_log)
        self.btn_remove = QPushButton(tr("Entfernen …"))
        self.btn_remove.clicked.connect(self._remove)
        for w in (self.btn_toggle, self.chk_auto, self.btn_settings, self.btn_log):
            row.addWidget(w)
        row.addStretch(1)
        row.addWidget(self.btn_remove)
        v.addLayout(row)
        v.addWidget(QLabel("<b>" + tr("Verfügbar") + "</b>"))
        self.lbl_state = _hint("")
        v.addWidget(self.lbl_state)
        self.tbl_rem = _table([tr("Addon"), tr("Version"), "", tr("Quelle"), tr("Beschreibung")])
        self.tbl_rem.itemSelectionChanged.connect(self._sel_changed)
        v.addWidget(self.tbl_rem, 2)
        row = QHBoxLayout()
        self.btn_install = QPushButton(tr("Installieren"))
        self.btn_install.clicked.connect(self._install)
        self.btn_reload = QPushButton(tr("Neu laden"))
        self.btn_reload.clicked.connect(self._load_remote)
        self.btn_file = QPushButton(tr("Aus Datei installieren …"))
        self.btn_file.setToolTip(tr("Ein Addon-ZIP (tools/build_addon.py) – für Tests und Rechner ohne Internet"))
        self.btn_file.clicked.connect(self._from_file)
        self.btn_sources = QPushButton(tr("Quellen …"))
        self.btn_sources.setToolTip(
            tr("Woher Addons kommen: Passermark (Branch zum Testen) und GitHub-Repositories anderer Anbieter")
        )
        self.btn_sources.clicked.connect(self._sources)
        row.addWidget(self.btn_install)
        row.addWidget(self.btn_reload)
        row.addWidget(self.btn_sources)
        row.addStretch(1)
        row.addWidget(self.btn_file)
        v.addLayout(row)
        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        bb.rejected.connect(self.reject)
        v.addWidget(bb)
        self._fill_installed()
        self._load_remote()

    # ---- installed ---- #
    def _fill_installed(self):
        man = addons.manager()
        man.load()
        self.inst = sorted(addons.installed().values(), key=lambda i: i.manifest.name.lower())
        self.tbl_inst.setRowCount(0)
        for i in self.inst:
            m = i.manifest
            lo = man.loaded.get(m.id)
            if not addons.is_enabled(m.id):
                state = tr("aus")
            elif lo is not None and lo.error:
                state = tr("Fehler")
            elif not m.fits():
                state = tr("braucht Passermark {0}").format(m.requires)
            else:
                state = tr("aktiv")
            r = self.tbl_inst.rowCount()
            self.tbl_inst.insertRow(r)
            self.tbl_inst.setItem(r, 0, _cell(m.name, m.description))
            self.tbl_inst.setItem(r, 1, _cell(m.version))
            self.tbl_inst.setItem(r, 2, _cell(state, lo.error if lo is not None else ""))
            self.tbl_inst.setItem(r, 3, _cell(tr(WHERE_TEXT.get(i.where, i.where)), i.path))
            self.tbl_inst.setItem(r, 4, _cell(i.source.label if i.source else tr("Datei"), _about(m)))
            self.tbl_inst.setItem(r, 5, _cell(_printers_text(m)))
        self._sel_changed()

    def _current_inst(self):
        r = self.tbl_inst.currentRow()
        return self.inst[r] if 0 <= r < len(getattr(self, "inst", [])) and self.tbl_inst.selectedItems() else None

    def _current_rem(self):
        r = self.tbl_rem.currentRow()
        return self.remotes[r] if 0 <= r < len(self.remotes) and self.tbl_rem.selectedItems() else None

    def _sel_changed(self):
        i = self._current_inst()
        for w in (self.btn_toggle, self.chk_auto, self.btn_log):
            w.setEnabled(i is not None)
        self.btn_remove.setEnabled(i is not None and i.where == "user")
        lo = addons.manager().loaded.get(i.manifest.id) if i is not None else None
        self.btn_settings.setEnabled(bool(lo is not None and lo.settings_spec))
        if i is not None:
            self.btn_toggle.setText(tr("Ausschalten") if addons.is_enabled(i.manifest.id) else tr("Einschalten"))
            self.chk_auto.blockSignals(True)
            self.chk_auto.setChecked(addons.auto_update(i.manifest.id))
            self.chk_auto.blockSignals(False)
            self.chk_auto.setEnabled(i.where == "user")
        rem = self._current_rem()
        have = {x.manifest.id: x for x in getattr(self, "inst", [])}
        if rem is None:
            self.btn_install.setEnabled(False)
            self.btn_install.setText(tr("Installieren"))
        else:
            old = have.get(rem.manifest.id)
            other = old is not None and not addons._same_source(old, rem)
            newer = old is None or addons.newer(rem.manifest.version, old.manifest.version)
            self.btn_install.setEnabled(newer and rem.manifest.fits() and not other)
            self.btn_install.setText(tr("Installieren") if old is None else tr("Aktualisieren"))

    def _toggle(self):
        i = self._current_inst()
        if i is not None:
            addons.set_enabled(i.manifest.id, not addons.is_enabled(i.manifest.id))
            self._fill_installed()

    def _auto(self, on: bool):
        i = self._current_inst()
        if i is not None:
            addons.set_auto_update(i.manifest.id, on)

    def _settings(self):
        i = self._current_inst()
        lo = addons.manager().loaded.get(i.manifest.id) if i is not None else None
        if lo is not None and lo.settings_spec:
            AddonSettingsDialog(lo, self).exec()

    def _open_log(self):
        i = self._current_inst()
        if i is None:
            return
        import os

        p = addons.log_path(i.manifest.id)
        if not os.path.exists(p):
            QMessageBox.information(self, tr("Protokoll"), tr("Noch kein Protokoll (oder Fehlerprotokolle aus)."))
            return
        QDesktopServices.openUrl(QUrl.fromLocalFile(p))

    def _remove(self):
        i = self._current_inst()
        if i is None or i.where != "user":
            return
        box = QMessageBox(self)
        box.setWindowTitle(tr("Entfernen"))
        box.setText(
            tr("Addon „{0}“ restlos entfernen (Dateien, Einstellungen, Druckweg-Wahl, Protokoll)?").format(
                i.manifest.name
            )
        )
        chk = QCheckBox(tr("Einstellungen behalten (z. B. Kalibrierung für eine spätere Installation)"))
        box.setCheckBox(chk)
        box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if box.exec() != QMessageBox.StandardButton.Yes:
            return
        try:
            addons.remove(i.manifest.id, keep_settings=chk.isChecked())
        except OSError as e:
            QMessageBox.warning(self, tr("Entfernen"), str(e))
        self._fill_installed()
        self._fill_remote()

    # ---- available ---- #
    def _sources(self):
        SourcesDialog(self).exec()
        self._fill_installed()
        self._load_remote()

    def _load_remote(self):
        adm = addons.admin_settings()
        if not adm["enabled"] or not adm["online"]:
            self.lbl_state.setText(tr("Von der Verwaltung abgeschaltet – nur „Aus Datei installieren …“."))
            self.btn_reload.setEnabled(False)
            return
        self.lbl_state.setText(
            tr("Liste wird von GitHub geholt ({0}) …").format(", ".join(src.label for src in addons.sources()))
        )
        self.btn_reload.setEnabled(False)
        bridge = self._bridge

        def work():
            try:
                found, errors = addons.remote_all()
                bridge.listed.emit(found, "; ".join(f"{k}: {v}" for k, v in errors.items()))
            except Exception as e:  # noqa: BLE001 – shown in the window
                bridge.listed.emit(None, str(e) or type(e).__name__)

        threading.Thread(target=work, daemon=True, name="addons-list").start()

    def _listed(self, remotes, error: str):
        self.btn_reload.setEnabled(True)
        if remotes is None:
            self.lbl_state.setText(tr("Keine Verbindung zu GitHub: {0}").format(error))
            return
        self.remotes = sorted(remotes, key=lambda r: (not r.source.official, r.manifest.name.lower()))
        text = (
            tr("{0} Addon(s) verfügbar.").format(len(self.remotes))
            if self.remotes
            else tr("In den Quellen gibt es noch keine Addons.")
        )
        if error:
            text += " " + tr("Nicht erreichbar: {0}").format(error)
        self.lbl_state.setText(text)
        self._fill_remote()

    def _fill_remote(self):
        have = {x.manifest.id: x for x in addons.installed().values()}
        self.tbl_rem.setRowCount(0)
        for rem in self.remotes:
            m = rem.manifest
            old = have.get(m.id)
            if old is not None and not addons._same_source(old, rem):
                state = tr("aus anderer Quelle installiert")
            elif not m.fits():
                state = tr("braucht Passermark {0}").format(m.requires)
            elif old is None:
                state = ""
            elif addons.newer(m.version, old.manifest.version):
                state = tr("Update ({0} installiert)").format(old.manifest.version)
            else:
                state = tr("installiert")
            r = self.tbl_rem.rowCount()
            self.tbl_rem.insertRow(r)
            self.tbl_rem.setItem(r, 0, _cell(m.name, _printers_text(m)))
            self.tbl_rem.setItem(r, 1, _cell(m.version))
            self.tbl_rem.setItem(r, 2, _cell(state))
            self.tbl_rem.setItem(r, 3, _cell(rem.source.label, rem.source.repo))
            self.tbl_rem.setItem(r, 4, _cell(m.description, _about(m)))
        self._sel_changed()

    def _install(self):
        rem = self._current_rem()
        if rem is None:
            return
        self.btn_install.setEnabled(False)
        self.lbl_state.setText(tr("{0} wird installiert …").format(rem.manifest.name))
        bridge = self._bridge

        def work():
            try:
                bridge.done.emit(addons.install_remote(rem).manifest, "")
            except Exception as e:  # noqa: BLE001 – shown in the window
                bridge.done.emit(None, str(e) or type(e).__name__)

        threading.Thread(target=work, daemon=True, name="addons-install").start()

    def _installed(self, manifest, error: str):
        if manifest is None:
            self.lbl_state.setText("")
            QMessageBox.warning(self, tr("Addons"), tr("Nicht installiert: {0}").format(error))
        else:
            self.lbl_state.setText(tr("{0} {1} installiert.").format(manifest.name, manifest.version))
        self._fill_installed()
        self._fill_remote()

    def _from_file(self):
        path, _f = QFileDialog.getOpenFileName(self, tr("Addon aus Datei"), "", tr("Addon-ZIP (*.zip)"))
        if not path:
            return
        want = addons.sidecar_sha256(path)
        if want == "":
            QMessageBox.warning(self, tr("Addons"), tr("Die .sha256-Datei daneben ist nicht lesbar."))
            return
        if want is None:
            ask = QMessageBox.question(
                self,
                tr("Herkunft nicht geprüft"),
                tr(
                    "Neben der Datei liegt keine .sha256 – Passermark kann nicht prüfen, ob sie unverändert ist. "
                    "Ein Addon kann Programmcode enthalten. Nur installieren, wenn du weißt, woher die Datei "
                    "kommt. Trotzdem installieren?"
                ),
            )
            if ask != QMessageBox.StandardButton.Yes:
                return
        try:
            done = addons.install_zip(path, expected_sha256=want)
        except (addons.AddonError, OSError) as e:
            QMessageBox.warning(self, tr("Addons"), tr("Nicht installiert: {0}").format(e))
            return
        self.lbl_state.setText(
            tr("Installiert: {0}").format(", ".join(f"{i.manifest.name} {i.manifest.version}" for i in done))
        )
        self._fill_installed()
        self._fill_remote()


class SourcesDialog(QDialog):
    """Where add-ons come from: Passermark's repository (branch for tests) and GitHub repositories of others."""

    WHO = {"passermark": "Passermark", "admin": "Verwaltung", "user": "ich"}

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("Addon-Quellen"))
        self.resize(640, 360)
        v = QVBoxLayout(self)
        v.addWidget(
            _hint(
                tr(
                    "Passermark holt Addons aus GitHub-Repositories. Jede Quelle braucht dort einen Ordner (Standard "
                    "„addons“) mit je einem Unterordner pro Addon und darin addon.json. Ein Addon kann Programmcode "
                    "enthalten, der mit deinen Rechten läuft – füge nur Quellen hinzu, denen du vertraust."
                )
            )
        )
        self.tbl = _table([tr("Quelle"), tr("Branch"), tr("Ordner"), tr("Eingetragen von")])
        self.tbl.itemSelectionChanged.connect(self._sel)
        v.addWidget(self.tbl, 1)
        row = QHBoxLayout()
        self.btn_add = QPushButton(tr("Hinzufügen …"))
        self.btn_add.clicked.connect(self._add)
        self.btn_add.setEnabled(addons.user_sources_allowed())
        if not addons.user_sources_allowed():
            self.btn_add.setToolTip(tr("Eigene Quellen sind von der Verwaltung abgeschaltet."))
        self.btn_ref = QPushButton(tr("Branch …"))
        self.btn_ref.setToolTip(tr("Passermark-Quelle: zum Testen eines Geräte-Branchs, z. B. geraet/epson-t7700"))
        self.btn_ref.clicked.connect(self._ref)
        self.btn_del = QPushButton(tr("Entfernen"))
        self.btn_del.clicked.connect(self._del)
        row.addWidget(self.btn_add)
        row.addWidget(self.btn_ref)
        row.addStretch(1)
        row.addWidget(self.btn_del)
        v.addLayout(row)
        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        bb.rejected.connect(self.reject)
        v.addWidget(bb)
        self._fill()

    def _fill(self):
        self.srcs = addons.sources()
        self.tbl.setRowCount(0)
        for src in self.srcs:
            r = self.tbl.rowCount()
            self.tbl.insertRow(r)
            self.tbl.setItem(r, 0, _cell(src.repo, f"https://github.com/{src.repo}"))
            self.tbl.setItem(r, 1, _cell(src.ref))
            self.tbl.setItem(r, 2, _cell(src.path or "/"))
            self.tbl.setItem(r, 3, _cell(tr(self.WHO.get(src.by, src.by))))
        self._sel()

    def _current(self):
        r = self.tbl.currentRow()
        return self.srcs[r] if 0 <= r < len(self.srcs) and self.tbl.selectedItems() else None

    def _sel(self):
        src = self._current()
        self.btn_del.setEnabled(src is not None and src.by == "user")
        self.btn_ref.setEnabled(src is None or src.official)

    def _add(self):
        d = QDialog(self)
        d.setWindowTitle(tr("Quelle hinzufügen"))
        f = QFormLayout(d)
        ed_repo = QLineEdit()
        ed_repo.setPlaceholderText("besitzer/repository  ·  https://github.com/besitzer/repository")
        ed_ref = QLineEdit()
        ed_ref.setPlaceholderText(addons.DEFAULT_REF)
        ed_path = QLineEdit()
        ed_path.setPlaceholderText(addons.DEFAULT_PATH)
        f.addRow(tr("Repository:"), ed_repo)
        f.addRow(tr("Branch:"), ed_ref)
        f.addRow(tr("Ordner:"), ed_path)
        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        bb.accepted.connect(d.accept)
        bb.rejected.connect(d.reject)
        f.addRow(bb)
        if d.exec() != QDialog.DialogCode.Accepted:
            return
        try:
            path = str(ed_path.text()).strip()
            src = addons.parse_source(str(ed_repo.text()), str(ed_ref.text()), path if path else None)
            ask = QMessageBox.question(
                self,
                tr("Quelle hinzufügen"),
                tr(
                    "Addons aus {0} können Programmcode enthalten, der mit deinen Rechten läuft. Passermark prüft "
                    "nur, dass die Dateien unverändert ankommen, nicht was sie tun. Quelle hinzufügen?"
                ).format(src.repo),
            )
            if ask != QMessageBox.StandardButton.Yes:
                return
            addons.add_source(src)
        except addons.AddonError as e:
            QMessageBox.warning(self, tr("Quelle hinzufügen"), str(e))
            return
        self._fill()

    def _ref(self):
        from PySide6.QtWidgets import QInputDialog

        ref, ok = QInputDialog.getText(
            self, tr("Branch der Passermark-Quelle"), tr("Branch (leer = main):"), text=addons.source_ref()
        )
        if not ok:
            return
        try:
            addons.set_source_ref(str(ref))
        except addons.AddonError as e:
            QMessageBox.warning(self, tr("Branch"), str(e))
        self._fill()

    def _del(self):
        src = self._current()
        if src is not None and src.by == "user":
            addons.remove_source(src)
            self._fill()


class AddonSettingsDialog(QDialog):
    """Settings of an add-on, built from its description (fields and a table with one row per paper)."""

    def __init__(self, lo: addons.Loaded, parent=None):
        super().__init__(parent)
        self.lo = lo
        spec = lo.settings_spec or {}
        self.setWindowTitle(str(spec.get("title") or tr("Einstellungen")) + " – " + lo.manifest.name)
        self.data = addons.settings_of(lo.manifest.id)
        v = QVBoxLayout(self)
        f = QFormLayout()
        self.fields = []
        for fd in spec.get("fields") or []:
            w = _field_widget(fd, self.data.get(fd.get("key")))
            if w is not None:
                f.addRow(str(fd.get("label", fd.get("key"))) + ":", w)
                self.fields.append((fd, w))
        v.addLayout(f)
        tbl = spec.get("table") or {}
        self.cols = [c for c in tbl.get("columns") or [] if isinstance(c, dict) and c.get("key")]
        self.rows: list = []
        self.grid = None
        if self.cols:
            saved = self.data.get("table") if isinstance(self.data.get("table"), dict) else {}
            self.rows = sorted(set(lo.media) | set(saved))
            if not self.rows:
                v.addWidget(_hint(tr("Noch keine Papiere bekannt – im Plandialog einmal „Rollen neu lesen“.")))
            else:
                v.addWidget(_hint(tr("Je Papier (wie vom Gerät gelesen). 0 = unverändert.")))
                self.grid = QTableWidget(len(self.rows), len(self.cols))
                self.grid.setHorizontalHeaderLabels([str(c.get("label", c["key"])) for c in self.cols])
                self.grid.setVerticalHeaderLabels(self.rows)
                self.grid.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
                for r, media in enumerate(self.rows):
                    vals = saved.get(media) if isinstance(saved.get(media), dict) else {}
                    for c, col in enumerate(self.cols):
                        w = _field_widget(col, vals.get(col["key"]))
                        if col.get("color_only"):
                            w.setToolTip(tr("Wirkt nur bei Farbe, nie bei Graustufen"))
                        self.grid.setCellWidget(r, c, w)
                v.addWidget(self.grid, 1)
                self.grid.resizeColumnsToContents()
                widest = max(self.grid.columnWidth(c) for c in range(len(self.cols))) + 8
                head = self.grid.horizontalHeader()
                head.setMinimumSectionSize(widest)  # labels and spin boxes never cut
                head.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)  # equal columns, use the width
                need = self.grid.verticalHeader().sizeHint().width() + 2 * self.grid.frameWidth() + 4
                self.grid.setMinimumWidth(need + widest * len(self.cols))  # all columns, no sideways scrolling
        if self.grid is None:
            v.addStretch(1)
        row = QHBoxLayout()
        reset = QPushButton(tr("Alles auf neutral"))
        reset.clicked.connect(self._reset)
        row.addWidget(reset)
        row.addStretch(1)
        v.addLayout(row)
        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        bb.accepted.connect(self._save)
        bb.rejected.connect(self.reject)
        v.addWidget(bb)
        self.setMinimumWidth(max(420, self.minimumSizeHint().width()))
        self.resize(max(self.minimumWidth(), 560), self.sizeHint().height() + (120 if self.grid is not None else 0))

    def _reset(self):
        for fd, w in self.fields:
            _set_widget(w, fd.get("default"))
        if self.grid is not None:
            for r in range(len(self.rows)):
                for c, col in enumerate(self.cols):
                    _set_widget(self.grid.cellWidget(r, c), col.get("default"))

    def _save(self):
        d = dict(self.data)
        for fd, w in self.fields:
            d[str(fd["key"])] = _widget_value(w)
        if self.grid is not None:
            table = {}
            for r, media in enumerate(self.rows):
                table[media] = {
                    str(col["key"]): _widget_value(self.grid.cellWidget(r, c)) for c, col in enumerate(self.cols)
                }
            d["table"] = table
        addons.save_settings_of(self.lo.manifest.id, d)
        self.accept()


def _field_widget(fd: dict, value) -> QWidget | None:
    t = fd.get("type")
    default = fd.get("default")
    val = default if value is None else value
    if t == "int":
        w = QSpinBox()
        w.setRange(int(fd.get("min", -1000)), int(fd.get("max", 1000)))
        w.setValue(int(val or 0))
        return w
    if t == "bool":
        w = QCheckBox()
        w.setChecked(bool(val))
        return w
    if t == "choice":
        w = QComboBox()
        for item in fd.get("choices") or []:
            if isinstance(item, (list, tuple)) and len(item) == 2:
                w.addItem(str(item[1]), str(item[0]))
        w.setCurrentIndex(max(0, w.findData(str(val))))
        return w
    if t == "text":
        w = QLineEdit(str(val or ""))
        return w
    return None


def _set_widget(w, value):
    if isinstance(w, QSpinBox):
        w.setValue(int(value or 0))
    elif isinstance(w, QCheckBox):
        w.setChecked(bool(value))
    elif isinstance(w, QComboBox):
        w.setCurrentIndex(max(0, w.findData(str(value))))
    elif isinstance(w, QLineEdit):
        w.setText(str(value or ""))


def _widget_value(w):
    if isinstance(w, QSpinBox):
        return int(w.value())
    if isinstance(w, QCheckBox):
        return bool(w.isChecked())
    if isinstance(w, QComboBox):
        v = w.currentData()
        return v if v is None or isinstance(v, (str, int, float, bool)) else str(v)
    if isinstance(w, QLineEdit):
        return str(w.text())
    return None


# --------------------------------------------------------------------------- #
# badge in the plan/poster window
# --------------------------------------------------------------------------- #
def make_badge() -> QToolButton:
    """The (hidden) add-on button next to the printer in the plan/poster window."""
    b = QToolButton()
    b.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
    b.setStyleSheet(
        f"QToolButton {{ color: {theme.ON_ACCENT}; background: {theme.ACCENT}; padding: 2px 8px; border-radius: 3px; }}"
    )
    b.hide()
    return b


def show_badge(button, printer: str, on_change=None, route_label=None) -> bool:
    """Show the add-on meant for the printer (name and route) with a menu: route for plan/poster, settings,
    *Addons …*. Returns True if an add-on route is in use (the direct-route label is hidden then)."""
    if button is None:
        return False
    try:
        man = addons.manager()
        found = man.for_printer(printer) if printer else []
    except Exception:  # noqa: BLE001 – the window works without add-ons
        found = []
    if not found:
        button.hide()
        return False
    lo = found[0]
    chosen = man.chosen_route(printer)
    text = tr("Addon: {0}").format(lo.manifest.name)
    if chosen is not None:
        text += " · " + chosen[0].routes[chosen[1]]["label"]
    button.setText(text + " ▾")
    button.setToolTip(
        tr("Für diesen Drucker ist ein Addon installiert. Klick: Druckweg für Plan und Poster, Einstellungen.")
    )
    menu = QMenu(button)
    head = menu.addAction(tr("Druckweg für Plan und Poster"))
    head.setEnabled(False)
    cur = addons.route_choice(printer)
    for lo2, key, label in man.routes(printer):
        a = menu.addAction(label)
        a.setCheckable(True)
        a.setChecked(chosen is not None and chosen[0] is lo2 and chosen[1] == key)
        a.triggered.connect(lambda _c=False, v=f"{lo2.manifest.id}:{key}": _set_route(printer, v, on_change))
    a = menu.addAction(tr("Wie eingestellt (Treiber oder „Druckweg …“)"))
    a.setCheckable(True)
    a.setChecked(cur == "")
    a.triggered.connect(lambda _c=False: _set_route(printer, "", on_change))
    menu.addSeparator()
    for lo2 in found:
        if lo2.settings_spec:
            s = menu.addAction(tr("Einstellungen {0} …").format(lo2.manifest.name))
            s.triggered.connect(lambda _c=False, x=lo2: AddonSettingsDialog(x, button.window()).exec())
    w = menu.addAction(tr("Addons …"))
    w.triggered.connect(lambda _c=False: _open_addons(button.window(), on_change))
    button.setMenu(menu)
    button.show()
    if route_label is not None and chosen is not None:
        route_label.hide()
    return chosen is not None


def _set_route(printer: str, value: str, on_change):
    addons.set_route(printer, value)
    if on_change is not None:
        on_change()


def _open_addons(parent, on_change=None):
    AddonsDialog(parent).exec()
    if on_change is not None:
        on_change()


# --------------------------------------------------------------------------- #
# after the update check
# --------------------------------------------------------------------------- #
def report_updates(res: dict, parent=None):
    """Tell about add-ons updated automatically and offer the others (each version is offered once)."""
    if res.get("installed"):
        names = ", ".join(f"{m.name} {m.version}" for m in res["installed"])
        QMessageBox.information(parent, tr("Addons"), tr("Aktualisiert: {0}").format(names))
    offer = []
    st = addons._state()
    asked = dict(st.get("asked") or {})
    for inst, rem in res.get("available") or []:
        if asked.get(inst.manifest.id) != rem.manifest.version:
            offer.append((inst, rem))
            asked[inst.manifest.id] = rem.manifest.version
    if not offer:
        return
    st["asked"] = asked
    addons._save_state(st)
    text = "\n".join(f"{r.manifest.name}: {i.manifest.version} → {r.manifest.version}" for i, r in offer)
    ask = QMessageBox.question(parent, tr("Addon-Update verfügbar"), text + "\n\n" + tr("Jetzt aktualisieren?"))
    if ask != QMessageBox.StandardButton.Yes:
        return
    QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
    errors = []
    try:
        for inst, rem in offer:
            if inst.where != "user":
                errors.append(tr("{0}: von der Verwaltung installiert – dort aktualisieren").format(inst.manifest.name))
                continue
            try:
                addons.install_remote(rem)
            except Exception as e:  # noqa: BLE001 – listed below
                errors.append(f"{inst.manifest.name}: {e}")
    finally:
        QApplication.restoreOverrideCursor()
    if errors:
        QMessageBox.warning(parent, tr("Addons"), "\n".join(errors))
