# Änderungen – Zusatz Epson SureColor T7700D

[English](CHANGELOG.md) · **Deutsch**

## 0.2.0

Braucht Passermark 1.21.5. Am Gerät noch nicht bestätigt.

### Kalibrierung

- Die Kalibrierung macht jetzt der Kern (Druckbedingung = Drucker + Material + Farbe/Graustufen, „Anpassung:“ im Plan-/Posterfenster). Der Druckweg „Epson IPP (Zusatz)“ ist mit `calibrate=True` angemeldet, der Kern wendet Feinkorrektur und Anpassung auf jeden Streifen an.
- Der Zusatz legt keine eigene Kurve mehr über den Raster. Das Modul `calib.py` und sein Test sind entfallen.
- Die Tabelle „Kalibrierung je Material“ ist aus den Einstellungen entfernt, dort steht nur noch die Qualität. Die alten Werte bleiben gespeichert, der Kern übernimmt sie einmal als Feinkorrektur.
- Gelesene Papiere werden nicht mehr als leere Zeilen in den Einstellungen gemerkt.
- Im Protokoll steht beim Druck `calibrated` (ob der Kern die Streifen ändert) statt der eigenen Werte.
- Neuer Test `test_core_calibrates_the_epson_strips`: Druck über den echten Kern 1.21.5 an den nachgebauten Epson. Ohne Einstellung geht der Raster unverändert hinaus, Anpassung +25 hellt auf, der alte Tabellenwert wird zur Feinkorrektur.

## 0.1.1

Braucht weiter Passermark 1.21.0. Am Gerät noch nicht bestätigt.

### Pläne

- Keine eigene Vorgabe für die Lage mehr (vorher „kurze Kante quer“). Es dreht der Kern automatisch: wenigstes Papier, bis zu 3 mm Rand dürfen wegfallen, der 5-mm-Rand der Pläne bleibt weiß. Ein A2 liegt so quer auf der 594er-Rolle, ein A1 quer auf der 841er, ein A0 längs auf der 841er. „Lage“ im Dialog und gespeicherte Einstellungen gehen weiter vor.

## 0.1.0

Erste Version, braucht Passermark 1.21.0 (Zusatz-API 1). Am Gerät noch nicht bestätigt.

### Rollen und Papier

- Breite, Papier und Grammatur je Rolle werden per IPP am Gerät gelesen. Die Reihenfolge der Adressen: ein IPP-Port aus der Adresse selbst, ipps auf 631 und 443 (wie beim Kern), zuletzt unverschlüsseltes ipp auf 631. So geht es auch mit der Maschinen-Flotte, die nur ipp spricht, auch wenn die Warteschlange per Socket oder LPD eingerichtet ist. Socket- und LPD-Ports werden nie gefragt. Der Port, der geantwortet hat, wird beim nächsten Mal zuerst versucht. Antwortet das Gerät gar nicht, liest Passermark die Rollen wie bisher.
- Jedes gelesene Papier bleibt als Zeile der Kalibrierung in den Einstellungen, auch nach einem Neustart. Gemerkt wird es beim Lesen der Rollen und vor jedem Druck über den Zusatz.

### Pläne

- Pläne liegen auf dem Epson standardmäßig mit der kurzen Kante quer zur Rolle. Große Pläne laufen damit längs. Passt ein Plan so nicht, wird wie gewohnt gedreht. „Lage“ im Dialog und gespeicherte Einstellungen gehen weiter vor.

### Druckweg „Epson IPP (Zusatz)“

- PWG-Raster geht direkt ans Gerät, ohne Treiber, mit den am Gerät erarbeiteten Einstellungen:
  - keine media-size;
  - Rolle in media-col und im Rasterkopf;
  - Ränder 3 mm, Seite = Rollenbreite, mindestens 220 mm lang;
  - 600 dpi, Qualität hoch.
- Treiber, IPP, LPR und 9100 bleiben unverändert wählbar.
- Passen Rolle oder Papiersorte nicht, kommt die Meldung vor dem Druck statt eines angehaltenen Auftrags am Gerät. Hält der Drucker den Auftrag trotzdem an, meldet Passermark das mit Grund.
- Meldet das Gerät für die Rolle mehr als 5 mm Rand oben/unten (Menü „Ränder oben/unten“), warnt der Zusatz vor dem Druck. Laut Epson-Handbuch bleibt dieser Streifen sonst weiß.
- Graustufen auf Papier ohne reines Schwarz werden mit allen Tinten gedruckt (process-monochrome), mit Hinweis. Graustufen werden nie zum Farbdruck.
- Ist der Drucker belegt, wartet der Auftrag und wird alle 15 s neu gesendet, höchstens 30 Minuten lang.

### Kalibrierung je Material

- Helligkeit, Kontrast und Farbtemperatur je an einer Rolle gelesenem Papier, ab Werk neutral.
- Welche Zeile gilt, bestimmt der Papiername, den der Zusatz beim Druck vom Gerät liest. Das gilt auch, wenn der Kern die Rollen selbst gelesen hat (dort zum Beispiel „stationery“ statt „Plain Paper“).
- Papierweiß und Schwarz bleiben. Bei Graustufen gibt es keine Farbtemperatur.
- Wirkt nur auf dem Druckweg des Zusatzes.

### Protokoll und Doku

- Jeder Schritt landet im Zusatz-Protokoll `addon-epson-t7700.log`, wenn Fehlerprotokolle an sind: Rollen mit Rändern, gesendete Attribute, Antworten des Druckers, Auftragszustand, fehlende Adresse.
- README mit den Geräteeinstellungen aus dem Epson-Handbuch:
  - Ränder, Papiergröße Prüfen, Rollenwechsel;
  - Fehlerhinweise, Längengenauigkeit;
  - Autom. Drehen, Ziel wählen.
- Dazu eine Testliste für die Prüfung vor Ort.
