# Zusatz: Canon/Océ ColorWave 3600 (Plan & Poster)

[English](README.md) · **Deutsch** · Änderungen: [CHANGELOG.de.md](CHANGELOG.de.md)

Version 0.2.5 · braucht Passermark 1.21.0 (Zusatz-API 1) · GPL-3.0-or-later

Dieser Zusatz liest die Rollen der ColorWave 3600 selbst per SNMP aus und gibt jeder Rolle ihre Grammatur mit. Liegen
zwei Rollen gleicher Breite drin (914 mm 160 g und 914 mm 80 g), wählt Passermark damit die 80-g-Rolle. Ab 0.2.0
druckt der Zusatz Plan und Poster selbst über LPR und sagt dem Gerät per Océ Job Ticket, von welcher Rolle es
drucken soll. Mit der Treiber-Form steuert die 3600 die Rollen richtig an (12.12.2026). Graustufen gehen als `ColorMode monochrome` ins Ticket; die Druckqualität fasst der Zusatz nicht an (siehe unten).
Ohne installierten Zusatz ändert sich an Passermark nichts.

## Was der Zusatz anmeldet

| Haken | Wirkung |
|---|---|
| `on_rolls` | Rollen per SNMP vom Gerät (Printer-MIB, Eingabetabelle nach RFC 3805): Breite, Restlänge, Papier, Grammatur. Antwortet das Gerät nicht oder meldet es keine Rolle, liest Passermark die Rollen wie bisher. |
| `add_settings` | SNMP-Community (Standard `public`) und eine Tabelle „Grammatur je Papier“. |
| `add_route` | Druckweg „LPR mit Rollenwahl (Job-Ticket)“ für Plan und Poster, nur wenn in den Einstellungen eingeschaltet. |

Ränder, Rollenwahl und Drehung bestimmt der Kern.

## Druckweg „LPR mit Rollenwahl (Job-Ticket)“

Warum: Über LPR ohne Job-Ticket nimmt die 3600 ihre Standardeinstellungen aus WebTools Express (Handbuch der 3600,
Abschnitt LPR). Mit „Materialquelle: Automatisch“ druckt sie dann von der ersten passenden Rolle, also von Rolle 1
mit 160 g, egal welche Rolle Passermark gewählt hat.

Der Zusatz stellt dem PDF deshalb ein Océ Job Ticket voran. Ab 0.2.2 so, wie Océs eigene PostScript-Treiber es
einbetten: Kennung `%!` um die Trenner, `%!*Oce` und Tabulatoren vor jeder Ticketzeile, CR LF, `BeginTicket 2.1`,
die Daten als Block 1. Quelle: PPD-Dateien der Océ VarioPrint 2090/2100/2110 (OpenPrinting foomatic-db,
`*JCLBegin`/`*JCLToPSInterpreter`). Die Schlüsselwörter stehen im Océ Job Ticket Interface V2.0, Programmer's Manual.
(Tabulatoren unten als Einrückung.)

```
%!*OceJobBegin%!
%!*Oce	BeginTicket 2.1
%!*Oce		JobName "…"
%!*Oce		UserName "…"
%!*Oce		BeginBlock 1
%!*Oce			segment 1
%!*Oce		EndBlock
%!*Oce		BeginOutput
%!*Oce			includeblock 1
%!*Oce			MediaSource roll 2
%!*Oce			Copies 1
%!*Oce		EndOutput
%!*Oce	EndTicket
%!*OceJobData%!
<PDF>
```

- Die Rollennummer kommt vom Gerät selbst: aus dem Namen der Quelle, den der Zusatz per SNMP liest („Roll 2“).
- Die Kopien stehen nur im Ticket. Die LPR-Steuerdatei hat eine Druckzeile, sonst würden sie sich vervielfachen.
- Warteschlange: aus einer Adresse `lpd://host/warteschlange`, sonst `lp`. Die 3600 nimmt jeden Namen an.
- Der Druckweg ist an, und der Kern nimmt ihn für Plan und Poster von selbst. Umschalten ohne Neustart am
  Addon-Knopf im Plan-&-Poster-Fenster: „Wie eingestellt (Treiber oder „Druckweg …“)“. Ganz ausschalten:
  *Einstellungen …* → Haken „Druckweg … anbieten“ weg, Passermark neu starten.
- *Einstellungen …* → „Form des Job-Tickets“: „Wie der Océ-Treiber“ (Standard) oder „Wie im Handbuch (OJT 2.0,
  wie 0.2.0)“, also die schlichte Form ohne Kennungen mit LF und `*OceJobEnd`. Gilt ab dem nächsten Druck.
