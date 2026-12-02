# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
"""Generates pdfdruck/docs/passermark-cli-anleitung.pdf (command line with case studies).

    python3 docs/make_cli_howto.py

Regenerate on every new version; the case studies are executed in tests/test_cli_howto.py.
Requires reportlab and the DejaVu Sans / DejaVu Sans Mono fonts.
"""

import os

LANG = os.environ.get("PM_HOWTO_LANG", "de")  # language of the manual: de, en, es, fr, hu
os.environ["PASSERMARK_LANG"] = LANG  # runtime strings from the program (datakinds, vdp) follow it
import sys

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    CondPageBreak,
    KeepTogether,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
from pdfdruck import __version__  # noqa: E402

OUT = os.path.join(ROOT, "pdfdruck", "docs", "passermark-cli-anleitung.pdf")
if LANG != "de":
    OUT = OUT[:-4] + f".{LANG}.pdf"  # e.g. passermark-cli-anleitung.en.pdf
FONT_DIRS = ["/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/dejavu", "C:/Windows/Fonts"]


def _font(name, file):
    for d in FONT_DIRS:
        p = os.path.join(d, file)
        if os.path.exists(p):
            pdfmetrics.registerFont(TTFont(name, p))
            return
    raise SystemExit(f"Schrift {file} nicht gefunden")


_font("DV", "DejaVuSans.ttf")
_font("DV-B", "DejaVuSans-Bold.ttf")
_font("DVM", "DejaVuSansMono.ttf")
pdfmetrics.registerFontFamily("DV", normal="DV", bold="DV-B", italic="DV", boldItalic="DV-B")

MSG = {}  # translation catalog docs/howto_<LANG>.py (key = German)


