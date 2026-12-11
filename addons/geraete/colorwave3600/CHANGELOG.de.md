# Änderungen – Zusatz Canon/Océ ColorWave 3600

[English](CHANGELOG.md) · **Deutsch**

## 0.2.2

- Der Druckweg „LPR mit Rollenwahl (Job-Ticket)“ ist wieder an. Ausschalten in den Einstellungen.
- Das Ticket hat jetzt die Form, in der Océs eigene PostScript-Treiber es einbetten (PPD der Océ VarioPrint
  2090/2100/2110): `%!*OceJobBegin%!`, jede Ticketzeile mit `%!*Oce` und Tabulatoren, CR LF, `BeginTicket 2.1`,
  Daten als Block 1, `%!*OceJobData%!`, kein `*OceJobEnd`. Die schlichte Form aus 0.2.0 ist in den Einstellungen
  wählbar („Form des Job-Tickets“). Am Gerät noch nicht bestätigt.
- Protokoll: `route: send` mit `form`.

## 0.2.1

- Der Druckweg „LPR mit Rollenwahl (Job-Ticket)“ ist jetzt aus, bis er in den Einstellungen eingeschaltet wird
  (wirkt nach Neustart). Grund: Mit 0.2.0 kamen die Drucke am Gerät nicht an. Der Kern nimmt den Druckweg eines
  Zusatzes von selbst, deshalb druckte mit installiertem Zusatz gar nichts mehr. Die Ursache ist noch offen.
- Protokoll: `registered` zeigt, ob der Druckweg an ist.

## 0.2.0

- Neuer Druckweg „LPR mit Rollenwahl (Job-Ticket)“ für Plan und Poster: Das PDF geht über LPR mit einem Océ Job
  Ticket davor (`MediaSource roll <n>`, OJT 2.0). Damit soll die 3600 von der Rolle drucken, die Passermark gewählt
  hat, statt von der ersten passenden. Ursache laut Protokoll und Handbuch: Über LPR ohne Ticket gelten die
  Standardeinstellungen des Geräts. Am Gerät noch nicht bestätigt.
- Der Kern nimmt den Druckweg von selbst. Zurück am Addon-Knopf: „Wie eingestellt“.
- Graustufen über diesen Druckweg brechen mit Meldung ab: Das Ticket kennt keinen Farbmodus, das Gerät würde farbig
  drucken.
- Protokoll: Ticket, Rolle, Kopien und Ergebnis jedes Drucks.

## 0.1.1

- Grammatur: Dein Eintrag in „Grammatur je Papier“ geht jetzt vor dem Wert des Geräts. Meldet die 3600 für alle
  Papiere denselben Wert, war der Eintrag bisher wirkungslos. Ob das die Ursache für die Pläne auf 160 g war, ist
  noch nicht bestätigt.
- Protokoll: Hinweis auch, wenn zwei Rollen gleicher Breite dieselbe Grammatur haben, nicht nur, wenn sie fehlt.

## 0.1.0

Erste Version, braucht Passermark 1.21.0 (Zusatz-API 1). Am Gerät noch nicht bestätigt, nur gegen ein simuliertes
Gerät getestet.

- Rollen werden per SNMP am Gerät gelesen (Printer-MIB, Eingabetabelle nach RFC 3805): Breite, Restlänge, Papier,
  Grammatur. SNMP v2c, sonst v1. Antwortet das Gerät nicht, liest Passermark die Rollen wie bisher.
- Grammatur in dieser Reihenfolge: vom Gerät, aus der Tabelle „Grammatur je Papier“, aus dem Papiernamen
  („80 g“, „160 g/m²“). Damit gehen Pläne bei zwei 914-mm-Rollen auf 80 g statt auf 160 g.
- Einstellungen: SNMP-Community und Grammatur je Papier. Jedes gelesene Papier bleibt als Zeile, auch nach einem
  Neustart.
- Protokoll `addon-colorwave3600.log`: Rohzeilen des Geräts, gelesene Rollen mit Herkunft der Grammatur, gleiche
  Breiten ohne Grammatur.
- Druck, Farbe und Qualität bleiben beim Kern.
