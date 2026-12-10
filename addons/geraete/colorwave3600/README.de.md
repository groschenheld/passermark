# Zusatz: Canon/Océ ColorWave 3600 (Plan & Poster)

[English](README.md) · **Deutsch** · Änderungen: [CHANGELOG.de.md](CHANGELOG.de.md)

Version 0.1.1 · braucht Passermark 1.21.0 (Zusatz-API 1) · GPL-3.0-or-later

Dieser Zusatz liest die Rollen der ColorWave 3600 selbst per SNMP aus und gibt jeder Rolle ihre Grammatur mit. Liegen
zwei Rollen gleicher Breite drin (914 mm 160 g und 914 mm 80 g), geht ein Plan damit auf die 80-g-Rolle statt auf
die erste Rolle. Gedruckt wird weiter über den Treiber oder LPR des Kerns. Farbe und Qualität fasst der Zusatz nicht an.
Ohne installierten Zusatz ändert sich an Passermark nichts.

## Was der Zusatz anmeldet

| Haken | Wirkung |
|---|---|
| `on_rolls` | Rollen per SNMP vom Gerät (Printer-MIB, Eingabetabelle nach RFC 3805): Breite, Restlänge, Papier, Grammatur. Antwortet das Gerät nicht oder meldet es keine Rolle, liest Passermark die Rollen wie bisher. |
| `add_settings` | SNMP-Community (Standard `public`) und eine Tabelle „Grammatur je Papier“. |

Ränder, Rollenwahl und Drehung bestimmt der Kern.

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
  nur per SNMP lesen.
- Übliche Rollen: 914 mm 160 g, 914 mm 80 g, 841 mm 80 g, 594 mm 80 g. Sie wechseln mehrmals am Tag.

Noch **nicht am Gerät geprüft**:

- ob die 3600 die Grammatur in Spalte 20 meldet;
- wie sie ihre Papiere und Rollen nennt;
- ob sie SNMP v2c oder nur v1 spricht. Der Zusatz versucht beides.

Meldet das Gerät die Grammatur in Spalte 20, liest auch der Kern sie schon. Dann liegt das 160-g-Problem woanders,
etwa daran, dass das Gerät die Rollenwahl des Treibers nicht befolgt. Das Protokoll zeigt, welcher Fall vorliegt.

## Protokoll

`addon-colorwave3600.log` im Protokollordner, wenn Fehlerprotokolle an sind. Bei jedem Rollenlesen:

- die Gerätebeschreibung (`sysDescr`);
- alle Rohzeilen der Eingabetabelle, wie das Gerät sie meldet;
- die daraus gelesenen Rollen mit `weight_from` (`setting`, `device`, `name` oder leer).

Dazu fehlende Adresse, keine SNMP-Antwort, gleiche Breiten mit fehlender oder gleicher Grammatur.

## Zu welchen Druckern der Zusatz passt

Druckername oder Modell enthält `colorwave 3600`, `colorwave3600` oder `cw3600`. Groß-/Kleinschreibung zählt nicht.
Beispiele: „Colorwave 3600-PS“, „Colorwave 3600-HPGL2“, „Océ ColorWave 3600“.

Die Geräteadresse findet der Kern wie immer: eigener Eintrag unter „Rollen …“, Verwaltung oder Druckeranschluss.

## Testliste vor Ort

1. Zusatz installieren: *Addons* → *Quellen …* → Passermark → *Branch …* `geraet/colorwave3600`, oder das ZIP mit
   *Aus Datei installieren …*. Fehlerprotokolle einschalten.
2. Plan & Poster, ColorWave wählen, *Rollen neu lesen*. Erwartet: vier Rollen mit Breite. Steht bei den beiden
   914-mm-Rollen eine Grammatur?
3. Fehlt sie: *Addons* → ColorWave → *Einstellungen …* → in der Tabelle beim Papier der 80-g-Rolle 80, bei der
   160-g-Rolle 160 eintragen. Rollen neu lesen.
4. Großen Plan (über 841 mm breit) drucken. Erwartet: 914 mm 80 g.
5. Kommt er trotzdem auf 160 g, obwohl Passermark die 80-g-Rolle gewählt hat: Das Gerät befolgt die Rollenwahl des
   Treibers nicht. Das Protokoll (*Addons* → *Protokoll*) über *Fehler melden …* mitschicken.
6. Rolle wechseln (anderes Papier auf eine andere Rolle), Rollen neu lesen, wieder drucken.
