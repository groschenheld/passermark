# Änderungen – Zusatz Epson SureColor T7700D

[English](CHANGELOG.md) · **Deutsch**

## 0.1.0

Erste Version, braucht Passermark 1.21.0 (Zusatz-API 1). Am Gerät noch nicht bestätigt.

- Rollen vom Gerät: Breite, Papier und Grammatur je Rolle werden per IPP gelesen (ipps, Port 631). Antwortet das Gerät nicht, liest Passermark die Rollen wie bisher.
- Pläne auf dem Epson standardmäßig mit der kurzen Kante quer zur Rolle. Der große Plan liegt damit längs; passt er so nicht, wird wie gewohnt gedreht. „Lage“ im Dialog und gespeicherte Einstellungen gehen weiter vor.
- Neuer Druckweg „Epson IPP (Zusatz)“: PWG-Raster direkt ans Gerät, ohne Treiber, mit den am Gerät erarbeiteten Einstellungen (keine media-size, Rolle in media-col und im Rasterkopf, Ränder 3 mm, Seite = Rollenbreite, mindestens 220 mm lang, 600 dpi, Qualität hoch). Treiber, IPP, LPR und 9100 bleiben unverändert wählbar.
- Rolle oder Papiersorte passt nicht: Meldung vor dem Druck statt angehaltenem Auftrag am Gerät; hält der Drucker den Auftrag trotzdem an, meldet Passermark das mit Grund.
- Graustufen auf Papier ohne reines Schwarz: Druck mit allen Tinten (process-monochrome), mit Hinweis. Graustufen werden nie zum Farbdruck.
- Drucker belegt: Der Auftrag wartet und wird alle 15 s neu gesendet, höchstens 30 Minuten lang.
- Kalibrierung je Material: Helligkeit, Kontrast und Farbtemperatur je an einer Rolle gelesenem Papier, ab Werk neutral; Papierweiß und Schwarz bleiben; bei Graustufen keine Farbtemperatur; nur auf dem Druckweg des Zusatzes.
- Jeder Schritt landet im Zusatz-Protokoll `addon-epson-t7700.log` (wenn Fehlerprotokolle an sind): Rollen, gesendete Attribute, Antworten des Druckers, Auftragszustand.
- Rand oben/unten: Meldet das Gerät für die Rolle mehr als 5 mm (Menü „Ränder oben/unten“), warnt der Zusatz vor dem Druck. Laut Epson-Handbuch bleibt dieser Streifen sonst weiß. Der Wert steht bei jeder Rolle im Protokoll.
- README: Geräteeinstellungen aus dem Epson-Handbuch (Ränder, Papiergröße Prüfen, Rollenwechsel, Fehlerhinweise, Längengenauigkeit, Autom. Drehen, Ziel wählen) und Ergänzungen der Testliste.
- Kalibrierung: Jedes an einer Rolle gelesene Papier bleibt als Zeile in den Einstellungen, auch nach einem Neustart. Vorher kannte das Fenster nur die Papiere aus der laufenden Sitzung und blieb sonst leer.
- Adresse: Antwortet das Gerät auf Port 631 nicht, versucht der Zusatz Port 443 (wie der Kern). Der Port, der geantwortet hat, kommt beim nächsten Mal zuerst. Fehlt die Adresse ganz, steht das jetzt im Protokoll.
