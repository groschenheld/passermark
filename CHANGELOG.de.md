# Changelog – Passermark

**English:** [CHANGELOG.md](CHANGELOG.md) · **Deutsch** · [Magyar](CHANGELOG.hu.md) · [Français](CHANGELOG.fr.md) · [Español](CHANGELOG.es.md)

## 1.21.7

- Zurücksetzen im Druckdialog: Ein gelbes Feld mit Rücksetz-Symbol steht direkt unter dem Step-&-Repeat-Reiter. Es setzt alles zurück, auch Step & Repeat mit Schritt 2; nur der Drucker bleibt. Die Windows-Druckmethode bleibt ebenfalls stehen - sie ist pro Drucker gespeichert und gehört nicht zum einzelnen Auftrag.
- Plan- und Posterfenster: Der bisherige Knopf „Standard" ist jetzt gelb und heißt „Auf Standard zurücksetzen"; er verwirft auch die Abweichungen einzelner Pläne; Drucker, Dateien und Mengen bleiben.
- PostScript-Hinweis unter Windows: Ist „PostScript" gewählt, fragt der Druckdialog den Treiber einmal im Hintergrund ab. Kann der Treiber kein PostScript, steht unter „Druckmethode" ein Hinweis, dass als Raster gesendet wird; die Warnung vor großen Aufträgen bietet bei so einem Drucker „Mit PostScript senden" nicht mehr an.
- Mehr Messpunkte in druck-vorschau.log: Das Senden wird in Teilen festgehalten - vorbereiten, setzen, speichern, Farbe, Treiber; die Bogenübersicht misst die Gesamtzeit vom Klick bis zum Fenster und wie lange das Fenster mit den Vorschaubildern zum Aufbauen braucht; außerdem gemessen: Seitenformate, Step & Repeat und der Druckerwechsel.
- Behoben: „Kalibrieren …" im Plan- und Posterfenster war immer ausgegraut - der Knopf suchte ein Dokumentfenster als Elternfenster, das das Planfenster nicht hat. Er nimmt jetzt ein offenes Dokumentfenster; ist kein Material bekannt, öffnet er das Kalibrierfenster nur mit dem Drucker.
- Der Druckdialog zeigt bei jedem Druck, ob die Kalibrierung der Druckbedingung angewendet wird - „Wird bei diesem Druck angewendet …" bzw. „Wird NICHT angewendet" mit dem Grund. Das Addon-Protokoll notiert nach dem Druck core-calibration mit Bedingung und ob sie wirkte.
- Bei der Rollenwahl „Automatisch" zeigt die Kalibrierungsbox jetzt etwas: Haben alle Rollen dasselbe Material, steht dessen Kalibrierung; sonst ein Hinweis. Eine Rolle ohne Material erhält keine Kalibrierung, und die Box sagt das.
- Abbrechen beim Senden unter Windows: Während Passermark über den Windows-Treiber sendet, steht ein Fortschrittsfenster mit Abbrechen offen, auch im Plan- und Posterdruck. Beim Abbrechen landet nichts mehr in der Windows-Warteschlange, und im Protokoll steht cancelled mit true.

## 1.21.6

- Testsätze: ArgyllCMS erzeugt jetzt die Teststreifen, passend zum gewählten Messgerät, z. B. i1Pro, i1Pro3+ oder ColorMunki. Schnell rund 250 Felder, voll rund 950, Graustufen 50 oder 100. Papier A4, A3, Letter oder eine eigene Rollengröße Breite mal Länge; Inhalt Graukeil, die Verläufe der drei Kanäle und Rot, Grün und Blau, dazu gleichmäßig verteilte Mischfarben, die ArgyllCMS ergänzt. Das Fenster zeigt, wie viele Streifen je Seite herauskommen.
- Messen: „Streifen messen …" öffnet ein Terminalfenster; ArgyllCMS führt Streifen für Streifen durch und meldet eine falsch gemessene Zeile; danach kommt das Ergebnis von selbst ins Fenster. Für Geräte ohne Streifenmodus gibt es „Feld für Feld". Eine abgebrochene Messung lässt sich fortsetzen.
- Der Testsatz gehört zur Druckbedingung: Er wird mit ihr gespeichert, also misst jeder denselben Satz; „Neu anlegen" fragt zurück und löscht dann Referenz und Korrektur.
- Drucken: Der Druckdialog steht beim Testsatz fest auf Originalgröße; über den Plandruck gibt es einen eigenen Eintrag. Behoben: Über den Plandruck hätte der Testsatz die Korrektur abbekommen; das ist jetzt unterbunden.
- Behoben: Die Duplex-Vorschau im Druckdialog hat die Rückseite immer im Format der Vorderseite gezeichnet; gemischte Formate standen gequetscht. Die Rückseite hat jetzt ihr eigenes Format, Vorder- und Rückseite liegen im selben Maßstab neben- bzw. untereinander, und der bedruckbare Bereich wird je Seite eigens gezeichnet.
- Druckmethode je Drucker unter Windows: Im Druckdialog steht unter dem Drucker die neue Zeile „Druckmethode:"; zur Wahl stehen Vorgabe aus den Einstellungen, Automatisch Raster, Raster mit JPEG, PostScript und Vektor. Jeder Drucker merkt sich seine Methode; für alle anderen gilt weiter die Vorgabe aus Datei → Einstellungen. Hat ein Drucker Direktdruck, ist die Zeile ausgegraut, weil das PDF dann ohne Treiber ans Gerät geht. Die Wahl gilt überall, wo Passermark über den Windows-Treiber druckt, auch im Plan- und Posterdruck.
- Warnung bei großen Aufträgen: Würden mehr als rund 1,5 GB Rasterdaten an den Treiber gehen, fragt Passermark vor dem Senden nach; dann kannst du mit PostScript senden (für diesen Drucker gemerkt), trotzdem rastern oder abbrechen.
- Behoben: Die Zeile „Anpassung" hat den Druckdialog ins Flackern gebracht: Bei schmalem Fenster stellten sich ihre Felder neben- und untereinander um, woraufhin der Dialog das Layout im Kreislauf neu aufbaute - bei jedem Wechsel wurde das Fenster neu gezeichnet und die Vorschau neu gerechnet, bei großen Dateien bis zum „Keine Rückmeldung". Die Zeile behält jetzt eine feste Mindestbreite, der Hinweistext bricht einfach um, der Speicherpfad steht als Quickinfo; das gilt auch für den Plan- und Posterdruck. Die Vorschau rechnet außerdem nur noch neu, wenn sich wirklich etwas ändert.
- Behoben: Das Kalibrierfenster aus dem Druckdialog hat sich als modaler Dialog am Hauptfenster festgehakt; unter GNOME-artigen Fenstermanagern landete es deshalb im Eck des Bildschirms des Hauptfensters und zog beim Verschieben das Hauptfenster mit. Es gehört jetzt zu dem Fenster, aus dem du es öffnest, kommt mittig darüber auf denselben Bildschirm, lässt sich allein verschieben und schließt mit diesem Fenster. Es wird nie größer als der Bildschirm; reicht der Platz nicht, scrollt der Inhalt. Die Zeile „Kalibriert am …" im Druckdialog aktualisiert sich, sobald du im Kalibrierfenster speicherst oder es schließt.
- Material vom Gerät im Kalibrierfenster: Sobald ein Drucker gewählt ist, fragt das Fenster im Hintergrund ab, was eingelegt ist; der Knopf „Vom Gerät lesen" fragt erneut. Rollen von Plottern stehen mit ihrem Medium in der Material-Liste, über das Add-on, sonst über IPP oder SNMP; bei Plottern ist die erste Rolle vorgewählt. Geräte mit RIP wie Fiery oder PRISMAsync melden über IPP, was in den Fächern liegt - es steht unter der Liste, mit dem Grund, wenn das Gerät nichts meldet. Papiersorten des Treibers stehen als „Treiber - …" ebenfalls in der Liste. Die Zuordnung bleibt deine Wahl: Der Plandruck ordnet die Kalibrierung dem Material der Rolle zu, der normale Druckdialog der Papiersorte des Treibers, und die Bezeichnung des Fachs passt nicht immer zum Namen im Treiber.
- ArgyllCMS-Ordner: Unter „3 · Messen" steht, woher ArgyllCMS kommt, daneben der Knopf „ArgyllCMS-Ordner …". Findet Passermark es beim Anlegen oder Messen nicht, bietet die Meldung gleich „Ordner wählen …" an; du kannst den Ordner selbst oder den bin-Ordner darin wählen, und Passermark merkt sich die Wahl. Dasselbe gilt für die Papiermessung.

## 1.21.5

- Druckbedingungen: Drucker + Material + Farbe oder Graustufen. Je Bedingung legt Passermark eine Datei an, ohne Admin-Rechte. Gesucht wird in dieser Reihenfolge: im Ordner aus der Verwaltung, neues Feld „Kalibrierungen:", z. B. eine Netzfreigabe; im gemeinsamen Druckordner unter kalibrierung; sonst beim Benutzer, mit dem Hinweis „nur für dich gespeichert".
- „Anpassung" im Druckdialog und im Plan-/Posterfenster: Helligkeit, Kontrast, Temperatur für diesen einen Druck; danach steht alles wieder auf 0.
- „Für dieses Material speichern" macht daraus die Feinkorrektur der Druckbedingung; sie gilt dann bei jedem Druck auf diesem Material, für alle.
- Wirkt nur, wo Passermark selbst rastert: Addon-Druckwege und Windows im Rastermodus. Auf den anderen Wegen ist das Feld ausgegraut, und darunter steht der Grund.
- Addons können ihre Kalibrierung abgeben: mit calibrate bei api.add_route anmelden und in addon.json die Version 1.21.5 verlangen; der Kern übernimmt die gespeicherten Werte beim ersten Druck je Material; eigene Kurve und Einstellungstabelle im Addon entfallen.
- Bestehende gemeinsame Druckordner laufen weiter; einmal die Einrichtung des gemeinsamen Ordners ausführen, damit der Ordner kalibrierung angelegt wird.

## 1.21.4

- Änderungsprotokoll im Ergebnis-PDF: Jede Bearbeitung durch Passermark wird im PDF vermerkt - Farbregeln, Anschnitt, CMYK, Reparaturen, RGB pflegen, Rastern, CutContour, Ausschießen und alle anderen Werkzeuge, im Programm, auf der Kommandozeile und in Abläufen. Ein Eintrag enthält, was gemacht wurde, wann und mit welcher Version; von den Einstellungen stehen nur die drin, die vom Standard abweichen.
- Gespeichert im Standard-XMP-Verlauf: Acrobat und andere Programme zeigen ihn auch an, Einträge aus InDesign und anderen Programmen bleiben erhalten. Anzeige unter Eigenschaften im neuen Reiter „Änderungen" und bei inspect.
- Kein Eintrag, wenn die Datei unverändert bleibt. Verschlüsselte PDFs und PDFs mit kaputtem XMP lässt es in Ruhe; ein Auftrag scheitert nie am Protokoll. Noch nicht drin sind Bearbeitungen direkt im Fenster - Text und Objekte, Seiten drehen oder löschen; sie laufen nicht über Aufträge.
- Die Seitenleiste lässt sich als eigenes Fenster auslagern: Sie merkt sich ihren Platz über den Neustart; ist der Monitor abgesteckt, kommt sie wieder neben das Hauptfenster. Eigene Symbole fürs Auslagern und Andocken, im Stil der vorhandenen gebaut.

## 1.21.3

- Sätze für Addon-Druckwege: Ein Druckweg kann sich mit api.add_route für Sätze anmelden; Passermark ruft ihn dann je Satz einmal auf, und in job.parts liegt je Plan das PDF mit Rolle, Lage, Menge und Titel. job.copies nennt die Zahl der Sätze, job.collate, ob satzweise sortiert wird; die Kopien macht das Gerät, wie beim Druckertreiber. Kommt ein Plan in einem Satz doppelt vor, steht die Seite auch doppelt in dessen PDF. Druckwege ohne diese Anmeldung laufen weiterhin je Druckbogen, für sie ändert sich nichts.
- Graustufen für Addon-Druckwege: Mit der Grau-Option wandelt Passermark bei Graustufen jedes PDF vorher in Grau um, so wie seit 1.21.2 bei LPR, und markiert den Auftrag entsprechend; schlägt die Umwandlung fehl, geht nichts raus. Ohne die Option bleibt alles wie vorher - Druckwege, die ihr Grau selbst rendern, brauchen dafür kein Ghostscript.
- Verträglichkeit: api.add_route ignoriert von jetzt an unbekannte Optionen; spätere Erweiterungen brechen dadurch keine Addons mehr. Wer die neuen Optionen nutzt, sollte in addon.json die Version 1.21.3 verlangen.

## 1.21.2

- Behoben: Graustufen-Druck über die Direktdruckwege LPR und Port 9100 wirkte seit 1.20.3 nicht - der Auftrag ging in Farbe raus. Diese Wege können am Gerät keine Graustufen anfordern, das kann nur IPP; bis 1.20.2 hat Passermark deshalb vorher in Grau gerastert, und dieser Schritt war mit dem Rückbau von Plan & Poster verloren gegangen. Jetzt wird das PDF vor dem Senden in reines Grau umgewandelt; Linien und Text bleiben Vektoren, Pläne bleiben scharf.
- Ist die Umwandlung nicht verfügbar, z. B. ohne Ghostscript, bricht der Auftrag mit einer Meldung ab; er geht nie in Farbe raus.
- Farbdrucke über diese Wege laufen unverändert; über den Windows-Treiber, über IPP und über den Druckweg eines Addons funktionierte Grau schon.
- Im Protokoll druck-direkt.log steht bei Grau gray_pdf: true, und die Bytezahl weicht vom Farbdruck ab - so siehst du am Gerät sofort, ob es gegriffen hat.
- Formen „Auf das Endformat": Der Überfüller reicht jetzt auch dort über die Schnittlinie hinaus - als Vektor, gespiegelt oder gestreckt über das Endformat fortgesetzt, so wie beim erzeugten Anschnitt; die neue Einstellung „Überfüller-Art" wählt. Gespiegelt holt den Inhalt am Rand verkehrt herum in den Überfüller, gestreckt zieht ihn auseinander - bei Text am Rand ist gestreckt die richtige Wahl.
- Der Überfüller reicht immer mindestens den eingestellten Wert über die Schnittlinie und wächst mit, wenn die Form über das Endformat hinausragt; echter Anschnitt in der Datei geht vor; mit fester Überfüller-Farbe gibt es einen gleichmäßigen Rand in dieser Farbe; die Vorschau zeigt den Überfüller.
- Behoben: Bei Formen „Auf das Endformat" fehlte der Überfüller, vorhandener Anschnitt wurde sogar weggeschnitten. Um das Motiv und um die Kontur entsteht der Überfüller weiterhin aus den Nachbarpixeln - dort liegt das Motiv meist auf weißem Grund, und Spiegeln würde nur Weiß nach außen ziehen; die neue Einstellung gibt es deshalb nur bei „Auf das Endformat".

## 1.21.1

- Ein Weg für Rollen: „Rollen neu lesen" im Plan-&-Poster-Fenster, „Rollen … → Abfragen" und der Druck laufen jetzt alle über dieselbe Funktion, die zuerst das Addon fragt und dann wie bisher das Gerät. Plandialog und Druck zeigen dieselben Rollen, mit allen Angaben, die das Addon liefert, etwa die Grammatur; nach „Rollen neu lesen" steht bei der Rolle „vom Gerät (Addon)", und die Papiere sind gleich in der Kalibrierung.
- Behoben: In 1.21.0 gingen die Knöpfe „Rollen neu lesen" und „Rollen … → Abfragen" am Addon vorbei und lasen die Rollen ohne es; der Druckweg fragte das Addon schon.
- Behoben: Das Einstellungsfenster der Addons war zu schmal, der Inhalt ist jetzt vollständig sichtbar.
- Neuer Test, der den Weg über die Knöpfe prüft.

## 1.21.0

- Addons: Lösungen für einzelne Geräte, z. B. ein eigener Druckweg, Rollen direkt vom Gerät oder eine Kalibrierung je Papier; sie sind nicht Teil der Installation und werden nur dort installiert, wo man sie braucht. Neuer Reiter "Addons" am rechten Rand nach "Poster", auch über das Menü Plan & Poster und im Werkzeuge-Panel erreichbar.
- Installation mit einem Klick: verfügbare Addons kommen aus dem Passermark-Repository auf GitHub, jede Datei wird gegen ihre Prüfsumme geprüft, ein Token oder Konto braucht es nicht. Updates prüft Passermark zusammen mit der Programm-Update-Prüfung, fragt einmal je neuer Version nach und aktualisiert auf Wunsch pro Addon automatisch; die Einstellungen bleiben dabei erhalten.
- Weitere Quellen unter Addons -> "Quellen ...": GitHub-Repositories anderer Anbieter, mit einer Warnung, dass Addons Programmcode enthalten; jedes Addon wird nur aus der Quelle aktualisiert, aus der es kommt. Aus Datei installieren: jedes ZIP mit einem Addon-Ordner samt addon.json, auch mehrere Addons in einem ZIP; liegt keine Prüfsummen-Datei daneben, kommt zuerst ein Hinweis.
- Entfernen ist restlos: Dateien, Einstellungen, Druckweg-Wahl und Protokoll; die Einstellungen lassen sich auf Wunsch behalten. Pro Addon gibt es Ein/Aus, Einstellungen und ein eigenes Protokoll (addon-<id>.log); ein fehlerhaftes Addon wird für die Sitzung abgeschaltet, Passermark läuft weiter.
- Plan & Poster: ist für den gewählten Drucker ein Addon installiert, zeigt das Fenster eine Plakette neben dem Drucker; darüber wählst du den Druckweg (der des Addons oder "Wie eingestellt") und öffnest die Addon-Einstellungen. Ein Addon kann Rollen vom Gerät liefern und Vorgaben setzen, etwa die Lage; was du als eigenen Standard gespeichert hast, geht vor. Ohne Addon verhält sich alles wie in 1.20.3.
- Direktdruck: Lehnt das Gerät die Rolle, die Papiersorte oder den Graustufen-Modus ab, bricht Passermark mit Meldung ab; vorher wurde der Auftrag trotzdem gesendet und blieb am Gerät hängen oder kam in Farbe.
- Werkzeuge: neue Gruppe "Plan und Poster" mit "Rollen der Drucker" und "Addons".
- Verwaltung: neuer Konfigurationsschlüssel addons; enabled schaltet Addons ganz ab, online nur die Abfrage bei GitHub, user_sources legt fest, ob Benutzer eigene Quellen eintragen dürfen, sources gibt Quellen für alle Benutzer vor; Addons für alle Benutzer gehören in den Verwaltungsordner unter addons/.
- Kleineres: das RGB-Werkzeug heißt im Englischen überall einheitlich "Tidy up RGB".
- Für Entwickler: docs/addons.md (Aufbau, addon.json, Schnittstelle API 1), docs/addon.schema.json (JSON-Schema für Editoren), tools/build_addon.py (packt ein Addon als ZIP mit .sha256) und tools/run_tests.sh (läuft auch über die Tests der Addons); Setup.exe und AppImage enthalten jetzt die Standardmodule, die Addons nutzen dürfen.
## 1.20.3

