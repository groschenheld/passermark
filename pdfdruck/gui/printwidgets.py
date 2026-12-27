# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Widgets of the print dialog: page stack, sheet preview, side tab and the helper that keeps the dialog responsive while sending."""

from __future__ import annotations

import os

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import (
    QApplication,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from .. import layout
from ..l10n import tr
from . import theme


class PageBox(QWidget):
    """Instead of QStackedWidget: only the visible page is in the layout — the group
    adapts its height exactly in EVERY mode (no empty space, no huge reserve).
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self._pages: list[QWidget] = []
        self._idx = -1
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        self._lay = lay

    def addWidget(self, w: QWidget):
        """Add a page (hidden until it is made current)."""
        self._pages.append(w)
        self._lay.addWidget(w)
        w.hide()
        if self._idx < 0:
            self.setCurrentIndex(0)

    def count(self) -> int:
        return len(self._pages)

    def currentIndex(self) -> int:
        """Index of the visible page."""
        return self._idx

    def currentWidget(self):
        """The visible page, or None."""
        return self._pages[self._idx] if 0 <= self._idx < len(self._pages) else None

    def setCurrentIndex(self, i: int):
        """Show page ``i`` and hide the previous one."""
        if i == self._idx or not (0 <= i < len(self._pages)):
            return
        if 0 <= self._idx < len(self._pages):
            self._pages[self._idx].hide()
        self._idx = i
        self._pages[i].show()


class Preview(QWidget):
    """Shows an imposed sheet in reading direction + the printable area.
    With duplex also the back side – left/right/below, depending on the flip edge.
    """

    def __init__(self):
        super().__init__()
        self.setMinimumSize(380, 460)
        self.pixmap = None
        self.back = None  # back side (pixmap) or None
        self.back_side = None  # "left" | "right" | "below" | "above"
        self.sheet = None
        self.landscape = False
        self.back_landscape = False

    def set_content(self, pixmap, sheet, landscape, back=None, back_side=None, back_landscape=None):
        """Set the sheet image to show, with its sheet, orientation and optional back side (in its own orientation:
        a landscape page behind a portrait one is shown landscape, not squeezed into the front's shape)."""
        self.pixmap, self.sheet, self.landscape = pixmap, sheet, landscape
        self.back, self.back_side = back, back_side
        self.back_landscape = landscape if back_landscape is None else back_landscape
        self.update()

    def _size(self, landscape: bool) -> tuple[float, float]:
        w, h = self.sheet.width, self.sheet.height
        return (h, w) if landscape else (w, h)

    def _rects(self):
        """Rechtecke (vorne, hinten|None) in Vorschaukoordinaten, gemeinsam skaliert."""
        if not self.sheet:
            return None, None
        w, h = self._size(self.landscape)
        m, gap, lab = 16, 10, 14
        pair = self.back is not None and self.back_side in ("left", "right", "below", "above")
        bw, bh = self._size(self.back_landscape) if pair else (0.0, 0.0)
        side = pair and self.back_side in ("left", "right")
        stack = pair and self.back_side in ("below", "above")
        g = gap if pair else 0  # pixels between the sheets
        aw, ah = self.width() - 2 * m - (g if side else 0), self.height() - 2 * m - lab - (g if stack else 0)
        tw = w + bw if side else max(w, bw)  # both sheets together in pt
        th = h + bh if stack else max(h, bh)
        s = min(aw / max(1.0, tw), ah / max(1.0, th))
        ox = (self.width() - tw * s - (g if side else 0)) / 2
        oy = lab + (self.height() - lab - th * s - (g if stack else 0)) / 2
        if not pair:
            return QRectF(ox, oy, w * s, h * s), None
        if side:  # side by side, centred on each other vertically
            fx = ox + bw * s + g if self.back_side == "left" else ox
            bx = ox if self.back_side == "left" else ox + w * s + g
            fy, by = oy + (th - h) * s / 2, oy + (th - bh) * s / 2
        else:  # one above the other, centred horizontally
            fy = oy + bh * s + g if self.back_side == "above" else oy
            by = oy if self.back_side == "above" else oy + h * s + g
            fx, bx = ox + (tw - w) * s / 2, ox + (tw - bw) * s / 2
        return QRectF(fx, fy, w * s, h * s), QRectF(bx, by, bw * s, bh * s)

    def _draw_sheet(self, p, r, pixmap, label, landscape=None):
        p.fillRect(r.translated(3, 3), QColor(0, 0, 0, 120))
        p.fillRect(r, Qt.GlobalColor.white)
        if pixmap is not None:
            p.drawPixmap(r, pixmap, QRectF(pixmap.rect()))
        # printable area (dashed)
        LW, LH, (x, y, w, h) = layout._logical(self.sheet, self.landscape if landscape is None else landscape)
        s = r.width() / LW
        pen = QPen(QColor(theme.ACCENT), 1, Qt.PenStyle.DashLine)
        p.setPen(pen)
        p.drawRect(QRectF(r.left() + x * s, r.top() + (LH - y - h) * s, w * s, h * s))
        p.setPen(QColor(theme.BORDER))
        p.drawRect(r)
        p.setPen(QColor(theme.MUTED))
        p.drawText(int(r.left()), int(r.top()) - 4, label)

    def paintEvent(self, _):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(theme.VIEW))
        if not self.sheet:
            return
        front, back = self._rects()
        self._draw_sheet(p, front, self.pixmap, tr("Vorderseite"))
        if back is not None:
            self._draw_sheet(p, back, self.back, tr("Rückseite"), self.back_landscape)


class SideTab(QPushButton):
    """Vertical tab at the left edge of the dialog (yellow, text from bottom to top, arrow for opening).
    Opens/closes an associated window; the arrow shows whether it is open, the dot
    whether the function is active.
    """

    W = 30

    def __init__(self, text: str, parent=None):
        super().__init__(parent)
        self._text = text
        self.window_fn = lambda: None  # -> the associated window (for the open state)
        self.active_fn = lambda: False  # -> function switched on?
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedWidth(self.W)
        fm = self.fontMetrics()
        self.setFixedHeight(fm.horizontalAdvance(text) + 2 * self.W + 24)
        self.setAccessibleName(text)

    def watch(self, w):
        """Follow show/hide events of the window this tab belongs to."""
        w.installEventFilter(self)

    def eventFilter(self, obj, ev):
        from PySide6.QtCore import QEvent

        if ev.type() in (QEvent.Type.Show, QEvent.Type.Hide, QEvent.Type.WindowStateChange):
            self.update()
        return False

    def _open(self) -> bool:
        w = self.window_fn()
        return bool(w is not None and w.isVisible() and not w.isMinimized())

    def paintEvent(self, _e):
        from PySide6.QtCore import QPointF
        from PySide6.QtGui import QPainterPath, QPolygonF

        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect())
        bg = QColor(theme.ACCENT)
        if self.isDown() or self._open():
            bg = bg.darker(118)
        elif self.underMouse():
            bg = bg.lighter(110)
        # rounded on the left, flush with the dialog on the right
        rad = 7.0
        path = QPainterPath()
        path.moveTo(r.right(), r.top())
        path.lineTo(r.left() + rad, r.top())
        path.quadTo(r.left(), r.top(), r.left(), r.top() + rad)
        path.lineTo(r.left(), r.bottom() - rad)
        path.quadTo(r.left(), r.bottom(), r.left() + rad, r.bottom())
        path.lineTo(r.right(), r.bottom())
        path.closeSubpath()
        p.fillPath(path, bg)
        ink = QColor(theme.PAPER_INK)
        # arrow at the top: ◀ = open (the window opens to the left), ▶ = close
        cx, cy, a = r.center().x(), r.top() + self.W / 2 + 2, 5.5
        pts = (
            [QPointF(cx + a * 0.6, cy - a), QPointF(cx - a * 0.6, cy), QPointF(cx + a * 0.6, cy + a)]
            if not self._open()
            else [QPointF(cx - a * 0.6, cy - a), QPointF(cx + a * 0.6, cy), QPointF(cx - a * 0.6, cy + a)]
        )
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(ink)
        p.drawPolygon(QPolygonF(pts))
        # text from bottom to top
        p.save()
        p.translate(r.center().x(), r.center().y() + self.W / 2 - 4)
        p.rotate(-90)
        f = p.font()
        f.setBold(True)
        p.setFont(f)
        p.setPen(ink)
        h = self.height() - self.W - 20
        p.drawText(QRectF(-h / 2, -self.W / 2, h, self.W), int(Qt.AlignmentFlag.AlignCenter), self._text)
        p.restore()
        # active: dot at the bottom
        if self.active_fn():
            p.setBrush(ink)
            p.drawEllipse(QPointF(cx, r.bottom() - 10), 3.5, 3.5)
        if self.hasFocus():
            p.setPen(QPen(ink, 1, Qt.PenStyle.DotLine))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRect(r.adjusted(3, 3, -3, -3))
        p.end()

    def enterEvent(self, e):
        self.update()
        super().enterEvent(e)

    def leaveEvent(self, e):
        self.update()
        super().leaveEvent(e)


