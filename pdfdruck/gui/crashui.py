# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
"""Error log in the interface: message on unexpected errors, notice after a crash."""

from __future__ import annotations

import os

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
)

from .. import crashlog
from ..l10n import tr

_showing = {"on": False}


def open_log_dir():
    """Open the folder with the error logs in the file manager."""
    d = crashlog.log_dir()
    os.makedirs(d, exist_ok=True)
    QDesktopServices.openUrl(QUrl.fromLocalFile(d))


class ReportDialog(QDialog):
    """Help → Report a bug: anonymously to the developer (after preview) or via the GitHub form."""

    def __init__(self, parent=None, kind: str = "manual"):
        from .. import bugreport, config

        super().__init__(parent)
        self.kind = kind
        self.setWindowTitle(tr("Fehler melden"))
        self.resize(640, 560)
        lay = QVBoxLayout(self)
        intro = QLabel(
            tr(
                "Anonym senden: geht direkt an den Entwickler, ohne Konto. Benutzer- und Rechnername, Dokumentpfade, "
                "Mail- und IP-Adressen werden vorher entfernt; unten steht genau, was gesendet wird. "
                "Auf GitHub: öffentlich, mit GitHub-Konto, dort kann man nachfragen und mitlesen."
            )
        )
        intro.setWordWrap(True)
        lay.addWidget(intro)
        lay.addWidget(QLabel(tr("Was ist passiert?")))
        self.txt = QPlainTextEdit()
        self.txt.setPlaceholderText(tr("Was hast du gemacht, was hast du erwartet, was ist stattdessen passiert?"))
        lay.addWidget(self.txt, 1)
        self.chk = QCheckBox(tr("Fehlerprotokolle mitschicken (bereinigt)"))
        lay.addWidget(self.chk)
        self.lbl_prev = QLabel(tr("Wird so gesendet – du kannst noch kürzen oder ändern:"))
        lay.addWidget(self.lbl_prev)
        self.prev = QPlainTextEdit()
        self.prev.setPlainText(bugreport.anonymize(bugreport.recent_logs()))
        lay.addWidget(self.prev, 2)
        self.chk.toggled.connect(self.prev.setEnabled)
        self.chk.toggled.connect(self.lbl_prev.setEnabled)
        self.chk.setChecked(crashlog.enabled() and bool(self.prev.toPlainText().strip()))
        self.prev.setEnabled(self.chk.isChecked())
        self.lbl_prev.setEnabled(self.chk.isChecked())
        try:
            self.cfg = bugreport.settings(config.load())
        except Exception:  # noqa: BLE001 – no admin configuration: defaults
            self.cfg = bugreport.settings({})
        row = QHBoxLayout()
        self.btn_anon = QPushButton(tr("Anonym senden"))
        if not self.cfg["enabled"]:
            self.btn_anon.setEnabled(False)
            self.btn_anon.setToolTip(tr("In der Verwaltung abgeschaltet"))
        elif not self.cfg["url"]:
            self.btn_anon.setEnabled(False)
            self.btn_anon.setToolTip(tr("Noch kein Empfänger eingerichtet"))
        self.btn_anon.clicked.connect(self._send)
        row.addWidget(self.btn_anon)
        b = QPushButton(tr("Auf GitHub melden …"))
        b.clicked.connect(self._github)
        row.addWidget(b)
        row.addStretch(1)
        b = QPushButton(tr("Abbrechen"))
        b.clicked.connect(self.reject)
        row.addWidget(b)
        lay.addLayout(row)

    def _logs(self) -> str:
        return self.prev.toPlainText().strip() if self.chk.isChecked() else ""

    def _send(self):
        from .. import bugreport

        if not self.txt.toPlainText().strip() and not self._logs():
            QMessageBox.information(self, tr("Fehler melden"), tr("Bitte kurz beschreiben, was passiert ist."))
            return
        rid = bugreport.new_id()
        data = bugreport.payload(rid, self.kind, self.txt.toPlainText(), self._logs())
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            rid = bugreport.send(self.cfg["url"], data)
        except Exception as e:  # noqa: BLE001 – shown; the GitHub way stays open
            QApplication.restoreOverrideCursor()
            QMessageBox.warning(
                self,
                tr("Fehler melden"),
                tr("Die Meldung ging nicht durch: {0}\n\nDu kannst sie stattdessen auf GitHub melden.").format(e),
            )
            return
        QApplication.restoreOverrideCursor()
        QMessageBox.information(
            self,
            tr("Fehler melden"),
            tr("Danke! Die Meldung {0} ist angekommen. Wenn du auf GitHub nachfragst, nenne diese Nummer.").format(rid),
        )
        self.accept()

    def _github(self):
        import sys

        from .. import bugreport

        logs = self._logs()
        if logs:
            QApplication.clipboard().setText(logs)
        url = bugreport.issue_url(bool(logs), self.txt.toPlainText())
        if sys.platform.startswith("linux"):
            # own xdg-open without the library/Qt paths of AppImage and frozen build – with them the browser it
            # starts often fails silently (Qt's openUrl still reports success)
            ok = bugreport.open_in_browser(url)
        else:
            ok = QDesktopServices.openUrl(QUrl.fromEncoded(url.encode("ascii"))) or bugreport.open_in_browser(url)
        box = QMessageBox(
            QMessageBox.Icon.Information,
            tr("Fehler melden"),
            (tr("Das GitHub-Formular wird im Browser geöffnet.") if ok else tr("Der Browser ließ sich nicht öffnen."))
            + "\n\n"
            + tr("Kommt kein Browser: die Adresse unter „Details“ kopieren und im Browser aufrufen."),
            parent=self,
        )
        box.setDetailedText(url)
        box.exec()
        self.accept()


