# Zusatz: Epson SureColor T7700D (Plan & Poster)

[English](README.md) · **Deutsch** · Änderungen: [CHANGELOG.de.md](CHANGELOG.de.md)

Version 0.2.0 · braucht Passermark 1.21.5 (Zusatz-API 1) · GPL-3.0-or-later

Dieser Zusatz druckt Pläne und Poster direkt per IPP auf den Epson, ohne Druckertreiber. Er liest Rollen und Papier am Gerät aus. Die Kalibrierung macht der Kern. Ohne installierten Zusatz ändert sich an Passermark nichts.

## Was der Zusatz anmeldet

| Haken | Wirkung |
|---|---|
| `on_rolls` | Rollen per IPP vom Gerät: zuerst ein IPP-Port aus der Adresse selbst (Maschinen-Flotte im Ports-Modus, 6310 …), dann `ipps` auf 631 und 443 wie beim Kern, zuletzt unverschlüsseltes `ipp` auf 631 (Maschinen-Flotte mit eigener IP). Ports von Socket- und LPD-Warteschlangen (9100, 515) werden nie gefragt. Gelesen werden Breite, Papier, Grammatur. Antwortet das Gerät nicht, liest Passermark die Rollen wie bisher. |
| `add_route` „Epson IPP (Zusatz)“ | Eigener Druckweg neben Treiber, IPP, LPR und 9100, angemeldet mit `calibrate=True`: Der Kern wendet die Kalibrierung auf jeden Streifen an. Wählen unter „Druckweg …“. |
| `add_settings` | Qualität (Hoch/Normal). |

Ränder, Rollenwahl und Drehung bestimmt der Kern. Der Zusatz druckt genau die Seite, die der Kern berechnet hat. Eine eigene Vorgabe für die Lage meldet er nicht an: Mit „Lage“ Automatisch nimmt der Kern die Rolle mit dem wenigsten Papier und schneidet dabei bis zu 3 mm Rand ab (der 5-mm-Rand der Pläne bleibt weiß). So liegt ein A2 quer auf der 594er-Rolle, ein A1 quer auf der 841er und ein A0 längs auf der 841er. Wer „Lage“ als eigene Vorgabe gespeichert hat, stellt sie auf Automatisch und speichert neu.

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
- **Rand oben/unten:** Meldet das Gerät für die Rolle mehr als 5 mm, warnt der Zusatz vor dem Druck. Gedruckt wird trotzdem. Ob das Gerät die Menü-Einstellung so über IPP meldet, ist noch nicht am Gerät bestätigt; das Protokoll zeigt den Wert bei jeder Rolle (`margins_tb`).

## Geräteeinstellungen laut Epson-Handbuch

Aus dem Benutzerhandbuch der SC-T7700D-Serie (CMP0316-06 DE). Das sind Angaben von Epson, am Gerät noch nicht geprüft.

| Einstellung am Gerät | Wo | Warum wichtig |
|---|---|---|
| **Ränder oben/unten** (Standard, 3/3, 15/15, 20/15, 45/15 mm) | Papiereinstellung → Rolle N → Erweiterte Papiereinstellungen (S. 156) | Ist der Rand im Menü größer als im Auftrag, gewinnt das Menü und der Streifen bleibt weiß. Die Seite wird nicht verkleinert (S. 80, 222). „Standard“ hängt vom Papier ab, ab Werk 3 mm oder 15 mm. Pläne haben 5 mm Rand: Bei 15 mm fehlen oben und unten je 10 mm. Für Pläne 3/3 wählen. Die Abbildung auf S. 80 nennt auch links/rechts 3 oder 15 mm, im Menü einstellbar ist aber nur oben/unten. |
| **Papiergröße Prüfen** | dort (S. 156) | Bei Ein misst das Gerät die Rollenbreite selbst. Bei Aus gilt die von Hand eingetippte Breite, und genau die liest der Zusatz. Bei Aus kann das Gerät außerdem über den Papierrand drucken (S. 222). Ein lassen. |
| **Rollenwechsel** (Auto, Rolle 1, Rolle 2) | Allgemeine Einstellungen → Druckereinstellungen → Papierquelleneinst. → Einrichtung Rollenpapier (S. 168) | Bei Auto darf das Gerät je nach Papiertyp, Breite und Restmenge selbst die Rolle wechseln. Ob es dann die Rolle aus dem Auftrag übergeht, sagt das Handbuch nicht. Landet ein Plan auf der falschen Rolle, hier nachsehen. |
| **Typabstimmung** | Rollenwechsel → Auto → Papiertyp (S. 101 f.) | Mit Typabstimmung druckt das Gerät nur auf Papier, das zum Auftrag passt. Mit Deaktiv. druckt es auch, wenn Papiertyp am Gerät und im Auftrag verschieden sind. |
| **Papiergrößenhinweis / Papiertyphinweis** | Druckereinstellungen → Fehlerhinweis (S. 169) | Vermutlich die Meldungen, mit denen das Gerät Aufträge bei falschem Papier anhält. Für den Test „falsche Papiersorte“ notieren, wie sie stehen. |
| **Papiereinzug Einst. → Längengenauigkeit priorisieren** | Papiereinstellung → Rolle N → Druckeinstellungen (S. 155) | Für maßhaltige Pläne. Stimmt die Länge eines Plans nicht, wird das hier je Papiertyp korrigiert, nicht in Passermark. |
| **Menü PS → Autom. Drehen** | Druckereinstellungen (S. 174) | Der T7700D hat PostScript 3 und PDF 1.7 eingebaut. Schickt ein anderer Druckweg PDF, kann das Gerät die Seite selbst um 90° drehen. Der Zusatz schickt Raster und ist davon nicht betroffen. |
| **Universaldruckeinstell. → Ziel wählen** (Poster/Dokument, GIS, CAD/Strichzeichnung, Aus) | Druckereinstellungen (S. 173) | Farbverarbeitung im Gerät. Ob sie auch für IPP-Raster gilt, steht nicht im Handbuch. Beim Farbvergleich notieren, was eingestellt ist. |