class ResetTab(QPushButton):
    """Yellow square at the left edge under the Step & Repeat tab: all print settings back to the default
    (1.21.7) – same shape as the tab, in the warning yellow (always with the reset icon, never colour alone)."""

    W = SideTab.W
    H = 36

    def __init__(self, tip: str, parent=None):
        super().__init__(parent)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(self.W, self.H)
        self.setToolTip(tip)
        self.setAccessibleName(tip)

    def paintEvent(self, _e):
        from PySide6.QtGui import QPainterPath

        from .icons import pixmap

        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect())
        bg = QColor(theme.WARN)
        if self.isDown():
            bg = bg.darker(118)
        elif self.underMouse():
            bg = bg.lighter(110)
        rad = 7.0
        path = QPainterPath()
        path.moveTo(r.right(), r.top())
        path.lineTo(r.left() + rad, r.top())
        path.quadTo(r.left(), r.top(), r.left(), r.top() + rad)
        path.lineTo(r.left(), r.bottom() - rad)
        path.quadTo(r.left(), r.bottom(), r.left() + rad, r.bottom())
        path.lineTo(r.right(), r.bottom())
        path.closeSubpath()
        p.fillPath(path, bg)
        size = 20
        pm = pixmap("reset_defaults", theme.PAPER_INK, size)
        p.drawPixmap(int((self.W - size) / 2), int((self.H - size) / 2), pm)
        if self.hasFocus():
            p.setPen(QPen(QColor(theme.PAPER_INK), 1, Qt.PenStyle.DotLine))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRect(r.adjusted(3, 3, -3, -3))
        p.end()

    def enterEvent(self, e):
        self.update()
        super().enterEvent(e)

    def leaveEvent(self, e):
        self.update()
        super().leaveEvent(e)