def report_bug(parent=None, kind: str = "manual"):
    """Help → Report a bug (also from the error messages)."""
    ReportDialog(parent or QApplication.activeWindow(), kind).exec()


def show_error(summary: str, details: str):
    """Unexpected Python error: the program keeps running, message with the path to the log."""
    if _showing["on"]:  # do not stack several messages on top of each other
        return
    _showing["on"] = True
    try:
        box = QMessageBox(
            QMessageBox.Icon.Warning,
            tr("Unerwarteter Fehler"),
            tr("Es ist ein Fehler aufgetreten – Passermark läuft weiter.")
            + "\n\n"
            + summary
            + "\n\n"
            + tr("Protokoll zum Mitschicken: {0}").format(crashlog.current_path() or "–"),
            parent=QApplication.activeWindow(),
        )
        box.setDetailedText(details)
        btn = box.addButton(tr("Protokollordner öffnen"), QMessageBox.ButtonRole.ActionRole)
        rep = box.addButton(tr("Fehler melden …"), QMessageBox.ButtonRole.ActionRole)
        box.addButton(QMessageBox.StandardButton.Ok)
        box.exec()
        if box.clickedButton() is btn:
            open_log_dir()
        elif box.clickedButton() is rep:
            report_bug(kind="error")
    finally:
        _showing["on"] = False


def notify_previous_crashes():
    """At startup: report earlier hard crashes (once)."""
    paths = crashlog.pending_crashes()
    if not paths:
        return
    crashlog.mark_seen(paths)
    box = QMessageBox(
        QMessageBox.Icon.Information,
        tr("Passermark wurde unerwartet beendet"),
        tr(
            "Passermark wurde beim letzten Mal unerwartet beendet. Das Protokoll hilft beim Beheben – "
            "bitte mitschicken:"
        )
        + "\n\n"
        + paths[-1],
        parent=QApplication.activeWindow(),
    )
    btn = box.addButton(tr("Protokollordner öffnen"), QMessageBox.ButtonRole.ActionRole)
    rep = box.addButton(tr("Fehler melden …"), QMessageBox.ButtonRole.ActionRole)
    box.addButton(QMessageBox.StandardButton.Ok)
    box.exec()
    if box.clickedButton() is btn:
        open_log_dir()
    elif box.clickedButton() is rep:
        report_bug(kind="crash")
