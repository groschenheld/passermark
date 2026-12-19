# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
"""Change log in the PDF (1.21.4): what Passermark changed, kept in the document itself.

Every job (CMYK, colour rules, bleed, repairs, RGB care, rastering …) adds one event to the standard XMP history
(``xmpMM:History``, events of type ``stEvt``: action, when, softwareAgent, parameters). Any XMP-aware program shows
it (Acrobat: Properties → Additional Metadata → History); Passermark shows it under Properties → "Änderungen".
Events of other programs in the history stay as they are. Recording never makes a job fail.
"""

from __future__ import annotations

import datetime
import io
import logging

from .l10n import tr

log = logging.getLogger(__name__)

NS = {
    "x": "adobe:ns:meta/",
    "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
    "xmpMM": "http://ns.adobe.com/xap/1.0/mm/",
    "stEvt": "http://ns.adobe.com/xap/1.0/sType/ResourceEvent#",
}
FIELDS = ("action", "when", "softwareAgent", "parameters", "changed", "instanceID")
MAX_TEXT = 400


def _q(prefix: str, name: str) -> str:
    return "{" + NS[prefix] + "}" + name


def label(kind: str) -> str:
    """Name of a job as the user knows it from the menus."""
    return {
        "cutcontour": tr("CutContour erzeugen"),
        "separate": tr("Objekte trennen"),
        "manip": tr("Dokument-Manipulation"),
        "repair": tr("Reparieren"),
        "preflight_fix": tr("Prüfung: Korrektur"),
        "impose": tr("Ausschießen"),
        "vdp": tr("Variable Daten"),
        "split": tr("Seiten teilen"),
        "shrink": tr("Datei verkleinern"),
        "press": tr("Für Druckerei ausgeben"),
        "colorrules": tr("Farbregeln"),
        "bleed": tr("Anschnitt erzeugen"),
        "autofix": tr("Alles reparieren"),
        "raster": tr("Rastern"),
        "rgbcare": tr("RGB pflegen"),
    }.get(kind, kind)


def _value(v) -> str:
    if isinstance(v, bool):
        return "1" if v else "0"
    if isinstance(v, float):
        return f"{v:g}"
    if isinstance(v, dict):
        return "{" + ", ".join(f"{k}={_value(x)}" for k, x in v.items()) + "}"
    if isinstance(v, (list, tuple)):
        return "[" + ", ".join(_value(x) for x in v[:8]) + (" …" if len(v) > 8 else "") + "]"
    return str(v)


def describe(kind: str, settings=None, options: dict | None = None) -> str:
    """Short text for the history: the job and only the settings that differ from the defaults."""
    from . import core

    text = label(kind)
    try:
        if settings is not None:
            data = core.settings_to_dict(settings)
            diff = core.compact_settings(type(settings), data)
            parts = [f"{k}={_value(v)}" for k, v in diff.items() if v not in ("", None, [], {})]
            if parts:
                text += ": " + ", ".join(parts)
    except Exception:  # noqa: BLE001 – the label alone is enough
        pass
    pages = (options or {}).get("pages")
    if pages:
        text += " · " + tr("Seiten {0}").format(", ".join(str(p + 1) for p in list(pages)[:12]))
    return text if len(text) <= MAX_TEXT else text[: MAX_TEXT - 1] + "…"


def _now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).astimezone().replace(microsecond=0).isoformat()


def _tree(pdf):
    """The XMP of ``pdf`` as an lxml tree (created if missing) – or None if it cannot be read."""
    from lxml import etree

    if "/Metadata" not in pdf.Root:
        with pdf.open_metadata(set_pikepdf_as_editor=False) as md:
            md["xmp:MetadataDate"] = _now()
    raw = pdf.Root.Metadata.read_bytes()
    parser = etree.XMLParser(remove_blank_text=False, resolve_entities=False, no_network=True)
    return etree.parse(io.BytesIO(raw), parser)


def _history_seq(tree, create: bool):
    from lxml import etree

    root = tree.getroot()
    rdf = root if root.tag == _q("rdf", "RDF") else root.find(".//" + _q("rdf", "RDF"))
    if rdf is None:
        return None
    hist = rdf.find(".//" + _q("xmpMM", "History"))
    if hist is None:
        if not create:
            return None
        desc = rdf.find(_q("rdf", "Description"))
        if desc is None:
            desc = etree.SubElement(rdf, _q("rdf", "Description"))
            desc.set(_q("rdf", "about"), "")
        hist = etree.SubElement(desc, _q("xmpMM", "History"), nsmap={"xmpMM": NS["xmpMM"]})
    seq = hist.find(_q("rdf", "Seq"))
    if seq is None and create:
        seq = etree.SubElement(hist, _q("rdf", "Seq"))
    return seq


def add_event(pdf, parameters: str, action: str = "edited") -> None:
    """Append one event to the XMP history of the open pikepdf ``pdf`` (saved by the caller)."""
    from lxml import etree

    from . import __version__

    tree = _tree(pdf)
    seq = _history_seq(tree, create=True)
    if seq is None:
        raise ValueError("XMP without rdf:RDF")
    li = etree.SubElement(seq, _q("rdf", "li"), nsmap={"stEvt": NS["stEvt"]})
    li.set(_q("rdf", "parseType"), "Resource")
    for name, value in (
        ("action", action),
        ("when", _now()),
        ("softwareAgent", f"Passermark {__version__}"),
        ("parameters", parameters),
    ):
        etree.SubElement(li, _q("stEvt", name)).text = value
    pdf.Root.Metadata.write(etree.tostring(tree, encoding="utf-8"))


def record(path: str, parameters: str, action: str = "edited") -> bool:
    """Add one event to the history of the PDF file ``path`` (in place). False if that was not possible –
    the file stays untouched then."""
    import pikepdf

    try:
        with pikepdf.open(path, allow_overwriting_input=True) as pdf:
            if pdf.is_encrypted:
                return False  # would have to be saved encrypted again – leave it alone
            add_event(pdf, parameters, action)
            pdf.save(path, fix_metadata_version=False)  # keep the XMP as written
        return True
    except Exception as e:  # noqa: BLE001 – the change log is a convenience, the job is done
        log.info("Änderungsprotokoll nicht geschrieben (%s): %s", path, e)
        return False


def history(pdf) -> list[dict]:
    """All events of the XMP history of the open pikepdf ``pdf`` (also those of other programs), oldest first:
    [{"action", "when", "softwareAgent", "parameters", …}]."""
    if "/Metadata" not in pdf.Root:
        return []
    try:
        seq = _history_seq(_tree(pdf), create=False)
    except Exception:  # noqa: BLE001 – unreadable XMP: no history
        return []
    if seq is None:
        return []
    out = []
    for li in seq.findall(_q("rdf", "li")):
        ev = {}
        for node in [li, *li.findall(_q("rdf", "Description"))]:
            for name in FIELDS:
                v = node.get(_q("stEvt", name))
                if v:
                    ev[name] = v
                child = node.find(_q("stEvt", name))
                if child is not None and (child.text or "").strip():
                    ev[name] = child.text.strip()
        if ev:
            out.append(ev)
    return out