def reset_button(text: str, tip: str) -> QPushButton:
    """Yellow push button with the reset icon (1.21.7) – for the plan and poster window."""
    from .icons import icon_in

    b = QPushButton(icon_in("reset_defaults", theme.PAPER_INK), text)
    b.setToolTip(tip)
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    b.setObjectName("resetDefaults")
    b.setStyleSheet(
        f"QPushButton#resetDefaults {{ background: {theme.WARN}; color: {theme.PAPER_INK}; font-weight: bold; "
        f"border: none; border-radius: 4px; padding: 4px 10px; }}"
        f"QPushButton#resetDefaults:hover {{ background: {QColor(theme.WARN).lighter(110).name()}; }}"
        f"QPushButton#resetDefaults:pressed {{ background: {QColor(theme.WARN).darker(118).name()}; }}"
    )
    return b


class SendProgress:
    """While a job is prepared and sent (1.21.7): the window keeps repainting, after a short moment a small window
    "Wird gesendet …" with "Abbrechen" appears. Cancelling stops imposing, Ghostscript and Windows spooling before the
    job is with the printer (progress.Cancelled). Once handed over, the job is cancelled in the print queue."""

    SHOW_AFTER_S = 0.4
    PUMP_EVERY_S = 0.05

    def __init__(self, parent, printer: str = ""):
        import time

        from PySide6.QtWidgets import QProgressDialog

        from .. import progress

        self._time, self._prog = time.monotonic, progress
        self._t0 = self._last = time.monotonic()
        self.dlg = QProgressDialog(
            tr("Wird für „{0}“ aufbereitet und gesendet …").format(printer) if printer else tr("Wird gesendet …"),
            tr("Abbrechen"),
            0,
            0,
            parent,
        )
        self.dlg.setWindowTitle(tr("Drucken"))
        self.dlg.setWindowModality(Qt.WindowModality.ApplicationModal)
        self.dlg.setAutoClose(False)
        self.dlg.setAutoReset(False)
        self.dlg.setMinimumDuration(0)
        self.dlg.hide()
        self._shown = False
        progress.HOOK = self._tick

    def _tick(self):
        now = self._time()
        if not self._shown and now - self._t0 >= self.SHOW_AFTER_S:
            self._shown = True
            QApplication.changeOverrideCursor(Qt.CursorShape.ArrowCursor)  # the cancel button must be clickable
            self.dlg.show()
        if now - self._last >= self.PUMP_EVERY_S:
            self._last = now
            QApplication.processEvents()  # only this small window takes input (application modal)
        if self.dlg.wasCanceled() is True:  # (a real bool; the Qt stand-in of the tests answers otherwise)
            raise self._prog.Cancelled()

    def close(self):
        """Remove the hook and the window."""
        if self._tick == self._prog.HOOK:
            self._prog.HOOK = None
        self.dlg.hide()
        self.dlg.deleteLater()


class _print_pump:
    """Windows printing rasterises page by page in the main window (2–6 s for large sheets). In between the window
    may repaint and the heartbeat keeps running – input stays blocked until the end.
    """

    def __init__(self):
        self._mod = None
        if os.name != "nt":
            return
        try:
            from PySide6.QtCore import QEventLoop

            from .. import printers_win

            flags = QEventLoop.ProcessEventsFlag.ExcludeUserInputEvents
            printers_win.PUMP = lambda: QApplication.processEvents(flags)
            self._mod = printers_win
        except Exception:  # noqa: BLE001 – without the pump it prints as before
            self._mod = None

    def close(self):
        """Remove the hook again."""
        if self._mod is not None:
            self._mod.PUMP = None
            self._mod = None