- Fehler melden: über das Käfer-Symbol neben "Hilfe" erreichbar; anonym (Protokolle bereinigt, Vorschau editierbar) an issue.passwright.eu oder über das vorausgefüllte GitHub-Formular; in der Verwaltung abschaltbar.
- RGB für RIPs: neue Prüfpunkte für RGB ohne Profil, Grau oder Schwarz als RGB und auffällige Profile; "RGB pflegen" gibt es in "Alles reparieren" und jetzt auch als Werkzeug, das ein neues Dokument erzeugt.
- Werkzeug "Rastern ...": 150, 300 oder 600 dpi, nur Graustufen und harte Kanten wählbar; erzeugt ein neues Dokument, das du vor dem Drucken ansehen kannst, auch über die Kommandozeile.
- Druckweg direkt ans Gerät (IPP, LPR oder Port 9100) nur noch als Sonderfall hinter dem Knopf "Druckweg ...".
- Prüfung bei CAD-Plänen schneller: die Ebenenprüfung liest nur noch die nötigen Befehle.
- Behoben unter Windows: das Speichern in der installierten Verwaltung bricht nicht mehr ab, und der Schalter "Fehlerprotokolle aus" gilt jetzt auch für druck-windows.log.
- Plan & Poster: unverändert wie in 1.20.2.
## 1.20.2

- Prüfprofile: Die Prüfung läuft nach einem Profil. Es legt pro Prüfpunkt fest, ob er als Fehler, Warnung, Hinweis oder gar nicht gemeldet wird, samt Grenzwerten (Auflösung, Mindestschrift, Linienstärke, Anschnitt, Farbauftrag, PDF/X-Version ...). Eingebaut: Standard, Offset (angelehnt an PDF/X-4), GWG Bogenoffset (GWG2015), Digitaldruck, Plan- und Großformat, Bildschirm; eigene Profile im Profileditor mit Import und Export als JSON, gewählt im Prüf-Panel oder unter Dokument -> Prüfprofil. Kommandozeile und Abläufe prüfen ohne Angabe immer mit "standard", das Ergebnis bleibt so reproduzierbar.
- Neue Prüfpunkte: Farbauftrag über der Grenze (die Flächen werden mit Ghostscript gefunden), PDF/X-Version zu alt, Courier als mögliche Ersatzschrift, eigene Auflösungsgrenzen für Strichbilder.
- Prüf-Panel, neu für die schmale Seitenleiste: Befunde nach Art gruppiert und so als Übersicht nutzbar, nur Gruppen mit Fehlern sind aufgeklappt; jeder Befund zeigt Seiten, Meldung und einen Reparatur-Link; die Ansicht wird über eine Klappliste gewählt; ein erneuter Klick auf einen Befund springt zur nächsten Stelle.
- Prüfbericht als PDF: vorne die Zusammenfassung, danach die betroffenen Originalseiten mit umrahmten, nummerierten Stellen; auch per Kommandozeile mit inspect --report.
- Alles reparieren: repariert in einem Durchgang Ebenen, HDR-Seiten, Schriften, Verläufe, Sonderfarben -> CMYK, RGB -> CMYK, Überdrucken und Anschnitt und weist die Datei zuletzt als PDF/X-4 aus; jeder Schritt ist vorher abwählbar, danach siehst du, was noch von Hand bleibt; auch als Auftrag autofix für Abläufe und Kommandozeile.
- Plan & Poster: das offene Dokument lässt sich direkt übergeben, auch bearbeitet, über den Knopf "Plan & Poster" oder das Menü; jede Datei in der Liste wird geprüft, eine Spalte "Prüfung" zeigt das Ergebnis je Plan, und bei Fehlern fragt Passermark vor dem Drucken nach; Farbprofil, Intent und Treiber-Farbanpassung sind für einen einzelnen Druck wählbar, zum Testen, und werden nie gespeichert.
- Drucken: neuer Schalter "Farbanpassung des Treibers aus (nur dieser Druck)", unter Windows über ICM, unter Linux über die passende Treiberoption; ein Plandruck verändert das Farbprofil für spätere normale Drucke nicht mehr.
- Behoben: bei "Text kleiner als ..." steht jetzt die Seite des kleinsten Texts; wurde auf einer Seite schon ein zu grobes Bild gemeldet, werden nun auch weitere, nur etwas zu grobe Bilder dort gemeldet.
## 1.20.1

- Seitenleiste auslagern: der Knopf links neben der Seite holt Seiten, Prüfung, Farbe, Ausgabenvorschau und Bearbeiten in ein eigenes Fenster; die Seite selbst wird dadurch breiter. Ein zweiter Klick oder das Schließen des Fensters dockt die Leiste wieder an, mit demselben Reiter vorne.
- Das Fenster zeigt immer das vordere Dokument und wechselt mit den Reitern mit; Prüfergebnisse, Farbeinstellungen und Miniaturen bleiben erhalten. Größe und Lage merkt es sich bis zum Programmende, und Tastenkürzel gelten auch, wenn das Fenster der Seitenleiste den Fokus hat.
## 1.20.0

