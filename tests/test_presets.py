# SPDX-License-Identifier: GPL-3.0-or-later
"""Presets (save/load/delete, recently used, command line with preset names), password-protected PDF,
window workspaces (Qt stub) and unique keyboard shortcuts."""

import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
SAMPLE = os.path.join(HERE, "sample.pdf")

TMP = tempfile.mkdtemp(prefix="pm-presets-")
os.environ["XDG_CONFIG_HOME"] = TMP  # own storage, touch nothing of the user's
os.environ["APPDATA"] = TMP

from pdfdruck import core, cutcontour, presets  # noqa: E402
from pdfdruck.layout import LayoutSettings  # noqa: E402


def test_roundtrip_and_list():
    s = cutcontour.CutSettings(shape="rounded", corner_mm=4.5, bleed_mm=3.0)
    s.detect.tolerance = 55
    p = presets.save("cutcontour", "Sticker rund", s)
    assert os.path.isfile(p) and os.path.dirname(p).endswith(os.path.join("presets", "cutcontour"))
    assert presets.list_presets("cutcontour") == ["Sticker rund"]
    t = presets.load("cutcontour", "Sticker rund")
    assert t.shape == "rounded" and t.corner_mm == 4.5 and t.bleed_mm == 3.0 and t.detect.tolerance == 55
    with open(p, encoding="utf-8") as f:
        assert json.load(f)["job"] == "cutcontour"  # same format as `passermark-cli settings`
    presets.delete("cutcontour", "Sticker rund")
    assert presets.list_presets("cutcontour") == []


def test_names_and_last():
    for bad in ("", "  ", "../..", "..."):
        try:
            presets.clean_name(bad)
            raise AssertionError(bad)
        except ValueError:
            pass
    assert presets.clean_name('a/b:c*?"<>|d') == "abcd"
    assert presets.load_last("manip") is None
    from pdfdruck.cmyk import ManipSettings

    presets.save_last("manip", ManipSettings(crop=True, crop_size="A5"))
    last = presets.load_last("manip")
    assert last.crop and last.crop_size == "A5"
    assert presets.list_presets("manip") == []  # "last used" is not in the list


def test_print_layout_kind():
    L = LayoutSettings(handling="booklet", booklet_gutter_mm=4.0, step_repeat=True, sr_cols=3)
    presets.save(presets.PRINT, "Heft A5", L)
    M = presets.load(presets.PRINT, "Heft A5")
    assert M.handling == "booklet" and M.booklet_gutter_mm == 4.0 and M.step_repeat and M.sr_cols == 3
    try:
        presets.load("cutcontour", "Heft A5")
        raise AssertionError("falscher Auftrag")
    except FileNotFoundError:
        pass


def test_migrate_print_presets_from_17():
    """Version 1.7 stored print presets under "druck" – they are adopted and apply to `impose`."""
    import shutil

    shutil.rmtree(presets.job_dir(presets.PRINT), ignore_errors=True)
    old = os.path.join(presets.root_dir(), "druck")
    os.makedirs(old, exist_ok=True)
    core.save_settings(os.path.join(old, "Alt.json"), "druck", {"handling": "booklet"})
    assert "Alt" in presets.list_presets(presets.PRINT)
    assert presets.load(presets.PRINT, "Alt").handling == "booklet"


def test_wrong_kind_rejected():
    p = presets.save("manip", "x", core.settings_class("manip")())
    os.makedirs(presets.job_dir("cutcontour"), exist_ok=True)
    os.replace(p, presets.path_for("cutcontour", "x"))
    try:
        presets.load("cutcontour", "x")
        raise AssertionError("muss abgelehnt werden")
    except ValueError:
        pass
    presets.delete("cutcontour", "x")


def _cli(*args):
    env = dict(os.environ, PYTHONPATH=ROOT, PASSERMARK_LANG="de", PASSERMARK_WORKERS="1")
    return subprocess.run(
        [sys.executable, "-m", "pdfdruck.cli", *args], capture_output=True, text=True, env=env, cwd=ROOT, timeout=300
    )


def test_cli_preset_by_name():
    from pdfdruck.cmyk import ManipSettings

    presets.save("manip", "A5 zuschneiden", ManipSettings(crop=True, crop_size="A5"))
    r = _cli("presets", "manip")
    assert r.returncode == 0 and r.stdout.strip() == "A5 zuschneiden", (r.stdout, r.stderr)
    out = os.path.join(TMP, "a5.pdf")
    r = _cli("manip", SAMPLE, out, "--preset", "A5 zuschneiden", "--quiet")
    assert r.returncode == 0, r.stderr
    import pypdfium2 as pdfium

    d = pdfium.PdfDocument(out)
    w, h = d.get_page_size(0)
    d.close()
    assert abs(min(w, h) - 148 / 25.4 * 72) < 1.5, (w, h)
    r = _cli("manip", SAMPLE, out, "--preset", "gibtsnicht")
    assert r.returncode == 2 and "A5 zuschneiden" in r.stderr, r.stderr