def _load_howto(lang):
    """Load the catalogue docs/howto_<lang>.py (missing file = empty catalogue)."""
    import importlib.util

    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"howto_{lang}.py")
    if not os.path.exists(p):
        return {}
    spec = importlib.util.spec_from_file_location(f"howto_{lang}", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return getattr(mod, "MESSAGES", {})


if LANG != "de":
    MSG.update(_load_howto("en"))  # fallback language English …
    MSG.update(_load_howto(LANG))  # … complete/override with the manual language


def T(t):
    """Translate a manual string; missing entries stay German."""
    return MSG.get(t, t)


ACCENT = colors.HexColor("#c2185b")
INK = colors.HexColor("#1d1d1f")
MUTED = colors.HexColor("#5f6368")
CODEBG = colors.HexColor("#f3f3f5")

H1 = ParagraphStyle("h1", fontName="DV-B", fontSize=20, leading=25, textColor=INK, spaceAfter=4)
SUB = ParagraphStyle("sub", fontName="DV", fontSize=10.5, leading=15, textColor=MUTED, spaceAfter=14)
H2 = ParagraphStyle("h2", fontName="DV-B", fontSize=14, leading=19, textColor=ACCENT, spaceBefore=14, spaceAfter=6)
H3 = ParagraphStyle("h3", fontName="DV-B", fontSize=11, leading=15, textColor=INK, spaceBefore=10, spaceAfter=3)
BODY = ParagraphStyle("body", fontName="DV", fontSize=9.5, leading=13.5, textColor=INK, alignment=TA_LEFT, spaceAfter=5)
NOTE = ParagraphStyle("note", parent=BODY, textColor=MUTED, fontSize=8.8, leading=12.5)
CELL = ParagraphStyle("cell", fontName="DV", fontSize=8.5, leading=11.5, textColor=INK)
CELLB = ParagraphStyle("cellb", parent=CELL, fontName="DV-B")
CODE = ParagraphStyle(
    "code",
    fontName="DVM",
    fontSize=8.3,
    leading=11.2,
    textColor=INK,
    backColor=CODEBG,
    borderPadding=(5, 6, 5, 6),
    leftIndent=6,
    rightIndent=6,
    spaceBefore=3,
    spaceAfter=9,
)


def P(t, st=BODY):
    return Paragraph(T(t), st)


def code(t):
    return Preformatted(T(t.strip("\n")), CODE)


def c(t):
    return f'<font face="DVM">{t}</font>'


def table(rows, widths, head=True):
    data = [[Paragraph(T(str(x)), CELLB if (head and i == 0) else CELL) for x in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1 if head else 0)
    st = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor("#d9d9de")),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]
    if head:
        st += [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#ececf0"))]
    t.setStyle(TableStyle(st))
    return t


def example(title, text, cmd):
    return KeepTogether([P(title, H3), P(text), code(cmd)])


W = A4[0] - 40 * mm

# workflow examples: shown in the manual and really executed in tests/test_cli_howto.py
WORKFLOWS = {
    "visitenkarten.json": """{
  "passermark": "workflow", "version": 1,
  "name": "Visitenkarten SRA3",
  "description": "Ebenen festschreiben, 85 x 55 mm so oft wie möglich auf SRA3",
  "output": "${dir}/fertig/${stem}-sra3.pdf",
  "steps": [
    {"job": "preflight_fix", "settings": {"fix": "flatten_layers"}},
    {"job": "impose", "pages": "1-2",
     "settings": {"sheet": "SRA3", "step_repeat": true, "crop_marks": true, "bleed_mm": 3}}
  ]
}""",
    "kunde.json": """{
  "passermark": "workflow", "version": 1,
  "output": "${dir}/${kunde}/${date}-${stem}.pdf",
  "steps": [
    {"job": "shrink", "settings": {"downsample": true, "target_dpi": 300}},
    {"job": "impose", "settings": {"sheet": "A4", "handling": "booklet", "booklet_fold_marks": true}}
  ]
}""",
    "drucken-a4.json": """{
  "passermark": "workflow", "version": 1,
  "steps": [
    {"job": "print", "settings": {
      "printer": "Canon_iR-ADV_C3822i", "paper": "A4", "tray": "Fach 2",
      "duplex": "long", "copies": 2, "finishing": {"staple": "links oben"},
      "dry_run": true}}
  ]
}""",
    "verteilen.json": """{
  "passermark": "workflow", "version": 1,
  "output": "${dir}/fertig/${stem}.pdf",
  "steps": [
    {"job": "shrink", "if": {"size_mb": {">": 20}}},
    {"choose": [
      {"if": {"format": "A5", "pages": {">=": 8}},
       "steps": [{"job": "impose", "settings": {"sheet": "A4", "handling": "booklet"}}]},
      {"if": {"format": "A4"},
       "steps": [{"job": "stop", "message": "A4 – bleibt wie es ist"}]},
      {"else": [{"job": "fail", "message": "Format ${format} wird hier nicht verarbeitet"}]}
    ]}
  ]
}""",
}

# watcher example: shown in the manual and checked in tests/test_cli_howto.py
WATCH = """{
  "passermark": "watch", "version": 1,
  "interval": 5, "settle": 5,
  "folders": [
    {"in": "eingang/visitenkarten", "workflow": "visitenkarten.json"},
    {"in": "eingang/drucken", "workflow": "drucken-a4.json", "done": "",
     "patterns": ["*.pdf"], "name": "A4 heften"}
  ]
}"""


def build():
    s = []
    s += [
        P("Passermark – Kommandozeile", H1),
        P(
            T("Anleitung zu")
            + " "
            + c("passermark-cli")
            + " "
            + T("mit Fallbeispielen · Passermark")
            + f" {__version__}",
            SUB,
        ),
    ]
    s.append(
        P(
            "Mit der Kommandozeile laufen die schweren Funktionen von Passermark ohne Oberfläche: in Skripten, "
            "für ganze Ordner auf einmal oder später automatisch im Hintergrund. Alles, was hier steht, macht "
            "dasselbe wie die entsprechenden Dialoge im Programm."
        )
    )

    # ------------------------------------------------------------------ basics
    s.append(P("1 · Aufruf", H2))
    s.append(code("passermark-cli <auftrag> <eingabe.pdf> <ausgabe.pdf> [optionen]"))
    s.append(
        table(
            [
                ["System", "So heißt der Befehl"],
                ["Linux (installiert mit install.sh)", c("passermark-cli …")],
                ["Linux (AppImage)", c("./Passermark-*-x86_64.AppImage --cli …")],
                ["Windows", c('"C:\\Program Files\\Passermark\\passermark-cli.exe" …')],
                ["Windows (Suchpfad bei der Installation angehakt)", c("passermark-cli …")],
            ],
            [55 * mm, W - 55 * mm],
        )
    )
    s.append(
        P(
            "Windows: Im Setup gibt es (ab 1.7) das Häkchen „Kommandozeile passermark-cli in jeder "
            "Eingabeaufforderung verfügbar machen“. Dann genügt " + c("passermark-cli") + " – in einem "
            "<b>neu geöffneten</b> Fenster von Eingabeaufforderung oder PowerShell. Ohne Häkchen immer den vollen "
            "Pfad in Anführungszeichen angeben.",
            NOTE,
        )
    )
    s.append(Spacer(1, 6))
    s.append(
        P(
            "Die Eingabedatei wird nie verändert. Die Ausgabe entsteht erst, wenn alles fertig ist – nach einem "
            "Fehler oder Abbruch bleibt keine halbe Datei liegen. Eingabe und Ausgabe dürfen nicht dieselbe "
            "Datei sein."
        )
    )

    s.append(P("Die zwölf Aufträge", H3))
    s.append(
        table(
            [
                ["Auftrag", "Was er macht"],
                [c("cutcontour"), "Schnittlinie für Schneideplotter (Sonderfarbe CutContour), optional mit Überfüller"],
                [c("separate"), "Motive erkennen, jedes Motiv als eigene Seite"],
                [c("manip"), "CMYK-Umwandlung mit ICC-Profil und/oder Beschneiden auf ein Format"],
                [c("repair"), "Reparieren, für Druck optimieren, verkleinern, PDF/A, Passwort"],
                [
                    c("preflight_fix"),
                    "Ebenen festschreiben, Schriften einbetten, Text in Pfade, Transparenzen reduzieren, "
                    "Überdrucken korrigieren",
                ],
                [c("impose"), "Ausschießen wie im Druckdialog: Broschüre und Lagen, Nutzen, Mehrere pro Blatt, Poster"],
                [
                    c("vdp"),
                    "Variable Daten: Nummern, Texte aus CSV, QR-Codes, Code 128, EAN-13 – jede Seite der nächste Datensatz",
                ],
                [
                    c("split"),
                    "Seiten teilen: halbieren oder Raster, z. B. als Doppelseiten exportierte Broschüre in Einzelseiten",
                ],
                [
                    c("shrink"),
                    "Dateigröße verkleinern: verlustfreie Maßnahmen einzeln schaltbar, optional Bilder herunterrechnen",
                ],
                [
                    c("press"),
                    "Für die Druckerei ausgeben: umwandeln wie empfohlen, Output Intent immer einbetten, optional Paket mit "
                    "Profil und Bericht",
                ],
                [
                    c("colorrules"),
                    "Farbregeln fürs ganze Dokument: Schwarz → 100 % K, Sonderfarben umbenennen/zusammenführen/in CMYK, "
                    "Schneidkonturen vereinheitlichen",
                ],
                [c("bleed"), "Anschnitt erzeugen: Seitenränder spiegeln oder strecken, Endformat und Anschnitt setzen"],
                [
                    c("autofix"),
                    "Alles reparieren, was ein Prüfprofil bemängelt und automatisch geht – bis zur PDF/X-4-Datei",
                ],
            ],
            [32 * mm, W - 32 * mm],
        )
    )

    s.append(P("Optionen", H3))
    s.append(
        table(
            [
                ["Option", "Bedeutung"],
                [
                    c("--set name=wert"),
                    "eine Einstellung setzen; mehrfach möglich. Zahlen, "
                    + c("true")
                    + "/"
                    + c("false")
                    + " und Listen werden erkannt, alles andere ist Text. Verschachtelt mit Punkt: "
                    + c("--set detect.tolerance=40"),
                ],
                [
                    c("--preset datei.json"),
                    "Einstellungen aus einer Datei laden (siehe Abschnitt 3). "
                    + c("--set")
                    + " überschreibt einzelne Werte daraus",
                ],
                [c('--preset "Name"'), "ein im Programm gespeichertes Preset verwenden (siehe Abschnitt 3)"],
                [c("--pages 1,3-5"), "nur diese Seiten bearbeiten (wo sinnvoll)"],
                [c("--quiet"), "keine Fortschrittsanzeige"],
                [
                    c("--json") + " / " + c("--json-progress"),
                    "Fortschritt und Ergebnis als JSON-Zeilen – für andere Programme",
                ],
                [c("list"), "alle Aufträge anzeigen: " + c("passermark-cli list")],
                [
                    c("settings <auftrag>"),
                    "alle Einstellungen eines Auftrags mit Standardwerten als JSON – die Vorlage für eigene Presets",
                ],
                [c("presets [auftrag]"), "die im Programm gespeicherten Presets auflisten"],
                [
                    c("reprint protokoll.json"),
                    "Druckauftrag aus dem Druckprotokoll genauso nochmal drucken (Abschnitt 6)",
                ],
                [c("plan plaene.pdf …"), "Plandruck auf Rollen: Rollenwahl, Laufmeter, drucken (Abschnitt 6)"],
                [c("rolls DRUCKER"), "geladene Rollen des Druckers (vom Gerät oder von Hand eingetragen)"],
                [
                    c("tidy datei.json"),
                    "Preset oder Ablauf auf die Werte kürzen, die vom Standard abweichen ("
                    + c("--full")
                    + " = Preset mit allen Werten, "
                    + c("--print")
                    + " = nur anzeigen)",
                ],
                [
                    c("beispiele [ordner]"),
                    "Beispiele für Variable Daten in den Benutzerordner kopieren (Standard: "
                    + c("Passermark-Beispiele")
                    + ") und als Presets „Beispiel 1 …“ eintragen",
                ],
                [
                    c("datenarten"),
                    "Datenarten für Tabellen (Visitenkarte, WLAN, E-Mail, Code 128, EAN-13 …) mit ihren Spalten",
                ],
                [
                    c("datenvorlage <art> [datei.csv]"),
                    "leere Tabelle mit den passenden Spalten und einer Beispielzeile",
                ],
                [
                    c("datencheck <datei.csv> [art]"),
                    "Tabelle prüfen – meldet Zeile und Fehler; Rückgabe 1 bei Problemen",
                ],
                [
                    c("run") + ", " + c("check") + ", " + c("workflows"),
                    "Abläufe ausführen, prüfen, auflisten (Abschnitt 5)",
                ],
                [c("printers") + ", " + c("caps"), "Drucker und ihre Optionen (Abschnitt 6)"],
                [c("inspect"), "Dokument untersuchen (Abschnitt 7)"],
                [c("version") + ", " + c("schema"), "für andere Programme (Abschnitt 8)"],
                [c("serve"), "Drop-Ordner überwachen (Abschnitt 9)"],
            ],
            [42 * mm, W - 42 * mm],
        )
    )

    s.append(P("Rückgabewerte und Abbrechen", H3))
    _rc = (
        f"{c('0')} = fertig · {c('1')} = Fehler (z. B. Datei fehlt, kein Motiv gefunden) · {c('2')} = falscher "
        f"Aufruf · {c('130')} = abgebrochen. <b>Strg+C</b> bricht sauber ab, ohne Ausgabedatei. In Skripten "
        f"kann man so auf Fehler reagieren (Abschnitt 4)."
    )
    s.append(P(T(_rc)))

    # ------------------------------------------------------------------ CutContour
    s.append(PageBreak())
    s.append(P("2 · Die Aufträge mit Fallbeispielen", H2))
    s.append(P("cutcontour – Schnittlinie für den Plotter", H3))
    s.append(
        table(
            [
                ["Einstellung", "Standard", "Bedeutung"],
                [
                    c("shape"),
                    c("contour"),
                    "Form: "
                    + c("contour")
                    + " (folgt dem Motiv), "
                    + c("rect")
                    + ", "
                    + c("rounded")
                    + ", "
                    + c("circle")
                    + ", "
                    + c("oval")
                    + ", "
                    + c("hexagon")
                    + ", "
                    + c("octagon")
                    + ", "
                    + c("heart")
                    + ", "
                    + c("star")
                    + ", "
                    + c("shield")
                    + ", "
                    + c("arch"),
                ],
                [c("offset_mm"), "0", "Abstand der Linie vom Motiv: + nach außen (weißer Rand), − nach innen"],
                [c("smooth_mm"), "1,5", "Glättung der Kontur (folgt dem Motiv bewusst nicht exakt)"],
                [c("bleed"), c("true"), "Überfüller erzeugen (Farbe läuft über die Schnittlinie hinaus)"],
                [c("bleed_mm"), "2", "Breite des Überfüllers"],
                [c("inner"), c("false"), "Innenkonturen (Löcher im Motiv) mitschneiden"],
                [
                    c("width_mm") + " / " + c("height_mm"),
                    "0",
                    "Grundform: Größe der Schnittlinie in mm (0 = aus dem Motiv)",
                ],
                [
                    c("shift_x_mm") + " / " + c("shift_y_mm"),
                    "0",
                    "Grundform: Versatz gegenüber der Motivmitte (+ rechts / + oben)",
                ],
                [c("corner_mm"), "3", "Eckenradius bei " + c("rounded")],
                [
                    c("single_shape"),
                    c("true"),
                    "Grundform: eine Form um das ganze Motiv; " + c("false") + " = eine je Objekt (Aufkleberbogen)",
                ],
                [c("per_object"), c("false"), "jedes Objekt auf eine eigene Seite"],
                [c("margin_mm"), "6", "Seitenrand bei " + c("per_object")],
                [c("spot"), c("CutContour"), "Name der Sonderfarbe – je nach RIP-Software anders"],
                [c("stroke_pt"), "0,25", "Linienstärke"],
                [c("dpi"), "200", "Genauigkeit; 300 dauert gut doppelt so lang"],
                [c("detect.*"), "", "Motiverkennung, siehe " + c("separate")],
            ],
            [32 * mm, 22 * mm, W - 54 * mm],
        )
    )
    s.append(Spacer(1, 4))
    s.append(
        example(
            "Aufkleberbogen mit Kontur und 2 mm Überfüller",
            "Jeder Aufkleber bekommt seine Kontur, die Farbe läuft 2 mm über die Linie – kein weißer "
            "Blitzer beim Schneiden.",
            "passermark-cli cutcontour bogen.pdf bogen-cut.pdf --set bleed_mm=2",
        )
    )
    s.append(
        example(
            "Logo mit Rechteck 80 × 50 mm, ohne Überfüller",
            "Feste Größe der Schnittlinie, mittig auf dem ganzen Logo – auch wenn das Logo aus mehreren "
            "Teilen besteht.",
            "passermark-cli cutcontour logo.pdf logo-cut.pdf \\\n"
            "    --set shape=rect --set width_mm=80 --set height_mm=50 --set bleed=false",
        )
    )
    s.append(
        example(
            "Runde Aufkleber Ø 60 mm auf einem Bogen",
            "Jeder Aufkleber einzeln (" + c("single_shape=false") + "), jeder Kreis exakt 60 mm.",
            "passermark-cli cutcontour bogen.pdf rund.pdf \\\n"
            "    --set shape=circle --set width_mm=60 --set height_mm=60 --set single_shape=false",
        )
    )
    s.append(
        example(
            "3 mm weißer Rand um das Motiv",
            "Die Kontur liegt 3 mm außerhalb, ohne Überfüller bleibt der Rand weiß.",
            "passermark-cli cutcontour logo.pdf logo-rand.pdf --set offset_mm=3 --set bleed=false",
        )
    )
    s.append(
        example(
            "Jeder Aufkleber auf einer eigenen Seite",
            "Praktisch für Einzelaufträge oder wenn der Plotter Seite für Seite schneidet.",
            "passermark-cli cutcontour bogen.pdf einzeln.pdf --set per_object=true --set margin_mm=5",
        )
    )
    s.append(
        example(
            "Andere Sonderfarbe für die RIP-Software",
            "Manche Programme erwarten einen anderen Namen als „CutContour“, z. B. „Thru-cut“.",
            "passermark-cli cutcontour bogen.pdf bogen-cut.pdf --set spot=Thru-cut",
        )
    )
    s.append(
        example(
            "Nur bestimmte Seiten",
            "Seiten 1 sowie 3 bis 5 bearbeiten.",
            "passermark-cli cutcontour mappe.pdf mappe-cut.pdf --pages 1,3-5",
        )
    )

    # ------------------------------------------------------------------ separate
    s.append(P("separate – Motive als einzelne Seiten", H3))
    s.append(
        table(
            [
                ["Einstellung", "Standard", "Bedeutung"],
                [c("margin_mm"), "0", "Rand um jedes Motiv (negativ = nach innen)"],
                [
                    c("detect.mode"),
                    c("auto"),
                    c("auto")
                    + ", "
                    + c("transparent")
                    + " (freigestellt) oder "
                    + c("color")
                    + " (einfarbiger Hintergrund)",
                ],
                [
                    c("detect.tolerance"),
                    "28",
                    "wie stark sich das Motiv vom Hintergrund unterscheiden muss (0–255); höher = "
                    "unempfindlicher gegen Flecken",
                ],
                [c("detect.min_size_mm"), "5", "kleinere Teile gelten als Staub"],
                [c("detect.gap_mm"), "1", "Teile, die näher beisammen liegen, gehören zu einem Motiv"],
            ],
            [38 * mm, 22 * mm, W - 60 * mm],
        )
    )
    s.append(Spacer(1, 4))
    s.append(
        example(
            "Scan mit mehreren Motiven zerlegen",
            "Jedes Motiv wird eine Seite, mit 3 mm Rand.",
            "passermark-cli separate scan.pdf motive.pdf --set margin_mm=3",
        )
    )
    s.append(
        example(
            "Fleckiger Hintergrund (z. B. Altpapier)",
            "Höhere Toleranz und größere Mindestgröße – Flecken werden nicht mehr als Motiv erkannt.",
            "passermark-cli separate scan.pdf motive.pdf \\\n    --set detect.tolerance=40 --set detect.min_size_mm=10",
        )
    )

    # ------------------------------------------------------------------ manip
    s.append(P("manip – CMYK-Umwandlung und Beschneiden", H3))
    s.append(
        table(
            [
                ["Einstellung", "Standard", "Bedeutung"],
                [c("crop"), c("false"), "auf ein Format bringen (Überstand beidseitig gleich)"],
                [
                    c("crop_scale"),
                    c("true"),
                    "zuerst skalieren, bis das Format ganz gefüllt ist (A4 → A6 = 50 %), dann den "
                    "Überstand der anderen Kante abschneiden; "
                    + c("false")
                    + " = nur abschneiden (Dateien mit Anschnitt)",
                ],
                [c("crop_inset_mm"), "0", "vorher rundum so viel abschneiden (weiße Ränder der Vorlage)"],
                [
                    c("crop_size"),
                    c("A4"),
                    "A0–A7, B4, B5, C4–C6, DL, SRA4, SRA3, SRA2, A3+, Letter, Legal, Tabloid, „Visitenkarte "
                    "85×55“, „Visitenkarte 90×50“, „Quadrat 210“, „Quadrat 148“ oder " + c("custom"),
                ],
                [c("crop_w_mm") + " / " + c("crop_h_mm"), "210 / 297", "Maße bei " + c("custom")],
                [c("crop_follow"), c("true"), "Hoch-/Querformat der Seite folgen"],
                [c("cmyk"), c("false"), "nach CMYK umwandeln (braucht Ghostscript)"],
                [c("target"), "", "Pfad zum CMYK-Zielprofil (.icc), z. B. ISOcoated_v2_eci.icc"],
                [
                    c("cmyk_mode"),
                    c("rgb_only"),
                    c("rgb_only") + " (vorhandenes CMYK bleibt), " + c("all") + " (auch CMYK "
                    "umrechnen, Quellprofil in " + c("source") + "), " + c("gray"),
                ],
                [
                    c("intent"),
                    c("relative"),
                    c("perceptual") + ", " + c("relative") + ", " + c("saturation") + ", " + c("absolute"),
                ],
                [c("gray_to_k"), c("true"), "Grau/Schwarz nur mit K drucken"],
            ],
            [32 * mm, 22 * mm, W - 54 * mm],
        )
    )
    s.append(Spacer(1, 4))
    s.append(
        example(
            "Alle Seiten auf A5 bringen",
            "A4 wird auf 70,7 % verkleinert; ein schmaleres Motiv füllt die Breite, oben und unten wird "
            "gleich viel abgeschnitten.",
            "passermark-cli manip flyer.pdf flyer-a5.pdf --set crop=true --set crop_size=A5",
        )
    )
    s.append(
        example(
            "Datei mit 3 mm Anschnitt auf Endformat (nur abschneiden)",
            "",
            "passermark-cli manip flyer-anschnitt.pdf flyer-a4.pdf \\\n"
            "    --set crop=true --set crop_size=A4 --set crop_scale=false",
        )
    )
    s.append(
        example(
            "Eigenes Format 100 × 150 mm",
            "",
            "passermark-cli manip foto.pdf foto-10x15.pdf \\\n"
            "    --set crop=true --set crop_size=custom --set crop_w_mm=100 --set crop_h_mm=150",
        )
    )
    s.append(
        example(
            "Druckdaten nach CMYK (ISO Coated v2)",
            "Das Profil gibt es kostenlos bei der ECI (eci.org). Pfad an deinen Speicherort anpassen.",
            "passermark-cli manip druck.pdf druck-cmyk.pdf \\\n"
            "    --set cmyk=true --set target=/pfad/ISOcoated_v2_eci.icc",
        )
    )

    # ------------------------------------------------------------------ press
    s.append(P("press – Für die Druckerei ausgeben", H3))
    s.append(
        P(
            "Wie <b>Farbe → Für Druckerei ausgeben</b> im Programm: prüft die Datei gegen die Druckbedingung, wandelt "
            "um, was nötig ist, bettet das Profil immer als Output Intent ein und prüft das Ergebnis. Enthält die "
            "Datei RGB, muss " + c("rgb") + " gesetzt sein – die Kommandozeile fragt nicht, sie bricht ab."
        )
    )
    s.append(
        table(
            [
                ["Einstellung", "Standard", "Bedeutung"],
                [c("target"), "", "Pfad zum CMYK-Profil der Druckbedingung (.icc), z. B. PSOcoated_v3.icc – Pflicht"],
                [
                    c("cmyk_mode"),
                    c("auto"),
                    c("auto")
                    + " (wie die Farbprüfung empfiehlt), "
                    + c("rgb_only")
                    + ", "
                    + c("all")
                    + " (alles neu separieren), "
                    + c("none")
                    + " (nur Output Intent)",
                ],
                [
                    c("rgb"),
                    c("ask"),
                    c("convert") + " (nach dem Zielprofil umwandeln), " + c("keep") + " (RGB mit Profil "
                    "weitergeben, RGB ohne Profil wird sRGB), " + c("ask") + " = Fehler, wenn RGB vorkommt",
                ],
                [
                    c("source"),
                    "",
                    "Quellprofil für vorhandenes CMYK bei " + c("all") + " (leer = aus dem Output Intent der Datei)",
                ],
                [
                    c("intent"),
                    c("relative"),
                    c("perceptual") + ", " + c("relative") + ", " + c("saturation") + ", " + c("absolute"),
                ],
                [c("tac_limit"), "0", "Richtwert Farbauftrag in % (0 = üblicher Wert der Druckbedingung)"],
                [
                    c("package"),
                    c("false"),
                    "zusätzlich " + c("&lt;ausgabe&gt;_Druckerei.zip") + ": PDF, verwendete Profile, Bericht.txt",
                ],
            ],
            [32 * mm, 22 * mm, W - 54 * mm],
        )
    )
    s.append(Spacer(1, 4))
    s.append(
        example(
            "Flyer für die Offsetdruckerei (gestrichenes Papier)",
            "RGB-Bilder werden umgewandelt, das Profil als Output Intent eingebettet, dazu das Paket für "
            "Rückfragen. Die Profile der Standard-Druckbedingungen holt man im Programm unter Farbe → "
            "Standardprofile holen.",
            "passermark-cli press flyer.pdf flyer-druck.pdf \\\n"
            "    --set target=/pfad/PSOcoated_v3.icc --set rgb=convert --set package=true",
        )
    )

    # ------------------------------------------------------------------ repair
    s.append(P("repair – Reparieren, optimieren, PDF/A, Passwort", H3))
    s.append(
        table(
            [
                ["Einstellung", "Standard", "Bedeutung"],
                [
                    c("mode"),
                    c("print"),
                    c("repair") + " (nur reparieren), " + c("print") + " (für Weitergabe und Druck, "
                    "Schriften einbetten), "
                    + c("screen")
                    + " (für Mail verkleinern, 150 dpi), "
                    + c("pdfa")
                    + " (PDF/A-2b, Archiv/Behörden)",
                ],
                [c("password"), "", "Passwort der Eingabedatei, falls geschützt"],
                [
                    c("new_password"),
                    "",
                    "neues Passwort für die Ausgabe (leer = keins); nicht bei "
                    + c("pdfa")
                    + " – PDF/A verbietet Verschlüsselung, das Passwort wird dann weggelassen",
                ],
                [c("allow_print"), c("true"), "mit Passwort: Drucken trotzdem erlauben"],
            ],
            [32 * mm, 22 * mm, W - 54 * mm],
        )
    )
    s.append(Spacer(1, 4))
    s.append(
        example(
            "Kaputtes PDF für den Druck aufbereiten", "", "passermark-cli repair kaputt.pdf ok.pdf --set mode=print"
        )
    )
    s.append(
        example("Für Mail verkleinern", "", "passermark-cli repair katalog.pdf katalog-klein.pdf --set mode=screen")
    )
    s.append(
        example(
            "Archivieren als PDF/A",
            "Für Archiv, Behörden und E-Rechnungs-Anhänge.",
            "passermark-cli repair vertrag.pdf vertrag-a.pdf --set mode=pdfa",
        )
    )
    s.append(
        example(
            "Mit Passwort schützen",
            "Öffnen nur mit Passwort, Drucken bleibt erlaubt.",
            "passermark-cli repair angebot.pdf angebot-geschuetzt.pdf --set new_password=geheim",
        )
    )

    # ------------------------------------------------------------------ preflight_fix
    s.append(P("preflight_fix – Problem-PDFs druckfest machen", H3))
    s.append(
        table(
            [
                ["Einstellung", "Standard", "Bedeutung"],
                [
                    c("fix"),
                    c("flatten_layers"),
                    c("flatten_layers") + " (Ebenen festschreiben – gedruckt wird genau das "
                    "Sichtbare), "
                    + c("embed_fonts")
                    + ", "
                    + c("outline_text")
                    + " (Text in Pfade), "
                    + c("flatten_transparency")
                    + ", "
                    + c("flatten_softmask")
                    + " (transparente Verläufe in deckende Bilder – "
                    "gegen schwarze Flächen am RIP, ohne Ghostscript), "
                    + c("overprint")
                    + " (weiß überdruckende Objekte aussparen, kleinen schwarzen Text überdrucken – ohne Ghostscript)",
                ],
                [c("font_map"), "{}", "bei " + c("embed_fonts") + ": Ersatzschriften {Schriftname: Pfad}"],
                [
                    c("dpi"),
                    "300",
                    "bei "
                    + c("flatten_transparency")
                    + " und "
                    + c("flatten_softmask")
                    + ": Auflösung der gerasterten Bereiche",
                ],
            ],
            [30 * mm, 32 * mm, W - 62 * mm],
        )
    )
    s.append(Spacer(1, 4))
    s.append(
        example(
            "Plan mit Ebenen: nur das Sichtbare drucken",
            "",
            "passermark-cli preflight_fix plan.pdf plan-fest.pdf --set fix=flatten_layers",
        )
    )
    s.append(
        example(
            "Alter RIP: Transparenzen reduzieren",
            "",
            "passermark-cli preflight_fix plakat.pdf plakat-flach.pdf \\\n"
            "    --set fix=flatten_transparency --set dpi=300",
        )
    )
    s.append(
        example(
            "Weißer Text verschwindet im Druck",
            "Die Prüfung meldet „weiß überdruckt“: nur genau diese Stellen werden auf Aussparen gestellt, kleiner "
            "schwarzer Text (100 % K, bis 12 pt) auf Überdrucken.",
            "passermark-cli preflight_fix flyer.pdf flyer-ok.pdf --set fix=overprint",
        )
    )
    _gs = (
        f"{c('embed_fonts')}, {c('outline_text')}, {c('flatten_transparency')}, {c('repair')} und die "
        f"CMYK-Umwandlung brauchen Ghostscript. Windows-Setup und AppImage bringen es mit; bei der "
        f"Linux-Installation installiert es {c('install.sh')}."
    )
    s.append(P(T(_gs), NOTE))

    # ------------------------------------------------------------------ shrink
    s.append(P("shrink – Dateigröße verkleinern", H3))
    s.append(
        P(
            "Jede Maßnahme ist ein eigenes Häkchen – macht eine Probleme, einfach mit "
            + c("--set name=false")
            + " abschalten. Ohne Ghostscript. Ist das Ergebnis nicht kleiner, wird die Datei unverändert übernommen."
        )
    )
    s.append(
        table(
            [
                ["Einstellung", "Standard", "Bedeutung"],
                [
                    c("rewrite"),
                    c("true"),
                    "neu schreiben: alte Speicherstände weg, komprimierte Objekt-Streams, ZIP stärker",
                ],
                [c("unreferenced"), c("true"), "nicht mehr verwendete Ressourcen entfernen"],
                [c("dedupe"), c("true"), "doppelt gespeicherte Bilder, Schriften, ICC-Profile zusammenlegen"],
                [c("private"), c("true"), "Illustrator-/Photoshop-Bearbeitungsdaten (PieceInfo) entfernen"],
                [c("thumbs"), c("true"), "eingebettete Seitenvorschaubilder entfernen"],
                [
                    c("pack"),
                    c("true"),
                    "Bilder verlustfrei packen (ZIP mit Prädiktor), ZIP um JPEG entfernen – nur wenn kleiner",
                ],
                [c("bits16"), c("false"), "16-Bit-Bilder auf 8 Bit"],
                [c("attachments"), c("false"), "eingebettete Dateien (Anhänge) entfernen"],
                [c("hidden"), c("false"), "Inhalte ausgeblendeter Ebenen entfernen"],
                [
                    c("downsample"),
                    c("false"),
                    "Bilder über "
                    + c("target_dpi")
                    + " × "
                    + c("threshold")
                    + " (gemessen an der größten Platzierung) auf "
                    + c("target_dpi")
                    + " herunterrechnen",
                ],
                [c("target_dpi"), "300", "Ziel-Auflösung beim Herunterrechnen"],
                [c("threshold"), "1.5", "erst ab Ziel × Schwelle (1.5 bei 300 dpi = ab 450 dpi)"],
                [
                    c("photos_jpeg"),
                    c("false"),
                    "Fotos, die als ZIP gespeichert sind, als JPEG speichern (nur echte Fotos, nur wenn deutlich kleiner)",
                ],
                [c("jpeg_quality"), "92", "JPEG-Qualität beim Herunterrechnen und für " + c("photos_jpeg")],
            ],
            [30 * mm, 22 * mm, W - 52 * mm],
        )
    )
    s.append(Spacer(1, 4))
    s.append(
        example(
            "Nur verlustfrei verkleinern",
            "Das Druckbild bleibt pixelgleich.",
            "passermark-cli shrink flyer.pdf flyer-klein.pdf",
        )
    )
    s.append(
        example(
            "Plakat: Bilder auf 150 dpi",
            "Bearbeitungsdaten behalten.",
            "passermark-cli shrink plakat.pdf plakat-klein.pdf \\\n"
            "    --set downsample=true --set target_dpi=150 --set private=false",
        )
    )

    # ------------------------------------------------------------------ impose
    s.append(PageBreak())
    s.append(P("impose – Broschüren, Lagen und Nutzen ausschießen", H3))
    s.append(
        P(
            "Dasselbe wie der Druckdialog, aber als PDF-Datei: jede Seite der Ausgabe ist ein Druckbogen. "
            "Das Bogenformat steht in "
            + c("sheet")
            + ". Alle Einstellungen des Druckdialogs zeigt "
            + c("passermark-cli settings impose")
            + "; die wichtigsten:"
        )
    )
    s.append(
        table(
            [
                ["Einstellung", "Standard", "Bedeutung"],
                [
                    c("sheet"),
                    c("A4"),
                    "Bogen: A0–A6, A3+, SRA3, B4–B6, LETTER, LEGAL, TABLOID oder "
                    + c("custom")
                    + " mit "
                    + c("sheet_w_mm")
                    + "/"
                    + c("sheet_h_mm"),
                ],
                [
                    c("handling"),
                    c("size"),
                    c("booklet") + " (Broschüre), " + c("multiple") + " (mehrere pro Blatt), " + c("poster"),
                ],
                [
                    c("booklet_kind"),
                    c("saddle"),
                    c("saddle")
                    + " = Sammelheftung (alle Bögen ineinander), "
                    + c("grouped")
                    + " = Lagen aus mehreren Bögen, "
                    + c("stack")
                    + " = Einzelbögen (Klebebindung)",
                ],
                [c("booklet_per_sig"), "4", "bei " + c("grouped") + ": Bögen je Lage (4 Bögen = 16 Seiten)"],
                [c("booklet_creep_mm"), "0", "Bundzug je Bogen, etwa die Papierstärke (0.1 bei 80 g/m²)"],
                [
                    c("booklet_blanks"),
                    c("end"),
                    "Leerseiten " + c("end") + " oder " + c("before_back") + " (Rückseite bleibt letzte Seite)",
                ],
                [c("booklet_blank_text"), "–", "Hinweistext auf aufgefüllten Leerseiten"],
                [c("booklet_fold_marks"), c("false"), "Falzmarken"],
                [c("booklet_reg_marks"), c("false"), "Passermarken"],
                [c("booklet_collation_marks"), c("false"), "Flattermarken am Rücken jeder Lage"],
                [c("booklet_gutter_mm"), "0", "Bundsteg (Abstand zum Falz)"],
                [
                    c("step_repeat"),
                    c("false"),
                    "Nutzen: eine Seite mehrfach je Bogen; "
                    + c("sr_by")
                    + "="
                    + c("long")
                    + "/"
                    + c("short")
                    + " + "
                    + c("sr_mm")
                    + " für die Nutzengröße",
                ],
                [
                    c("bleed_mm") + ", " + c("crop_marks"),
                    "0, " + c("false"),
                    "Anschnitt (gespiegelt) und Schnittmarken",
                ],
            ],
            [47 * mm, 20 * mm, W - 67 * mm],
        )
    )
    s.append(Spacer(1, 4))
    s.append(
        example(
            "Heft A5 auf A4 (Sammelheftung)",
            "Leerseiten vor der Rückseite, Falzmarken.",
            "passermark-cli impose heft.pdf heft-bogen.pdf --set handling=booklet --set sheet=A4 \\\n"
            "    --set booklet_blanks=before_back --set booklet_fold_marks=true",
        )
    )
    s.append(
        example(
            "Dickes Buch in Lagen zu 16 Seiten",
            "4 Bögen je Lage, Bundzug 0,1 mm, Flattermarken.",
            "passermark-cli impose buch.pdf buch-bogen.pdf --set handling=booklet --set sheet=A3 \\\n"
            "    --set booklet_kind=grouped --set booklet_per_sig=4 --set booklet_creep_mm=0.1 \\\n"
            "    --set booklet_collation_marks=true",
        )
    )
    s.append(
        example(
            "Flyer A4 als A6 8× auf SRA3",
            "Lange Kante 148 mm, 2 mm Anschnitt, Schnittmarken.",
            "passermark-cli impose flyer.pdf flyer-sra3.pdf --pages 1 --set sheet=SRA3 \\\n"
            "    --set step_repeat=true --set sr_by=long --set sr_mm=148 \\\n"
            "    --set bleed_mm=2 --set crop_marks=true",
        )
    )
    s.append(
        P(
            "Druck-Presets aus dem Programm gelten hier direkt – samt Papierformat: im Druckdialog einstellen, "
            "oben <b>Speichern…</b>, dann " + c('--preset "Name"') + ". Die Druckreihenfolge der Bögen ist "
            "für beidseitigen Druck über die <b>kurze Kante</b> ausgelegt. Hat das PDF ein Endformat mit Anschnitt "
            "(TrimBox, z. B. aus InDesign mit „Anschnitt verwenden“), wird das Endformat platziert und der "
            "Anschnitt aus dem Dokument genommen – " + c("sr_mm") + " meint dann das Endformat.",
            NOTE,
        )
    )

    # ------------------------------------------------------------------ vdp
    s.append(PageBreak())
    s.append(P("vdp – Variable Daten: Nummern, Namen, QR- und Barcodes", H3))
    s.append(
        P(
            "Legt Felder auf die Vorlage – jede Seite bekommt den nächsten Datensatz. Datensätze kommen aus "
            "einer CSV-Datei (erste Zeile = Spaltennamen, Trennzeichen ; , oder Tab werden erkannt) oder aus einer reinen "
            "Nummerierung ("
            + c("count")
            + "). Inhalte sind Vorlagen: "
            + c("{{Spalte}}")
            + ", "
            + c("{{nr}}")
            + " (formatierte Nummer), "
            + c("{{i}}")
            + " (laufend ab 1). Alles bleibt Vektor."
        )
    )
    s.append(
        P(
            "Die Felder legt man am einfachsten im Programm an (Arbeitsbereich Variable Daten, Strg+Umschalt+D, Felder mit "
            "der Maus platzieren, Vorschau je Datensatz) und speichert ein Preset. Die Kommandozeile nimmt dann "
            "das Preset und ändert nur, was sich je Auftrag ändert:"
        )
    )
    s.append(
        table(
            [
                ["Einstellung", "Standard", "Bedeutung"],
                [c("csv_path"), "–", "CSV-Datei; leer = nur Nummerierung"],
                [c("count"), "1", "ohne CSV: so viele Kopien"],
                [c("records"), "–", "nur diese Datensätze, z. B. 1-50"],
                [
                    c("numbering.start") + " / " + c(".step") + " / " + c(".digits"),
                    "1 / 1 / 0",
                    "Start, Schrittweite, mit Nullen auf so viele Stellen",
                ],
                [c("numbering.prefix") + " / " + c(".suffix"), "–", "Text vor/nach der Nummer"],
                [
                    c("numbering.check"),
                    c("none"),
                    c("luhn") + ", " + c("ean") + ", " + c("mod11") + " – Prüfziffer anhängen",
                ],
                [c("numbering.continue_key"), "–", "Zählername: der nächste Auftrag zählt dort weiter"],
                [c("reverse"), c("false"), "rückwärts (Abreißblock: oberstes Blatt höchste Nummer)"],
                [
                    c("pages_per_record"),
                    "1",
                    "bei " + c("each") + ": so viele Seiten je Datensatz – 2 = Vorder- und Rückseite",
                ],
                [
                    c("fields[].pages"),
                    "–",
                    "Feld nur auf diesen Vorlagenseiten: "
                    + c("1,3-4")
                    + ", "
                    + c("ungerade")
                    + ", "
                    + c("gerade")
                    + ", "
                    + c("ungerade 1-50"),
                ],
                [
                    c("order"),
                    c("each"),
                    c("each") + " = jede Seite der nächste Datensatz (einseitige Vorlage: je Datensatz eine "
                    "Seite), "
                    + c("record")
                    + " = je Datensatz alle Seiten, "
                    + c("page")
                    + " = wie record, Seite für Seite",
                ],
                [c("log_path"), "–", "Code-Protokoll als CSV (Ausgabeseite, Datensatz, Werte)"],
                [
                    c("placeholders"),
                    c("false"),
                    c("{{…}}") + " im PDF als Feldposition übernehmen, Platzhaltertext entfernen",
                ],
                [
                    c("fields[].qr_type"),
                    c("text"),
                    "QR-Feld: "
                    + c("vcard")
                    + ", "
                    + c("wifi")
                    + ", "
                    + c("email")
                    + ", "
                    + c("url")
                    + ", "
                    + c("phone")
                    + ", "
                    + c("sms")
                    + ", "
                    + c("event")
                    + ", "
                    + c("geo")
                    + " – Inhalt aus den Tabellenspalten (im Preset; im Programm „Art des QR-Codes“)",
                ],
                [
                    c("fields[].qr_map"),
                    "{}",
                    "Zuordnung Angabe → CSV-Spalte, z. B. "
                    + c('{"Position": "Title"}')
                    + "; "
                    + c("-")
                    + " = leer lassen; nicht genannte werden automatisch erkannt (auch Outlook-/Google-Exporte)",
                ],
            ],
            [47 * mm, 20 * mm, W - 67 * mm],
        )
    )
    s.append(Spacer(1, 4))
    s.append(
        P(
            "Fertige Beispiele mit Vorlage, CSV und Presets (QR-Code, Code 128, EAN-13) holt "
            + c("passermark-cli beispiele")
            + "; ausführlich erklärt in der Anleitung „Variable Daten“ "
            "(Hilfe → Variable Daten – Anleitung).",
            NOTE,
        )
    )
    s.append(
        example(
            "500 nummerierte Tickets",
            "Preset „Tickets“ im Programm angelegt (Feld mit {{nr}}).",
            'passermark-cli vdp ticket.pdf tickets.pdf --preset "Tickets" --set count=500',
        )
    )
    s.append(
        example(
            "Namensschilder aus einer Gästeliste",
            "Felder {{Name}} und QR-Code mit {{Name}}; Protokoll dazu.",
            'passermark-cli vdp schild.pdf schilder.pdf --preset "Namensschilder" \\\n'
            "    --set csv_path=gaeste.csv --set log_path=codes.csv",
        )
    )
    s.append(
        example(
            "Visitenkarten mit QR-Code aus einer Kontaktliste",
            "Leere Tabelle anlegen, in Excel ausfüllen, prüfen, erzeugen. Das Preset hat ein QR-Feld mit "
            "Art „Visitenkarte“ (qr_type vcard).",
            "passermark-cli datenvorlage vcard kontakte.csv\n"
            "passermark-cli datencheck kontakte.csv\n"
            'passermark-cli vdp karte.pdf karten.pdf --preset "Visitenkarte" --set csv_path=kontakte.csv',
        )
    )
    s.append(
        example(
            "Jede Karte mit eigenem Code 8× auf SRA3, schneiden und stapeln",
            "Erst die Daten, dann ausschießen – je Nutzen die nächste Seite, Stapel bleiben fortlaufend.",
            "passermark-cli impose tickets.pdf tickets-sra3.pdf --set sheet=SRA3 \\\n"
            "    --set step_repeat=true --set sr_sequence=true --set sr_stack=stack \\\n"
            "    --set crop_marks=true",
        )
    )

    # ------------------------------------------------------------------ split
    s.append(P("split – Seiten teilen (halbieren, Raster, Doppelseiten)", H3))
    s.append(
        P(
            "Teilt Seiten in Einzelseiten – verlustfrei, der Inhalt wird nicht verändert. Hat die Seite ein "
            "Endformat, wird darin geteilt und der Anschnitt bleibt außen. Gedrehte Seiten werden so geteilt, wie "
            "man sie sieht. Im Programm: Seiten markieren, Rechtsklick → Teilen → halbieren; oder Seiten → Seiten teilen … "
            "bzw. Doppelseiten teilen."
        )
    )
    s.append(
        table(
            [
                ["Einstellung", "Standard", "Bedeutung"],
                [
                    c("mode"),
                    c("halves_v"),
                    c("halves_v")
                    + " = links | rechts, "
                    + c("halves_h")
                    + " = oben / unten, "
                    + c("grid")
                    + " = Raster",
                ],
                [c("cols") + " / " + c("rows"), "2 / 2", "nur bei " + c("grid") + ": Spalten × Zeilen"],
                [
                    c("only_spreads"),
                    c("false"),
                    "nur Seiten teilen, die doppelt so breit (bzw. Raster-mal so groß) wie die übrigen sind",
                ],
                [c("rtl"), c("false"), "Reihenfolge rechts nach links (Bindung rechts)"],
                [c("use_trim"), c("true"), "im Endformat teilen, Anschnitt außen behalten"],
            ],
            [34 * mm, 22 * mm, W - 56 * mm],
        )
    )
    s.append(
        example(
            "Broschüre als Doppelseiten exportiert",
            "Seite 1 einzeln A4, dann A3-Doppelseiten: nur die Doppelseiten halbieren – ergibt fortlaufende A4-Seiten.",
            "passermark-cli split broschuere.pdf einzelseiten.pdf --set only_spreads=true",
        )
    )
    s.append(
        example(
            "Bogen mit 2 × 4 Karten in Einzelkarten",
            "Raster auf Seite 1.",
            "passermark-cli split bogen.pdf karten.pdf --set mode=grid --set cols=2 --set rows=4 --pages 1",
        )
    )

    # ------------------------------------------------------------------ colorrules
    s.append(P("colorrules – Farbregeln fürs ganze Dokument", H3))
    s.append(
        P(
            "Ändert Farben im ganzen Dokument, auch in Formularen und Mustern – wie Farbe → Farbregeln … im "
            "Programm. Es wirkt nur, was eingeschaltet bzw. angegeben ist. Ohne Ghostscript."
        )
    )
    s.append(
        table(
            [
                ["Einstellung", "Standard", "Bedeutung"],
                [
                    c("black_text") + " / " + c("black_text_max_pt"),
                    c("true") + " / 12",
                    "kleiner Text in RGB-, Grau- oder 4c-Schwarz bis zu dieser Größe → 100 % K",
                ],
                [
                    c("black_lines") + " / " + c("black_line_max_pt"),
                    c("true") + " / 1",
                    "dünne Linien bis zu dieser Strichstärke ebenso",
                ],
                [c("rename"), "{}", "Sonderfarben umbenennen: {alter Name: neuer Name}"],
                [c("merge_duplicates"), c("true"), "gleiche Namen zusammenführen („HKS 43 K“ = „HKS43K“)"],
                [
                    c("to_process"),
                    "[]",
                    "Sonderfarben in ihre Ersatzfarbe (CMYK) umwandeln; "
                    + c('["*"]')
                    + " = alle außer Schneidkonturen",
                ],
                [
                    c("cut_name"),
                    '""',
                    "Schneidkonturen unter diesem Namen vereinheitlichen, z. B. "
                    + c("CutContour")
                    + "; leer = nicht anfassen",
                ],
                [
                    c("cut_aliases"),
                    "Cut, Kontur, Stanze …",
                    "Namen, die als Schneidkontur gelten (Groß-/Kleinschreibung und Leerzeichen egal)",
                ],
                [c("cut_overprint"), c("true"), "Schneidkontur überdruckt (spart den Druck nicht aus)"],
            ],
            [40 * mm, 30 * mm, W - 70 * mm],
        )
    )
    s.append(
        example(
            "Kundendatei für den Schneideplotter",
            "„Stanze“, „Cut“ oder „Kontur“ heißen danach CutContour und überdrucken; kleiner schwarzer Text wird "
            "reines Schwarz.",
            "passermark-cli colorrules kunde.pdf kunde-plot.pdf --set cut_name=CutContour",
        )
    )
    s.append(
        example(
            "Digitaldruck ohne Sonderfarben",
            "Alle Sonderfarben in CMYK, eine Farbe vorher umbenannt.",
            "passermark-cli colorrules kunde.pdf kunde-cmyk.pdf \\\n"
            '    --set \'to_process=["*"]\' --set \'rename={"HKS43K": "HKS 43 K"}\'',
        )
    )

    # ------------------------------------------------------------------ bleed
    s.append(P("bleed – Anschnitt erzeugen", H3))
    s.append(
        P(
            "Für Kundendateien ohne Beschnittzugabe – wie Seiten → Anschnitt erzeugen … im Programm. Die Seite wird "
            "ringsum um den Anschnitt größer; Endformat ist die TrimBox, sonst die Seite, wie sie ist. Danach gilt "
            "TrimBox = Endformat, BleedBox = MediaBox = Endformat + Anschnitt. Vorhandener Anschnitt bleibt echt, nur "
            "der Rest wird ergänzt; alles bleibt Vektor."
        )
    )
    s.append(
        table(
            [
                ["Einstellung", "Standard", "Bedeutung"],
                [c("bleed_mm"), "3", "Anschnitt in mm"],
                [
                    c("mode"),
                    c("mirror"),
                    c("mirror")
                    + " = Rand nach außen spiegeln (nahtlos), "
                    + c("stretch")
                    + " = 1-mm-Randstreifen nach außen ziehen (wenn ein Spiegelbild auffallen würde)",
                ],
            ],
            [30 * mm, 22 * mm, W - 52 * mm],
        )
    )
    s.append(
        example(
            "Flyer ohne Beschnitt",
            "3 mm gespiegelt auf allen Seiten.",
            "passermark-cli bleed kunde.pdf kunde-anschnitt.pdf --set bleed_mm=3",
        )
    )
    s.append(
        example(
            "Schrift nah am Rand",
            "Strecken statt Spiegeln, nur Seite 1.",
            "passermark-cli bleed kunde.pdf kunde-gestreckt.pdf --set mode=stretch --pages 1",
        )
    )

    # ------------------------------------------------------------------ Presets
    s.append(PageBreak())
    s.append(P("3 · Presets: Einstellungen als Datei", H2))
    s.append(
        P(
            "Wer dieselben Einstellungen immer wieder braucht, legt sie einmal in einer Datei ab. Die Vorlage mit "
            "allen Einstellungen und ihren Standardwerten liefert " + c("settings") + "."
        )
    )
    s.append(code("passermark-cli settings cutcontour > sticker.json"))
    s.append(P("Dann die Datei in einem Texteditor anpassen – nur die Werte hinter dem Doppelpunkt ändern:"))
    s.append(
        code("""{
  "job": "cutcontour",
  "settings": {
    "shape": "rounded",
    "corner_mm": 4,
    "offset_mm": 2,
    "bleed_mm": 2,
    ...
  }
}""")
    )
    s.append(
        P(
            "Es genügen die Werte, die vom Standard abweichen – alles andere ergänzt Passermark beim Laden. "
            + c("tidy")
            + " kürzt eine lange Datei auf genau diese Werte (auch Abläufe):"
        )
    )
    s.append(code("passermark-cli tidy sticker.json"))
    s.append(P("Verwenden – einzelne Werte lassen sich trotzdem noch mit " + c("--set") + " ändern:"))
    s.append(
        code(
            "passermark-cli cutcontour bogen.pdf bogen-cut.pdf --preset sticker.json\n"
            "passermark-cli cutcontour bogen.pdf bogen-cut.pdf --preset sticker.json --set bleed_mm=3"
        )
    )
    s.append(
        P(
            "Ein Preset gehört immer zu einem Auftrag – ein CutContour-Preset kann nicht für "
            + c("separate")
            + " verwendet werden. Werte mit Sonderzeichen (z. B. "
            + c("font_map")
            + " mit Windows-Pfaden) "
            "trägt man am einfachsten im Preset statt mit " + c("--set") + " ein.",
            NOTE,
        )
    )

    s.append(P("Presets aus dem Programm", H3))
    s.append(
        P(
            "Einfacher geht es im Programm selbst: In den Fenstern für CutContour, CMYK/Beschneiden und im "
            "Druckdialog gibt es oben die Zeile <b>Preset</b>. Einstellungen wie gewünscht setzen, "
            "<b>Speichern…</b> und einen Namen vergeben. Gespeichert wird nur, was vom Standard abweicht – wer "
            "alles in der Datei haben will, hakt im Menü <b>…</b> „Alle Einstellungen speichern“ an. Die "
            "Kommandozeile findet das Preset dann über seinen Namen – ohne Pfad:"
        )
    )
    s.append(
        code(
            "passermark-cli presets cutcontour\n"
            'passermark-cli cutcontour bogen.pdf bogen-cut.pdf --preset "Sticker rund"'
        )
    )
    s.append(
        P(
            "Abgelegt sind die Presets als JSON-Dateien je Auftrag – unter Linux in "
            + c("~/.config/passermark/presets/")
            + ", unter Windows in "
            + c("%APPDATA%\\Passermark\\presets\\")
            + ". Im Programm: Arbeitsbereich <b>Automatisierung</b> → <b>Presets</b> öffnet den Ordner. "
            "Druck-Presets (Broschüre, Poster, Nutzen) gehören zum Auftrag " + c("impose") + ".",
            NOTE,
        )
    )

    # ------------------------------------------------------------------ batch
    s.append(P("4 · Ganze Ordner auf einmal", H2))
    s.append(
        P(
            "Linux (Terminal): alle PDFs aus "
            + c("eingang")
            + " schneiden, Ergebnisse nach "
            + c("fertig")
            + ", Fehler werden gemeldet."
        )
    )
    s.append(
        code("""mkdir -p fertig
for f in eingang/*.pdf; do
    passermark-cli cutcontour "$f" "fertig/$(basename "$f" .pdf)-cut.pdf" \\
        --preset sticker.json --quiet || echo "FEHLER: $f"
done""")
    )
    s.append(P("Windows (PowerShell):"))
    s.append(
        code("""$cli = "C:\\Program Files\\Passermark\\passermark-cli.exe"
New-Item -ItemType Directory -Force -Path fertig | Out-Null
Get-ChildItem eingang\\*.pdf | ForEach-Object {
    & $cli cutcontour $_.FullName "fertig\\$($_.BaseName)-cut.pdf" `
        --preset sticker.json --quiet
    if ($LASTEXITCODE -ne 0) { Write-Host "FEHLER: $($_.Name)" }
}""")
    )

    # ------------------------------------------------------------------ workflows
    s.append(PageBreak())
    s.append(P("5 · Abläufe: mehrere Schritte als JSON", H2))
    s.append(
        P(
            "Ein Ablauf ist eine JSON-Datei mit mehreren Aufträgen hintereinander – jeder Schritt arbeitet mit "
            "dem Ergebnis des vorigen. Die Ausgabe wird erst geschrieben, wenn alle Schritte geklappt haben. "
            "Abläufe schreibt man von Hand (oder lässt sie von einem Zusatzprogramm erzeugen); im Programm "
            "selbst werden keine Abläufe zusammengestellt."
        )
    )
    s.append(code(WORKFLOWS["visitenkarten.json"]))
    s.append(
        table(
            [
                ["Eintrag", "Bedeutung"],
                [
                    c("input"),
                    "Eingabedatei oder Liste – mehrere Dateien, Bilder und Office-Dokumente werden zuerst zu einem "
                    "PDF zusammengeführt. Meist gibt man sie beim Aufruf mit " + c("--in") + " an",
                ],
                [c("output"), "Ergebnis. Fehlende Ordner werden angelegt. Darf fehlen, wenn ein Schritt druckt"],
                [
                    c("steps"),
                    "die Schritte: " + c("job") + " wie oben, dazu " + c("settings") + " (nur, was vom Standard "
                    "abweicht), " + c("preset") + " (Name oder Datei) und " + c("pages"),
                ],
                [
                    c("${name}"),
                    "Variablen: "
                    + c("--var name=wert")
                    + ", dazu fest "
                    + c("${input}")
                    + ", "
                    + c("${dir}")
                    + " (Ordner der Eingabe), "
                    + c("${stem}")
                    + " (Name ohne Endung), "
                    + c("${date}")
                    + ", "
                    + c("${workflow_dir}"),
                ],
            ],
            [28 * mm, W - 28 * mm],
        )
    )
    s.append(
        P(
            "Unbekannte Einträge und falsche Werte sind Fehler – ein Tippfehler fällt nicht still auf den "
            "Standard zurück. " + c("check") + " meldet alle Probleme auf einmal, ohne etwas auszuführen.",
            NOTE,
        )
    )
    s.append(
        example(
            "Prüfen und ausführen",
            "Pfade beim Aufruf gelten ab dem aktuellen Ordner, Pfade in der Datei ab deren Ordner.",
            "passermark-cli check visitenkarten.json --in karten.pdf\n"
            "passermark-cli run visitenkarten.json --in karten.pdf",
        )
    )
    s.append(
        example(
            "Eigene Ausgabe und Variablen",
            "Ablauf " + c("kunde.json") + ": verkleinern, dann Broschüre; die Ausgabe landet in einem Ordner je Kunde.",
            "passermark-cli run kunde.json --in katalog.pdf --var kunde=Muster\n"
            "passermark-cli run kunde.json heft.pdf --in katalog.pdf --var kunde=Muster",
        )
    )
    s.append(code(WORKFLOWS["kunde.json"]))

    s.append(P("Bedingungen: wenn – sonst", H3))
    s.append(
        P(
            "Ein Schritt mit "
            + c('"if"')
            + " läuft nur, wenn die Bedingung stimmt. "
            + c('"choose"')
            + " nimmt den ersten Zweig, dessen Bedingung stimmt, sonst "
            + c('"else"')
            + ". "
            + c("fail")
            + " bricht mit einer Meldung ab (der Watcher legt die Datei nach "
            + c("failed/")
            + "), "
            + c("stop")
            + " ist vorzeitig fertig. Geprüft wird immer die PDF, wie sie nach den Schritten davor aussieht."
        )
    )
    s.append(code(WORKFLOWS["verteilen.json"]))
    s.append(
        table(
            [
                ["Prüfwert", "Bedeutung"],
                [c("pages") + ", " + c("size_mb"), "Seitenzahl, Dateigröße in MB"],
                [
                    c("format") + ", " + c("page_format"),
                    "Normformat der ersten Seite (Endformat, falls vorhanden) bzw. der "
                    "Seite selbst: " + c("A4") + ", " + c("SRA3") + " …, " + c('""') + " = keins",
                ],
                [
                    c("width_mm") + ", " + c("height_mm") + ", " + c("orientation") + ", " + c("mixed_sizes"),
                    "Maße, Lage (" + c("portrait") + "/" + c("landscape") + "), verschiedene Seitengrößen",
                ],
                [c("trim") + ", " + c("bleed_mm"), "Endformat vorhanden, Anschnitt in mm"],
                [
                    c("errors")
                    + ", "
                    + c("warnings")
                    + ", "
                    + c("rgb")
                    + ", "
                    + c("spot_colors")
                    + ", "
                    + c("fonts_missing")
                    + ", "
                    + c("transparency"),
                    "Ergebnisse der Prüfung (läuft nur, wenn gebraucht)",
                ],
                [
                    c("filename") + ", " + c("output_intent") + ", " + c("layers"),
                    "Dateiname, Ausgabeprofil, Anzahl Ebenen",
                ],
                [c("var.NAME"), "Variable aus " + c("--var") + " bzw. " + c("vars") + " des Watchers"],
            ],
            [62 * mm, W - 62 * mm],
        )
    )
    s.append(
        P(
            "Vergleiche: ein Wert allein heißt „gleich“, sonst "
            + c('{">=": 8}')
            + " – möglich sind "
            + c("== != > >= < <= in matches")
            + " ("
            + c("matches")
            + " = Muster mit * und ?). Mehrere Angaben "
            "gelten zusammen, " + c("any") + ", " + c("all") + " und " + c("not") + " verknüpfen. In Meldungen "
            "werden " + c("${format}") + ", " + c("${pages}") + " … eingesetzt.",
            NOTE,
        )
    )
    s.append(
        example(
            "Bedingungen prüfen",
            c("check")
            + " zeigt die Verzweigungen und meldet Tippfehler; "
            + c("run --json")
            + " meldet jede Entscheidung mit Begründung.",
            "passermark-cli check verteilen.json --in heft.pdf",
        )
    )

    s.append(P("Ablauf-Ordner: Abläufe beim Namen aufrufen", H3))
    s.append(
        P(
            "Liegt ein Ablauf in einem der Ablauf-Ordner, genügt sein Name (Dateiname ohne "
            + c(".json")
            + "). Gesucht wird in dieser Reihenfolge – der erste Ablauf mit dem Namen gilt. Presets und "
            "CSV-Dateien, die der Ablauf braucht, legt man einfach daneben."
        )
    )
    s.append(
        table(
            [
                ["", "eigene", "gemeinsame (Administrator)", "für alle Benutzer (Administrator)"],
                [
                    "Linux",
                    c("~/.config/passermark/workflows/"),
                    "beliebige Ordner, z. B. eine Netzwerkfreigabe",
                    c("/etc/passermark/workflows/"),
                ],
                [
                    "Windows",
                    c("%APPDATA%\\Passermark\\workflows\\"),
                    "z. B. " + c("\\\\server\\druck\\workflows"),
                    c("%ProgramData%\\Passermark\\workflows\\"),
                ],
            ],
            [18 * mm, (W - 18 * mm) / 3, (W - 18 * mm) / 3, (W - 18 * mm) / 3],
        )
    )
    s.append(Spacer(1, 6))
    s.append(
        P(
            "Die gemeinsamen Ordner trägt der Administrator in der Verwaltung ein (<b>Allgemein → Weitere "
            "Ablauf-Ordner</b>). Wer dort Abläufe ablegen darf, regeln die Rechte des Ordners – z. B. eine Gruppe "
            "mit Schreibrecht. Dafür braucht niemand Administratorrechte."
        )
    )
    s.append(
        code(
            "passermark-cli workflows\n"
            "passermark-cli workflows --dirs\n"
            "passermark-cli run Visitenkarten --in karten.pdf"
        )
    )
    s.append(
        P(
            "Den eigenen Ordner legt man einmal selbst an (Linux: "
            + c("mkdir -p ~/.config/passermark/workflows")
            + "); "
            + c("workflows --dirs")
            + " zeigt, wo er hingehört. Bis 1.14 hießen die Ordner "
            + c("ablaeufe")
            + " – ein alter Ordner wird beim ersten Aufruf umbenannt.",
            NOTE,
        )
    )

    # ------------------------------------------------------------------ print
    s.append(P("6 · Drucken", H2))
    s.append(
        P(
            "Der Schritt " + c("print") + " schickt das PDF an einen Drucker – auf demselben Weg wie der "
            "Druckdialog: Seitenhandhabung (Broschüre, Nutzen, Poster …), Farbprofil des Druckers aus der "
            "Verwaltung, automatische Fachwahl. Das PDF bleibt dabei unverändert; danach kann der Ablauf "
            "weitermachen oder speichern."
        )
    )
    s.append(code(WORKFLOWS["drucken-a4.json"]))
    s.append(
        table(
            [
                ["Einstellung", "Bedeutung"],
                [c("printer"), "Name wie bei " + c("passermark-cli printers") + "; leer = Standarddrucker"],
                [
                    c("paper") + ", " + c("tray") + ", " + c("media") + ", " + c("output_bin"),
                    "Papierformat, Fach, Medium, Ausgabefach – Treiberwert oder der angezeigte Name, ein eindeutiger Teil "
                    "genügt (" + c('"Fach 2"') + ")",
                ],
                [
                    c('"paper": "auto"'),
                    "Papier passend zur PDF: bei Größe die Seite, bei der Broschüre zwei Seiten "
                    "nebeneinander (A5-Seiten → A4). Ohne " + c("paper") + " nimmt der Drucker sein Standardpapier",
                ],
                [
                    c("duplex") + ", " + c("color"),
                    c("none")
                    + " / "
                    + c("long")
                    + " / "
                    + c("short")
                    + " bzw. "
                    + c("color")
                    + " / "
                    + c("gray")
                    + " – oder der Treiberwert",
                ],
                [
                    c("finishing"),
                    "Finisher: "
                    + c("staple")
                    + ", "
                    + c("punch")
                    + ", "
                    + c("fold")
                    + ", "
                    + c("saddle")
                    + ", "
                    + c("trim")
                    + ", "
                    + c("stacker"),
                ],
                [
                    c("finisher_preset"),
                    "Finisher-Vorlage aus der Verwaltung – unter Windows der Weg zu allen "
                    "Herstellerfunktionen (Original-Treiberdialog)",
                ],
                [c("options"), "weitere Treiberoptionen roh: " + c('{"Schlüsselwort": "Wert"}')],
                [c("copies") + ", " + c("collate") + ", " + c("reverse"), "Kopien, sortiert, umgekehrte Reihenfolge"],
                [c("layout"), "Seitenhandhabung wie im Druckdialog, z. B. " + c('{"handling": "booklet"}')],
                [c("dry_run"), c("true") + " = nichts senden, nur anzeigen, was gesendet würde"],
            ],
            [42 * mm, W - 42 * mm],
        )
    )
    s.append(
        example(
            "Drucker und ihre Möglichkeiten",
            "Alle Optionen, Fächer, Formate und Finisher eines Druckers – was dort steht, gehört in den Ablauf.",
            'passermark-cli printers\npassermark-cli caps "Canon_iR-ADV_C3822i"',
        )
    )
    s.append(
        P(
            "Ein Wert, der zu keiner Auswahl passt, ist ein Fehler, der alle möglichen Werte nennt. Was der "
            "Treiber mit der eingetragenen Hardware nicht kann (z. B. Lochen ohne Locher), wird abgelehnt. "
            "Druckernamen mit Leerzeichen in Anführungszeichen; unter Linux hat die CUPS-Warteschlange keine "
            "Leerzeichen (" + c("Canon_iR-ADV_C3822i") + ").",
            NOTE,
        )
    )
    s.append(
        P(
            "Mehrfachnutzen mit Schritt 2: Gedruckt wird wie gespeichert – die fertigen Schritt-2-Bögen, als "
            "Papier das Zielformat aus Schritt 2.",
            NOTE,
        )
    )
    s.append(P("Druckprotokoll", H3))
    s.append(
        P(
            "Ist das Druckprotokoll eingeschaltet (<b>Datei → Einstellungen</b>, oder vom Admin für alle), wird "
            "jeder Druckauftrag mit allen Einstellungen als JSON abgelegt – dazu eine Liste "
            + c("printlog.csv")
            + ". Ordner: "
            + c("~/.local/state/passermark/printlog")
            + " bzw. "
            + c("%LOCALAPPDATA%\\Passermark\\printlog")
            + " oder der vom Admin vorgegebene. Genau so "
            "nochmal drucken: "
            + c("passermark-cli reprint protokoll.json")
            + " ("
            + c("--dry-run")
            + " zum Testen, "
            + c("--in")
            + " für eine andere Datei)."
        )
    )
    s.append(P("Farbe: Papiere, Softproof, Farbprüfung", H3))
    s.append(
        P(
            "Alles zur Farbe steht im Programm im Menü <b>Farbe</b> (und im Arbeitsbereich Druckaufbereitung). "
            "<b>Papiere und Messungen</b>: eigene Papiere ohne Adminrechte – Name, Grammatur, Oberfläche, "
            "gemessenes Papierweiß (Messgerät über ArgyllCMS, Messdatei oder von Hand) und je Drucker das "
            "passende Profil; Vorschläge nach Papierweiß (ΔE), Oberfläche und Drucker. Papiere für alle legt der "
            "Admin unter <b>Verwaltung → Standardeinstellungen → Materialien</b> an. <b>Standardprofile "
            "holen</b> lädt PSO Coated v3, PSO Uncoated v3, FOGRA39 … kostenlos von registry.color.org. "
            "<b>Farbprüfung</b> (" + c("Strg+Umschalt+F") + ") prüft das Dokument gegen die Druckbedingung (RGB, "
            "Output Intent, Farbauftrag, Sonderfarben, Papierweiß, Schriften) und schlägt vor, was zu tun ist – "
            "mit Knopf zum Ausführen. <b>Softproof</b> (" + c("Strg+Y") + ") zeigt die Seite in den Druckfarben. "
            "<b>Für Druckerei ausgeben</b> entspricht dem Auftrag " + c("press") + ". Messen und Vorschläge gibt "
            "es nur im Programm; der Druck über die Kommandozeile nimmt das Profil des Druckers aus der "
            "Verwaltung."
        )
    )

    s.append(P("Plandruck auf Rollen", H3))
    s.append(
        P(
            "Im Programm: Arbeitsbereich <b>Plan &amp; Poster → Plandruck</b>. Jede Seite ist ein Plan. "
            "Gedruckt wird standardmäßig bis zum Außenrand, also die Seite, wie sie ist – die Rolle steht sofort "
            "fest. " + c("pad") + " gibt rundum 5 mm weißen Rand dazu, " + c("auto") + " sucht zwei Außenlinien "
            "(langsamer). Jeder Plan geht auf die Rolle mit der kürzesten "
            "Länge (Drehen erlaubt – ein A1 kommt quer auf die 841er statt hoch auf die 594er), bei gleicher "
            "Länge auf die schmälere. Für Pläne zählen nur Rollen mit Planpapier (Standard 75/80 g/m², "
            + c("weights")
            + "). Laufmeter: nur die Plangrößen, je Rolle für einen Satz und für alle "
            "Exemplare. Standard ist unsortiert (Plan 1 ×3, Plan 2 ×3 …), " + c("collate") + " druckt Satz "
            "für Satz, " + c('"order": "roll"') + " zuerst alle Pläne der schmalsten Rolle."
        )
    )
    s.append(
        P(
            "Die Rollen liest Passermark vom Gerät (IPP, sonst SNMP; Adresse aus der Verwaltung oder der "
            "Warteschlange). Meldet das Gerät nichts, gelten die im Programm unter <b>Rollen …</b> eingetragenen. "
            + c("--rolls 594,841,914")
            + " gibt sie direkt vor – damit rechnet "
            + c("--dry-run")
            + " die Laufmeter auch ohne Drucker. Jeder Auftrag landet mit Rolle und Laufmetern im "
            "Druckprotokoll (" + c("roll_mm") + ", " + c("run_m") + ")."
        )
    )
    s.append(
        P(
            "Poster und Banner: Arbeitsbereich <b>Plan &amp; Poster → Posterdruck</b> bzw. "
            + c("--kind poster")
            + ". Stücke nebeneinander mit dem wenigsten Papier, was breiter ist als jede Rolle, wird "
            "abgeschnitten oder in Bahnen geteilt ("
            + c("overwidth")
            + "). Banner: Saum/Tunnel ("
            + c("hem_mm")
            + "), Ösenmarken ("
            + c("grommet_spacing_mm")
            + "), "
            + c("cut_contour")
            + " zeichnet die "
            "Schneidlinie in der Sonderfarbe CutContour für Print &amp; Cut, " + c("--plt") + " schreibt eine "
            "Schneidedatei. Druckmaterialien (Kategorie Plandruck/Qualitätsdruck, Grammatur, Medientyp, Qualität, "
            "Tintenmenge, Profil) legt man im Programm an und wählt sie mit " + c("material") + ". Geräte ohne "
            "Treiber (Roland über VersaWorks) bekommen die PDFs in einen Ausgabe-Ordner: "
            + c('"printer": "folder:Name"')
            + "."
        )
    )
    s.append(
        example(
            "Laufmeter für eine Planmappe",
            "Drei Exemplare, nur rechnen – nichts wird gesendet.",
            "passermark-cli plan Mappe.pdf --rolls 594,841,914 --copies 3 --dry-run",
        )
    )
    s.append(
        example(
            "Pläne im Ablauf drucken",
            "Schritt „plan“ mit denselben Einstellungen wie im Programm (alle: passermark-cli schema plan).",
            '{"job": "plan", "settings": {"printer": "ColorWave", "copies": 2, "color": "gray",\n'
            '                             "order": "roll", "fix_hairlines": true}}',
        )
    )

    # ------------------------------------------------------------------ inspect
    s.append(P("7 · Dokumente untersuchen", H2))
    s.append(
        P(
            c("inspect")
            + " zeigt Seiten, Formate, Endformat und Anschnitt je Seite, Dokumentangaben und mit "
            + c("--check")
            + " die Prüfergebnisse (Schriften, Ebenen, Bilder, Farben) – dieselben Angaben wie "
            "<b>Datei → Eigenschaften</b> im Programm."
        )
    )
    s.append(code("passermark-cli inspect karten.pdf --check"))
    s.append(P("Prüfprofile", H3))
    s.append(
        P(
            "Was als Fehler, Warnung oder Hinweis gilt, legt ein Prüfprofil fest – je Prüfpunkt die Schwere und dazu "
            "Grenzwerte (Auflösung, Mindestschrift, Linienstärke, Anschnitt, Farbauftrag, PDF/X-Version). Ohne "
            + c("--profile")
            + " prüft die Kommandozeile immer mit "
            + c("standard")
            + " – das im Programm gewählte Profil gilt nur dort, so kommt überall dasselbe heraus."
        )
    )
    s.append(
        table(
            [
                ["Profil", "Wofür"],
                [c("standard"), "wie bisher: allgemeine Prüfung"],
                [c("offset"), "Druckerei, angelehnt an PDF/X-4: CMYK, 300 ppi, 3 mm Anschnitt, Farbauftrag 300 %"],
                [
                    c("gwg"),
                    "Bogenoffset nach GWG2015: PDF/X-4, kein RGB, keine Sonderfarben, Bilder 149/224 ppi, Schrift 8 pt, "
                    "Farbauftrag 320 %",
                ],
                [c("digital"), "Digitaldruck"],
                [c("plot"), "Plan- und Großformat (Plotter)"],
                [c("screen"), "Bildschirm und Web"],
            ],
            [24 * mm, W - 24 * mm],
        )
    )
    s.append(
        code(
            "passermark-cli checkprofiles\n"
            "passermark-cli checkprofiles --show gwg\n"
            "passermark-cli inspect kunde.pdf --check --profile gwg"
        )
    )
    s.append(
        P(
            "Eigene Profile sind JSON-Dateien im Ordner, den "
            + c("checkprofiles --dirs")
            + " zeigt (anlegen am einfachsten im Programm: Dokument → Prüfprofil → Prüfprofile bearbeiten). "
            + c("--profile")
            + " nimmt einen Namen oder den Pfad einer .json-Datei.",
            NOTE,
        )
    )
    s.append(P("Prüfbericht als PDF", H3))
    s.append(
        P(
            "Mit "
            + c("--report")
            + " entsteht zusätzlich ein Bericht für den Kunden: vorne die Zusammenfassung mit allen Befunden, "
            "dahinter die betroffenen Originalseiten mit umrahmten, nummerierten Stellen. "
            + c("--report")
            + " schließt "
            + c("--check")
            + " ein."
        )
    )
    s.append(code("passermark-cli inspect kunde.pdf --report kunde-bericht.pdf --profile offset"))
    s.append(P("Alles reparieren: autofix", H3))
    s.append(
        P(
            "Repariert in einem Durchgang alles, was das Profil bemängelt und sich automatisch lösen lässt – in "
            "dieser Reihenfolge: Ebenen festschreiben, HDR-Zusatzseiten entfernen, Schriften einbetten, transparente "
            "Verläufe umwandeln, Sonderfarben in CMYK (Schneidkonturen bleiben), RGB pflegen (ohne Umwandlung: "
            "RGB ohne Profil als sRGB kennzeichnen, Grau und Schwarz aus RGB zu Graustufen, kaputte Profile "
            "ersetzen), RGB in CMYK, Überdrucken korrigieren, "
            "Anschnitt erzeugen und zuletzt als PDF/X-4 ausweisen. Zu kleine Bilder, zu kleine Schrift, Haarlinien "
            "und zu hoher Farbauftrag bleiben – die stehen danach in den Hinweisen."
        )
    )
    s.append(
        table(
            [
                ["Einstellung", "Standard", "Bedeutung"],
                [c("profile"), c("standard"), "Prüfprofil, nach dem repariert wird"],
                [c("target"), '""', "CMYK-Profil (.icc) für RGB → CMYK und PDF/X; leer = Output-Intent der Datei"],
                [c("intent"), c("relative"), "Render-Intent der Farbumwandlung"],
                [c("steps"), "[]", "nur diese Schritte, z. B. " + c('["fonts", "pdfx"]') + "; leer = alle nötigen"],
                [c("layers"), c("print"), "Ebenen festschreiben wie beim Druck (" + c("view") + ": wie am Bildschirm)"],
                [c("rgb_tag"), c("true"), "RGB pflegen: RGB ohne Profil als sRGB kennzeichnen (Werte bleiben)"],
            ],
            [24 * mm, 24 * mm, W - 48 * mm],
        )
    )
    s.append(
        example(
            "Kundendatei als PDF/X-4 für die Druckerei",
            "Mit Druckbedingung: RGB wird nach PSO Coated v3 umgewandelt, die Datei als PDF/X-4 ausgewiesen.",
            "passermark-cli autofix kunde.pdf kunde-x4.pdf --set profile=gwg \\\n"
            "    --set target=/pfad/PSOcoated_v3.icc",
        )
    )
    s.append(
        example(
            "RGB für den RIP aufbereiten",
            "Nichts umwandeln – nur RGB ohne Profil als sRGB kennzeichnen, Grau und schwarzen Text zu Graustufen.",
            "passermark-cli autofix kunde.pdf kunde-rip.pdf --set profile=plot \\\n    --set 'steps=[\"rgbcare\"]'",
        )
    )
    s.append(
        example(
            "Nur ausgewählte Reparaturen",
            "Überdrucken korrigieren und Ebenen festschreiben, sonst nichts.",
            "passermark-cli autofix kunde.pdf kunde-fix.pdf --set profile=offset \\\n"
            '    --set \'steps=["overprint", "layers"]\'',
        )
    )

    # ------------------------------------------------------------------ programs
    s.append(P("8 · Für andere Programme", H2))
    s.append(
        P(
            "Andere Programme (Skripte, Watcher, Shop- und Intranet-Anbindung) verwenden Passermark nur über die "
            "Kommandozeile – mit " + c("--json") + " kommt alles als JSON-Zeilen mit festen Fehlercodes "
            "("
            + c("usage")
            + ", "
            + c("not_found")
            + ", "
            + c("invalid")
            + ", "
            + c("failed")
            + ", "
            + c("cancelled")
            + "). Die genaue Beschreibung steht in "
            + c("docs/cli-api.md")
            + "."
        )
    )
    s.append(
        code(
            "passermark-cli version --json\n"
            "passermark-cli schema impose\n"
            "passermark-cli run visitenkarten.json --in karten.pdf --json"
        )
    )

    # ------------------------------------------------------------------ watcher
    s.append(PageBreak())
    s.append(P("9 · Drop-Ordner: Watcher", H2))
    s.append(
        P(
            "Mit " + c("serve") + " überwacht Passermark Ordner: Jede Datei, die man hineinlegt (auch über das "
            "Netzwerk oder vom Scanner), läuft durch den Ablauf, der dem Ordner zugeordnet ist – sie wird "
            "verarbeitet, gedruckt oder beides. Welcher Ordner welchen Ablauf hat, steht in " + c("watch.json") + ":"
        )
    )
    s.append(code(WATCH))
    s.append(
        table(
            [
                ["Eintrag", "Bedeutung"],
                [c("in"), "der Drop-Ordner (muss es geben)"],
                [c("workflow"), "Name aus den Ablauf-Ordnern oder JSON-Datei"],
                [
                    c("out"),
                    "Ergebnisse, Standard " + c("output") + "; " + c('""') + " = kein Ergebnis behalten. Ein Ablauf, "
                    "der nur druckt, behält ohne " + c("out") + " keins",
                ],
                [c("done"), "Originale danach, Standard " + c("processed") + "; " + c('""') + " = löschen"],
                [
                    c("error"),
                    "Originale mit Fehler, daneben eine " + c(".log") + " mit dem Grund; Standard " + c("failed"),
                ],
                [c("patterns"), "welche Dateien, Standard " + c('["*.pdf"]')],
                [c("vars"), "Variablen für den Ablauf, wie " + c("--var")],
                [
                    c("interval") + ", " + c("settle"),
                    "Sekunden zwischen zwei Durchgängen; wie lange eine Datei unverändert "
                    "sein muss, bis sie als fertig kopiert gilt",
                ],
            ],
            [28 * mm, W - 28 * mm],
        )
    )
    s.append(Spacer(1, 4))
    s.append(
        P(
            "Relative Pfade: "
            + c("in")
            + " und "
            + c("workflow")
            + " ab dem Ordner von "
            + c("watch.json")
            + ", "
            + c("out")
            + "/"
            + c("done")
            + "/"
            + c("error")
            + " ab dem Drop-Ordner. Das Ergebnis heißt "
            "wie die Datei und wird nie überschrieben (" + c("-1") + ", " + c("-2") + " …). Halb kopierte "
            "Dateien (" + c(".part") + ", " + c(".tmp") + ") und versteckte Dateien werden nie angefasst.",
            NOTE,
        )
    )
    s.append(
        example(
            "Prüfen, einmal durchlaufen, dauerhaft",
            "Ohne "
            + c("--config")
            + " gilt die eigene "
            + c("watch.json")
            + " ("
            + c("~/.config/passermark/")
            + ", "
            + c("%APPDATA%\\Passermark\\")
            + "), sonst die für alle ("
            + c("/etc/passermark/")
            + ", "
            + c("%ProgramData%\\Passermark\\")
            + "). Beenden mit <b>Strg+C</b> – eine Datei in Arbeit kommt zurück in ihren Ordner.",
            "passermark-cli serve --config watch.json --check\n"
            "passermark-cli serve --config watch.json --once\n"
            "passermark-cli serve --config watch.json",
        )
    )
    s.append(
        P(
            "Eine fertige Vorlage legt " + c("passermark-cli serve --init") + " an – samt Beispiel-Ablauf und "
            "Beispiel-Ordner " + c("hotfolder/beispiel") + "; " + c("--system") + " für alle Benutzer. Eine "
            "bestehende " + c("watch.json") + " wird nie überschrieben.",
            NOTE,
        )
    )
    s.append(P("Als Dienst ohne angemeldeten Benutzer", H3))
    s.append(
        P(
            "Am besten mit einem eigenen Benutzer ohne besondere Rechte, der in die Drop-Ordner schreiben darf. "
            "Linux: " + c("linux/passermark-watch.service") + " (systemd, die Schritte stehen in der Datei), "
            "Protokoll mit "
            + c("journalctl -u passermark-watch -f")
            + ". Windows: "
            + c("windows/watch-task.ps1")
            + " legt eine Aufgabe beim Systemstart an, Protokoll in "
            + c("%ProgramData%\\Passermark Watcher\\")
            + " – die Drucker müssen für diesen Benutzer eingerichtet sein."
        )
    )
    s.append(
        P(
            "Mehrere Watcher dürfen denselben Ordner überwachen: Jede Datei wird zuerst in "
            + c(".passermark")
            + " verschoben und nur einmal verarbeitet. Nach einem Absturz kommen liegengebliebene Dateien beim "
            "nächsten Start zurück.",
            NOTE,
        )
    )

    # ------------------------------------------------------------------ tips
    s.append(CondPageBreak(70 * mm))
    s.append(P("10 · Tipps und Fehler", H2))
    s.append(
        table(
            [
                ["Meldung / Problem", "Lösung"],
                [
                    "Kein Motiv gefunden",
                    "Toleranz senken ("
                    + c("--set detect.tolerance=15")
                    + ") oder Modus festlegen ("
                    + c("--set detect.mode=color")
                    + ")",
                ],
                ["Flecken werden als Motiv erkannt", "Toleranz erhöhen, " + c("detect.min_size_mm") + " vergrößern"],
                ["Teile eines Logos bekommen getrennte Konturen", c("detect.gap_mm") + " erhöhen, z. B. 3"],
                [
                    "Dauert lange",
                    c("dpi") + " auf 200 lassen; 300 dauert gut doppelt so lang. Große Seiten mit vielen "
                    "Objekten rechnet Passermark automatisch auf mehreren Rechenkernen",
                ],
                [
                    "Rechner soll nebenbei frei bleiben",
                    "Rechenkerne begrenzen: Linux "
                    + c("PASSERMARK_WORKERS=2 passermark-cli …")
                    + ", Windows (PowerShell) "
                    + c("$env:PASSERMARK_WORKERS=2")
                    + " davor; 1 = nicht parallel",
                ],
                ["Preset ist für „…“", "Das Preset gehört zu einem anderen Auftrag"],
                [
                    "Wert wird als Text statt Zahl gelesen",
                    "Dezimalpunkt verwenden: " + c("bleed_mm=2.5") + " (nicht 2,5)",
                ],
                ["Leerzeichen im Dateinamen", "Namen in Anführungszeichen setzen: " + c('"mein bogen.pdf"')],
                [
                    "„… ist kein Auftrag“ bei einer .json",
                    "Abläufe mit " + c("run") + " starten: " + c("passermark-cli run ablauf.json --in datei.pdf"),
                ],
                [
                    "„ist ein Ablauf, kein Preset“",
                    "Die Datei hat " + c("steps") + " – mit " + c("run") + " ausführen, nicht "
                    "als " + c("--preset") + " laden",
                ],
                [
                    "Ablauf nicht gefunden",
                    c("passermark-cli workflows") + " zeigt alle Namen, " + c("--dirs") + " die Ordner",
                ],
                [
                    "Druck kommt auf A4 statt A3",
                    "Ohne "
                    + c("paper")
                    + " nimmt der Drucker sein Standardpapier – "
                    + c('"paper": "A3"')
                    + " oder "
                    + c('"auto"')
                    + " angeben",
                ],
                [
                    "Watcher nimmt eine Datei nicht",
                    "Muster in " + c("patterns") + " prüfen; die Datei wird erst genommen, "
                    "wenn sie " + c("settle") + " Sekunden unverändert ist",
                ],
                [
                    "„Ergebnis würde wieder im Eingangsordner landen“",
                    c("out") + " auf einen eigenen Ordner setzen (nicht " + c('""') + ")",
                ],
            ],
            [60 * mm, W - 60 * mm],
        )
    )
    return s


def on_page(canvas, doc):
    canvas.saveState()
    canvas.setFont("DV", 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(20 * mm, 12 * mm, f"Passermark {__version__} · {T('Kommandozeile')}")
    canvas.drawRightString(A4[0] - 20 * mm, 12 * mm, str(doc.page))
    canvas.restoreState()


if __name__ == "__main__":
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    doc = SimpleDocTemplate(
        OUT,
        pagesize=A4,
        leftMargin=20 * mm,
        rightMargin=20 * mm,
        topMargin=18 * mm,
        bottomMargin=20 * mm,
        title=T("Passermark – Kommandozeile"),
        author="Passermark",
        subject=T("Anleitung passermark-cli"),
    )
    doc.build(build(), onFirstPage=on_page, onLaterPages=on_page)
    print(OUT)