- Am Gerät mit 0.2.0, Handbuch-Form (11.12.2026): Die Drucke kamen nicht an.
- Am Gerät mit 0.2.2, Treiber-Form (12.12.2026): Die Rollen werden richtig angesteuert.

### Mehrere Pläne als ein Auftrag (Sätze)

Publisher Select schickt z. B. drei Pläne zweimal als **einen** Auftrag; das Gerät zeigt „Satz 1/2, Seite 1/3“.
Passermark schickt bisher jeden Druckbogen als eigenen Auftrag. Das Job-Ticket kann es wie Publisher: ein
Datensegment je Plan, jeder Block mit seiner Rolle, die Ausgabe nimmt alle Blöcke `Copies <Sätze>` mal,
`Collate on` = satzweise (Beispiel 2 und „Collate“ im Programmer's Manual). Der Zusatz kann das schon
(`job.parts`), es wirkt aber erst, wenn der Kern alle Pläne eines Drucks in einem Aufruf übergibt (siehe
SCHNIPSEL-7, „Braucht vom Kern“). Am Gerät noch nicht geprüft.

### Graustufen und Druckqualität

Quelle: der PostScript-Treiber der 3600 („Driver Express for Adobe PostScript 3“ 1.35, Treiberdatei `occw36005.ppd`
und Ticket-Schreiber `ocetdsps.dll`).

- **Graustufen**: Der Treiber schreibt `ColorMode monochrome` (Farbe: `ColorMode color`) in den Ausgabeblock des
  Tickets. Der Zusatz macht das ab 0.2.5 bei Graustufen genauso. Am Gerät noch nicht geprüft.
- **Druckqualität**: Der Treiber setzt sie **nicht** im Ticket, sondern nur als PostScript-Befehl:
  `<< /PreRenderingEnhance true /PreRenderingEnhanceDetails << /Type 3 /Quality q >> >> setpagedevice` mit
  q = 0 Druckassistent, 9 Hochgeschwindigkeit, 1 Economy, 5 Produktionsdruck, 3 Qualität. Für ein PDF gibt es dafür
  kein Ticket-Wort. Das ginge nur, wenn der Kern das PDF in PostScript umwandelt (siehe SCHNIPSEL-10). Bis dahin
  wählt das Gerät selbst („Druckassistent“).
- Die Streifen im Posterdruck passen zu Economy (1 Durchgang); Qualität hat 4. Bestätigt ist das nicht.
- Kontrolle: Unter Windows liest der Zusatz einmal je Drucker die Beschreibungsdatei (PPD) des installierten Treibers,
  nur lesend, und schreibt ihre Ticket-Zeilen ins Protokoll (`driver`). Weicht der Treiber von Driver Express 1.35 ab,
  sieht man es dort. Am Druck ändert das nichts.

Der Druckweg bricht mit einer Meldung ab, statt falsch zu drucken:

- **Rolle unbekannt**: Die Rolle wurde nicht vom Gerät gelesen (kein „Roll N“). Rollen neu lesen.
- **Keine Geräteadresse**: unter „Rollen …“ eintragen.

Ein Fehler beim Senden (Gerät nicht erreichbar, Warteschlange abgelehnt) kommt als Meldung, der Zusatz bleibt an.

## Woher die Grammatur kommt

In dieser Reihenfolge:

1. **Aus der Tabelle „Grammatur je Papier“** in den Einstellungen des Zusatzes. Jedes Papier, das einmal an einer
   Rolle gelesen wurde, steht dort als Zeile, auch nach einem Neustart. 0 heißt: automatisch. Dein Eintrag geht
   vor, weil das Gerät womöglich für alle Papiere denselben Wert meldet.
2. **Vom Gerät**, Spalte 20 der Eingabetabelle (`prtInputMediaWeight`).
3. **Aus dem Papiernamen**, wenn dort eine Zahl mit „g“ steht: „Papier 80 g“, „Bond 80gsm“, „160 g/m²“.

Fehlt die Grammatur bei zwei Rollen gleicher Breite oder ist sie gleich, nimmt der Kern weiter die erste Rolle. Das
steht dann im Protokoll („same width, grammage missing or equal“). Abhilfe: In der Tabelle für dieses Papier die Grammatur eintragen.

Die Tabelle hängt am Papiernamen, nicht an der Rollennummer. Wechselt das Papier die Rolle, stimmt die Grammatur
trotzdem.

## Was über das Gerät bekannt ist

- Laut Einstellungs-Zusammenfassung des Geräts: **kein IPP, kein Port 9100, LPR an.** Passermark kann die Rollen also
  nur per SNMP lesen. „Materialquelle: Automatisch“, „Farbmodus: Farbe“, „Ziel für Druckaufträge außer Kraft
  setzen: Nein, gemäß Angabe im Job Ticket“.
- Übliche Rollen: 914 mm 160 g, 914 mm 80 g, 841 mm 80 g, 594 mm 80 g. Sie wechseln mehrmals am Tag.
- Gerät vor Ort (Protokoll, Dez. 2026): `Oce, ColorWave3600 R6.1`. Es meldet die Rollen als „Roll 1“ bis „Roll 4“
  und die Grammatur in Spalte 20 richtig. Passermark wählte die richtige Rolle, das Gerät druckte trotzdem von der
  ersten passenden.
- Laut Handbuch der 3600 erkennt das Gerät Job-Tickets, die in der Datei stecken (Meldung „Konflikt bei den
  Druckeinstellungen …“).

Noch **nicht am Gerät geprüft**:

- ob die 3600 das Ticket im OJT-2.0-Format vor einem PDF über LPR annimmt. Das Handbuch beschreibt ältere
  Océ-Geräte;
- ob „roll 2“ bei der 3600 „Roll 2“ ist. Laut Handbuch legt das Gerät die Zuordnung der Nummern fest.

## Protokoll

`addon-colorwave3600.log` im Protokollordner, wenn Fehlerprotokolle an sind. Bei jedem Rollenlesen:

- die Gerätebeschreibung (`sysDescr`);
- alle Rohzeilen der Eingabetabelle, wie das Gerät sie meldet;
- die daraus gelesenen Rollen mit `weight_from` (`setting`, `device`, `name` oder leer).

Bei jedem Druck über den Druckweg: Warteschlange, Rolle, Kopien und das ganze Ticket (`route: send`), dann
`route: sent` mit der Auftragsnummer oder `route: failed` / `route: refused` mit dem Grund.

Dazu fehlende Adresse, keine SNMP-Antwort, gleiche Breiten mit fehlender oder gleicher Grammatur.

## Zu welchen Druckern der Zusatz passt

Druckername oder Modell enthält `colorwave 3600`, `colorwave3600` oder `cw3600`. Groß-/Kleinschreibung zählt nicht.
Beispiele: „Colorwave 3600-PS“, „Colorwave 3600-HPGL2“, „Océ ColorWave 3600“.

Die Geräteadresse findet der Kern wie immer: eigener Eintrag unter „Rollen …“, Verwaltung oder Druckeranschluss.

## Testliste vor Ort

1. Zusatz installieren: *Addons* → *Quellen …* → Passermark → *Branch …* `geraet/colorwave3600`, oder das ZIP mit
   *Aus Datei installieren …*. Fehlerprotokolle einschalten.
2. Plan & Poster, ColorWave wählen, *Rollen neu lesen*. Erwartet: vier Rollen mit Breite und Grammatur.
3. Der Addon-Knopf zeigt „LPR mit Rollenwahl (Job-Ticket)“.
4. 160-g-Rolle in Rolle 1, 80-g-Rolle gleicher Breite in einer anderen Rolle. Großen Plan (über 841 mm breit) in
   Farbe drucken. Erwartet: 914 mm 80 g.
5. Am Gerät nachsehen (WebTools Express → *Aufträge*, Bedienfeld): Kommt der Auftrag mit seinem Namen an? Druckt es nichts, oder steht der Tickettext auf dem
   Papier: Das Gerät nimmt das Ticket so nicht an. Dann „Form des Job-Tickets“ umstellen und noch einmal drucken.
   Protokoll über *Fehler melden …* mitschicken, mit Teil `addon-colorwave3600.log`.
6. Kommt er auf 160 g, obwohl im Protokoll `MediaSource roll` mit der Nummer der 80-g-Rolle steht: Die Nummern
   zählen am Gerät anders. Protokoll mitschicken.
7. Zwei Kopien drucken. Erwartet: zwei, nicht vier.
8. Einen Plan in Graustufen drucken. Erwartet: Abbruch mit Meldung, kein Druck.
9. Rolle wechseln (anderes Papier auf eine andere Rolle), Rollen neu lesen, wieder drucken.
