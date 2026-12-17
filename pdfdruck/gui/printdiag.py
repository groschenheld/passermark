# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Print dialog: where the time goes (1.21.6) – ``druck-vorschau.log`` in the log folder, part of bug reports.

* A watchdog timer (every 100 ms) notices when the window did not get its turn (the program was busy and could
  not redraw – "Keine Rückmeldung", glitching boxes) and keeps the longest such blocks.
* The steps of the dialog are timed (``step``): working out the sheets, the preview here in the program, showing it,
  the "Anpassung" line, the bleed line, sending. The preview requests to the render process are timed from request to
  answer.
* Slow things (a step or a block of 1 s and more) are written at once – so they are in the log even if the program is
  closed by force afterwards; "send" is written before it starts. When the dialog closes a summary follows.

Nothing is written if the error logs are switched off (File → Settings), like the other job logs.
"""

from __future__ import annotations

import contextlib
import datetime
import json
import os
import time

LOG = "druck-vorschau.log"
LOG_LINES = 200
SLOW_S = 1.0  # written at once from this duration
TICK_MS = 100


def write(entry: dict):
    """One line into druck-vorschau.log (the last LOG_LINES are kept) – never raises."""
    try:
        from .. import crashlog

        if not crashlog.enabled():
            return
        d = crashlog.log_dir()
        os.makedirs(d, exist_ok=True)
        p = os.path.join(d, LOG)
        lines = []
        if os.path.exists(p):
            with open(p, encoding="utf-8", errors="replace") as f:
                lines = f.read().splitlines()[-(LOG_LINES - 1) :]
        stamp = datetime.datetime.now().isoformat(timespec="seconds")
        lines.append(f"{stamp} {json.dumps(entry, ensure_ascii=False, default=str)}")
        with open(p, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    except Exception:  # noqa: BLE001 – the diagnosis must never disturb printing
        pass


class PrintDiag:
    """Timing of one print dialog (see the module text)."""

    def __init__(self, parent=None, info: dict | None = None, clock=time.monotonic):
        self.info = dict(info or {})
        self.clock = clock
        self.steps: dict = {}  # name -> [count, total s, max s]
        self.stalls: list = []  # (s, step running last)
        self.requests: list = []  # seconds per preview answer from the render process
        self.local = 0  # previews rendered here (render process not usable)
        self.updates = 0
        self.skipped = 0  # resizes without a change of the preview size
        self.last = ""
        self._t = clock()
        self.timer = None
        if parent is not None:
            from PySide6.QtCore import QTimer

            self.timer = QTimer(parent)
            self.timer.setInterval(TICK_MS)
            self.timer.timeout.connect(self.tick)
            self.timer.start()

    def tick(self):
        """Watchdog: how much later than planned did we get our turn?"""
        now = self.clock()
        late = now - self._t - TICK_MS / 1000.0
        self._t = now
        if late >= 0.5:
            self.stalls.append((round(late, 2), self.last))
            self.stalls = sorted(self.stalls, reverse=True)[:5]
            if late >= SLOW_S:
                write({"event": "blockiert", "s": round(late, 2), "zuletzt": self.last, **self.info})

    @contextlib.contextmanager
    def step(self, name: str, **extra):
        """Time one step; ≥ SLOW_S is written at once."""
        t0 = self.clock()
        try:
            yield
        finally:
            d = self.clock() - t0
            s = self.steps.setdefault(name, [0, 0.0, 0.0])
            s[0] += 1
            s[1] += d
            s[2] = max(s[2], d)
            self.last = name
            if d >= SLOW_S:
                write({"event": "langsam", "schritt": name, "s": round(d, 2), **extra, **self.info})

    def answer(self, seconds: float):
        """A preview came back from the render process after ``seconds``."""
        self.requests.append(seconds)
        if seconds >= SLOW_S * 3:
            write({"event": "vorschau-langsam", "s": round(seconds, 2), **self.info})

    def summary(self) -> dict:
        """What the dialog spent its time on."""
        req = self.requests
        return {
            "event": "zusammenfassung",
            **self.info,
            "aktualisiert": self.updates,
            "groesse_gleich_uebersprungen": self.skipped,
            "vorschau_im_programm": self.local,
            "vorschau_prozess": {
                "n": len(req),
                "mittel_s": round(sum(req) / len(req), 2) if req else 0,
                "max_s": round(max(req), 2) if req else 0,
            },
            "schritte": {
                k: {"n": v[0], "summe_s": round(v[1], 2), "max_s": round(v[2], 2)} for k, v in self.steps.items()
            },
            "blockiert": self.stalls,
        }

    def close(self):
        """Dialog closed: stop the watchdog, write the summary."""
        if self.timer is not None:
            self.timer.stop()
        write(self.summary())


def doc_info(path: str | None, pages: int) -> dict:
    """File size and pages for the log lines (no file name: the log goes into bug reports)."""
    mb = 0.0
    try:
        if path and os.path.isfile(path):
            mb = round(os.path.getsize(path) / 1e6, 1)
    except OSError:
        pass
    return {"mb": mb, "seiten": pages}