- Überdrucken prüfen und korrigieren: Die Prüfung meldet weiß überdruckende Objekte als Fehler (sie verschwinden im Druck) und kleinen aussparenden Schwarntext bis 12 pt als Warnung (Blitzgefahr), beides mit Fundstelle; „Überdrucken korrigieren" (Prüfung -> Transparenz) ändert genau diese Stellen und braucht kein Ghostscript; Softproof und Pipette simulieren Überdrucken (standardmäßig an).
- Ausgabevorschau (Farbe -> Ausgabenvorschau, Strg+Alt+Y): Auszüge blenden jede Druckfarbe samt Sonderfarben ein und aus; Farbauftrag mit Grenzwert - Stellen darüber sind rot umrandet, dazu Höchstwert und Anteil der Seite darüber; unter der Maus stehen die Werte je Farbe und die Summe.
- Farbregeln (Farbe -> Farbregeln): kleiner Text und dünne Linien in RGB-, Grau- oder 4c-Schwarz werden 100 % K; Sonderfarben lassen sich umbenennen, zusammenführen („HKS 43 K" / „HKS43K") oder in CMYK umwandeln; Schneidkonturen werden unter einem Namen vereinheitlicht (Vorgabe CutContour), wahlweise auf Überdrucken.
- Anschnitt erzeugen (Seiten -> Anschnitt erzeugen): die Ränder werden gespiegelt oder gestreckt (Vorgabe 3 mm), alles bleibt Vektor; TrimBox und BleedBox sind danach richtig gesetzt, vorhandener Anschnitt bleibt echt, ergänzt wird nur, was fehlt.
- Sicherheitsabstand in der Prüfung: Text und Logos näher als 3 mm am Schnitt sind eine Warnung mit Fundstellen; der Hinweis „zu wenig Beschnitt" verweist jetzt auf „Anschnitt erzeugen".
- Anschnitt im Druckdialog: bei vorhandenem Anschnitt zeigt ein Hinweis Seiten und Maß, „Vorhandenen Anschnitt verwenden" ist vorausgewählt; fehlender Anschnitt wird nur mit „Fehlenden Anschnitt beim Druck ergänzen" erzeugt (standardmäßig aus, Spiegeln oder Strecken); Schnittmarken sitzen immer am Endformat.
- CLI: neue Aufträge Farbregeln und Anschnitt erzeugen, Überdrucken als preflight_fix sowie die Druck-Einstellungen doc_bleed, bleed_fill und bleed_mode.
- Behoben: gequetschte Fenster sind so hoch, wie ihr Inhalt braucht; kein Absturz beim Drucken mehr („_FitHeight"); Formular-Beschriftungen verschwinden nicht mehr in schmalen Fenstern; Anschnitt 0 mm verhält sich mit und ohne Schnittmarken gleich; Softproof und CMYK-Vorschau laufen auch mit Pillow 10.2 (Ubuntu 24.04); Strg+Alt+Y holt die Ausgabevorschau nach vorne; zwei Aktionen heißen intern nicht mehr gleich.
## 1.19.9

- Seitenrahmen setzen (Seiten-Menü): Anzeigebereich, Anschnitt, Endformat und Objektrahmen als Abstand vom Blattrand in mm, für alle, die aktuelle oder die gewählten Seiten; „Anschnitt = Endformat + 3 mm“ mit einem Klick.
- Text suchen und ersetzen (Strg+H): ersetzt in der Originalschrift, mit Hinweis, wenn der eingebetteten Teilschrift Zeichen fehlen.
- Vorher/Nachher vergleichen: die gespeicherte Datei neben dem jetzigen Stand, Änderungen rot markiert, mit Prozentangabe.
- CMYK-Bilder mit eingebettetem Profil öffnen als PDF mit diesem Profil als Output Intent.
- Schmale Fenster: Seitenleisten und Fenster mit Einstellungen rechts (Druckdialog, Variable Daten, Objekte trennen, CutContour …) werden schmal, statt abzuschneiden, Beschriftungen rücken über die Felder, Texte brechen um, Knöpfe ordnen sich in gleichen Spalten; die Werkzeuge-Leiste wird schmal bis auf die Symbole.
- Behoben: Messen mit Strg rastet wieder an Bild- und Vektorkanten ein, das Fadenkreuz erscheint auf der Seite unter der Maus; Softproof geht ohne vorherige Änderung im Dialog (vor allem Windows); kein Absturz mehr beim Schließen, während Farbprüfung oder Reparatur laufen; als zuletzt verwendeter Ordner zählt nur das Öffnen einer anderen Datei.
## 1.19.8

- Datei → Als Bild exportieren (Strg+Alt+E): Seiten als PNG, JPG oder TIFF, je Seite eine Datei oder ein mehrseitiges TIFF; RGB, Graustufen oder CMYK mit Druckprofil, PNG mit durchsichtigem Hintergrund. Auch auf der Kommandozeile (passermark-cli export) und als Workflow-Schritt.
- SVG öffnet als Vektor-PDF über rsvg-convert (jetzt im AppImage mitgeliefert); die Statusleiste sagt, womit es geöffnet wurde, und ein Hinweis erscheint, wenn Teile gerastert wurden.
- Farbe: Vorhandenes CMYK wird mit dem Profil gelesen, für das die Datei separiert ist (Output Intent), statt mit dem Ghostscript-Standard SWOP; die Farbvorschau zeigt Vorher und Nachher mit demselben Profil und sagt, welcher Fall vorliegt; unter Datei → Eigenschaften stehen Ausgabeprofil, Farbräume und eingebettete Profile.
- Datei-Dialoge starten im zuletzt verwendeten Ordner (auch nach Neustart), die Seitenanordnung bleibt über einen Neustart erhalten, und die Statuszeile zeigt die laufende Version („Aktuell: v1.19.8").
## 1.19.7

- Passermark kann sich selbst aktualisieren: Ein Tag v… startet die Builds für Linux und Windows jetzt automatisch, und beide hängen ihre Dateien samt Prüfsumme ans Release. Ein Tag mit Zusatz wie v1.19.8-test1 wird automatisch Vorab-Release.
- Der Releasetext kommt aus dem passenden Abschnitt ## 1.19.x der Changelogs (Englisch und Deutsch); genau diesen Text zeigt der Updatedialog. Den Abschnitt also vor dem Tag schreiben.
- Kann sich eine Installation nicht selbst aktualisieren, sagt der Dialog jetzt warum: Die Dateien am Release bauen noch, oder Passermark läuft aus einem Quellordner.

## 1.19.6

- Passermark lässt sich jetzt mit einer Tabelle übersetzen, ganz ohne Code. Unter Datei → Einstellungen → Sprache schreibt „Übersetzungsvorlage exportieren …" die Tabelle mit allen Texten (CSV oder JSON); ist eine Sprache gewählt, steht ihre bisherige Übersetzung schon drin. „Übersetzung einspielen …" prüft die Datei und installiert sie für den Benutzer; kaputte Platzhalter wie {0} werden mit den betroffenen Texten abgelehnt.
- Eingespielte Übersetzungen werden als JSON gespeichert und führen nie Code aus.
- Neue CLI-Befehle: passermark-cli lang list, export, import, check, install, remove.

## 1.19.5

- Die Ansicht kehrt nach dem Umordnen der Seiten und auch nach dem Wechsel zwischen einer und mehreren Seiten auf dieselbe Seite und Stelle zurück.
- Die Bildlaufleiste der Dokumentübersicht zeigt das Scroll-Symbol, ebenso die Leisten in den Seitenleisten (Werkzeuge, Prüfung …).
- Werkzeugleiste rechts: Beim Schmalerziehen bricht der Text erst in zwei Zeilen um, erst dann verschwinden die Überschriften; das „?" zeigt im Tooltip Titel und Erklärung.
- Prüfung, Bearbeiten und Farbe: Knopftexte brechen um statt abgeschnitten zu werden; Reiter laufen über mehrere Zeilen, statt hinter Pfeilen zu verschwinden; Listen und Tabellen brechen ihren Text um. Die Zahlen in den Reitern, z. B. „Text (12)", ändern sich weiter mit.
## 1.19.4

- Passermark bringt jetzt eigene Schriften mit: Inter für die Oberfläche und JetBrains Mono für Maße und Formate. Das Aussehen hängt nicht mehr von den auf dem Rechner installierten Schriften ab.
## 1.19.3

### Neues Gesicht des Hauptfensters
- Neues Aussehen mit wählbarer eigener Titelleiste: Die Reiter sitzen im Rand oben rechts, die Werkzeugbox unten links im Seitenbereich, mit einem Pfeil einklappbar, ihr Zustand über den Neustart gemerkt. Die Gruppen der Werkzeugleiste erklären sich mit Tooltips; Klicks in den leeren Rand gehen an das Fenster dahinter. Mit dem Systemrahmen bleibt alles wie bisher.
- Aktualisierungsprüfung im Hilfe-Menü („Nach Aktualisierungen suchen …“): Das Symbol dreht sich während der Suche und zeigt bei einer neuen Version das rote Rufzeichen. Testversionen erscheinen nur mit der Verwaltungs-Einstellung. Neues Programmsymbol.
## 1.18.19 – 1.18.37

### Neue Ansichten: Doppelseite und Raster
- Doppelseite wie ein offenes Buch (Seite 1 allein rechts, danach 2|3, 4|5 …) und Raster mit 2, 3 oder 4 Spalten für den Überblick.
- Gewählt über den neuen Knopf neben dem Zoom und über Ansicht → Seitenanordnung; Kürzel Strg+4 Einzelseite, Strg+5 fortlaufend, Strg+6 Doppelseite, Strg+7 Raster. Strg+4 wählt die Einzelseite jetzt an, statt sie ein- und auszuschalten.
- „An Breite/Seite anpassen" passt sich der Anordnung an; ein fester Zoom bleibt beim Blättern und Umschalten erhalten.
- Die Einzelseiten-Ansicht hat jetzt eine Scrollleiste für das ganze Dokument; Ziehen blättert durch die Seiten.

### Korrekturen
- Absturz beim Herunterladen einer freien Schrift.
- Dokumentprüfung: Schriften und Transparenzen in eingebetteten Objekten fehlten manchmal, mit unterschiedlichen Ergebnissen von Lauf zu Lauf; solche Befunde können jetzt erscheinen, wo sie vorher fehlten.
- Sprung auf eine andere Seite beim Bearbeiten, wenn das Seitenzahl-Feld unbemerkt den Fokus bekommen hatte.
- Verwaltungs-Einstellungen mit falschem Datentyp melden sich jetzt verständlich statt mit einem Programmfehler.
- Nicht abgefangene Fehler stehen als Hinweis im Protokoll, ohne Absturzmeldung beim nächsten Start; stirbt der Render-Prozess, steht seine letzte Ausgabe im Protokoll.
- „Querformat"/„Hochformat" in der Infozeile der Blattvorschau folgt jetzt der Sprache.
- Der Softproof rendert die Schrift deutlich weicher.

### Intern
- Aufräumarbeiten: lange Funktionen zerlegt, Kommentare und Docstrings auf Englisch, alle Oberflächen-Farben in einem Theme-Modul, abgefangene Fehler eingeordnet und das Viewer-Modul in Ansichts- und Hauptfenster-Teile aufgeteilt. Keine weiteren Verhaltensänderungen.
## 1.18.18

### Eigenes Fenster für Plan- und Posterdruck
- Plan und Poster öffnen je ein eigenes Fenster, mit Minimieren/Maximieren und eigenem Eintrag in der Taskleiste. Ist es schon offen, holt ein zweiter Aufruf es nur nach vorne. Das Programm endet erst, wenn das letzte Fenster zu ist.
- Keine Übergabe mehr: Das Dokument, das im Hauptfenster offen ist, landet nicht mehr im Plan- oder Posterdruck. Dateien kommen nur noch über „hinzufügen …“, durch Hineinziehen oder beim Start dazu.
- `passermark --plan [Dateien]` bzw. `--poster [Dateien]` öffnet nur dieses Fenster; läuft Passermark schon, kommen die Dateien ins offene Fenster. Unter Windows legt der Installer zwei Startmenü-Einträge an, unter Linux gibt es zwei Schnellaktionen im Programmeintrag; das AppImage übernimmt sie automatisch.
- Nach dem Drucken bleibt das Fenster offen, statt sich zu schließen: Die Liste wird geleert, die Einstellungen gehen auf den Standard zurück, der Druck steht im Verlauf. Esc schließt das Fenster nicht mehr, damit nicht versehentlich eine volle Liste verloren geht.

### Produktions- und Qualitätsdruck
- Im Fenster gibt es neu den Umschalter „Qualität“. Plan startet mit Produktionsdruck (niedrigste Qualitätsstufe des Treibers), Poster mit Qualitätsdruck (höchste Stufe).
- Ein Material derselben Kategorie mit eigener Qualität geht vor, ebenso eine Treiberoption, die von Hand gesetzt ist.
- Die Stufen werden über die Namen geordnet (Entwurf/Schnell bis Hoch/Beste), über dpi-Werte oder bei IPP über 3/4/5. Lassen sie sich nicht einordnen, bleibt der Treiberwert.
- Die Qualitätsoption wird jetzt auch über ihren Anzeigenamen erkannt, z. B. „Druckqualität“; im Probelauf mit `--dry-run` sieht man, ob der Treiber eine liefert.
- Für CLI und Abläufe heißt die Einstellung `quality_mode` (`production` oder `quality`).
## 1.18.17

### Verlauf der letzten Drucke in Plan & Poster
- Jeder Druck wird gespeichert: Dateien, Mengen, Ausrichtung je Datei, Drucker und alle Einstellungen. Die PDFs werden mitgesichert – ein früherer Druck geht also auch dann noch auf, wenn das Original weg oder verschoben ist. Es bleiben höchstens die letzten 50 Drucke, ältere fallen von selbst raus.
- Wieder öffnen: im Dialog über den neuen Knopf „Verlauf“ oder im Hauptmenü unter „Plan & Poster → Letzte Drucke“. Die aktuelle Liste im Dialog wird durch den früheren Druck ersetzt.
- „Verlauf aufräumen …“ gibt es im Dialog und im Menü; vor dem Löschen fragt es nach und zeigt Anzahl und Platzbedarf.
- Nach einem Druck stellt sich der Dialog wie gewohnt auf den Standard zurück. Öffnest du aber einen früheren Druck und schließt ohne zu drucken, merkt er sich dessen Einstellungen als zuletzt benutzt.

## 1.18.16

### Medientyp beim Poster
- Meldet das Gerät ein Medium für die Rolle und gibt es dazu keinen passenden Medientyp im Treiber, verlangt Passermark keinen bestimmten mehr. Es geht „Auto“ bzw. die Treibervorgabe raus, nie mehr der Medientyp aus dem Material – das Gerät nimmt dann einfach die gewählte Rolle. (Schließt die Lücke des 1.18.15-Fixes bei Geräten, die eigene Medien-Namen melden, die im Treiber nicht vorkommen; manche IPP-Treiber melden die Rolle mit so einem Namen, und vorher wartete das Gerät weiter auf ein nicht geladenes Medium.)

### Probelauf zeigt, was ans Gerät geht
- `passermark-cli plan`/`poster … --dry-run --json` zeigt jetzt je Auftrag `options` (alle Treiberwerte, genau wie sie gesendet würden) und `roll_media` (was das Gerät für die Rolle meldet). Bisher war das im Probelauf nicht zu sehen.
## 1.18.15

### Posterdruck: Medium muss zum Gerät passen
- Meldet das Gerät das Medium der geladenen Rolle, verlangt der Auftrag jetzt genau dieses. Vorher ging der Medientyp aus dem Material mit (Import, von Hand) – passte der nicht zum Namen am Gerät, wartete das Gerät auf ein Medium, das gar nicht geladen ist. Pläne waren nicht betroffen (ohne Material).

### Plan- und Posterdruck: nach dem Drucken wieder der Standard
- Nach dem Drucken stehen beim nächsten Öffnen wieder die Standard-Einstellungen da; nur der Drucker bleibt, wie er war. Schließen ohne Drucken merkt sich die Einstellungen wie bisher.
- „Als Standard speichern“ legt den eigenen Standard fest – je Plan- und Posterdruck, ohne Abweichungen einzelner Pläne; Exemplare sind immer 1.
- „Standard“ setzt alle Felder sofort darauf zurück.

## 1.18.14

### Farbpipette
- Neu im Menü „Farbe“, als Knopf in Druckaufbereitung und Bearbeiten und mit Strg+Umschalt+C: Ein Klick auf die Seite öffnet ein kleines Fenster.
- „Objekt“: Text, Fläche, Kontur, Bild (mit Pixelmaß und ppi) oder Papier.
- „Im PDF“: die Farbe, wie sie dort steht – CMYK mit Gesamtwert, RGB mit Hex-Code, Grau, Sonderfarbe mit Name und Tonwert, bei Bildern der Pixelwert.
- „Im Druck“: C, M, Y und K in Prozent plus Gesamtauftrag, gerechnet mit der Druckbedingung, die oben im Fenster wählbar ist (wie bei der Farbprüfung). Bei RGB zeigt es, wie viel CMYK daraus wird. Liegt ein Wert über dem Richtwert, wird er rot.
- „Als CMYK übernehmen“ / „Als RGB übernehmen“: Die Farbe steht danach bei Bearbeiten → „Farbe …“ schon eingetragen. „Kopieren“ legt alle Werte als Text in die Zwischenablage.
- Esc beendet die Pipette; danach ist man wieder im vorherigen Modus.

### Verschieben im Bearbeiten
- Im Bearbeiten-Fenster gibt es neu den Bereich „Verschieben“.
- „Einrasten“: Kanten und Mitte der Auswahl rasten beim Ziehen an Seitenrand, Endformat, Anschnitt, Seitenmitte, anderen Objekten und am Raster ein; eine gestrichelte Hilfslinie zeigt, wo. Mit gedrückter Umschalttaste zieht man frei.
- „Raster“: Weite in mm, gemessen ab der linken oberen Ecke der Seite; 0 schaltet das Raster aus.
- „Lineale“ gehen im Bearbeiten-Modus automatisch an und lassen sich dort abschalten.
- In der Statuszeile steht beim Ziehen die Verschiebung und die Lage links und oben in mm.
- „Schrittweise“: Wert in mm, pt oder px eingeben, dann mit den Knöpfen ← → ↑ ↓ oder den Pfeiltasten verschieben; Umschalt verschiebt um das Zehnfache. Das geht für Text, Objekte und Ebenen, auch bei gedrehter Ansicht. „px“ ist hier 1/72 Zoll, also gleich viel wie pt.
## 1.18.13

### Objektbearbeitung: kein Textverlust mehr
- „Objekt löschen“ und „Skalieren/Verschieben“ haben bisher die ganze Seite neu geschrieben – bei manchen PDFs ging dabei Text verloren. Jetzt wird nur noch das gewählte Objekt im Seiteninhalt geändert, der Rest der Seite bleibt unverändert. Das Ergebnis ist pixelgleich mit dem alten Weg, nur ohne Textverlust.

### Randlos drucken
- Im Druckdialog steht unter dem Papierformat neu die Zeile „Rand: ☐ Randlos drucken“. Sie erscheint nur bei Geräten, deren Treiber randlos anbietet – egal, wie der Treiber das löst: als eigene Papiervariante (auch unter Windows), als eigene Treiberoption oder bei IPP-Warteschlangen ohne PPD über Rand 0.
- Bietet der Treiber eine Einstellung, wie weit das Bild über den Rand gezogen wird, steht die direkt daneben.
- PDFs mit Anschnitt: Das Endformat liegt genau auf dem Blatt, der echte Anschnitt läuft über den Rand; die Erweiterung kann dann auf die kleinste Stufe. Ohne Anschnitt füllt die Seite das ganze Blatt.
- Formate ohne Randlos-Variante: Das Häkchen ist gesperrt, mit einem Hinweis. Wechselst du auf ein Format, das es randlos gibt, bleibt randlos an.
- In Abläufen: `borderless: true` im Druck-Schritt. `passermark-cli caps DRUCKER` zeigt unter borderless, was dein Gerät anbietet.

### Dokumentprüfung
- Die Warnung vor Haarlinien (dünner als 0,1 mm) ist wieder drin – sie war seit 1.18.2 versehentlich nicht mehr enthalten.
## 1.18.12

### Variable Daten: Bildfelder
- Neuer Knopf „+ Bild“ – der Inhalt ist der Pfad zur Bilddatei, meist aus einer Spalte wie `{{Foto}}`. Die passende Spalte (Bild, Foto, Logo, Datei …) wird beim Anlegen erraten.
- Pfade: absolut oder relativ zum Ordner der CSV; `\` geht wie `/`, Groß- und Kleinschreibung ist egal. Fehlt die Endung, wird selbst gesucht – `.png`, `.jpg`, `.tif`, `.pdf` und weitere.
- Formate: PNG, JPG, TIFF (auch CMYK), BMP, GIF, WebP und PDF (erste Seite). PDF-Bilder bleiben Vektor, JPEGs gehen unverändert ins PDF, hochkant gespeicherte Handyfotos werden richtig aufgestellt, und ein Bild, das öfter vorkommt, liegt nur einmal im PDF.
- Einpassen: Einpassen, Füllen (Überstand wird abgeschnitten) oder Verzerren; Ausrichtung und Drehung wie bei Textfeldern.
- Ersatzbild: springt ein, wenn die Spalte leer ist oder die Datei fehlt oder kaputt ist. Ohne Ersatzbild bleibt ein leeres Feld leer.
- „Daten prüfen“ meldet mit der Zeile in der CSV: fehlende und unlesbare Bilder (ohne Ersatzbild bricht das Erzeugen ab, mit Ersatzbild ist es nur ein Hinweis), wo ein Ersatzbild verwendet wurde, leere Bildfelder und zu geringe Auflösung – unter 150 ppi in Druckgröße.
- In Abläufen und auf der Kommandozeile: `kind: image`, dazu `fit` und `fallback` – siehe docs/cli-api.md.

### Übersetzungen
- Ergänzt: zwei in 1.18.10/11 fehlende Texte (Meldung „Drucker nicht gefunden“ und der Hinweis zu „Nur einbetten“).

## 1.18.11

### Druckmaterialien: Farbweg, Herkunft und Import
- Neue Spalte „Farbe“ je Material mit drei Wegen: **Umwandeln** – Passermark rechnet ins Profil um, Standard und so wie bisher. **Nur einbetten** – es wird nichts umgewandelt; das Profil des Materials, sonst das des Druckers, geht als Output Intent mit, und das Gerät bzw. der RIP wendet es an. **Nichts** – die Datei geht unverändert raus.
- Jedes Material zeigt Quelle, Stand und „geprüft“: von Hand angelegt, vom Gerät übernommen oder importiert, mit Datum der letzten Änderung. Übernommenes ist ungeprüft, bis du es abhakst – in der Liste steht dann ⚠ „ungeprüft“, der Dialog gibt einen Hinweis.
- **„Vom Gerät übernehmen“** legt die gemeldeten Medien – geladene und aus dem Katalog – als Materialien an; danach erscheinen sie in der Liste nicht mehr doppelt.
- **„Importieren …“** übernimmt Materialien aus CSV (Trennzeichen Semikolon, Komma oder Tab) oder JSON. Die Spalten werden am Namen erkannt, z. B. Name/Material, Grammatur/gsm, Medientyp, Qualität und Profil; gleiche Namen werden übersprungen.
- Kommandozeile: `passermark-cli materials list` und `materials import DATEI [--printer DRUCKER] [--dry-run]`.
- Behoben: Notizen und Schneidwerte gingen beim Speichern im Material-Dialog bisher verloren.

## 1.18.10

### Fehlerprotokolle abschaltbar
- Unter Datei → Einstellungen gibt es die neue Gruppe „Fehlerprotokolle“ – standardmäßig an.
- Aus heißt: keine Protokolldatei, kein Fenster bei unerwarteten Fehlern oder nach einem Absturz, keine Ruckler-Liste. Das gilt ab dem nächsten Start.

### Prüfung der Variablen Daten
- Im Variable-Daten-Fenster gibt es den neuen Knopf „Daten prüfen“. Vor „Erzeugen“ läuft die Prüfung automatisch und fragt bei Funden „Trotzdem erzeugen?“.
- Geprüft werden: Text zu lang oder zu hoch für sein Feld (gemessen mit der Schrift des Felds), leere Spalten, Platzhalter, die es weder als Spalte noch als Variable gibt, ungültige EAN-13 und Codes ohne Inhalt.
- Jeder Fund steht mit seiner Zeile in der CSV da, z. B. „Zeile 3 · Feld 1: Text zu lang: 95,5 mm breit, Feld 50 mm“.
- Im Ablauf bzw. über die Kommandozeile erscheint das Ergebnis als Hinweis. Bei ungültigen Codes bricht es jetzt mit der vollständigen Liste ab, vorher nur mit dem ersten Fehler.

### Format gegen Gerät
- Die Dokumentprüfung vergleicht die Seiten mit den Papierformaten des Standarddruckers. Der Befund heißt „Drucker“.
- Kann der Treiber Sonderformate, ist das nur ein Hinweis. Bei Rollengeräten wird gemeldet, wenn eine Seite breiter ist als jede Rolle.
- Auf der Kommandozeile geht es mit `passermark-cli inspect DATEI.pdf --check --printer DRUCKER`.

## 1.18.9

### Druckprotokoll: Bestellvariablen
- Bei einem Druck im Ablauf – auch beim Plan- und Posterdruck – schreibt das Druckprotokoll neu „vars“ mit: order, item, qty, product und shop, so wie sie übergeben werden.
- Mitgeschrieben werden nur diese fünf Werte, als reiner Text mit höchstens 120 Zeichen. Kundenname, E-Mail und meta_… kommen nie ins Protokoll.
- `printlog.csv` hat zwei neue Spalten: order und item. Bei einer bestehenden CSV wird nur die Kopfzeile ergänzt, die alten Zeilen bleiben unverändert.
- Drucke ohne Ablauf bleiben wie bisher – dort gibt es kein vars.
- Kommandozeile: `passermark-cli run` nimmt die Werte als `--var order=…` `--var item=…` `--var qty=…` `--var product=…` entgegen, optional auch `--var shop=…`.

## 1.18.8

### Materialliste: Medienkatalog des Geräts
- Beim Abfragen der Rollen liest Passermark den ganzen Medienkatalog des Geräts mit ein (IPP media-col-database).
- In der Materialliste stehen die geladenen Medien als „(Gerät)“, alle weiteren angelegten als „(Gerät, nicht geladen)“ – danach kommen die eigenen Materialien.
- Wählst du ein nicht geladenes Material, schickt Passermark dessen Medientyp an den Treiber. Der Dialog meldet, dass es am Gerät angelegt, aber nicht geladen ist – Rolle einlegen bzw. eine Rolle wählen.
- `passermark-cli rolls DRUCKER` zeigt die Liste unter „Am Gerät angelegt, nicht geladen:“ – mit `--json` als `catalog`.
- Einschränkung: Den Katalog gibt es nur über IPP. Geräte, die nur SNMP sprechen, melden nur die geladenen Rollen.

## 1.18.7

### Einstellungen je Plan
- Sind einzelne Pläne oder Poster ausgewählt, gelten Änderungen nur für diese: Material, Rolle, Lage auf der Rolle, Drehung, Druckbereich, Rand, Skalierung und Überfüller.
- Ist nichts oder alles ausgewählt, gelten sie für alle. Über den Einstellungen steht, wenn nur die Auswahl betroffen ist; in der Liste steht bei abweichenden Plänen ✎ mit dem, was anders ist (z. B. „✎ 200 % · Posterpapier matt 180 g“).
- Ein Plan mit eigenem Material oder eigener Rolle wird für sich platziert.
- Skalierung: in Prozent, „Kurze Kante auf … mm“ oder „Lange Kante auf … mm“ – die andere Kante passt sich im Verhältnis an.

### Materialien
- Die Medien der geladenen Rollen stehen jetzt automatisch in der Materialliste, markiert mit „(Gerät)“; die eigenen Materialien kommen dazu.
- Ein Material vom Gerät wählt genau die Rolle mit diesem Medium.
- „Medientyp“ ist aus dem Dialog raus.

### Versand
- „Ein Auftrag, je Exemplar ein Blatt“ ist der neue Standard. Wahlweise geht je Exemplar ein eigener Auftrag oder eine Kopienzahl.

### Vorschau und Probelauf
- Unter der Liste wird jedes Druckblatt klein gerendert, mit Größe, Rolle und „×3 ✂“ – auch bei mehrseitigen Plänen und Postern.
- Beim Probelauf steht die Zeile zum Abschneiden jetzt auch in der Textausgabe.

### Kommandozeile und Druckprotokoll
- `--copies-mode sheets|jobs|count`; `scale_mode`/`scale_mm` für die Skalierung; `overrides` je Seitennummer für Abweichungen einzelner Pläne.
- Das Druckprotokoll speichert die Abweichungen – beim Nachdrucken stimmen sie.

## 1.18.5

### Plan- und Posterdruck: automatisches Schneiden
- Plan- und Posterdruck wurden trotz richtiger Einstellung nicht automatisch geschnitten – der Fehler ist behoben.

## 1.18.6

### Rollenerkennung verbessert
- Die Rollenerkennung ist verbessert – Rollen vom Gerät werden zuverlässiger erkannt.

## 1.18.4

### Gemeinsamer Druckordner
- Eine einzige Umsetzung im Root-Helfer (`passermark-admin shared-folder`): Sie legt Gruppe und Ordner an, setzt `root:passermark` mit 2775 und der Standard-ACL und nimmt die Benutzer in die Gruppe auf. Symbolische Links werden aus Sicherheitsgründen abgelehnt.
- Die Einrichtung läuft über drei Wege: install.sh (zusätzlich das Paket `acl`, der installierende Benutzer und der Dienstbenutzer `passermark`), Verwaltung → Allgemein → „Gemeinsamen Druckordner einrichten …“ (Passwortabfrage, mit Statusanzeige, funktioniert auch im AppImage) und `passermark-cli shared-folder [--user NAME] [--status]`.
- Ohne `acl` bekommt eine Datei, die ein anderes Programm mit strenger umask anlegt, zwar die Gruppe, ist für sie aber nicht beschreibbar – deshalb steht `acl` jetzt in install.sh.
- Das Windows-Setup legt die drei Unterordner (`hotfolder`, `ausgabe`, `archiv`) mit Ändern-Recht für die Benutzer an; den Rest von ProgramData lässt es den Administratoren – dort liegen die Admin-Vorgaben, Farbprofile und Abläufe.
- Der Watcher-Dienst läuft mit `UMask=0007`; `serve --init --system` legt den Beispiel-Ordner unter `/srv/passermark/hotfolder/beispiel` an.
- `serve --check` und die Ausgabe-Ordner im Plandruck melden Ordner unter `/home`; die Ordnerwahl startet im gemeinsamen Hotfolder.
- Die Anleitung (docs/cli-api.md) hat einen eigenen Abschnitt dazu.
- Bewusst nicht drin: Beim ersten Start des AppImage fragt Passermark nicht von selbst nach dem Ordner – das wäre auf jedem Arbeitsplatz-PC lästig. Die Einrichtung geht über den Knopf in der Verwaltung.

## 1.18.3

### Druckprotokoll: gesendete Seiten (out_pages)
- Passermark schreibt jetzt `out_pages` ins Protokoll: die gesendeten Seiten je Exemplar.
- Mit Duplex und Exemplaren ergibt das die Bogen – bei jeder Seitenbehandlung.
- In älteren Protokolleinträgen steht der Wert nicht.
- Die Anleitung ist ergänzt.

## 1.18.2

### Dokumentprüfung: Seitenrahmen, Beschnitt, Schutz, PDF/X, Formularfelder
- **Seitenrahmen:** `UserUnit ≠ 1` ist ein Fehler; eine CropBox, die kleiner als die MediaBox ist oder außerhalb davon liegt, ebenfalls (der ColorWave-Fall); eine TrimBox außerhalb des sichtbaren Bereichs oder größer als die BleedBox; gedrehte Seiten und gemischte Formate als Hinweis.
- **Beschnitt:** Geht der Inhalt bis an den Endformat-Rand, hat die Seite aber weniger als 2 mm Beschnitt, gibt es eine Meldung. Geprüft wird an einer groben Vorschau – Pläne ohne Beschnitt bleiben sauber, es meldet nur, wenn Inhalt wirklich bis zum Rand geht.
- **Schutz:** „Drucken verboten“ ist ein Fehler; nur niedrige Auflösung ist eine Warnung.
- **PDF/X:** Die Datei gibt sich als PDF/X aus, hat aber keinen Output Intent dafür; Output Intent ohne eingebettetes Profil; Seiten ohne TrimBox.
- **Formularfelder:** Gemeldet wird, wie viele davon beim Drucken nicht mitkommen. Passermark druckt die Formularwerte beim eigenen Druck ohnehin mit – gewarnt wird nur, wenn ein Feld wirklich nicht gedruckt wird; der Hinweis auf NeedAppearances gilt für Weitergabe und Hotfolder.
- **Leere Seiten** werden gemeldet.
- Gemischte Formate sind nur ein Hinweis, keine Warnung – bei Plansätzen sind verschiedene Formate normal.
- Der Prüfbericht listet jetzt die Seitenrahmen und den Beschnitt der ersten Seite auf.
- **Für Abläufe** gibt es zwei neue Prüfwerte: `blank_pages` und `print_allowed`.

### Kommandozeile: plan
- `passermark-cli plan` kann jetzt `--roll` (Zufuhr, Name am Gerät oder Breite, z. B. `--roll 914`), `--align center|left|right` und `--no-split`.

### Anleitung
- Die Anleitung (docs/cli-api.md) ist ergänzt, deutsch und englisch: Plan- und Posterdruck (feste Rolle, Material nach Name, Lage auf der Rolle, je Exemplar ein Auftrag, Poster-Standards), ein neuer Abschnitt zur Prüfung und zwei Beispiele.

## 1.18.1

### Meldung beim Rollen-Lesen
- Die Meldung steht jetzt in einer eigenen Zeile unter der Druckerleiste – nicht mehr zwischen Druckerauswahl und Knöpfen.
- Sie wird höchstens 3 Zeilen hoch, alles darüber ist scrollbar; Text markieren und mit Strg+C kopieren geht.
- Genauso funktionieren jetzt die Meldung im Fenster „Rollen …“ (bis 5 Zeilen, auch das Ergebnis von „Gerät prüfen“) und die Warnungen unter „Laufmeter je Rolle“ (bis 4 Zeilen).

### Responsive
- Lange Rollen-, Material- und Druckernamen machen die Auswahllisten nicht mehr breiter: Sie werden gekürzt, aufgeklappt sieht man den ganzen Text.
- Bei wenig Platz rutscht ein Feld in den Einstellungen unter seine Beschriftung, statt sich mit dem Nachbarn zu überlappen.
- Die rechte Spalte mit Laufmetern und Einstellungen ist scrollbar; die Trennlinie zwischen Planliste und Einstellungen lässt sich verschieben, keine Seite klappt dabei ganz zu.
- Das Fenster lässt sich bis 640 × 420 verkleinern.

## 1.18.0

### Arbeitsbereich „Plan & Poster“
- Neuer Arbeitsbereich für Plandruck und Posterdruck – auch als Schritt im Ablauf und über `passermark-cli plan` bzw. `passermark-cli poster`. Mit `--dry-run` wird nur die Laufmeter-Rechnung gemacht.

### Rollen vom Gerät lesen
- Über IPP, sonst über SNMP; SNMP versucht v2c und fällt auf v1 zurück. Zufuhren vom Typ „other“ mit Breite zählen als Rolle, die Community ist je Gerät einstellbar.
- Roland wird extra abgefragt; sonst trägst du die Rollen von Hand ein.
- Unter Windows kommt die Geräteadresse aus dem Anschluss (IP-, TCP/IP- oder WSD-Anschluss) oder wird von Hand eingetragen.
- „Gerät prüfen“ (probe) fragt Ports, IPP und SNMP ab und speichert alles als JSON-Bericht. Es wird nur gelesen, nichts gedruckt.

### Druckbereich
- Bei zwei Außenlinien wird auf die äußere beschnitten; sonst bekommt der Inhalt einen Rand von 5 mm – je Plan überschreibbar.

### Rollenwahl
- Automatisch: die schmälste passende Rolle, gewählt nach Planpapier-Grammatur bzw. Material – das Material jetzt auch über den Namen.
- Fest: jede gelesene Rolle ist wählbar, auch ohne angelegtes Material.
- Der Medientyp der Rolle wird an den Treiber mitgeschickt.
- Lage auf der Rolle: mittig oder am Rand (links bzw. rechts); die Druckseite ist dabei immer so breit wie die Rolle. Beim Plan ist „am Rand“ Standard, beim Poster „mittig“.

### Exemplare und Laufmeter
- Sortiert oder unsortiert, nach der Liste oder nach Rollenbreite. „Einzeln abschneiden“ ist Standard: jedes Exemplar wird ein eigener Auftrag (1/3, 2/3 …).
- Laufmeter live je Rolle, Warnung wenn die Restlänge nicht reicht – und sie stehen im Druckprotokoll.

### Plan-Werkzeuge
- Skalierung, Drehung, Überfüller (gespiegelt, Leerraum oder Einzelfarbe), Schnittmarken, Haarlinien anheben, Faltmarken nach DIN 824.

### Poster-Werkzeuge
- Nebeneinander auf die Rolle ist optional und jetzt standardmäßig aus.
- Was breiter als die Rolle ist, wird abgeschnitten oder in Bahnen mit Überlappung geteilt.
- Saum, Ösenmarken, CutContour und Passermarken für Print & Cut mit der Roland.

### Materialien für Plan & Poster
- Plandruck oder Qualitätsdruck, je Material Grammatur, Medientyp, Qualität, Tintenmenge und Profil. Gespeichert je Benutzer, mit Standards vom Admin.

### Sonstiges
- Hotfolder-Ausgabe, z. B. für VersaWorks.
- Verständlichere Fehlermeldungen, wenn das Gerät nicht gefunden wird.

## 1.17.1

### Zusammenführen per Rechtsklick (Windows)
- Der Explorer startet pro markierter Datei einen eigenen Passermark-Prozess. Ohne laufende Instanz wurden mehrere davon gleichzeitig zum Server, weil unter Windows `listen()` nicht fehlschlägt, wenn auf dem Namen schon einer lauscht – jeder Prozess bekam so nur einen Teil der Dateien. Ab dem dritten oder sechsten Versuch klappte es, weil dann schon eine Instanz offen war.
- Jetzt gibt es eine Startsperre (unter Windows ein Named Mutex, sonst `flock`), noch bevor Qt lädt: Genau ein Prozess wird Hauptinstanz, die anderen warten und reichen ihre Dateien an ihn weiter.
- Zusätzlich prüft der Start unter Windows vor `listen()`, ob schon ein Server läuft. Das Sammeln der Dateien beginnt erst, wenn die Ereignisschleife läuft.
- Unter Linux mit 10 parallel gestarteten Prozessen getestet: ein Server, alle Dateien drin. Der Mutex-Teil für Windows ist ungetestet.

### Leerseite einfügen
- Im Rechtsklick-Menü der Seitenleiste und im Menü Seiten: „Leerseite einfügen – vor Auswahl“ und „Leerseite einfügen – nach Auswahl“ (Strg+Alt+I).
- Die neue Seite übernimmt Format, Drehung und Trim-/Bleed-Box der Nachbarseite. Übersetzungen in allen Sprachen.

### Ruckler
- Der Mausrad-Schutz (Combo-, Spin- und Slider-Felder) lief als Filter über jedes Ereignis der App – fast alle 0,4–0,5 s beim Öffnen von Tabs und Fenstern kamen daher. Jetzt wird `wheelEvent` dieser Felder direkt ersetzt; beim Start prüft Passermark, ob das greift, und fällt sonst auf den alten Filter zurück.
- Der Treiberdialog (4–6 s) war kein echter Hänger, sondern der offene Windows-Dialog; er wird nicht mehr protokolliert.
- Beim Rastern beim Drucken (2–5,7 s) zeichnet das Fenster jetzt zwischen den Streifen weiter – schneller wird der Druck dadurch nicht.
- `load_settings` liest die Datei nur noch neu, wenn sie sich geändert hat.
- Das erste Fenster: Der Preflight lädt urllib/SSL erst, wenn sie gebraucht werden.
- Nicht angegriffen (bräuchten einen Umbau in einen Hintergrund-Thread oder -prozess): `get_page` in `page_doc_bleeds` (1–1,5 s), `paintEvent` und der Preflight-Analyse-Aufruf im Bearbeiten-Panel.

### CLI: Absturz bei Zeichen, die die Konsole nicht kann
- Die Absturzberichte („→“, cp1252) stammten noch von 1.10.4 – das `emit` war schon gefixt. Jetzt sind alle CLI-Ausgaben abgesichert: Zeichen, die die Konsole nicht darstellen kann, werden ersetzt, statt das Programm zum Absturz zu bringen.

## 1.17.0

### Menü „Farbe“
- Neues Hauptmenü **Farbe** (zwischen Dokument-Manipulation und Ansicht) bündelt alles Farbliche: Farbprüfung, Softproof (Strg+Y, eingerichtet wie bisher mit Strg+Umschalt+Y), Für Druckerei ausgeben, CMYK-Umwandlung, Papiere und Messungen, Standardprofile holen und die Kurzhilfe „Farbmanagement kurz erklärt“.
- Im Arbeitsbereich Druckaufbereitung gibt es dieselben Funktionen als Knöpfe in der Werkzeugleiste.
- Der Softproof zieht vom Menü Ansicht ins Menü Farbe um; Strg+Y bleibt.
- Fehlt ArgyllCMS (spotread) zum Messen, zeigt das Hilfemenü einen Link mit Installationshilfe.

### Farbprüfung (Strg+Umschalt+F)
- Eine Seitenleiste wie der Preflight, nur fürs Papier: Oben wählst du die Druckbedingung (Material oder Systemprofil), darunter steht, was im Dokument steckt – RGB-Bilder je Seite, größter Farbauftrag je Seite, Sonderfarben und der vorhandene Output Intent. Zur Druckbedingung siehst du Profil bzw. Material und den ΔE2000 vom Papierweiß.
- Die Befunde stehen in Klartext, jeder mit eigenem Knopf: umwandeln, Output Intent einbetten, neu separieren, Papier messen, passende Profile holen oder Dokumentprüfung. Die Fundstellen sind anklickbar wie im Preflight (◀ ▶, roter Rahmen).
- Geprüft wird: RGB vorhanden; Farbauftrag über dem Limit des Profils; Output Intent fehlt oder passt nicht zur Druckbedingung; Sonderfarben vorhanden (nur Hinweis).

### Für Druckerei ausgeben
- Ein Assistent in vier Schritten: Druckbedingung wählen (Material oder Systemprofil), nach Empfehlung umwandeln, prüfen (vorher und nachher), speichern.
- Das ICC-Profil wird immer als Output Intent eingebettet.
- Steckt RGB in der Datei, fragt Passermark immer: umwandeln oder mit Profil weitergeben? Es gibt keine Vorauswahl.
- Optional legt Passermark ein Paket `…_Druckerei.zip` an: PDF, die verwendeten ICC-Profile und ein Bericht (Druckbedingung, Intent, Papierweiß, Warnungen).
- Das Ergebnis ist nach Passermarks Regeln PDF/X-4-tauglich: RGB geregelt, Output Intent drin, Farbauftrag im Limit. Die Datei wird nicht als PDF/X-4 gekennzeichnet und nicht validiert.
- Bewusst nicht drin: ein Softproof-Vergleich vorher/nachher im Assistenten – das Ergebnis lässt sich mit „In Passermark öffnen“ ansehen.

### CLI: press
- `passermark-cli press ein.pdf aus.pdf` macht den Druckerei-Export auch für Abläufe und Watcher: Druckbedingung, Umwandlung nach Empfehlung, Output Intent immer drin.
- Steckt RGB in der Datei und `rgb` ist nicht gesetzt, bricht der Auftrag ab, statt zu raten.
- Die CLI-Anleitung hat einen eigenen Abschnitt zu press.

### Papiere und Messungen
- Eigene Materialien ohne Adminrechte: Sie liegen in `~/.config/passermark/materials.json` und werden sofort gespeichert. Die Materialien aus der Verwaltung bleiben, beide erscheinen überall.
- Der Knopf „Papier messen …“ legt das Papier an und startet gleich die Messung. „Gerät suchen“ findet das X-Rite-Gerät über ArgyllCMS (spotread); fehlt ArgyllCMS, hilft eine Installationsanleitung (Linux-Paket, Windows-Download).
- Tooltips erklären Papierweiß, ΔE, Intent und Output Intent.
- Im Admin-Dialog erklärt die leere Materialliste jetzt die vier Schritte (Papier anlegen, Papierweiß messen, Profil zuordnen, auswählen), statt ausgegraut nichts zu sagen.
- Bewusst weiter nicht drin: eigene Profile per Testchart erstellen.

### Standardprofile
- „Standardprofile holen“ lädt PSO Coated v3, PSO Uncoated v3 (FOGRA52), FOGRA39/47, SC-B, GRACoL und SWOP von registry.color.org in deinen eigenen ICC-Ordner.
- Mitgeliefert werden sie nicht: Die ECI-Profile dürfen laut Registry nur mit Erlaubnis der ECI weitergegeben werden – benutzen und einbetten ist frei.
- Die Profilvorschläge zeigen auch noch nicht installierte Standardprofile; „Übernehmen“ holt sie und ordnet sie zu.

## 1.16.5

### Abläufe: Bedingungen
- **„if“ an jedem Schritt:** ein Schritt läuft nur, wenn seine Bedingung erfüllt ist.
- **Verzweigungen:** `{"choose": [{"if": …, "steps": […]}, {"else": …}]}` führt genau den Zweig aus, dessen Bedingung passt.
- **„fail“ und „stop“:** fail lehnt die Datei ab (Exit-Code 1, Fehlercode `rejected`), stop beendet den Ablauf ohne Fehler. Beide können eine Meldung mitgeben, mit `${pages}`, `${format}` usw.
- `check` meldet Tippfehler in einer Bedingung, mit genauer Stelle.
- Prüfbar sind: Seitenzahl, Format, Maße, Anschnitt, Dateigröße, Dateiname, Fehler und Warnungen aus dem Preflight, RGB, Sonderfarben, fehlende Schriften, Transparenz, Ebenen und `var.NAME`.

### serve: --init und abgelehnte Dateien
- `passermark-cli serve --init` (oder `--init --system`, für alle) legt eine Vorlage `watch.json`, einen Beispiel-Ablauf und den Ordner `hotfolder/beispiel` an. Bestehendes wird nie überschrieben.
- Der Watcher legt abgelehnte Dateien (Bedingung fail) samt Log nach `failed/`.
- Das Linux-Installations-Skript und der Windows-Setup rufen nach der Installation einmal `serve --init --system` auf, wenn noch nichts da ist.

### Nutzen (Step & Repeat): Schritt 2 beim Direktdruck
- Die zweite Montage (Schritt 2) wird jetzt auch beim direkten Drucken aus dem Druckdialog angewendet – nicht nur bei `passermark-cli impose`. Neun Visitenkarten auf halbem SRA3, 2× davon, kommen so auch beim Direktdruck auf SRA3 an.

### Preflight: Funde anklickbar
- Jeder Fund nennt seine Stelle im Klartext („Seite 2 – unten rechts, 40 × 20 mm“).
- Ein Klick springt hin und rahmt die Stelle rot ein; mit ◀ ▶ gehst du durch die Stellen.

### Druckprotokoll
- Einschalten pro Benutzer in den Einstellungen oder vom Admin erzwingen (`print_log`: `force`, `dir`, `keep_days`).
- Pro Auftrag schreibt Passermark eine JSON mit den exakten Einstellungen, dazu eine `printlog.csv`. Standardordner: `printlog`.
- `passermark-cli reprint <log.json>` druckt den Auftrag neu. Hat sich das Original inzwischen geändert, gibt es eine Warnung.

### Softproof
- In der Seitenansicht unter Ansicht → Softproof (Strg+Y) oder über den Knopf in der Werkzeugleiste. Eingerichtet wird mit Strg+Umschalt+Y; Änderungen wirken sofort, die Einstellung wird gemerkt.
- Die Druckbedingung ist ein Material (je Drucker), ein Profil aus der Verwaltung oder ein CMYK-Profil vom System. Dazu Intent und BPC.
- Wählbar: Papierfarbe simulieren, schwarze Druckfarbe simulieren, gemessenes Papierweiß des Materials verwenden.
- Warnungen für den Farbumfang (nicht druckbare Farben werden magenta) und für den Farbauftrag über einer einstellbaren Grenze in %.
- Mit CMYK-Profil und Ghostscript wird die Seite echt separiert wie bei der CMYK-Umwandlung: Vorhandenes CMYK bleibt, RGB und Grau werden umgerechnet. Ohne Ghostscript oder bei einem RGB-Druckerprofil wird über das Bildschirmbild angenähert. Unten rechts steht immer, was gerade simuliert wird.
### Materialien
- Verwaltung → neuer Reiter „Materialien“; gespeichert wird wie die Profile mit Admin-Rechten.
- Pro Papier: Name, Grammatur, Oberfläche, Render-Intent, Notizen und das Profil je Drucker (oder für alle Drucker).
- Grammatur und Oberfläche werden aus dem Namen vorbelegt, etwa „ungestrichen 120 g“.
- Papierweiß auf drei Wegen: mit dem Messgerät über ArgyllCMS (spotread), mit Kalibrieren und mehreren Messungen, die gemittelt werden – die Streuung wird angezeigt; aus einer Messdatei (CGATS von i1Profiler oder ArgyllCMS, das Feld ohne Farbe wird genommen); oder per Hand als L*a*b*.
- Profilvorschläge reihen die Profile nach ΔE2000 zum Papierweiß, bei gleicher Oberfläche und Drucker, mit Bewertung und Begründung. „Übernehmen“ ordnet das Profil zu; ein Systemprofil wird dabei gleich importiert.
- Passt nichts gut, kommt ein Tipp, z. B. FOGRA52 von eci.org oder ein eigenes Profil messen.
- Wird ein Profil entfernt, verlieren die Materialien diese Zuordnung automatisch.
- Bewusst nicht drin: ein Profil per Testchart erstellen; Materialien in der Kommandozeile (gedruckt wird weiter mit dem Druckerprofil aus der Verwaltung).
- install.sh nimmt optional argyll in die apt-Pakete auf (sonst gibt es unter Linux kein Messgerät).
### Material im Druckdialog
- Wählst du ein Material, werden Profil und Intent gesetzt, und du siehst den ΔE-Wert vom Papierweiß zum Profil. Änderst du das Profil von Hand, wird das Material wieder abgewählt.
### Material in der CMYK-Umwandlung
- Das Material setzt Zielprofil und Intent. Die Methode wird nach der Datei empfohlen: Ist die Datei schon für dieses Profil angelegt, bleibt CMYK. Ist sie für etwas anderes angelegt (z. B. FOGRA39), wird alles neu separiert, mit diesem Quellprofil, wenn es installiert ist. Die Farbvorschau nimmt das gemessene Papierweiß.
## 1.15.1
### Nutzen (Step & Repeat): Drehung
- Passt das Raster in keiner Lage ganz aufs Blatt, gewinnt jetzt die Lage mit dem kleinsten Überhang. Erst danach zählt „lieber ungedreht“.
- Hochformat-Daten werden damit genauso platziert wie Querformat-Daten.
- Gleich geändert in Schritt 2 und für den Fall, dass ein Nutzen nicht einmal einzeln aufs Blatt passt.
- Passt alles, bleibt es bei „ungedreht“. „Nutzen drehen: 0°“ bzw. „90°“ erzwingt die Drehung weiterhin.

### Papierformate
- Die Maße kommen jetzt immer zuerst vom Drucker, in dieser Reihenfolge: `*PaperDimension`, sonst `<</PageSize[b h]>>` aus der PPD, sonst aus Name oder Anzeigetext (z. B. „8K 270 x 390 mm“) – erst dann die Tabelle.
- Eine Formattabelle (papersizes.py) statt drei. Neu dabei: SRA4, SRA2, SRA0–1, RA-Reihe, A7–A10, ISO-B, C0–C10. Die bisherigen Werte sind gleich geblieben.
- Komma statt Punkt in der PPD wird erkannt: Die Maße werden trotzdem übernommen, gemeldet wird es auch.
- Fehlt der bedruckbare Bereich, nimmt Passermark die Ränder, die der Drucker bei seinen anderen Formaten hat. Bei randlosen Formaten ist es das ganze Blatt.
- Die Warnung im Druckdialog nennt die Ursache und gibt die fertigen PPD-Zeilen mit richtigen pt-Werten aus.
- IPP- und Windows-Drucker greifen auf Name und Tabelle zurück, wenn der Treiber nichts oder 0 × 0 meldet.
- `caps --json` zeigt neu, woher jedes Format seine Maße hat, und eventuelle PPD-Fehler.

### Als PDF speichern
- Bei „Wie Dokument“ kommt keine falsche A4-Warnung mehr. SRA4 und SRA2 sind jetzt auch in der Liste.

### Lesbare JSONs
- Presets speichern nur noch, was vom Standard abweicht. Ein Broschüren-Preset ist dann z. B. nur `{"handling": "booklet", "sheet": "A3"}`.
- Im Menü der Preset-Zeile gibt es den Haken „Alle Einstellungen speichern“. Der gilt für alle Dialoge.
- `passermark-cli tidy datei.json` kürzt bestehende Presets und Abläufe. Mit `--print` zeigt es nur an, mit `--full` schreibt es ein Preset wieder komplett.
- Zwei Sachen kürzt tidy bewusst nicht: Ablauf-Schritte mit `preset` (ein Standardwert dort kann das Preset absichtlich überschreiben) und `layout` im Druckschritt (fehlende Werte dort kommen aus der Admin-Einstellung, nicht vom Programmstandard).

## 1.15.0
### Drop-Ordner: passermark-cli serve (Watcher)
- `passermark-cli serve` überwacht Ordner und schickt jede Datei durch den zugeordneten Ablauf. Die Zuordnung steht in `watch.json` (genommen wird `--config`, sonst die eigene, sonst die für alle).
- Nach der Verarbeitung landet das Ergebnis in `output/`, das Original in `processed/`; bei Fehlern kommt das Original nach `failed/` mit einer `.log` daneben. Jede dieser Einstellungen geht auch auf `""` (kein Ergebnis behalten bzw. Original löschen). Ein Ablauf, der nur druckt, behält standardmäßig kein Ergebnis.
- Zuverlässig: Eine Datei wird erst genommen, wenn sie `settle` Sekunden unverändert ist; halb kopierte Dateien (`.part`, `.tmp`) werden nie angefasst. Jede Datei wird zuerst nach `.passermark/` verschoben – zwei Watcher auf demselben Ordner verarbeiten nie dieselbe Datei doppelt, und nach einem Absturz kommen liegengebliebene Dateien beim nächsten Start zurück. Ergebnisse landen nie zurück im Eingangsordner und werden nie überschrieben (`-1`, `-2` …).
- Optionen: `--check`, `--once` (Fehlercode 1, wenn eine Datei fehlschlägt), `--json`, `--quiet`, `--log`.
- Als Dienst: `linux/passermark-watch.service` mit einem eigenen Benutzer ohne Rechte (die Schritte stehen in der Datei); für Windows `windows/watch-task.ps1`, das eine Aufgabe beim Systemstart anlegt.

### Ablauf-Ordner: ablaeufe → workflows
- Der Ordner heißt jetzt `workflows`; ein alter `ablaeufe`-Ordner wird beim ersten Aufruf automatisch umbenannt. Fehlen dafür die Rechte, liest Passermark den alten Ordner einfach weiter.
- **Gemeinsame Ablauf-Ordner:** Neu in der Verwaltung unter Allgemein → „Weitere Ablauf-Ordner“, z. B. eine Netzwerkfreigabe. Reihenfolge: eigene → gemeinsame → für alle; der erste Ablauf mit dem Namen gilt. Wer dort Abläufe ablegen darf, regeln die Ordnerrechte (z. B. eine Gruppe mit Schreibrecht) – Admin-Rechte braucht dafür niemand. `workflows --dirs` zeigt, aus welchem Ordner (user / shared / system) ein Ablauf kommt.

### Druckschritt
- **`"paper": "auto"`:** Bei Seitenhandhabung Größe nimmt der Druckschritt das Papier passend zur Seite, bei Broschüre für zwei Seiten nebeneinander (A5 → A4). Gibt es beim Drucker kein passendes Papier, kommt ein Fehler mit den vorhandenen Formaten; bei Nutzen oder Poster einen klaren Fehler – dort muss das Papier angegeben werden. Leeres `paper` funktioniert wie bisher (Standardpapier).

### Nebenbei behoben
- Seitenangaben außerhalb des Dokuments (z. B. `pages: "1-2"` bei einer einseitigen PDF) liefern jetzt „Seite 2 gibt es nicht …“ statt „list index out of range“.

## 1.14.2
### Datei → Eigenschaften … (Strg+D)
- Fünf Reiter:
  - **Datei:** Name, Ordner („Ordner öffnen“, „Pfad kopieren“), Größe, geändert am, Status (gespeichert / geändert / nur im Arbeitsspeicher / Zwischenspeicher). Bei zusammengeführten, umgewandelten oder aus Bildern erzeugten Dokumenten steht „Entstanden aus:“ mit den Quelldateien, bei Ergebnissen „Ergebnis aus …“.
  - **Dokument:** PDF-Version, Titel, Autor, Thema, Stichwörter, Erstellt mit / PDF erzeugt mit, Erstellt am / Geändert am; Verschlüsselung mit Verfahren, erlaubten und gesperrten Rechten; Ausgabeprofil (Output Intent), Ebenen, Formularfelder, Kommentare und Stempel, Lesezeichen, Anhänge, JavaScript, Schnelle Webanzeige.
  - **Seiten:** Tabelle je Seite mit Format, Ausrichtung, Drehung, Endformat und Anschnitt, darüber eine Übersicht der Formate.
  - **Schriften:** Name, Art, eingebettet, Teilmenge, Seiten. Nicht eingebettete Schriften sind gelb hervorgehoben.
  - **Prüfung:** Fehler, Warnungen und Hinweise mit Seiten.
- Das Fenster ist sofort da; die Dokumentangaben werden im Analyse-Prozess gelesen und kommen kurz danach – auch bei großen Dateien hängt das Programm nicht. Bei geänderten Dokumenten wird der aktuelle Stand gezeigt, nicht die Datei auf der Platte. Die Angaben sind dieselben wie bei `passermark-cli inspect`, das jetzt ebenfalls die zusätzlichen Dokumentangaben liefert.

### Anleitung Kommandozeile (Hilfe, Deutsch und Englisch)
- Neue Abschnitte zu Abläufen (mit Ablauf-Ordnern), zum Drucken (mit Finishern), zu `inspect` und zur Schnittstelle für andere Programme; ergänzt sind außerdem die Befehlsübersicht, neue Tipps und das Ausblick-Kapitel (Watcher, geplant für 1.15).
- Alle Beispiele laufen als Tests wirklich mit, inklusive der gezeigten Ablauf-JSONs; nur das Druck-Beispiel wird geprüft und nicht ausgeführt, wenn kein Drucker eingerichtet ist.
- Die Anleitung gibt es derzeit auf Deutsch und Englisch; Ungarisch, Spanisch und Französisch zeigen wie bisher die englische.

## 1.14.1
### Kommandozeile: Drucken
- **Schritt `print` im Ablauf:** Drucker, Papier, Fach, Medium, Duplex (`none` | `long` | `short`), Farbe (`color` | `gray`), Kopien, Sortierung und Seitenbereich – dazu alle Optionen des Druckdialogs (Nutzen, Broschüre, Poster usw.), das Admin-Farbprofil des Druckers und rohe Treiberoptionen direkt. `dry_run` schickt nichts und zeigt nur, was gesendet würde.
- Gedruckt wird auf demselben Weg wie aus dem Druckdialog: mit automatischer Fachwahl und den Windows-Herstellereinstellungen.
- Werte gehen als Treiberwert, als Anzeigename oder als eindeutiges Stück davon; passt etwas nicht, nennt die Fehlermeldung alle möglichen Werte.
- Das PDF bleibt nach dem Druck unverändert – danach weiterarbeiten, speichern oder mit anderen Einstellungen nochmal drucken. Ohne `output` wird nur gedruckt.
- **Neue Befehle:** `printers` (Drucker mit Status und Standarddrucker) und `caps <drucker>` (alle Treiberoptionen mit Auswahl, Papierformate und welche Option für Papier, Fach, Medium, Duplex, Farbe, Ausgabefach und die Finisher – Heften, Lochen, Falzen, Sattel, Schneiden, Versatz – zuständig ist).
- Intern: Die Drucksitzung liegt jetzt ohne Qt in `pdfdruck/session.py`, damit die CLI sie nutzen kann; das Programm bekommt sie wie bisher über `gui/common.py`.
- Testpaket: Die Abläufe 30 und 31 sind Probeläufe (`dry_run`) und laufen bei „alle testen“ mit; im eigenen Ordner `ablaeufe-echt-drucken/` liegen zwei Abläufe, die wirklich drucken (laufen nicht automatisch mit).

## 1.14.0
### Kommandozeile: Abläufe
- **Mehrere Aufträge hintereinander als versionierte JSON-Datei** („Ablauf", Formatversion 1): Die Schritte laufen hintereinander, jeder arbeitet mit dem Ergebnis des vorigen. Die Ausgabe wird nur geschrieben, wenn alles geklappt hat.
- **Neue Befehle:** `run` (Ablauf ausführen, auch mit mehreren Eingaben – Bilder und Office-Dateien werden vorher umgewandelt und mit den PDFs zusammengeführt), `check` (prüfen ohne Ausführen, alle Fehler auf einmal), `schema` (JSON-Schema der Ablauf-Datei oder eines Auftrags), `inspect` (Dokument-Informationen: Seiten, Formate, Endformat/Anschnitt, Prüfbefunde – mit `--check`), `version --json` (Version, API- und Formatversion, verfügbare Aufträge).
- **Variablen** im Ausgabepfad: `${…}` von `--var`; eingebaut sind `${input}`, `${dir}`, `${stem}`, `${date}` und `${workflow_dir}`.
- **Tippfehler sind Fehler:** unbekannte Einstellungen und falsche Typen werden gemeldet, nichts fällt still auf einen Standardwert zurück.
- **Für Zusatzprogramme:** feste JSON-Ereignisse (`start` → `step` → `progress` → `step_done` → `done`) und feste Fehlercodes (`usage`, `not_found`, `invalid`, `failed`, `cancelled`) mit Schritt und Auftrag; API- und Formatversion stehen in der Ausgabe von `version --json`. Die Schnittstelle ist in [docs/cli-api.md](docs/cli-api.md) beschrieben (Englisch, mit deutscher Kurzfassung) – der verbindliche Vertrag für Zusatzprogramme, aus allen READMEs verlinkt.

## 1.13.2
### Druckdialog: Vorschau im Hintergrund
- **Vorschau ohne Warten:** Der Bogen wird jetzt im Render-Prozess montiert und gezeichnet – das Fenster wartet nicht mehr darauf. Mit einer großen Datei braucht die Vorschau im Hauptfenster 0,001 s statt vorher bis zu 6 s Hänger. Wird etwas geändert, während noch gerechnet wird, wird nur der neueste Stand fertig gezeichnet.
- Die Wartezeit bleibt: Fertig ist die Vorschau trotzdem erst nach 2–5 s, weil die Seite selbst so lange zum Zeichnen braucht. Das Fenster bleibt dabei aber bedienbar.
- **Mehrfach-Nutzen (z. B. Step & Repeat):** Die Seite wird nur einmal gerendert statt für jeden Nutzen neu – etwa doppelt so schnell. Das Bild weicht minimal ab, weil es ein Rasterbild ist; nur bei sehr feinen Mustern sieht man leichtes Moiré. Gedruckt wird weiterhin aus dem Original.
- **Ohne Mehrfach-Nutzen** ist die Vorschau pixelgleich zu vorher (verglichen für Einzelseiten, 9 auf 1, Broschüre, Druckbögen und Duplex).
- **Endformat/Anschnitt** kommt jetzt aus den Seitendaten, ohne die Seiten zu laden – die Werte sind gleich wie vorher.
- **Bogenübersicht** wird ebenfalls im Hintergrund gerechnet.
- **Noch im Hauptfenster:** „Broschüre als Druckbögen“ braucht beim Umstellen noch ca. 0,9 s; das Erzeugen der Druckbögen ist nicht ausgelagert.
- **Seitenansicht:** Große Seitenbilder werden beim Zoomen sofort grob skaliert, das saubere Bild kommt im Hintergrund nach. Die Obergrenze fürs Seitenbild bleibt unverändert bei 16 Megapixeln.

### Zusammenführen unter Windows
- **Ein Fenster:** Kommen mehrere Dateien gleichzeitig an, landen alle im selben Fenster. Mit 12 gleichzeitig gestarteten Aufrufen getestet: 1 Fenster, 12 Dateien, nach Namen sortiert.
- **Neue Knöpfe:** „Ordner hinzufügen …“, Nach oben/unten und „Nach Name sortieren“. Dateien lassen auch hineinziehen; angezeigt wird, wie viele drin sind.
- **Für viele Pläne:** Am besten „Senden an → Passermark – zusammenführen“ – das übergibt alle Dateien auf einmal und wird beim ersten Start einmalig angelegt. Alternativ im Fenster gleich den ganzen Ordner hinzufügen.
- **Seitenleiste:** Markierte Seiten lassen sich verschieben. Der gelbe Balken zeigt, wo sie landen; am Rand scrollt die Leiste automatisch weiter.

## 1.13.1
### Geschwindigkeits-Fix
- Kleinere Geschwindigkeitsverbesserungen in der neuen Ansicht (Rendering).

## 1.13.0
### Schnellere Ansicht (Render-Überarbeitung)
- **Rendern im eigenen Prozess:** Seiten werden von einem Hintergrundprozess gerendert (`passermark-cli render-server`); die Oberfläche wartet nie mehr darauf. Es ist immer nur eine Anfrage unterwegs – beim schnellen Blättern stauen sich keine veralteten. Stürzt der Prozess ab, startet er neu; geht er gar nicht (oder ist das PDF passwortgeschützt), rendert die Ansicht wie früher im Programm selbst.
- **Ein Seitenbild je Seite:** jede Seite wird einmal in etwa doppelter Ansichtsgröße gerendert; Zoomstufen bis dahin und die Miniaturen werden daraus nur skaliert. Die Bilder einer Seite werden also nur einmal entpackt – statt je Zoomstufe und je Miniatur.
- **Starkes Zoomen rendert nur den sichtbaren Ausschnitt,** pixelgenau auch bei gedrehter Ansicht. Bei 400 % ist die Seite kurz unscharf, dann scharf (vorher hochgezogen und unscharf).
- **Über dieselbe Datei speichern geht jetzt auch unter Windows:** die Datei wird in den Speicher gelesen und bleibt frei.
- **Bearbeiten:** beim Ziehen läuft das Objekt halbdurchsichtig mit; nach dem Übernehmen bleiben die alten Bilder als Platzhalter stehen und werden im Hintergrund erneuert, die bearbeitete Seite zuerst. Vorher wurde alles weiß und alle Miniaturen wurden im Hauptfenster neu gerendert.
- **Die automatische Prüfung liest unveränderte Dateien direkt** – beim Öffnen entfällt das Neuspeichern im Hauptfenster.
- Fehler eingrenzen: mit `PASSERMARK_RENDER=local` läuft alles wie vorher – damit lässt sich schnell klären, ob es am neuen Render-Prozess liegt.
- Bekanntes Restproblem: das Loslassen beim Bearbeiten dauert bei schweren Seiten noch ca. 1 s (die Sicherheitsprüfung vergleicht die Seite vorher und nachher). Ein Element, das auf mehreren Seiten verwendet wird, kann sich durch eine Änderung überall ändern – darum werden nach dem Bearbeiten alle Seiten im Hintergrund neu gerendert, die bearbeitete zuerst.

## 1.12.6
### Vorabprüfung (Preflight)
- Kleine Anpassungen an „Dateigröße reduzieren“ (`shrink`) und den Preflight-Prüfungen; Übersetzungen vervollständigt; CLI-Handbuch (DE/EN) aktualisiert.

## 1.12.5
### Lizenzen
- Installer und AppImage enthalten jetzt alle Drittanbieter-Lizenzhinweise (Python-Pakete, Qt LGPL-3.0, Ghostscript AGPL-3.0 mit Quellcode-Verweis, mitgelieferte Systembibliotheken), einsehbar über den neuen Menüeintrag Hilfe → Lizenzen.
- READMEs: neuer Abschnitt zu Drittanbieter-Lizenzen, Quellcode auf Anfrage erhältlich.
### Dokumentation
- Das CLI-Handbuch (DE/EN) wurde um `shrink` und `flatten_softmask` ergänzt.

## 1.12.4
### Dateigröße reduzieren (neu)
- Erreichbar über den Reiter „Dateigröße“ oder Dokument → „Dateigröße reduzieren …“, auch bei Dateien, die nicht als zu groß markiert sind.
- Jede Maßnahme ist einzeln ein- und ausschaltbar:
  - **Verlustfrei, standardmäßig aktiv:** Neuschreiben (entfernt alte gespeicherte Versionen), ungenutzte Ressourcen entfernen, Duplikate zusammenführen (Schriften, Bilder, ICC-Profile), Bearbeitungsdaten und Vorschaubilder entfernen, Bilder verlustfrei neu komprimieren (entfernt auch ZIP um JPEG, wenn kleiner).
  - **Standardmäßig deaktiviert:** 16 → 8 Bit, Anhänge entfernen, Inhalt verborgener Ebenen entfernen.
  - **Optionales Herunterrechnen:** auf 300/240/150/100 dpi mit Schwellwert und JPEG-Qualität, gemessen an der größten Platzierung. Soft Masks werden mitskaliert.
- Das Ergebnis öffnet sich in einem neuen Fenster, das Original bleibt unverändert. Ist das Ergebnis nicht kleiner, bleibt die Datei, wie sie ist.
- CLI: `passermark-cli shrink in.pdf out.pdf [--set downsample=true --set target_dpi=150 …]`
- Beispiel: Eine 34-MB-Datei mit 90-mal eingebettetem, identischem CMYK-Profil schrumpfte auf 0,5 MB, pixelidentisch.

## 1.12.3
### Vorabprüfung (Preflight)
- **Neuer Reiter „Dateigröße“:** zeigt, wohin die Bytes gehen: Bilder, Schriften, Farbprofile, Illustrator-/Photoshop-Bearbeitungsdaten, Vorschaubilder, Anhänge, Seiteninhalt.
  - Listet außerdem alte gespeicherte Versionen, Duplikate und die größten Bilder mit ihrer effektiven dpi-Zahl auf.
  - Warnt vor sehr großen Dateien (mehr als 20 MB je A4-Fläche) und großen Duplikaten.

## 1.12.2
### Vorabprüfung (Preflight)
- **Transparente Farbverläufe (Soft Mask im Muster):** werden erkannt und sind reparierbar. Manche RIPs/Plotter drucken sie als schwarze Fläche, die die darunterliegenden Bilder verdeckt. Die neue Reparatur „Transparente Farbverläufe als Bilder umwandeln (300 dpi)“ rendert nur die betroffenen Verläufe, zusammen mit dem darunter Liegenden, als deckendes Bild. Text und Vektoren darüber bleiben erhalten. Kein Ghostscript nötig.
- **HDR-Fotos (Gain Map):** ein Handy-HDR-Foto, das mit beiden Bildern geöffnet wurde, wird jetzt von der Prüfung erkannt. Reparatur: „HDR-Hilfsseiten entfernen …“, mit wählbarer Größe und optionaler Gain-Map-Zusammenführung.
- **Neuer Reiter „Bilder & Farben“:**
  - Farbraum je Bild und Seite (RGB, CMYK, Grau, Schmuckfarben), inklusive exaktem ICC-Profilnamen und Ausgabe-Farbraum (Output Intent).
  - Effektive Auflösung je Platzierung, auch bei mehrfach verwendeten Bildern oder Bildern in Formularen (XObjects).
  - Empfohlene Maximalgröße bei 300 und 150 dpi, plus maximale Skalierung je Seite.
  - Warnungen bei niedriger Auflösung, Hinweise zu RGB-Inhalten und Schmuckfarben.

## 1.12.1
- **Bearbeiten: mehrere Objekte und Zeilen auf einmal.** „Skalieren / Verschieben …“, „Objekt
  löschen“, „Übernehmen“ (Schrift und Größe) und „Zeile löschen“ wirken jetzt auf alle gewählten
  Objekte bzw. Zeilen, nicht mehr nur auf eine. Bei mehreren gewählten Zeilen ist das Textfeld
  gesperrt – Text ändern geht nur bei einer Zeile
- **Bearbeiten: Farbe ändern.** Neuer Knopf „Farbe …“ für Textzeilen und Vektorobjekte, wahlweise
  CMYK (Standard, für den Druck) oder RGB; bei Vektoren Fläche und Kontur getrennt wählbar.
  Schwarz 0/0/0/100 bleibt reines Schwarz. Die Farbe wird direkt im Seiteninhalt gesetzt – alles
  außerhalb der Auswahl bleibt unverändert, auch Objekte, die ihre Farbe nur übernommen haben
- **Bearbeiten: Übersicht.** Die Reiter zeigen die Anzahl („Text (12)“, „Objekte (40)“); im Reiter
  „Objekte“ lässt sich nach Vektoren oder Bildern filtern, mit Anzahl je Art. Bei aktivem Filter
  wählt ein Klick auf die Seite nur diese Art
- **HDR-Fotos vom Handy (iPhone, Android) werden erkannt.** Solche JPGs enthalten neben dem Foto
  eine graue Helligkeitskarte für HDR-Bildschirme. Bisher wurde daraus eine zweite Seite in anderer
  Größe – am Plotter mit falschen Farben. Jetzt erscheint beim Öffnen ein Hinweis; „Reparieren“
  ergibt eine Seite mit dem unveränderten Foto, Größe wählbar (wie das Zusatzbild oder wie im Foto
  hinterlegt). Die Helligkeitskarte lässt sich optional einrechnen. Ohne Rückfrage (Kommandozeile,
  Direktdruck) wird automatisch repariert
- **Behoben: Kreistext-Schriftgröße.** Nach dem Ändern zeigte die Liste weiter die alte Größe, jede
  weitere Änderung vergrößerte erneut (24 → 36 → 54 pt). Jetzt wird die tatsächliche Größe angezeigt;
  kurze Bögen mit wenigen Buchstaben werden ebenfalls als Pfadtext erkannt. „Übernehmen“ ohne
  Änderung lässt die Seite unangetastet
- **Behoben: Z-Ordnung.** „Eins nach vorn“ beim obersten Objekt meldete fälschlich „Struktur der Seite
  nicht erkannt“ – jetzt bleibt einfach alles, wie es ist
- **Behoben: Text mit der Maus ziehen** brach bei manchen PDFs (z. B. aus Chrome) mit einer
  Fehlermeldung ab
- Übersetzungen für die Nutzen-Anordnung im Druckdialog ergänzt (Englisch, Ungarisch, Spanisch,
  Französisch)

## 1.11.3
- **VDP-Dialog aufgehübscht.** Variable Daten bekam das gleiche Gesicht wie der Druckdialog: vier
  nummerierte, einklappbare Abschnitte (Felder, Daten, Nummerierung, Ausgabe) plus oben eine
  zugeklappte „Anleitung“. Feld-Erklärungen stehen jetzt als Tooltip am Feld und erscheinen nur
  mit dem neuen Schalter „Hilfetexte anzeigen“ unter dem Feld. Der veraltete Ausgabe-Hinweis
  zeigt jetzt auf den Druckdialog (Nutzen, Reihenfolge „Je Nutzen die nächste Seite“). Das
  CollapsibleSection-Widget liegt zentral in common.py (beide Dialoge nutzen es).
- **Druckdialog ohne Reiter.** Die Moduswahl oben („Was soll gedruckt werden?") führt nun in
  einer einzigen, durchlaufenden Spalte durch den ganzen Dialog: Preset, Modus, Modus-Panel,
  Skalierung („Wie aufs Blatt?"), Schnittmarken, Papier/Ausgabe, Finisher, Farbmanagement. Die
  frühere Reiter-Navigation ist weg.
- **Nutzen (Step & Repeat) ist ein eigener Modus.** „Nutzen" steht im Drehkreuz neben Einzelblätter,
  Mehrere pro Blatt, Broschüre und Poster – mit Erklärtext wie die anderen Modi. Das alte Häkchen
  ersetzt der Modus-Knopf; das Nutzen-Panel erscheint dort, wo auch die anderen Modus-Panels
  liegen.
- **„Wie aufs Blatt?"** Skalierung und Ausrichtung sind jetzt eine Gruppe: Einpassen/Originalgröße/
  Verkleinern/Eigene, Drehung, automatisches Drehen, Zentrieren, Ränder. Die Skalierungswahl
  (Anpassen/Tatsächlich/…) ist in jedem Druckmodus sichtbar und wirksam: Anpassen = Modus-Standard,
  Originalgröße/Verkleinern/Benutzerdefiniert überschreiben die Modus-Skalierung – die Modus-Felder
  (Kachel-Skalierung, Nutzen-Maßstab, Poster) bleiben daneben erhalten.
- **Spiegeln und Treiber einklappbar.** Beide Abschnitte bleiben mit deutlich sichtbarem Titel
  erhalten und lassen sich erst bei Bedarf aufklappen – alle Optionen unverändert.
- **Broschüre: „Standard" zuerst.** Die klassische Sattelheftung („alle Bögen ineinander, einmal
  falzen") führt die Bindeart-Liste jetzt unter dem klaren Namen „Standard" – der Spinner
  „Bögen je Lage" erscheint nur noch bei „Gruppierte Lagen" und kann keine scheinbar
  wirkungslose Einstellung mehr nahelegen.
- **Einheitliche einklappbare Abschnitte.** Jeder Block der neuen Spalte – Preset, Moduswahl
  („Was soll gedruckt werden?"), „Wie aufs Blatt?", Schnittmarken, Papier/Ausgabe, Finisher,
  Farbmanagement, Spiegeln, Treiber – hat dieselbe einklappbare Überschrift in gleicher Größe.
  Die Modi-Knöpfe liegen untereinander, alle Beschriftungen bleiben lesbar; das Modus-Panel
  schrumpft auf den sichtbaren Modus (kein Leerraum mehr). Aus dem Nutzen-Modus lässt sich
  jederzeit in jeden anderen Modus wechseln.
- **Übersetzungen:** 26 neue/nachgepflegte Meldungen je Sprache (EN/DE/ES/FR/HU); fehlende
  1.11.1-Strings in den Meldungskatalogen ES/FR/HU/EN wurden nachgepflegt. Alte Presets bleiben
  voll kompatibel (handling „size"/„multiple"/„sr" laden weiterhin).

## 1.11.2
- **Schritt 2: Nutzen erneut montieren.** Der fertig montierte Nutzen-Bogen (Schritt 1) wird ein zweites
  Mal auf ein frei wählbares Zielformat gesetzt (Geräteformate oder eigene Maße in mm) – zeilenweise,
  immer mittig, inhaltlich unverändert; das Ergebnis lässt sich per Button als neues Dokument ausgeben
  (neuer Reiter), die Vorschau zeigt es wie bei Schritt 1 und der Dialog schließt danach. Drehung und
  Ausrichtung aus Schritt 1 gelten auch für Schritt 2. Raster: 0 × 0 = automatisch (so oft wie möglich).
- **Vorhandene Schnittmarken verwenden.** Bei Dokumenten mit Endformat (TrimBox) zeigen die Außenseiten
  des Nutzenblocks den echten Dokumentrand – vorhandene Schnittmarken bleiben sichtbar; eigene Marken
  bleiben wie gehabt per Häkchen zuschaltbar.
- **Raster exakt montieren.** Ein definiertes Raster (z. B. 3 × 3) bleibt in Schritt 1 und Schritt 2 immer
  exakt – passt es nicht aufs Blatt, wird symmetrisch am Rand beschnitten und gewarnt, nie abgebrochen.
- **Zielformat randlos geplant:** z. B. passen zwei A4-Bögen aus Schritt 1 sauber auf ein A3.
- Schritt-1-Druckpfad und Ausrichtung unverändert.

## 1.11.1
- **Sonderformate: nur noch „Als PDF speichern“.** Selbst angelegte Formate werden nicht mehr an Drucker
  gesendet – Windows-Treiber und Spooler nehmen Sondergrößen oft nicht an (leere Blätter, Abbrüche);
  bei „Als PDF speichern“ (★) bleiben sie voll nutzbar
- **Beschneiden: zwei neue Modi.** „Kanten abschneiden“: die Seite ohne Zielformat an allen vier Seiten
  in mm beschneiden; „Weißraum entfernen“: erkennt den sichtbaren Inhalt (inkl. JPEG-Rauschen), das neue
  Seitenformat ergibt sich aus dem Inhaltsrahmen ± Rand (auch negativ), der Inhalt bleibt 1:1 (nur verschoben)

## 1.11.0
- **Variable Daten – Fenster (Seitengruppen).** Bei Vorlagen mit mehreren Seiten gehört jedes Feld zu einem
  Fenster (z. B. „Vorderseiten (Name), Rückseiten (QR-Code)“); Fenster lassen sich anlegen, umbenennen und
  entfernen – ihre Felder wandern dann ins erste Fenster. Seitenauswahl je Fenster: alle Seiten, ungerade
  (Vorderseiten), gerade (Rückseiten) oder Bereiche („1,3-5 oder ungerade 1-50“); ohne eigene Auswahl gilt
  die Grundschicht „alle Seiten“. Datensatz-Verteilung „Bogen für Bogen“ (erst alle Seiten mit Datensatz 1)
  oder „Seite für Seite“ (erst Seite 1 mit allen Datensätzen); Anzeige „{0} Datensätze → {1} Seiten“ und
  Warnung „– {0} Seiten ohne Fenster!“
- **VDP-Vorschau:** Endformat grün, Anschnitt rot; einstellbarer Innenrahmen (Hilfslinie) zwischen Endformat und Anschnitt
- **Seitenanzeige „aktuell / gesamt“** in der Werkzeugleiste; Seitenzahl eintippen und Enter springt direkt zur Seite
- **Lineale, Messen und Endformat-Anzeige dauerhaft in der Haupt-Werkzeugleiste** – in jedem Arbeitsbereich,
  nicht mehr nur unter „Anzeigen & Drucken“
- **Endformat und Anschnitt in der Hauptansicht:** innere Grenze (Endformat) grün statt rot, Anschnitt als
  dezente rote Punktlinie statt roter Vollfläche
- **Messen mit Einrasten:** Steuerung (Strg) gedrückt halten und das Fadenkreuz rastet magnetisch an Schnitt-
  und Innenlinien (Seitenrand, Endformat, Anschnitt) sowie an Bildkanten und Vektorlinien ein – nie an Text.
  Das Vorschau-Fadenkreuz bleibt an der Kante kleben, bis die Maus deutlich weiterzieht; Umschalt sperrt
  weiterhin waagrecht/senkrecht/45°

## 1.10.7
- **CutContour: Grundformen ohne Berechnung.** Neue Lage „Auf das Endformat (ohne Berechnung)“: Rechteck,
  abgerundetes Rechteck, Kreis … werden direkt aufs Endformat (TrimBox, sonst die Seite) gelegt – kein Rendern,
  keine Motiv-Erkennung, keine Arbeitsprozesse, in Sekundenbruchteilen. Abstand, Größe, Versatz und Ziehen mit der
  Maus gelten wie bisher. Gerechnet wird nur noch bei „Kontur“ oder wenn die Form ums Motiv bzw. je Objekt gelegt
  wird. Kommandozeile: `--set fit=trim`
- **Standard in CutContour:** Rechteck auf das Endformat (solange keine eigenen zuletzt verwendeten Einstellungen
  gespeichert sind)

## 1.10.6
- **Fix Windows: CutContour blieb bei 0 % hängen** (seit 1.10.5). Die Umstellung der Kommandozeilen-Ausgabe auf
  UTF-8 ist wieder entfernt; der Fix für „Seiten teilen“ bleibt (Fortschrittsmeldungen als reines ASCII)
- CutContour: kein Fehler mehr, wenn beim Schließen des Fensters noch eine Vorschau-Berechnung nachkommt
  („expected LP_struct_fpdf_document_t … NoneType“)

## 1.10.5
- **Fix Windows:** „Seiten teilen“ (und jeder Auftrag, dessen Meldung Zeichen wie „→“ enthält) brach mit
  `UnicodeEncodeError … cp1252` ab. Die Kommandozeile stellt ihre Ausgabe jetzt selbst auf UTF-8 um, die
  Fortschrittsmeldungen an die Oberfläche sind reines ASCII
- `SECURITY.md`, `CONTRIBUTING.md` und GitHub-Vorlagen für Fehlermeldungen und Vorschläge im Paket

## 1.10.4
- README zweisprachig: `README.md` (Englisch) und `README.de.md` (Deutsch), auf aktuellem Stand (Seiten teilen,
  Variable Daten, Daten erfassen, alle Aufträge der Kommandozeile) und mit einem Hinweis zum Projektstatus
- Beispiel-Konfiguration `data/defaults.example.json` mit neutralen Druckernamen

## 1.10.3
- **Seiten teilen per Rechtsklick:** Seiten in der Seitenleiste markieren → Rechtsklick → **Teilen** →
  „Senkrecht halbieren“ / „Waagrecht halbieren“ – sofort, nur die markierten Seiten, keine Vergleichsseite nötig.
  „Raster / weitere Optionen …“ öffnet den Dialog mit der Auswahl voreingestellt

## 1.10.2
- **Variable Daten – Vorder- und Rückseite:** neu „Seiten je Datensatz“ (unter 2.): 2 = Seite 1+2 → Datensatz 1,
  3+4 → Datensatz 2 … – egal ob die Vorlage 2 Seiten hat oder schon alle Karten (z. B. 200 Seiten für 100
  Visitenkarten). Felder „Nur auf diesen Seiten“ kennen jetzt **ungerade** und **gerade**, auch kombiniert mit
  Bereichen („ungerade 1-50“). Beispiel 7: Visitenkarte mit Name vorne und QR-Visitenkarte hinten
- **Weitere Variablen:** {{datum}}, {{zeit}}, {{jahr}}, {{monat}}, {{tag}}, {{wochentag}}, {{kw}}, {{datum_iso}},
  {{datum:FORMAT}}, {{seite}}, {{seiten}}, {{vorlagenseite}}, {{datensatz}}, {{datensaetze}}, {{datei}},
  {{zufall}}, {{zufall:N}}, {{code:N}}, {{uuid}}. Knopf **?** neben dem Inhalt zeigt alle mit Beispielwert,
  Doppelklick fügt ein. CSV-Spalten gleichen Namens gehen vor
- Doppelklick auf eine Spalte **ersetzt** ein unverändertes {{nr}} statt es davor stehen zu lassen
- **Seiten teilen** (Seiten → Seiten teilen …, Arbeitsbereich Bearbeiten): senkrecht/waagrecht halbieren oder
  Raster, alle/diese/ausgewählte Seiten oder Bereich, nur Doppelseiten, Reihenfolge rechts→links; mit Vorschau der
  Schnittlinien. **Doppelseiten teilen** mit einem Klick für falsch exportierte Broschüren. Verlustfrei (Inhalt wird
  nicht kopiert oder gerastert), gedrehte Seiten so, wie man sie sieht; mit Endformat wird darin geteilt und der
  Anschnitt bleibt außen. Kommandozeile: Auftrag `split`
- **Seitenleiste:** die Miniaturen drehen mit „Ansicht links/rechts drehen“ mit
- **Behoben: Öffnen von außen landete in einem gesperrten Fenster** (Windows, Rechtsklick/Doppelklick, während
  in einem Fenster ein Werkzeug offen ist) – jetzt eigenes Fenster. Ursache: Öffnen im leeren Startfenster ließ
  einen unsichtbaren leeren Reiter zurück; das leere Fenster wird jetzt selbst verwendet. Ergebnisse aus einem
  gesperrten Fenster öffnen sich ebenfalls in einem eigenen Fenster

## 1.10.1
- **Eigene CSV mit anderen Spaltennamen direkt verwenden:** Variable Daten → CSV öffnen erkennt, wozu die Tabelle
  passt („Die Tabelle passt zu: QR – Visitenkarte“), **Passendes Feld anlegen** legt den QR-Code mit dieser Art an.
  Die Spalten werden automatisch zugeordnet – auch englische, ungarische, spanische, französische Namen und die
  Kopfzeilen der Kontakt-Exporte von **Outlook, Google und Thunderbird**. Die CSV bleibt unverändert
- **Spalten zuordnen …** beim QR-Feld mit Art: je Angabe die Spalte wählen, „leer lassen“ oder automatisch; mit
  Vorschau des fertigen Inhalts. Unter der Art steht, was woher kommt und was fehlt. Die Zuordnung wird im Preset
  gespeichert (`qr_map`) und gilt auch auf der Kommandozeile
- Daten erfassen: eine fremd benannte CSV bekommt keine doppelten Spalten mehr; die Kopfzeile zeigt die Zuordnung
  („First Name → Vorname“). `datencheck` erkennt fremde Spaltennamen ebenso
- Beispielordner: `kontakte-outlook.csv` (so sieht ein Outlook-Export aus); Anleitung um „Eigene CSV mit anderen
  Spaltennamen“ ergänzt

## 1.10.0
- **Daten erfassen** (Arbeitsbereich Variable Daten, Menü Dokument-Manipulation, oder im Dialog Variable Daten
  unter 2.): die Datentabelle direkt in Passermark anlegen. Je Art die passenden Spalten – **QR-Visitenkarte
  (vCard), WLAN-Zugang, E-Mail, Webadresse, Anruf, SMS, Termin, Standort**, freier QR-Text, **Code 128**,
  **EAN-13**, Text mit eigenen Spalten. Jede Zeile wird sofort geprüft (Pflichtangaben, EAN-Prüfziffer, Umlaute im
  Code 128, Datum …), rechts der fertige Code der gewählten Zeile. Einfügen aus Excel mit Strg+V, Zeilen
  duplizieren, Spalte mit Nummernreihe füllen (legt auch die Zeilen an), eigene Spalten. Speichern als CSV
  (UTF-8 mit BOM, Semikolon – Excel liest Umlaute richtig)
- **„In Variable Daten verwenden“** übernimmt die Tabelle als Datenquelle und legt das passende Feld an
- **QR-Feld „Art des QR-Codes“:** Inhalt wie eingegeben oder aus den Tabellenspalten zusammengesetzt (vCard,
  WLAN, mailto, tel, SMS, Termin, geo). Die CSV bleibt lesbar; den Code-Inhalt baut Passermark beim Erzeugen
- **Ruhezone:** QR-Code und Code 128 haben jetzt einen weißen Rand im Feld (abschaltbar). Ohne ihn waren Codes
  nahe an anderem Inhalt schlecht lesbar. *Bestehende Presets: der QR-Code wird dadurch etwas kleiner im Feld*
- **EAN-13 mit 13 Ziffern und falscher Prüfziffer ist jetzt ein Fehler** (mit der richtigen Nummer in der
  Meldung) – vorher wurde die letzte Ziffer still ersetzt
- Kommandozeile: `datenarten`, `datenvorlage <art> [datei.csv]`, `datencheck <datei.csv> [art]` (Rückgabe 1 bei
  Problemen); im Preset `qr_type` je QR-Feld
- Beispiele 5 (Visitenkarte aus Kontaktliste) und 6 (WLAN-Zugang); Anleitung „Variable Daten“ mit neuem
  Abschnitt „Daten erfassen“, CLI-Anleitung ergänzt
- Tests lesen die erzeugten Codes jetzt wirklich zurück: QR und EAN-13 mit OpenCV (wenn installiert), Code 128
  mit eigenem Leser samt Prüfsumme
- Behoben: Variable Daten nahm ohne Auswahl der Verteilung „je Datensatz das ganze Dokument“ statt „jede Seite
  der nächste Datensatz“

## 1.9.5
- **Beispiele für Variable Daten im Programm:** Vorlage, CSV, 4 Presets (QR mit Nummer, QR aus CSV, Code 128,
  EAN-13) und fertige Ergebnis-PDFs liegen im Programmpaket. *Hilfe → Beispiele für Variable Daten holen …* (auch im
  Arbeitsbereich Variable Daten) kopiert sie nach `~/Passermark-Beispiele/vdp`, trägt die Presets „Beispiel 1“ bis
  „Beispiel 4“ mit vollem CSV-Pfad ein und öffnet die Vorlage
- **Neue Anleitung „Variable Daten“ (PDF)** für Oberfläche und Kommandozeile, mit allen vier Beispielen Schritt für
  Schritt: *Hilfe → Variable Daten – Anleitung (PDF)*
- Kommandozeile: `passermark-cli beispiele [ordner]`; ein relativer `csv_path` im Preset wird auch neben der
  Preset-Datei gesucht
- Anleitung Kommandozeile: VDP-Texte auf den aktuellen Stand (jede Seite der nächste Datensatz, Arbeitsbereich)
- Windows-/Linux-Build: der ganze Ordner `pdfdruck/docs` wird mitgeliefert

## 1.9.4
- **Behoben: Code 128 – Klartextzeile verzerrt.** Die lesbare Zeile unter dem Strichcode wurde mit den Strichen
  auf die Feldgröße gestreckt; jetzt steht sie in der eingestellten Schriftgröße darunter
- Beispielpaket „passermark-vdp-beispiele“: Vorlage, CSV, Presets und fertige PDFs für QR-Code, Code 128 und EAN-13

## 1.9.3
- **Behoben: Variable Daten setzten auf jede Seite dieselben Werte** (Nummer 1, gleicher Name, {{i}} = 1) – ein
  Datensatz galt immer für eine Kopie des *ganzen* Dokuments. Neu und Standard: **jede Seite bekommt den nächsten
  Datensatz** (Seite 1 → Datensatz 1, Seite 2 → 2 …; bei einseitiger Vorlage je Datensatz eine Seite). Die
  bisherige Verteilung gibt es weiter als „Je Datensatz eine Kopie des ganzen Dokuments“ (z. B. Vorder- und
  Rückseite einer Karte). Die Wahl steht jetzt als erste Frage unter „2. Woher kommen die Daten?“
- Ohne CSV ist die Anzahl am Anfang die Seitenzahl des Dokuments; Seite und Datensatz in der Vorschau sind
  gekoppelt (Seite 3 zeigt Datensatz 3)

## 1.9.2
- **Variable Daten verständlicher:** jede Einstellung mit Überschrift und kurzer Erklärung darüber, Gruppen in
  der Reihenfolge der Arbeit (1. Felder, 2. Daten, 3. Nummerierung, 4. Ausgabe), Kurzanleitung oben; Lage/Größe,
  Zählen mit beschrifteten Einzelfeldern (links, oben, Breite, Höhe – erste Nummer, Schrittweite, Stellen);
  Anzeige, wo ein Zähler zum Weiterzählen gerade steht; CSV „Entfernen“
- **Alles zurücksetzen** (Knopf oben): ein Textfeld mit der Nummer, keine CSV, Nummerierung ab 1
- Variable Daten merken sich die letzten Einstellungen nur noch bis zum Programmende – nach einem Neustart
  beginnt der Dialog frisch. Dauerhaft behalten: als Preset speichern
- Neues EAN-13-Feld startet mit einer gültigen Beispielnummer statt mit {{nr}}

## 1.9.1
- **Fenster mit vielen Optionen werden nicht mehr abgeschnitten:** Variable Daten, CutContour, Objekte trennen und
  der Druckdialog haben zwischen Vorschau und Einstellungen einen verschiebbaren Teiler; der Einstellungsbereich
  scrollt senkrecht und – wenn er schmaler als sein Inhalt ist – auch waagrecht. Dasselbe in CMYK/Beschneiden und
  im Admin-Dialog. Dialoge werden nie größer als der Bildschirm geöffnet
- Variable Daten: Knopf „CSV öffnen …“ (war bei schmalem Fenster abgeschnitten – sichtbar blieb nur der
  Speichern-Knopf des Code-Protokolls, jetzt „Speichern unter…“); Enter in einem Eingabefeld startet nicht mehr
  versehentlich „Erzeugen“

## 1.9.0
- **Variable Daten** (Dokument-Manipulation → Variable Daten …, Strg+Umschalt+D; eigener Arbeitsbereich):
  Felder auf die Vorlage legen und mit der Maus platzieren – **Text**, **QR-Code**, **Code 128**, **EAN-13**,
  alles als Vektor. Inhalt als Vorlage: `{{Spalte}}` aus einer CSV-Datei, `{{nr}}` (Nummer), `{{i}}` (laufend).
  Schrift, Größe, Farbe, Ausrichtung, Drehung, nur auf bestimmten Seiten. Vorschau mit echtem Ergebnis für jeden
  Datensatz. Ergebnis als neuer Reiter
- **Nummerierung:** Start, Schrittweite, Stellen (mit Nullen), Vor-/Nachsatz, Prüfziffer (Luhn, GS1/EAN, Mod 11),
  rückwärts für Abreißblöcke, **Weiterzählen** über Aufträge hinweg (Zählername)
- **CSV:** Trennzeichen und Zeichensatz (UTF-8/Windows) werden erkannt; Spalten per Doppelklick einfügen;
  Datensatzbereich; Reihenfolge je Datensatz alle Seiten oder je Seite alle Datensätze
- **Platzhalter `{{…}}` im PDF** (z. B. aus InDesign) werden als Feldposition übernommen, der Platzhaltertext
  entfernt
- **Code-Protokoll** als CSV (Ausgabeseite, Datensatz, alle Werte)
- **Nutzen mit eigenem Datensatz je Nutzen:** Druckdialog → Nutzen → „Je Nutzen die nächste Seite“, Reihenfolge
  Bogen für Bogen oder **Schneiden und Stapeln** (jeder Stapel fortlaufend)
- Kommandozeile: Auftrag `vdp` (Felder am bequemsten als Preset aus dem Programm), `impose` mit `sr_sequence`
  und `sr_stack`; Anleitung mit Fallbeispielen
- Endformat/Anschnitt der Vorlage bleibt bei variablen Daten erhalten (für das Ausschießen danach)
- Neue Abhängigkeit: reportlab (Text, QR- und Barcodes als Vektor) – in Setup und AppImage enthalten

## 1.8.5
- **Sonderformate im Druckdialog:** neben „Papierformat“ der Knopf *Sonderformate …* – Name, Breite × Höhe in mm
  anlegen oder löschen. Die Formate bleiben gespeichert und stehen bei allen Druckern und bei „Als PDF speichern“
  zur Wahl (mit ★). Gespoolt werden sie als Sondergröße: CUPS `PageSize`/`media` = `Custom.BxHmm`, Windows
  benutzerdefiniertes Papier (DMPAPER_USER mit Breite/Länge). Ob ein Gerät das Maß annimmt, entscheidet sein
  Treiber; die Druckränder werden vom Standardformat des Druckers übernommen
- Druck-Presets mit Sonderformat merken sich das Maß (für `passermark-cli impose`: `sheet=custom`)

## 1.8.4
- **Behoben: Absturz-Meldung nach dem Schließen** eines Fensters/Reiters („expected LP_struct_fpdf_document …“ in
  der Seitenanzeige) – die Ansicht greift auf das geschlossene Dokument nicht mehr zu
- **CutContour Kreis:** Seitengriffe skalieren gleichmäßig (vorher kurz ein Oval, dann zurückgesprungen; die Felder
  blieben z. B. auf 60 × 120). Beim Kreis gibt es nur noch einen Durchmesser (Höhe folgt der Breite)
- CutContour: Knopf ↺ neben „Größe“ setzt Größe und Lage zurück (automatisch aus dem Motiv, mittig)
- **Auf Format beschneiden:** neu „Weißen Rand vorher abschneiden“ (mm, Kommandozeile `crop_inset_mm`) – zuerst
  wird die Vorlage rundum um diesen Wert verkleinert, dann wie eingestellt skaliert und beschnitten

## 1.8.3
- **Behoben: Nutzen „Überfüller an Überfüller“ ließ Abstände zwischen Objekten** – bei Einzelobjekten aus
  CutContour bzw. „Objekte trennen“ wurde die ganze Seite samt weißem Rand gesetzt. Jetzt tragen diese Seiten ihr
  Endformat mit: CutContour = Schnittlinie (Anschnitt = Überfüller), Objekte trennen = Objekt (Anschnitt = Rand).
  Beim Ausschießen liegen die Überfüller aneinander
- Nutzen „Überfüller an Überfüller“ mit Anschnitt 0: der Anschnitt aus dem Dokument (BleedBox) wird übernommen –
  ein eingestellter Wert hat Vorrang. „Mit Abstand“ 0 setzt die Endformate (Schnittlinien) direkt aneinander

## 1.8.2
- **Dialoge sperren nur noch ihr eigenes Fenster:** Druckdialog, CutContour, CMYK … offen – in anderen
  Passermark-Fenstern kann man weiter blättern, zoomen, arbeiten. (Reiter im selben Fenster gehören zum Fenster
  und sind solange gesperrt; „In eigenem Fenster öffnen“ löst einen Reiter.)
- Broschüre: „Bögen je Lage“ ist immer einstellbar; wer die Zahl ändert, bekommt automatisch „Gruppierte Lagen“
  (bei Sammelheftung blieb die Zahl sonst ohne Wirkung). Test für 24 Seiten mit 3 Bögen je Lage ergänzt

## 1.8.1
- **Reiter (Tabs):** Was im Programm entsteht oder geöffnet wird, kommt als Reiter ins selbe Fenster – Öffnen-Knopf
  bei offenem Dokument, Hineinziehen, Ergebnisse (CutContour, CMYK/Beschneiden, Objekte trennen …), „Jetzt in
  Passermark öffnen“ nach „Als PDF speichern“, Hilfe-Anleitung. Programmstart ohne Datei und Doppelklick bzw.
  „Öffnen mit“ im Dateimanager öffnen weiter ein eigenständiges Fenster. Jeder Reiter ist ein vollständiges
  Fenster mit eigenen Menüs, Leisten und Seitenleisten; mit nur einem Dokument ist die Reiterleiste ausgeblendet
- Reiter: verschieben per Ziehen, schließen mit ×, Rechtsklick → „In eigenem Fenster öffnen“ / „Andere
  schließen“; Datei → Neuer Reiter (Strg+Umschalt+N), Reiter in eigenes Fenster lösen, Neues Fenster (Strg+N).
  Beim Schließen eines Fensters mit mehreren Reitern wird für jedes ungespeicherte Dokument nachgefragt
- Abschaltbar: Datei → Einstellungen → Fenster → „Im Programm Geöffnetes als Reiter im selben Fenster“

## 1.8.0
- **Bindungsschemata** (Druckdialog → Broschüre): *Bindeart* Sammelheftung (alle Bögen ineinander), gruppierte
  Lagen (z. B. 4 Bögen = 16 Seiten je Lage, Lagen hintereinander) oder Einzelbögen gestapelt (Klebebindung).
  Vorschau beschriftet „Lage x · Bogen y – Vorder-/Rückseite“
- **Leerseiten:** werden auf ein Vielfaches von 4 aufgefüllt – am Ende oder vor der letzten Seite (Rückseite des
  Umschlags bleibt hinten); optional mit Hinweistext
- **Bundzug** (mm je Bogen, ≈ Papierstärke): innere Bögen werden zum Falz verschoben
- **Marken:** Falzmarken, Passermarken, Flattermarken am Rücken (Treppe beim Zusammentragen); dafür wird am
  Bogenrand Platz freigehalten
- **Bogenübersicht …:** alle Bögen als Miniaturen, Doppelklick springt in die Vorschau
- **Kommandozeile `impose`:** Ausschießen wie im Druckdialog als PDF (Broschüre/Lagen, Nutzen, Mehrere, Poster),
  Bogenformat mit `sheet` (z. B. SRA3). Druck-Presets aus dem Programm gelten direkt und merken sich das Papierformat
  (`--preset "Name"`); vorhandene Druck-Presets aus 1.7 werden übernommen. Anleitung um Fallbeispiele ergänzt
- **Anschnitt aus dem Dokument wird erkannt** (TrimBox/BleedBox, z. B. aus InDesign/Affinity/Scribus mit
  „Anschnitt verwenden“): Ansicht zeigt das Endformat als rote Linie, den Anschnittbereich rot getönt, die BleedBox
  gestrichelt (wird nicht gedruckt; Ansicht → Endformat und Anschnitt anzeigen, Strg+Umschalt+B); Statusleiste
  nennt Endformat und Anschnitt. Beim Ausschießen (Nutzen, Broschüre, Schnittmarken, Anschnitt) wird das
  Endformat platziert und skaliert – Schnittmarken sitzen am Endformat, der Anschnitt kommt echt aus dem
  Dokument; nur wenn mehr Anschnitt eingestellt ist als vorhanden, wird der Rest an der Seitenkante gespiegelt.
  Normaler Druck („Größe“) druckt weiter die ganze Seite
- **Behoben: Passermark ein zweites Mal starten (Startmenü, Symbol) tat nichts**, solange schon ein Fenster offen
  war – die laufende Instanz öffnet jetzt ein neues, leeres Fenster. Neu: Datei → Neues Fenster (Strg+N)
- Druckdialog: Preset-Zeile steht über den Reitern (gilt für Allgemein und Weitere Optionen)
- Test: Falz-Simulation (falzen, ineinanderstecken, Lagen stapeln) prüft für alle Bindearten, Bindung links/rechts
  und Leerseiten-Lagen, dass die Seiten 1…N ergeben

## 1.7.1
- **Beschneiden auf Format skaliert jetzt** (Standard): die passende Kante wird genau aufs Zielformat skaliert,
  der Überstand der anderen Kante beidseitig gleich abgeschnitten – A4 → A6 = 50 %, ein schmales Plakat füllt die
  Breite und verliert oben/unten gleich viel. Kleinere Seiten werden hochskaliert. Inhalt bleibt vektoriell.
  Bisher wurde nur abgeschnitten; das gibt es weiter als Option (Häkchen „Skalieren, bis das Format ganz gefüllt
  ist“ aus bzw. `--set crop_scale=false`) für Dateien, die schon in Endgröße mit Anschnitt kommen.
- Kommandozeile/Ketten: `preflight_fix --set fix=flatten_layers` bricht bei Dateien ohne Ebenen nicht mehr ab,
  sondern reicht die Datei unverändert durch (Hinweis „Keine Ebenen“)

## 1.7.0
- **Arbeitsbereiche:** zweite Leiste unter der Werkzeugleiste – *Anzeigen & Drucken*, *Druckaufbereitung*,
  *Bearbeiten*, *Automatisierung*. Rechts daneben stehen die Werkzeuge des gewählten Bereichs (z. B. Prüfen, CMYK,
  Beschneiden, CutContour, Objekte trennen, Reparieren). Druckaufbereitung öffnet die Prüfung, Bearbeiten die
  Seitenleiste; wer den Bereich verlässt, beendet den Bearbeiten-Modus. Der zuletzt gewählte Bereich gilt beim
  nächsten Start. Die Menüs bleiben vollständig.
- **Presets:** in den Fenstern CutContour, CMYK/Beschneiden und im Druckdialog oben die Zeile *Preset* – wählen,
  *Speichern…*, löschen, als Datei exportieren/laden, Standardwerte. Druck-Presets umfassen Seitenhandhabung,
  Mehrere, Broschüre, Poster, Nutzen und weitere Optionen (ohne Drucker und Fach).
  Ablage: Linux `~/.config/passermark/presets/`, Windows `%APPDATA%\Passermark\presets\`
- CutContour merkt sich die zuletzt verwendeten Einstellungen (ohne Versatz der Form)
- **Kommandozeile:** `--preset NAME` findet ein im Programm gespeichertes Preset; `passermark-cli presets [auftrag]`
  listet sie. Anleitung ergänzt.
- **Als PDF speichern mit Passwort** (Druckdialog, Ziel „Als PDF speichern“): Häkchen *PDF mit Passwort schützen*
  (AES-256, Passwort zweimal eingeben)
- **Windows-Setup:** optional *passermark-cli in jeder Eingabeaufforderung verfügbar machen* (Suchpfad PATH;
  beim Deinstallieren wieder entfernt)
- Tastenkürzel ohne Doppelbelegung: Messen jetzt Strg+Umschalt+L (Strg+Umschalt+M = CMYK und Beschneiden),
  Text und Ebenen bearbeiten Strg+T (Strg+E = Auswahl exportieren), Text der Seite markieren Strg+Alt+A
  (Strg+Umschalt+A = alle Seiten auswählen); ein Test prüft das künftig
- Eigene Symbole für CutContour, CMYK, Beschneiden, Objekte trennen, Bearbeiten, Prüfen, Reparieren, Messen u. a.
  (vorher teils doppelt vergebene Symbole)

## 1.6.7
- **Zeitbudget-Tests im GitHub-Build** (tests/test_performance.py): CutContour (Kontur + Überfüller, Rechteck),
  Objekterkennung, PDF-Aufbau und Broschüre werden gemessen – relativ zu einer Eichaufgabe auf demselben Rechner,
  damit unterschiedlich schnelle Build-Rechner keinen Fehlalarm auslösen. Ab 1,6× langsamer als bisher gelbe
  Warnung am Build, ab 3× schlägt der Build fehl. Bezugswerte in tests/perf_baseline.json
  (neu messen: `python3 tests/test_performance.py --messen`)

## 1.6.6
- **Behoben: leere Blätter beim Drucken unter Windows** (verschiedene Geräte). „Automatisch“ rastert jetzt immer
  ohne JPEG (300 dpi) – der verträglichste Weg. PostScript und JPEG-Durchreichen melden manche Treiber
  als unterstützt und liefern dann leere Blätter; beide gibt es nur noch auf Wunsch (Datei → Einstellungen)
- Neu: **Hilfe → Windows-Druck testen** – je Verfahren (Raster, Raster + JPEG, PostScript, Vektor) eine
  beschriftete Testseite; zeigt, was der Treiber wirklich kann
- Windows-Druck: Gerätekontext wird als 64-bit-Zeiger übergeben (vorher ctypes-Standard int), Halbton-Modus beim
  Rastern; jeder Auftrag wird in `druck-windows.log` im Protokollordner festgehalten (Verfahren, Auflösung,
  Treiber-Fähigkeiten)
- **Behoben: rötliches Rechteck über dem Objekt (CutContour)**, wenn ein Programm oder Druckertreiber die
  Transparenz der Überfüller-/Kantenbilder nicht auswertet (u. a. Windows-PostScript-Weg): unsichtbare Bereiche
  sind jetzt papierweiß bzw. zeigen das Original-Motiv statt der ersten Vollfarbe

## 1.6.5
- **Fehlerprotokoll:** jeder Fehler landet in einer Datei zum Mitschicken (mit Versionen und Systemangaben) –
  Linux `~/.local/state/passermark/logs`, Windows `%LOCALAPPDATA%\Passermark\logs`; Hilfe → Fehlerprotokolle öffnen
  - unerwarteter Fehler: Meldung mit Pfad zum Protokoll, Passermark läuft weiter
  - harter Absturz (z. B. in einer Bibliothek): beim nächsten Start einmalige Meldung mit dem Protokoll
  - Fehler in Hintergrund-Aufträgen samt Details; Fehler in Threads
  - ohne Fehler wird das Protokoll beim Beenden gelöscht; höchstens 10 werden aufgehoben
- Paralleles Rechnen: Speicherbudget nach dem tatsächlichen Arbeitsspeicher des Rechners (40 %, mind. 1 GB)

## 1.6.4
- CutContour mit **mehreren Seiten: ganze Seiten parallel** – jeder Arbeitsprozess rechnet eine komplette Seite
  (auch Rendern und Erkennen); kein Stocken mehr zwischen den Seiten. Eine Seite: weiterhin Objekte parallel
- Speicherschutz: Anzahl gleichzeitiger Seiten nach geschätztem Speicherbedarf (z. B. A4: bis 8, A0: 1 – dann
  Objekte parallel)
- Fortschritt bei mehreren Seiten: „3 von 12 Seiten fertig“; Ergebnis bitgleich zum seriellen Rechnen

## 1.6.3
- **Paralleles Rechnen:** CutContour verteilt die Objekte einer Seite auf mehrere Rechenkerne (alle bis auf einen,
  höchstens 8); Ergebnis bitgleich zum seriellen Rechnen. Arbeitsprozesse werden einmal je Auftrag gestartet und für
  alle Seiten verwendet; kleine Aufgaben bleiben seriell (lohnt sich dort nicht). Begrenzen mit der Umgebungsvariable
  `PASSERMARK_WORKERS` (1 = nicht parallel)
- Fortschritt je Objekt („Seite 1/1 · Objekt 12/40“)
- Abbrechen beendet auch die Arbeitsprozesse
- Intern: Objektberechnung als eigene Funktion; Programmdateien rufen `multiprocessing.freeze_support()` auf

## 1.6.2
- **Kein Einfrieren mehr:** CutContour, Objekte trennen und CMYK/Beschneiden rechnen als eigener Prozess im
  Hintergrund. Das Fenster bleibt bedienbar; unten in der Statusleiste Fortschritt und Abbrechen-Knopf (✕);
  mehrere Aufträge gleichzeitig möglich; das Ergebnis öffnet sich wie gewohnt in einem neuen Fenster
- Ein Absturz in der Berechnung reißt das Programm nicht mehr mit – es kommt eine Fehlermeldung mit Details
- Beim Schließen eines Fensters werden laufende Aufträge abgebrochen und aufgeräumt
- Anleitung: Beispiel „PDF/A mit Passwort“ korrigiert (PDF/A verbietet Verschlüsselung) – getrennt in „PDF/A“ und
  „Mit Passwort schützen“; Test der Beispiele legt jetzt für jedes Beispiel eine Eingabe an (Build-Fehler unter Linux)

## 1.6.1
- **Anleitung zur Kommandozeile** (PDF, 6 Seiten) mit Fallbeispielen für alle Aufträge, Presets und ganze Ordner
  (Linux und Windows); im Programm unter **Hilfe → Kommandozeile – Anleitung**
- Die Fallbeispiele der Anleitung werden automatisch getestet (tests/test_cli_howto.py) – die Anleitung kann nicht
  unbemerkt veralten; Erzeugen mit `python3 docs/make_cli_howto.py`

## 1.6.0
- **Kommandozeile** `passermark-cli`: CutContour, Objekte trennen, CMYK/Beschneiden, Reparieren und
  Preflight-Reparaturen ohne Oberfläche; Einstellungen per `--preset datei.json` und `--set schlüssel=wert`
  (auch verschachtelt), `--pages`, Fortschrittsbalken, Strg+C bricht sauber ab, `--json-progress` für Programme.
  Linux: `passermark-cli` (install.sh), AppImage: `… --cli`, Windows: `passermark-cli.exe`
- Intern: Kern-Schnittstelle `core.py` (Eingabe-PDF + Einstellungen → Ausgabe-PDF, Fortschritt, Abbrechen,
  atomares Schreiben) – Grundlage für Aufträge im eigenen Prozess, Presets und Watcher

## 1.5.3
- CutContour erzeugt schneller (ca. 17–20 %), Ergebnis bitgleich zu 1.5.2: Motiv-Erkennung rechnet ganzzahlig,
  Vollfarb-Suche nur noch im Randstreifen, unnötige Abstandsberechnungen entfallen (u. a. eine pro Objekt bei der
  Glättung, eine beim Aussparen unter 0,08 mm)

## 1.5.2
- CutContour-Grundformen: **Griffe** an der Form in der Vorschau – Ecken skalieren gleichmäßig ab der Mitte,
  Seitengriffe nur Breite bzw. Höhe, **Verschiebe-Griff** über der Form verschiebt sie
- Größe nur noch in **mm** („Größe (B × H)“, „auto“ = aus dem Motiv plus Abstand); Prozent entfällt.
  Eine eingetragene Größe gilt exakt als Schnittlinie; Ziehen an den Griffen schreibt die mm-Werte in die Felder
- Neu: **Versatz (X / Y)** in mm, mit Knopf zum Zurücksetzen
- Behoben: Nach dem Skalieren mit der Maus wirkten eingegebene Größen nicht mehr (versteckter Prozentfaktor)
- Anzeige unten: aktuelle Formgröße in mm, beim Ziehen live

## 1.5.1
- CutContour mit Grundform (Rechteck, Kreis, Herz …): **eine Form um das ganze Motiv** statt einer je erkanntem Teil;
  sitzt mittig, Größe ändert sich ab der Mitte. Option „Eine Form je Objekt“ für Aufkleberbögen
- CutContour: Form in der Vorschau **mit der Maus größer/kleiner ziehen** (Live-Anzeige in %, übernommen beim Loslassen)
- Kreis umschließt das Motiv (größere Seite als Durchmesser), statt bei breiten Motiven hindurchzuschneiden

## 1.5.0
- **Lineale und Messen** (Ansicht → Lineale anzeigen, Strg+R; Ansicht → Messen, Strg+Umschalt+M, auch in der
  Werkzeugleiste): Lineale in mm oben und links an der Kante der Ansicht, bleiben beim Scrollen stehen, Nullpunkt =
  linke obere Seitenecke, Mausposition markiert; Messen: 1. Klick Anfang, 2. Klick Ende, Umschalt rastet
  waagrecht/senkrecht/45° ein, Esc bricht ab; Ergebnis (Länge, ΔX, ΔY, Winkel) rechts unten in der Statusleiste;
  gemessen in echten Seitenmaßen, unabhängig von Zoom und Drehung

## 1.4.7
- CutContour: Vorschau aktualisiert sich automatisch bei jeder Einstellung – vorher zeigte sie nach einem
  Formwechsel (Rechteck, Kreis, Herz …) weiter die alte Kontur, bis man „Vorschau aktualisieren“ drückte
- CutContour: Vorschau rechnet im Hintergrund, das Fenster bleibt bedienbar („Berechne Vorschau …“); schnelle
  Änderungen hintereinander lösen nur eine Berechnung aus
- Neuer Test (tests/test_cut_dialog.py): Formwechsel ändert die Vorschau

## 1.4.6
- Behoben: Programm startete unter Python 3.10/3.11 nicht (z. B. Ubuntu 22.04) – Syntax in convert.py, die erst ab
  Python 3.12 erlaubt ist; das AppImage-Build prüft das jetzt als ersten Schritt
- AppImage: installiertes Ghostscript hat Vorrang, das mitgelieferte dient als Reserve; startet es beim Bauen
  nicht, wird es mit Warnung entfernt (Build bricht nicht ab)
- **Fertige Programme über GitHub:** Windows-Setup.exe und Linux-AppImage werden bei jedem Push gebaut, bei
  Tags `v*` als Release veröffentlicht; Abhängigkeiten (Python, Qt, alle Pakete, Ghostscript) sind enthalten
- Selbsttest der fertigen Programmdatei im Build (`--selftest`); `--version`
- Ghostscript wird neben der eigenen Programmdatei gefunden (Installer/AppImage bringen es mit)
- AppImage: Admin-Standards speichern über pkexec mit demselben abgesicherten Helfer
- Behoben: Admin-Fenster auf kleinen Bildschirmen nicht scrollbar (Reiter scrollen, Fenster passt sich an)
- Behoben: Touchpad-Scrollen (Seitenwechsel/Zoom) unter Windows
- `uninstall.sh`, `.gitignore`; Installer-Skript UTF-8 mit BOM; `build.ps1` reines ASCII; README auf Englisch

## 1.4.5
- **Windows-Druck neu** (wie pdfToolkit 1.4.3): PostScript direkt für PS-Treiber, sonst eigenes Rastern in Streifen
  mit JPEG – behebt langes Spoolen und Abbrüche (besonders bei Mehrfachnutzen); Einstellungen unter
  Datei → Einstellungen → „Drucken unter Windows“. Linux-Druck unverändert
- Behoben: mögliche Abstürze – die Dokumentprüfung nutzte pdfium in einem Hintergrund-Thread gleichzeitig mit der
  Anzeige (pdfium ist nicht thread-sicher); diese Teile laufen jetzt im Hauptthread

## 1.4.4
- **Ursache gefunden** (an einer Chrome-PDF): pdfium kann Seiten mit **Type3-Schriften** nicht neu schreiben –
  bisher verschwand dabei aller Text. Bearbeiten kommt jetzt ganz ohne Neuerzeugung der Seite aus:
  - Verschieben/Skalieren: Zeile wird aus ihrem Textblock herausgelöst (Zeilenmatrix wird mitgerechnet), auch wenn
    sich viele Zeilen einen Block teilen
  - Text/Schrift ändern: zuerst direkt; verliert die Seite dabei Inhalt, wird die alte Zeile entfernt und die neue
    an gleicher Stelle und in gleicher Farbe darübergelegt
  - Löschen: nur die Textbefehle der Zeile werden entfernt
- Koordinatensystem wird mitgerechnet (Chrome: Maßstab 0,24 + gespiegelt; CAD: 0,12) – beim Verschieben von Text
  und Ebenen, beim Ersetzen von Ebenen und bei der CutContour-Linie (Originalinhalt wird in q/Q eingeschlossen)
- Zeilen werden besser erkannt (auch bei Schriftwechsel in der Zeile und einzeln gesetzten Buchstaben)
- Nachprüfung empfindlicher (auch bei Seiten mit wenig Text)
- Neue Tests: Chrome-artige Type3-Datei, CAD-Ebene in skaliertem Koordinatensystem

## 1.4.3
- Behoben: Nach Verschieben/Skalieren per Maus, Textänderung oder Schriftwechsel konnten alle Texte der Seite
  verschwinden
  - Verschieben/Skalieren von Text ändert jetzt nur noch die betroffenen Textblöcke im PDF (q/cm/Q), die übrige
    Seite bleibt byte-gleich; pdfiums Neuerzeugung der Seite nur noch als Rückfall
  - jede Textbearbeitung läuft auf einer Kopie und wird **nachgeprüft** (Zeichen und Bildpunkte außerhalb der
    bearbeiteten Zeile); fehlt etwas, wird nichts übernommen und eine Meldung mit Details erscheint
  - die Ansicht gibt vor der Bearbeitung ihre offenen Seiten frei
- Start-Test deutlich strenger (fehlende eigene Methoden fallen sofort auf) und prüft jetzt auch Text ändern,
  Schrift wechseln und Löschen – dabei bleiben alle anderen Zeilen erhalten

## 1.4.2
- Behoben: „don't know how to encode value np.float64“ beim Skalieren von Ebenen (Bezug „Mitte der Ebene“)
- Behoben: Mausauswahl im Bearbeiten-Modus fand nichts, wenn die Listen beim Einschalten nicht geladen waren
- **Mit der Maus verschieben und skalieren:** Objekt (Textzeile/Ebene) greifen und ziehen; an den vier Eckgriffen
  skalieren (gegenüberliegende Ecke bleibt fix); gestrichelte Vorschau, passende Mauszeiger, Rückgängig
- Textzeilen verschieben/skalieren behält Schrift, Farbe und Ebene
- Feinere Ebenen-Erkennung; Start-Test prüft jetzt auch die Mausbedienung

## 1.4.1
- Behoben: Programm startete nicht (Namenskonflikt in der Seitenansicht durch die neue Textauswahl)
- Behoben: Strg+C (Text kopieren) hätte einen Fehler ausgelöst (fehlender Import)
- Neuer Start-Test (tests/test_gui_smoke.py): Programmstart, Fenster, Textauswahl, Bearbeiten-Modus – ohne Bildschirm

## 1.4.0
- **Bearbeiten-Modus** (Dokument-Manipulation → Text und Ebenen bearbeiten, Strg+E): Seitenleiste „Bearbeiten“
  - **Text:** Zeilen der Seite auflisten oder auf der Seite anklicken; Text, Schrift (Original, Standardschriften,
    eigene Datei) und Größe ändern, Zeile löschen
  - **Ebenen:** auflisten oder auf der Seite anklicken (wiederholter Klick wechselt durch übereinanderliegende);
    ein-/ausblenden, entfernen, skalieren/verschieben (inkl. „Auf die Seite zurückholen“), durch eine Seite einer
    anderen PDF ersetzen; Rückgängig
- **Text markieren** in der Seitenansicht (ziehen, Doppelklick = Wort, Strg+C kopiert)
- Schrift-Download: eigene Knöpfe unter der Tabelle, sichtbare Fehlermeldungen, Rückfall auf das fontsource-CDN
- Übersetzungen: fehlende Texte ergänzt (Druckdialog, Admin, Zusammenführen, Dateifilter, Meldungen),
  „&“ in Übersetzungen ausgeschrieben, deutsche Treiberbegriffe (deutsch installierte PPDs) werden übersetzt

## 1.3.2
- Behoben: Dialog „Freie Schrift herunterladen“ öffnete sich nicht
- Ebenen festschreiben / Empfohlene Reparaturen: unterscheiden sich Ansicht und Druck, fragt Passermark, welcher
  Zustand gelten soll („Wie beim Druck“ / „Wie am Bildschirm“) – statt still den Druck-Zustand zu nehmen
- Einbetten: Warnung, wenn für eine fehlende Schrift kein Ersatz gewählt ist (Ghostscript nähme sonst eine eigene)
- CAD-Normschriften (ISOCPEUR & Co.) ohne osifont: schmale Ausweichschrift (DejaVu Sans Condensed)
- Schriften mit eigenen Zeichennamen (ohne Einbettung) werden als nicht reparierbar erkannt

## 1.3.1
- Schrift-Download: kommerzielle Schriften werden auf ihren freien, metrisch gleichen Zwilling umgeleitet
  (Arial → Arimo, Times New Roman → Tinos, Courier New → Cousine, Calibri → Carlito, Cambria → Caladea,
  Georgia → Gelasio); der Dialog schlägt ihn vor und erklärt warum
- Unbekannter Name: Vorschläge ähnlicher freier Schriften („Meintest du …“) statt nur „404“

## 1.3.0
- **Neuer Name: Passermark** (vorher pdfToolbox – Namensgleichheit mit einem kommerziellen Preflight-Produkt);
  eigene Pfade (/etc/passermark, /usr/local/lib/passermark), läuft neben pdfToolkit/pdfToolbox
- **Dokumentprüfung (Preflight)** beim Öffnen: Schriften (Einbettung, Typ, Unicode, seltsame Zeichen), Ebenen
  (Ansicht/Druck, verrutscht), Transparenzen; Statusknopf, Seitenleiste „Prüfung“, Bericht
- Reparaturen: Ebenen-Zustand übernehmen, sichtbaren Zustand festschreiben, Ebenen entfernen, Schriften einbetten
  mit metrisch kompatiblem Ersatz / eigener Datei / Download (fontsource.org), Text in Pfade, Transparenzen reduzieren
- install.sh: freie Ersatzschriften (Liberation, Carlito, Caladea, URW, DejaVu)

## 1.2.5
- CutContour: **Überfüller abschaltbar** („erzeugen“ bzw. 0 mm) – Motiv bleibt unverändert (kein Überfüller, kein
  Ausstanzen), nur die Schnittlinie; mit positivem „Abstand zum Motiv“ entstehen weiße Ränder

## 1.2.4
- CutContour-Farben: **Entmischen** statt RGB-Abstand – Kantenpixel werden als Mischung Vollfarbe+Hintergrund
  bzw. Vollfarbe+Vollfarbe gedeutet (helles Rosa = Rot, nicht Grün); behebt falschfarbige Keile im Überfüller
- Überfüller-Farbe kommt aus dieser Zuordnung; innerhalb der Schnittform immer voll deckend
- Aussparung: winzige Löcher geschlossen (keine weißen Pünktchen), engere Toleranz (kein heller Strich)
- Neu: **Überfüller-Farbe fest wählbar** (gleichmäßiger Rand) für Motive, bei denen die Automatik nicht passt
- Neu (optional): **Mischkanten im Motiv bereinigen** (schmale Säume bis ~1 mm zwischen Vollfarben)

## 1.2.3
- CutContour-Überfüller in **Vollfarben**: Farbe = rechnerisch nächste Vollfarbe des Objekts (exakter
  Originalton), keine blassen Mischtöne mehr von Kantenglättung/skaliertem Raster
- **Heller Saum entfernt:** Bei Motiven mit Hintergrund wird der Mischsaum am Rand ausgespart (flächige Motive:
  adaptiv bis 1,5 mm, Fotos: 0,25 mm) – dort liegt der vollfarbige Überfüller
- **Innenschnitt mit Überfüller:** ausgeschnittene Löcher werden im Original ausgespart, der Überfüller läuft
  über die innere Schnittlinie; kleine Innenflächen (weiße Schrift) bleiben

## 1.2.2
- Behoben: Fehler „don't know how to encode value np.float64“ bei „Jedes Objekt als eigene Seite“ + Überfüller
  (Seitenmaße werden jetzt als normale Zahlen an pikepdf übergeben)
- Behoben: Überfüller unsichtbar bei Motiven mit Hintergrund (weiße Seite, Rasterbild) – das Original wird auf
  die Objektform begrenzt (Hintergrund ausgestanzt), Innenflächen wie weiße Schrift bleiben; Vorschau ebenso

## 1.2.1
- Objekte trennen: **Rand wirkt sofort** (auch negativ, auch auf selbst gezogene Rahmen) – vorher nur nach
  „neu erkennen“; gestrichelte Vorschau des Randes; übrige Regler erkennen automatisch neu
- CutContour: **Überfüller füllt die ganze Fläche innerhalb der Schnittlinie** (Raum zwischen Objekt und
  Linie, Einbuchtungen) plus Überfüller über die Linie – Randfarben (auch mehrfarbig) nach außen gezogen,
  liegt hinter dem Objekt; Farben aus dem Kern (keine Mischfarben von der Kantenglättung)
- Fehlermeldungen in den Objekt-Dialogen mit „Details“ (Ablauf zum Kopieren)

## 1.2.0
- CutContour: **Stickerformen** Rechteck, abgerundetes Rechteck, Kreis, Oval, Sechseck, Achteck, Herz, Stern,
  Wappen, Torbogen – in Objektgröße, skalierbar (%) oder feste Größe (mm); Abstand auch negativ
- CutContour: **Überfüller geht vom Objekt aus** (keine Rahmen in leeren Flächen); Schnitt am Motiv liegt
  immer im Überfüller
- CutContour: Ausgabe wahlweise **jedes Objekt als eigene Seite** mit Rand (Standard 6 mm), Nachbarn ausgeblendet
- Erkennung: Motiv, das die ganze Seite füllt, wird als ein Objekt erkannt (Kontur hing vorher am Seitenrand);
  Auto-Modus erkennt Hintergrund auch bei teilweise transparenten Seiten
- Objekte trennen: Rand auch **negativ** (nach innen)

## 1.1.0
- **Objekte trennen:** Objekte (Visitenkarten, Fotos auf Scans …) erkennen und als Einzelseiten ohne Weißraum
  öffnen; Vektor exakt über Transparenz, Raster über Hintergrundfarbe; Rahmen bearbeitbar
- **CutContour** für Schneideplotter (Roland VersaWorks): Sonderfarbe „CutContour“, Abstand, Glättung zum
  Entgittern, automatisch erzeugter Überfüller (Schnitt liegt immer darin), Innenkonturen, Vorschau
- **SVG/SVGZ öffnen** (vektoriell, echte Größe; rsvg-convert > Inkscape > Qt), auch per Rechtsklick und Zusammenführen
- Transparenz bei WebP/GIF/HEIC bleibt erhalten (statt auf Weiß geplättet)
- Neue Abhängigkeiten: scipy, contourpy, librsvg2-bin

## 1.0.1
- Dokument-Manipulation jetzt als eigenes Menü neben „Dokument“ (CMYK-Umwandlung, Beschneiden, beides);
  nicht mehr im Druckdialog
- Ergebnis öffnet sich in einem neuen Fenster, abgelegt nur temporär im Zwischenspeicher (beim Beenden gelöscht)
- Behoben: Beschneiden wirkte beim Druck nicht – gedruckt wird jetzt die beschnittene Datei selbst
  (durchgehender Test: Beschneiden -> Zwischenspeicher -> Druck, Rand verschwindet)
- Menü „Dokument“: Zusammenführen und Reparieren/Optimieren

## 1.0.0 (Oktober 2026)
Erste Version von Passermark, aufgebaut auf pdfToolkit 1.4.0 (alle Funktionen übernommen).

- **Dokument-Manipulation** (Reiter im Druckdialog und Menü Dokument):
  - CMYK-Umwandlung: RGB→CMYK mit unverändertem CMYK, komplette Neuseparation (Quell- → Zielprofil),
    Graustufen; Intent, BPC, Grau/Schwarz nur mit K, Output Intent
  - Farbvorschau vorher/nachher aus echten CMYK-Werten, Einzelauszüge, Farbauftrag (TAC), Papierweiß
  - Beschneiden auf Zielformat mit beidseitig gleichem Überstand, Hoch-/Querformat folgt der Seite
- Eigenständig installierbar neben pdfToolkit (eigene Pfade, Admin-Helfer, Polkit-Regel, Einzelinstanz)
- Eigenes Icon; alle Texte in Deutsch, Englisch, Ungarisch, Spanisch, Französisch







