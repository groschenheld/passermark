# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
"""Verwaltung → Druckerstandards → Druckweg und Vorrastern without a screen (Qt stand-in from tests/_qtstub): a direct
route is only stored after a successful check, an edited address drops it again."""

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

SCRIPT = r"""
import os, sys, tempfile, threading
os.environ["XDG_CONFIG_HOME"] = tempfile.mkdtemp(prefix="pm-routegui-")
from PySide6 import QtWidgets as W


class Combo(W.QComboBox):
    def __init__(self, *a):
        self.items, self.i = [], -1
    def addItem(self, text, data=None):
        self.items.append((text, data))
        if self.i < 0:
            self.i = 0
    def clear(self):
        self.items, self.i = [], -1
    def count(self):
        return len(self.items)
    def findData(self, d):
        return next((k for k, (_t, x) in enumerate(self.items) if x == d), -1)
    def setCurrentIndex(self, i):
        self.i = i
    def currentData(self):
        return self.items[self.i][1] if 0 <= self.i < len(self.items) else None
    def blockSignals(self, b):
        return False


class Edit(W.QLineEdit):
    def __init__(self, t="", *a):
        self.t = t
    def text(self):
        return self.t
    def setText(self, t):
        self.t = t

from pdfdruck.gui import admindialog as A
A.QComboBox, A.QLineEdit = Combo, Edit
from pdfdruck import config, printers, printroute
import test_printroute as TR
class Q:
    def __init__(s, n, model=""):
        s.name, s.model, s.is_default, s.uri = n, model, False, "socket://127.0.0.1"
printers.list_printers = lambda: [Q("CW", "Canon ColorWave 3600 PS")]
from pdfdruck.session import Session
sess = Session(config.load())
class Caps:
    backend = "cups"; groups = []; options = {}; roles = {}; page_sizes = {}
sess.caps_for = lambda *a, **k: Caps()
d = A.AdminDialog(None, sess)
d._show_printer()
pc = d._pcfg("CW")
assert d.cmb_route.currentData() == "" and "route" not in pc
srv = TR._server()
uri = f"ipp://127.0.0.1:{srv.server_port}/ipp/print"
TR._Ipp.printer = TR._ipp_answer(0, [(0x41, "printer-make-and-model", b"Canon ColorWave 3600"), (0x49, "document-format-supported", b"application/pdf")], group=4)
d.cmb_route.setCurrentIndex(d.cmb_route.findData("ipp"))
d._route_kind("CW", pc)
assert d.ed_route.text().startswith("ipp://"), d.ed_route.text()
d.ed_route.setText(uri)
d._route_edited("CW", pc)
assert "route" not in pc
d._route_check("CW", pc)
assert pc["route"]["uri"] == uri and pc["route"]["answer"] == "Canon ColorWave 3600", pc
from pdfdruck import cfgvalidate
cfgvalidate.validate(d.cfg, str(config.ICC_DIR))
d.ed_route.setText(uri + "x")
d._route_edited("CW", pc)
assert "route" not in pc
# the same per printer in the print windows (user setting, before the administration's)
from pdfdruck.gui import routebox as RB
RB.QComboBox, RB.QLineEdit = Combo, Edit
changed = []
sess.cfg = {"printers": {}}
rb = RB.RouteBox(sess, lambda: changed.append(1))
rb.set_printer("CW", "Canon ColorWave 3600 PS")
assert rb.cmb_kind.currentData() == "" and printroute.route_for(sess.cfg, "CW").kind == "driver"
rb.cmb_kind.setCurrentIndex(rb.cmb_kind.findData("ipp"))
rb._kind_changed()
assert rb.ed_uri.text().startswith("ipp://") and printroute.route_for(sess.cfg, "CW").kind == "driver"
TR._Ipp.printer = TR._ipp_answer(0, [(0x41, "printer-make-and-model", b"Canon ColorWave 3600"), (0x49, "document-format-supported", b"application/pdf")], group=4)
rb.ed_uri.setText(uri)
rb._check()
r = printroute.route_for(sess.cfg, "CW")
assert r.uri == uri and r.answer == "Canon ColorWave 3600" and changed, r
assert printroute.route_for({}, "CW").uri == uri            # remembered for the user, every window
rb.cmb_fmt.setCurrentIndex(rb.cmb_fmt.findData("pwg"))
rb._fmt_changed()                                             # data format: no new check, the address stays
assert printroute.route_for({}, "CW").fmt == "pwg" and "PWG" in printroute.label(printroute.route_for({}, "CW"))
rb.cmb_kind.setCurrentIndex(rb.cmb_kind.findData(""))
rb._kind_changed()                                            # driver: at once, also over an admin route
admin = {"printers": {"CW": {"route": {"uri": "ipp://10.9.9.9/ipp/print"}}}}
assert printroute.route_for(admin, "CW").kind == "driver"
printroute.set_user_route("CW", None)
assert printroute.route_for(admin, "CW").uri == "ipp://10.9.9.9/ipp/print"
srv.shutdown()
# tools that make a new document: settings for core.JOBS
from pdfdruck.gui import tooldialogs as TD
TD.QComboBox = Combo
rd = TD.RasterDialog()
assert rd.settings()["dpi"] == 300 and set(rd.settings()) == {"dpi", "gray", "crisp"}
cd = TD.RgbCareDialog()
assert set(cd.settings()) == {"tag", "gray", "profiles"}
print("ROUTE-GUI-OK")
"""


def test_route_admin():
    env = dict(
        os.environ, PYTHONPATH=os.pathsep.join([os.path.join(HERE, "_qtstub"), ROOT, HERE]), PASSERMARK_LANG="de"
    )
    r = subprocess.run([sys.executable, "-c", SCRIPT], capture_output=True, text=True, env=env, timeout=300)
    assert "ROUTE-GUI-OK" in r.stdout, r.stdout[-2000:] + r.stderr[-4000:]


if __name__ == "__main__":
    test_route_admin()
    print("ok test_route_admin")