def test_pdf_with_password():
    import pikepdf
    import pypdfium2 as pdfium

    from pdfdruck import printers, printjob

    caps = printers.pdf_caps()
    sess = type("S", (), {"caps_for": lambda self, n: caps})()
    out = os.path.join(TMP, "geschützt.pdf")
    doc = pdfium.PdfDocument(SAMPLE)
    printjob.submit_document(
        doc,
        "x.pdf",
        sess,
        printers.PDF_TARGET,
        [0],
        LayoutSettings(),
        1,
        True,
        False,
        values=dict(caps.defaults(), __out__=out, __password__="geheim"),
    )
    doc.close()
    try:
        pikepdf.open(out).close()
        raise AssertionError("ohne Passwort lesbar")
    except pikepdf.PasswordError:
        pass
    with pikepdf.open(out, password="geheim") as p:
        assert len(p.pages) == 1 and p.is_encrypted
    assert not os.path.exists(out + ".part")


GUI = r"""
import sys, types
from pdfdruck.gui import mainwindow, pageview
pageview.PageView._dpi_scale = lambda self: 1.0
pageview.PageView.page_zoom = lambda self, i: 1.0
from pdfdruck import config, l10n
from pdfdruck.gui.common import Session, window_modal_dialogs
window_modal_dialogs(); window_modal_dialogs()      # twice: must not hook in twice
import pypdfium2 as pdfium
w = mainwindow.MainWindow(types.SimpleNamespace(view_single=True, session=Session(config.BUILTIN), windows=[]))
w._set_doc(pdfium.PdfDocument(sys.argv[1]), sys.argv[1], "x.pdf", False)
# 1.19.0: no workspaces – tab "Werkzeuge" opens the tools panel, the layout switches follow the view mode
w.tab_tools.setChecked(True); w.tab_tools.setChecked(False)  # (the stub cannot tell visibility – must not fail)
assert w.view.view_mode.name == "single"
w._set_layout("continuous")
assert w.view.view_mode.name == "continuous"
w._set_layout("grid", columns=4)
assert w.view.view_mode.spec() == {"mode": "grid", "columns": 4} and w._last_multi == "grid"
w._set_layout("facing")
assert w._last_multi == "facing"
w._set_layout("single")
assert w.view.view_mode.name == "single"
w._edit_mode(True)
w._open_presets_dir()
# dialogs with a preset bar can be built and adopt presets
from pdfdruck.gui import objectsdialog as od, manipdialog as md
from pdfdruck import cutcontour, cmyk, presets
od._CutWorker.start = lambda self: None
od._CutWorker.isRunning = lambda self: False
presets.save_last("cutcontour", cutcontour.CutSettings(shape="heart", bleed_color="#ff0000"))
dlg = od.CutContourDialog(None, pdfium.PdfDocument(sys.argv[1]), 0)
dlg._load_settings(cutcontour.CutSettings(shape="rect"))
assert dlg._bcol == "#ff0000"                       # most recently used bleed colour adopted
dlg.presetbar.refresh()
s = Session(config.BUILTIN)
md_dlg = md.ManipDialog(None, pdfium.PdfDocument(sys.argv[1]), s, 0, "all")
md_dlg.panel.load_settings(cmyk.ManipSettings(crop=True, crop_size="A5"))
from pdfdruck.gui import printdialog as pd
from pdfdruck.layout import LayoutSettings
pdlg = pd.PrintDialog(None, pdfium.PdfDocument(sys.argv[1]), sys.argv[1], 0, s)
pdlg._load_layout(LayoutSettings(handling="booklet", cols=2, rows=3, booklet_kind="grouped", booklet_per_sig=2,
                                 booklet_fold_marks=True))
imp = pdlg._preset_settings()
# booklet as spreads: load the preset, unlock the arrangement, imposition via the spreads
pdlg._load_layout(LayoutSettings(handling="booklet", booklet_nutzen=True, booklet_spread="top", sr_join="bleed"))
pdlg._sync_enabled()
from pdfdruck import layout as _lay
_s = _lay.LayoutSettings(handling="booklet", booklet_nutzen=True)
pdlg.trims = _lay.page_trims(pdlg.doc)
_ss = pdlg._spreads(list(range(len(pdlg.doc))), _s)
assert _ss.step_repeat and pdlg._spr_doc is not None and len(pdlg._spr_pages) >= 1
pdlg._spr_active = True
assert pdlg._print_doc() is pdlg._spr_doc and pdlg._base_print_doc() is not pdlg._spr_doc
# 1.21.7: yellow "Auf Standard zurücksetzen" – layout incl. step & repeat back to the default, printer stays
_loaded, _orig_load, _printer_before = [], pdlg._load_layout, s.printer
pdlg._load_layout = _loaded.append
pdlg._reset_all()
pdlg._load_layout = _orig_load
assert _loaded and _loaded[-1] == LayoutSettings.from_dict(s.cfg.get("layout")) and not _loaded[-1].step_repeat
assert s.printer == _printer_before
from pdfdruck.gui.vdpdialog import VdpDialog
vd = VdpDialog(None, pdfium.PdfDocument(sys.argv[1]), 0)
vd._add("qr"); vd._add("ean13"); vd._select(0); vd._delete(); vd._refresh(); n_before = len(vd.fields); vd._reset(); vd._add("qr"); vd._add("ean13")
assert len(vd.fields) >= 2 and vd.fields[-1].kind == "ean13"      # Qt stub: deleting without a real selection
w._open_presets_dir()
from pdfdruck.gui.customsizes import CustomSizesDialog
CustomSizesDialog(None)
s.refresh_custom_sizes()
from pdfdruck.layout import ImposeSettings
assert isinstance(imp, ImposeSettings)              # the Qt stand-in delivers no real field values
# second program start without a file -> new window
from pdfdruck import app as appmod
import json as _json
ctl = appmod.Controller()
made = []
ctl.new_window = lambda: made.append(1) or types.SimpleNamespace(raise_=lambda: None, activateWindow=lambda: None)
class Sock:
    def __init__(s, msg): s.msg = msg
    def canReadLine(s): return True
    def readLine(s): return (_json.dumps(s.msg) + "\n").encode()
    def write(s, b): pass
    def flush(s): pass
    def deleteLater(s): pass
    disconnected = types.SimpleNamespace(connect=lambda f: None)
ctl._on_ready(Sock({"cmd": "open", "files": []}))
assert made == [1], made
# tabs: from within the program -> same frame; from outside / new window -> its own frame
ctl2 = appmod.Controller()
w1 = ctl2.new_window()
w2 = ctl2.new_window(tab_of=w1)
w3 = ctl2.new_window()
assert w1._host is w2._host and w3._host is not w1._host and len(ctl2.hosts) == 2, (w1._host, w2._host, w3._host, ctl2.hosts, ctl2.tabs_enabled())
st = l10n.load_settings(); st["open_in_tabs"] = False; l10n.save_settings(st)
w4 = ctl2.new_window(tab_of=w1)
assert w4._host is not w1._host                     # tabs switched off -> own window
st["open_in_tabs"] = True; l10n.save_settings(st)
n_win = len(ctl2.windows)
ctl2.open_paths([sys.argv[1]], tab_of=w1)           # open button in an empty window: use this window
assert w1.doc is not None and len(ctl2.windows) == n_win, (w1.doc, len(ctl2.windows), n_win)
ctl2.open_paths([sys.argv[1]], tab_of=w1)           # open button with a document open: tab next to it
assert ctl2.windows[-1]._host is w1._host and len(ctl2.windows) == n_win + 1
# window with an open (locked) tool: from outside and as a result -> its own window
ctl2.blocked = lambda w: w._host is w1._host
for w_ in ctl2.windows:
    if w_._host is w1._host and w_ is not w1:
        w_.doc = None                              # empty tab in the locked frame
assert ctl2._target_window()._host is not w1._host
assert ctl2._target_window(w1)._host is not w1._host
del ctl2.blocked
n_hosts = len(ctl2.hosts)
ctl2.open_paths([sys.argv[1]])                      # double click in the file manager: use the empty window / a new one
assert ctl2.windows[-1]._host is not w1._host or len(ctl2.hosts) == n_hosts
w1._detach()
print("ok")
"""


