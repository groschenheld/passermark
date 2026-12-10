# Änderungen – Zusatz Canon/Océ ColorWave 3600

[English](CHANGELOG.md) · **Deutsch**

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
