# Zusatz: Epson SureColor T7700D (Plan & Poster)

[English](README.md) · **Deutsch** · Änderungen: [CHANGELOG.de.md](CHANGELOG.de.md)

Version 0.1.0 · braucht Passermark 1.21.0 (Zusatz-API 1) · GPL-3.0-or-later

Dieser Zusatz druckt Pläne und Poster direkt per IPP auf den Epson, ohne Druckertreiber. Er liest Rollen und Papier am Gerät aus und hat eine Kalibrierung je Material. Ohne installierten Zusatz ändert sich an Passermark nichts.

## Was der Zusatz anmeldet

| Haken | Wirkung |
|---|---|
| `on_rolls` | Rollen per IPP vom Gerät (`ipps://<Adresse>:631/ipp/print`): Breite, Papier, Grammatur. Antwortet das Gerät nicht, liest Passermark die Rollen wie bisher. |
| `on_plan_defaults` | Pläne: kurze Kante quer zur Rolle (`rotate: short`). Passt der Plan so nicht, dreht der Kern wie gewohnt. Das ist nur eine Vorgabe: Die Einstellung „Lage“ im Dialog gilt weiter, eine gespeicherte Einstellung geht vor. |
| `add_route` „Epson IPP (Zusatz)“ | Eigener Druckweg neben Treiber, IPP, LPR und 9100. Wählen unter „Druckweg …“. |
| `add_settings` | Qualität (Hoch/Normal) und Kalibrierung je Material. |

Ränder, Rollenwahl und Drehung bestimmt der Kern. Der Zusatz druckt genau die Seite, die der Kern berechnet hat.

## Am Gerät erarbeitete Fakten (Epson-Programm, Nov./Dez. 2026)

- **Keine `media-size` senden.** Mit Breite × Länge hält der Epson den Auftrag für ein benutzerdefiniertes Blatt und meldet „Papiertyp/-größe, Fehler“.
- **`media-col`** enthält die Rolle (`roll-N`), alle vier Ränder mit 3 mm (`300`) und den Medientyp. Den Medientyp nur senden, wenn es kein Benutzerpapier (`com.epson-usersetting`) ist.
- **PWG-Kopf `MediaPosition` = Rolle (39 + N).** Mit 0 meldet der Epson bei jedem Auftrag „paper size or type or path mismatch“.
- **Seitenbreite = Rollenbreite, auf ganze Punkt abgerundet.** Schon ein Bruchteil eines Millimeters zu breit führt zu „Papiertyp/-größe, Fehler“.
- **Kürzeste Länge 220 mm.** Kürzere Seiten werden mit Weiß aufgefüllt.
- **Auflösung 600 dpi, 8 Bit, sRGB oder sGray.** Pläne ohne Kantenglättung, Poster mit.
- **`print-quality` 5, `print-scaling` none, `copies` 1.** Kopien sind wiederholte Seiten im Datenstrom.
- **Erst Validate-Job, dann Print-Job.**
  - Lehnt der Drucker `media`-Attribute ab, bricht der Zusatz mit Meldung ab. Sonst hält der Epson den Auftrag am Gerät an.
  - Lehnt er `monochrome` ab (reines Schwarz auf Fotopapier), druckt der Zusatz mit `process-monochrome` und gibt einen Hinweis.
- **Belegt (0x0506/0x0507):** alle 15 s neu versuchen, höchstens 30 Minuten.
- **Nach dem Senden** beobachtet der Zusatz den Auftrag etwa 40 s lang. Hält der Drucker ihn an (`pending-held`), kommt eine Meldung mit dem Grund statt „gedruckt“.

## Kalibrierung je Material

Für jedes Material, das an einer Rolle gelesen wurde, gibt es eine Zeile mit Helligkeit, Kontrast und Farbtemperatur (jeweils −50 bis +50).

- Ab Werk ist alles 0. Dann geht der Raster unverändert hinaus.
- Papierweiß und Schwarz verschieben sich nie: kein Ton auf leerem Papier, kein Grau statt Schwarz.
- Bei Graustufen wirken nur Helligkeit und Kontrast. Die Farbtemperatur würde Grau einfärben und wird dort nicht angewandt.
- Die Kalibrierung wirkt nur auf dem Druckweg „Epson IPP (Zusatz)“. Über den Windows-Treiber, LPR und 9100 druckt Passermark unverändert wie bisher.

Der Materialname kommt vom Gerät, zum Beispiel „Plain Paper“, „Premium Glossy“ oder der Name eines Benutzerpapiers. Er wird absichtlich nicht übersetzt, weil er auch der Schlüssel der Kalibrierzeile ist.

## Bekannte Fallen

- Steht am Epson „Erkennung Papiereinstellung / paper setting mismatch → Auftrag halten“ an und passen Papiersorte am Gerät und Auftrag nicht zusammen, wird der Auftrag gehalten. Der Zusatz meldet das. Freigeben oder abbrechen musst du am Gerät.
- Mehrere Benutzerpapiere teilen sich den Medientyp `com.epson-usersetting`. Für die Kalibrierung unterscheidet der Zusatz sie nur, wenn das Gerät einen Namen meldet (`media-info`).
- Die Geräteadresse kommt aus dem Kern (Anschluss, Registry, Verwaltung). Ein WSD-Anschluss hat keine Adresse: Dann die Adresse unter „Druckweg …“ eintragen.

## Testliste am Gerät

Vorher müssen die Fehlerprotokolle an sein. Nach dem Test die Meldung wie gewohnt schicken, dann ist das Zusatz-Protokoll `zusatz-epson-t7700.log` dabei.

1. Zusatz installieren und Rollen neu lesen: Breite und Papier je Rolle stimmen.
2. Kleiner Plan in Graustufen auf Rolle 1: druckt, kein Halt, wirklich grau.
3. Großer Plan, der bisher quer gesetzt und abgeschnitten wurde: liegt jetzt längs, ist vollständig, die Ränder stimmen.
4. Großer, komplexer CAD-Plan: Dauer und Ergebnis notieren.
5. Poster in Farbe: Farbe mit und ohne Kalibrierung vergleichen.
6. Falsche Papiersorte am Gerät einstellen: Meldung statt stummem Halt.

## Tests

```
python3 addons/geraete/epson-t7700/tests/test_epson_calib.py
python3 addons/geraete/epson-t7700/tests/test_epson_pwg.py
python3 addons/geraete/epson-t7700/tests/test_epson_route.py
python3 addons/geraete/epson-t7700/tests/test_epson_texts.py
```

Bis das Grundgerüst auf main ist, laufen die Tests gegen einen API-Stub (`tests/_stub.py`) und einen nachgebauten Epson auf localhost (IPP über HTTP).
