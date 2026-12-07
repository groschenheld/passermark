# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
"""Window *Zusatzinhalte*, the settings window built from an add-on's description and the badge in the plan window
– without a screen (Qt stand-in from tests/_qtstub)."""

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

SCRIPT = r"""
import json, os, sys, tempfile
from test_addons import make_addon   # sets its own temporary settings, state and admin folders
admin = os.environ["PDFDRUCK_CONFIG_DIR"]
with open(os.path.join(admin, "defaults.json"), "w") as f:
    json.dump({"version": 1, "addons": {"online": False}}, f)   # no GitHub in the test
from pdfdruck import addons
from pdfdruck.gui import addondialog as AD

with tempfile.TemporaryDirectory() as d:
    addons.install_folder(make_addon(d))
assert addons.admin_settings()["online"] is False
dlg = AD.AddonsDialog()
assert [i.manifest.id for i in dlg.inst] == ["test-dev"] and dlg.remotes == []
lo = addons.manager().loaded["test-dev"]
lo.media = ["Plain", "Photo"]
lo.settings_spec = {
    "title": "Kalibrierung",
    "table": {"rows": "media", "columns": [{"key": "brightness", "label": "Hell", "type": "int", "default": 0},
                                           {"key": "temperature", "label": "T", "type": "int", "default": 0,
                                            "color_only": True}]},
    "fields": [{"key": "quality", "label": "Q", "type": "choice", "choices": [["5", "Hoch"]], "default": "5"},
               {"key": "on", "label": "An", "type": "bool", "default": True}],
}
sd = AD.AddonSettingsDialog(lo)
assert sd.rows == ["Photo", "Plain"] and len(sd.fields) == 2 and len(sd.cols) == 2
sd._save()
saved = addons.settings_of("test-dev")
assert set(saved["table"]) == {"Photo", "Plain"} and "quality" in saved and "on" in saved
# sources window
src = AD.SourcesDialog()
assert [x.repo for x in src.srcs] == ["groschenheld/passermark"]
addons.add_source(addons.parse_source("acme/plotter-addons"))
src._fill()
assert [x.by for x in src.srcs] == ["passermark", "user"]
# badge: only for the printer the add-on is meant for
b = AD.make_badge()
assert AD.show_badge(b, "Canon C3822i") is False
assert AD.show_badge(b, "TEST PLOTTER 44") is True          # the add-on route is used by default
addons.set_route("TEST PLOTTER 44", "")
assert AD.show_badge(b, "TEST PLOTTER 44") is False
# after the update check: nothing to say -> no question
AD.report_updates({"installed": [], "available": []})
print("ADDON-GUI-OK")
"""


def test_addon_windows():
    env = dict(
        os.environ, PYTHONPATH=os.pathsep.join([os.path.join(HERE, "_qtstub"), ROOT, HERE]), PASSERMARK_LANG="de"
    )
    r = subprocess.run([sys.executable, "-c", SCRIPT], capture_output=True, text=True, env=env, timeout=300)
    assert "ADDON-GUI-OK" in r.stdout, r.stdout[-2000:] + r.stderr[-4000:]


if __name__ == "__main__":
    test_addon_windows()
    print("ok test_addon_windows")
