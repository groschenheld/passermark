# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
"""Every visible text of the add-on has its translation in lang/en, hu, fr, es with the same placeholders; every
public function and class has a docstring; addon.json is valid; the add-on never imports the core."""

import ast
import json
import os
import re

from _stub import ADDON, load_addon, run

LANGS = ("en", "hu", "fr", "es")


def _sources():
    for name in sorted(os.listdir(ADDON)):
        if name.endswith(".py"):
            path = os.path.join(ADDON, name)
            with open(path, encoding="utf-8") as f:
                yield name, ast.parse(f.read())


def texts() -> set:
    """German source texts: tr("…") literals plus the labels of the settings description."""
    out = set()
    for _name, tree in _sources():
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and n.args and isinstance(n.args[0], ast.Constant):
                f = n.func
                fname = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
                if fname == "tr" and isinstance(n.args[0].value, str):
                    out.add(n.args[0].value)
    spec = load_addon().SETTINGS
    out.add(spec["title"])
    out.update(c["label"] for c in spec["table"]["columns"])
    out.update(f["label"] for f in spec["fields"])
    out.update(t for f in spec["fields"] for _k, t in f.get("choices", []))
    return out


def test_translations_complete():
    """Each text in each language, placeholders kept, no stale entries."""
    want = texts()
    assert len(want) >= 4
    for code in LANGS:
        with open(os.path.join(ADDON, "lang", f"{code}.json"), encoding="utf-8") as f:
            table = json.load(f)
        missing = sorted(want - set(table))
        assert not missing, (code, missing)
        stale = sorted(set(table) - want)
        assert not stale, (code, stale)
        for k, v in table.items():
            assert sorted(re.findall(r"\{\d\}", k)) == sorted(re.findall(r"\{\d\}", v)), (code, k, v)


def test_docstrings():
    """Modules, public classes and functions have docstrings."""
    missing = []
    for name, tree in _sources():
        if not ast.get_docstring(tree):
            missing.append(name)
        nodes = list(tree.body)
        while nodes:
            n = nodes.pop()
            public = isinstance(n, (ast.FunctionDef, ast.ClassDef)) and not n.name.startswith("_")
            if public and not ast.get_docstring(n):
                missing.append(f"{name}:{n.lineno} {n.name}")
            if isinstance(n, ast.ClassDef):
                nodes.extend(n.body)
    assert not missing, missing


def test_no_core_imports_and_spdx():
    """Only the API and the standard library: no import of pdfdruck; every file has the GPL SPDX head."""
    allowed = {"__future__", "ctypes", "os", "re", "socket", "sys", "urllib"}
    for name, tree in _sources():
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                assert all(a.name.split(".")[0] in allowed for a in n.names), (name, [a.name for a in n.names])
            if isinstance(n, ast.ImportFrom) and n.module and not n.level:
                assert n.module.split(".")[0] in allowed, (name, n.module)
        with open(os.path.join(ADDON, name), encoding="utf-8") as f:
            assert f.readline().startswith("# SPDX-License-Identifier: GPL-3.0-or-later"), name


def test_addon_json():
    """addon.json as in the specification: id = folder name, API 1, entry exists."""
    with open(os.path.join(ADDON, "addon.json"), encoding="utf-8") as f:
        meta = json.load(f)
    assert meta["format"] == "passermark-addon" and meta["api"] == 1
    assert meta["id"] == os.path.basename(ADDON) and re.fullmatch(r"[a-z0-9-]+", meta["id"])
    assert os.path.isfile(os.path.join(ADDON, meta["entry"]))
    assert re.fullmatch(r"\d+\.\d+\.\d+", meta["version"]) and re.fullmatch(r"\d+\.\d+\.\d+", meta["requires"])
    assert meta["kind"] == "device"
    assert meta["match"]["printer"] and meta["match"]["ipp_model"]


if __name__ == "__main__":
    run(dict(globals()))
