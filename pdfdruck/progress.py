# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Heartbeat and cancelling for long work in the main thread (1.21.7): imposing, Ghostscript, Windows spooling.

The print dialog sets :data:`HOOK` while it sends: the window keeps repainting, and a click on "Abbrechen" makes
the hook raise :class:`Cancelled`. Without a hook (command line, tests) :func:`tick` does nothing."""

from __future__ import annotations

import subprocess
import time

HOOK = None  # callable without arguments; may raise Cancelled
POLL_S = 0.1  # how often a running Ghostscript is looked at


class Cancelled(Exception):
    """The user cancelled the job before it reached the printer."""


def tick() -> None:
    """Let the interface breathe; raises :class:`Cancelled` when the user cancelled."""
    if HOOK is not None:
        HOOK()


def run(cmd: list, timeout: float = 600, **kw) -> subprocess.CompletedProcess:
    """Like ``subprocess.run(cmd, capture_output=True, text=True)`` – but with a heartbeat while it runs. Cancelling
    stops the program. Without a hook it is subprocess.run."""
    if HOOK is None:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, **kw)
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, **kw)
    end = time.monotonic() + timeout
    try:
        while True:
            try:
                out, err = p.communicate(timeout=POLL_S)
                return subprocess.CompletedProcess(cmd, p.returncode, out, err)
            except subprocess.TimeoutExpired:
                if time.monotonic() > end:
                    raise
                tick()
    except BaseException:
        p.kill()
        try:
            p.communicate(timeout=5)
        except Exception:  # noqa: BLE001 – cleanup after kill
            pass
        raise