def test_gui_workspaces_and_presetbars():
    env = dict(
        os.environ, PYTHONPATH=os.pathsep.join([os.path.join(HERE, "_qtstub"), ROOT, HERE]), QT_QPA_PLATFORM="offscreen"
    )
    r = subprocess.run([sys.executable, "-c", GUI, SAMPLE], capture_output=True, text=True, env=env, timeout=300)
    assert r.returncode == 0 and r.stdout.strip().endswith("ok"), r.stdout[-2000:] + r.stderr[-4000:]


def test_shortcuts_unique():
    """Every keyboard shortcut in the main window only once (otherwise Qt triggers neither of the two)."""
    gui = os.path.join(ROOT, "pdfdruck", "gui")
    src = "".join(
        open(os.path.join(gui, f), encoding="utf-8").read() for f in sorted(os.listdir(gui)) if f.startswith("main")
    )
    keys = re.findall(r'\bA\(tr\("[^"]*"\),\s*[^\n]*?,\s*"((?:Ctrl|Alt|Shift|F\d|Home|End)[^"]*)"', src)
    seen = {}
    for k in keys:
        seen[k] = seen.get(k, 0) + 1
    dup = sorted(k for k, n in seen.items() if n > 1)
    assert len(keys) > 15, keys
    assert not dup, dup


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
            print("ok", k)
