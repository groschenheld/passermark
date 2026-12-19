# SPDX-License-Identifier: GPL-3.0-or-later
"""Print dialog timing (gui/printdiag.py, 1.21.6): blocks of the window, slow steps, preview answers, summary –
in druck-vorschau.log and in the bug report."""

import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))

TMP = tempfile.mkdtemp(prefix="pm-printdiag-")
for k in ("XDG_CONFIG_HOME", "XDG_STATE_HOME", "XDG_CACHE_HOME", "APPDATA", "LOCALAPPDATA", "PDFDRUCK_CONFIG_DIR"):
    os.environ[k] = TMP  # own folders, touch nothing of the user's

from pdfdruck import bugreport, crashlog  # noqa: E402
from pdfdruck.gui import printdiag  # noqa: E402


class Clock:
    def __init__(self):
        self.t = 100.0

    def __call__(self):
        return self.t


def _lines():
    p = os.path.join(crashlog.log_dir(), printdiag.LOG)
    with open(p, encoding="utf-8") as f:
        return [json.loads(ln.split(" ", 1)[1]) for ln in f.read().splitlines()]


def test_steps_blocks_answers_summary():
    clk = Clock()
    d = printdiag.PrintDiag(None, {"mb": 70.0, "seiten": 88}, clock=clk)
    with d.step("boegen"):
        clk.t += 0.2
    with d.step("vorschau-im-programm"):
        clk.t += 2.5  # slow: written at once
    d.local += 1
    d.tick()  # watchdog came 2.6 s late (planned every 0.1 s)
    clk.t += 0.15
    d.tick()  # on time
    d.answer(0.4)
    d.answer(4.0)  # slow answer of the render process
    d.updates, d.skipped = 3, 7
    d.close()
    lines = _lines()
    ev = [x["event"] for x in lines]
    assert ev == ["langsam", "blockiert", "vorschau-langsam", "zusammenfassung"], ev
    assert lines[0]["schritt"] == "vorschau-im-programm" and lines[0]["s"] == 2.5 and lines[0]["seiten"] == 88
    assert lines[1]["zuletzt"] == "vorschau-im-programm" and lines[1]["s"] == 2.6
    summ = lines[-1]
    assert summ["vorschau_im_programm"] == 1 and summ["groesse_gleich_uebersprungen"] == 7
    assert summ["vorschau_prozess"] == {"n": 2, "mittel_s": 2.2, "max_s": 4.0}
    assert summ["schritte"]["boegen"] == {"n": 1, "summe_s": 0.2, "max_s": 0.2}
    assert summ["blockiert"] == [[2.6, "vorschau-im-programm"]] or summ["blockiert"] == [(2.6, "vorschau-im-programm")]
    text = bugreport.recent_logs()
    assert "druck-vorschau.log" in text and "zusammenfassung" in text
    assert text.rstrip().endswith("}")  # the timing comes last: it survives when the report is cut from the front


def test_log_keeps_last_lines_and_doc_info():
    for i in range(printdiag.LOG_LINES + 20):
        printdiag.write({"event": "x", "i": i})
    lines = _lines()
    assert len(lines) == printdiag.LOG_LINES and lines[-1]["i"] == printdiag.LOG_LINES + 19
    f = os.path.join(TMP, "a.pdf")
    with open(f, "wb") as fh:
        fh.write(b"%PDF" + b"0" * 2_500_000)
    assert printdiag.doc_info(f, 12) == {"mb": 2.5, "seiten": 12}
    assert printdiag.doc_info(None, 3) == {"mb": 0.0, "seiten": 3}


def test_resize_without_change_renders_nothing():
    """Resizing the window or the layout moving without a new preview size: no new rendering of the sheet."""
    sys.path.insert(0, os.path.join(HERE, "_qtstub"))
    from pdfdruck.gui import printdialog as pd

    class P:
        def __init__(self):
            self.w, self.h = 600, 800

        def width(self):
            return self.w

        def height(self):
            return self.h

    class Fake:
        _timed_preview = pd.PrintDialog._timed_preview

        def __init__(self):
            self.preview, self.diag = P(), printdiag.PrintDiag(None, {})
            self._pv_dirty, self._pv_size, self.n = True, None, 0

        def _update_preview(self):
            self.n += 1

    f = Fake()
    f._timed_preview()  # first time: renders
    f._timed_preview()  # resize event, same size: nothing
    f.preview.h = 700
    f._timed_preview()  # really smaller: renders
    f._pv_dirty = True
    f._timed_preview()  # setting changed: renders
    assert f.n == 3 and f.diag.skipped == 1 and f.diag.updates == 3


if __name__ == "__main__":
    for k, fn in list(globals().items()):
        if k.startswith("test_"):
            fn()
            print("ok", k)
