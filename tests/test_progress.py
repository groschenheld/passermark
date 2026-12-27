# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
"""1.21.7: heartbeat and cancelling while sending (imposing, Ghostscript, Windows spooling)."""

import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pdfdruck import layout, progress


def test_run_without_hook_is_plain():
    progress.HOOK = None
    r = progress.run([sys.executable, "-c", "print('ok')"])
    assert r.returncode == 0 and r.stdout.strip() == "ok"


def test_run_beats_and_cancel_kills_the_program():
    beats = []
    progress.HOOK = lambda: beats.append(1)
    try:
        r = progress.run([sys.executable, "-c", "import time; time.sleep(0.5); print('fertig')"])
        assert r.stdout.strip() == "fertig" and len(beats) >= 2  # alive while it runs

        def stop():
            raise progress.Cancelled()

        progress.HOOK = stop
        t0 = time.monotonic()
        try:
            progress.run([sys.executable, "-c", "import time; time.sleep(30)"])
            raise AssertionError("not cancelled")
        except progress.Cancelled:
            pass
        assert time.monotonic() - t0 < 5  # the program was stopped, not waited for
    finally:
        progress.HOOK = None


def test_impose_ticks_per_sheet_and_can_be_cancelled():
    import pypdfium2 as pdfium

    src = pdfium.PdfDocument.new()
    for _ in range(6):
        src.new_page(298, 420).close()
    s = layout.LayoutSettings(handling="multiple", nup=2)
    sheet = layout.Sheet(595, 842)
    from pdfdruck import printjob

    plans = printjob.make_plans([src.get_page_size(i) for i in range(6)], list(range(6)), sheet, s, False)
    ticks = []
    progress.HOOK = lambda: ticks.append(1)
    try:
        layout.impose_with(src, sheet, plans, s).close()
        assert len(ticks) == len(plans) == 3

        def stop():
            raise progress.Cancelled()

        progress.HOOK = stop
        try:
            layout.impose_with(src, sheet, plans, s)
            raise AssertionError("not cancelled")
        except progress.Cancelled:
            pass
    finally:
        progress.HOOK = None


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
    print("OK")