Weitere Angaben: Rollenbreite 254 bis 1118 mm, kürzeste Länge 220 mm (S. 80, 259). Unter 1,5 m Restpapier wirft das Gerät die Rolle aus (S. 62). Läuft das Rollenende in den Druck, wird der Druck verzerrt (S. 80). Passen Papiertyp am Gerät und Papier nicht zusammen, gibt es ungleichmäßige Farben und Abrieb (S. 61).

## Kalibrierung

Ab 0.2.0 kalibriert der Kern (Passermark 1.21.5): je Druckbedingung (Drucker + Material + Farbe/Graustufen), mit „Anpassung:“ im Plan-/Posterfenster und „Für dieses Material speichern“. Der Zusatz meldet seinen Druckweg mit `calibrate=True` an. Damit wendet der Kern die Feinkorrektur und die Anpassung auf jeden Streifen an, den der Zusatz rastert. Der Zusatz selbst legt keine Kurve mehr darüber, sonst würde doppelt korrigiert.

- Die Tabelle „Kalibrierung je Material“ aus 0.1 ist weg. Ihre Werte bleiben in den Einstellungen des Zusatzes stehen. Der Kern übernimmt sie einmal als Feinkorrektur der Druckbedingung.
- Das Material ist der Papiername vom Gerät, zum Beispiel „Plain Paper“, „Premium Glossy“ oder der Name eines Benutzerpapiers. Er wird absichtlich nicht übersetzt.
- Steht bei den Rollen „(IPP)“ statt „vom Gerät (Addon)“, hat der Kern selbst gelesen, weil der Zusatz das Gerät nicht erreicht hat. Das Papier heißt dann „stationery“ statt „Plain Paper“ und ist für den Kern ein anderes Material. Addons → Epson → „Protokoll“ zeigt, warum (`rolls: device not reachable` mit Adresse und Fehler).

## Bekannte Fallen

- Steht am Epson „paper setting mismatch → Auftrag halten“ an (siehe oben Typabstimmung und Fehlerhinweis) und passen Papiersorte am Gerät und Auftrag nicht zusammen, wird der Auftrag gehalten. Der Zusatz meldet das. Freigeben oder abbrechen musst du am Gerät.
- Mehrere Benutzerpapiere teilen sich den Medientyp `com.epson-usersetting`. Als Material unterscheiden sie sich nur, wenn das Gerät einen Namen meldet (`media-info`).
- Die Geräteadresse kommt aus dem Kern (Anschluss, Registry, Verwaltung). Ein WSD-Anschluss hat keine Adresse: Dann die Adresse unter „Druckweg …“ eintragen.

## Testliste am Gerät

Vorher müssen die Fehlerprotokolle an sein. Nach dem Test die Meldung wie gewohnt schicken, dann ist das Zusatz-Protokoll `addon-epson-t7700.log` dabei.

1. Zusatz installieren und Rollen neu lesen: Breite und Papier je Rolle stimmen.
2. Kleiner Plan in Graustufen auf Rolle 1: druckt, kein Halt, wirklich grau.
3. Großer Plan, der bisher quer gesetzt und abgeschnitten wurde: liegt jetzt längs, ist vollständig, die Ränder stimmen. Vorher am Gerät „Ränder oben/unten“ der Rolle notieren. Kommt die Rand-Warnung, einmal mit 15 mm und einmal mit 3/3 drucken.
4. Großer, komplexer CAD-Plan: Dauer und Ergebnis notieren.
5. Poster in Farbe: mit „Anpassung:“ Helligkeit +20 drucken, muss heller sein; danach steht die Anpassung wieder auf 0. „Ziel wählen“ am Gerät notieren.
6. Falsche Papiersorte am Gerät einstellen: Meldung statt stummem Halt.

## Tests

```
python3 addons/geraete/epson-t7700/tests/test_epson_core.py
python3 addons/geraete/epson-t7700/tests/test_epson_pwg.py
python3 addons/geraete/epson-t7700/tests/test_epson_route.py
python3 addons/geraete/epson-t7700/tests/test_epson_texts.py
```

`test_epson_core.py` lädt den Zusatz über das echte Grundgerüst (`pdfdruck/addons.py`) und druckt über den Kern. Ist der Kern älter als 1.21.5, meldet er „skipped“. Die anderen Tests laufen gegen einen API-Stub (`tests/_stub.py`). Als Drucker dient in allen ein nachgebauter Epson auf localhost (IPP über HTTP).
