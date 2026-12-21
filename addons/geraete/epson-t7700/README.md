# Add-on: Epson SureColor T7700D (Plan & Poster)

**English** · [Deutsch](README.de.md) · Changes: [CHANGELOG.md](CHANGELOG.md)

Version 0.2.0 · needs Passermark 1.21.5 (add-on API 1) · GPL-3.0-or-later

This add-on prints plans and posters straight to the Epson over IPP, without a printer driver. It reads the rolls and the paper from the device. The calibration is done by the core. Without the add-on installed, nothing changes in Passermark.

## What the add-on registers

| Hook | Effect |
|---|---|
| `on_rolls` | Rolls read from the device over IPP: first an IPP port named in the address itself (machine fleet in ports mode, 6310 …), then `ipps` on 631 and 443 as in the core, last plain `ipp` on 631 (machine fleet with its own IP). Ports of socket and LPD queues (9100, 515) are never asked. Read are width, paper, grammage. If the device does not answer, Passermark reads the rolls as before. |
| `add_route` "Epson IPP (add-on)" | Own print route next to driver, IPP, LPR and 9100, registered with `calibrate=True`: the core applies the calibration to every strip. Chosen under "Print route …". |
| `add_settings` | Quality (high/normal). |

Margins, roll choice and rotation are decided by the core. The add-on prints exactly the page the core has computed. It registers no orientation default of its own: with "Lage" (orientation) set to automatic, the core takes the roll that uses the least paper and trims up to 3 mm of edge (the 5 mm margin of plans stays white). So an A2 goes across the 594 roll, an A1 across the 841 roll and an A0 along the 841 roll. Anyone who saved "Lage" as their own default sets it to automatic and saves again.

## Facts found at the device (Epson print program, Nov./Dec. 2026)

- **Never send `media-size`.** With width × length the Epson takes the job for a custom sheet and reports "paper type/size error".
- **`media-col`** holds the roll (`roll-N`), all four margins at 3 mm (`300`) and the media type. The media type is sent only if it is not a user paper (`com.epson-usersetting`).
- **PWG header `MediaPosition` = roll (39 + N).** With 0 the Epson reports "paper size or type or path mismatch" on every job.
- **Page width = roll width, rounded down to whole points.** Even a fraction of a millimetre too wide leads to "paper type/size error".
- **Shortest length 220 mm.** Shorter pages are filled up with white.
- **600 dpi, 8 bit, sRGB or sGray.** Plans without smoothing, posters with.
- **`print-quality` 5, `print-scaling` none, `copies` 1.** Copies are repeated pages in the data stream.
- **Validate-Job first, then Print-Job.**
  - If the printer rejects `media` attributes, the add-on stops with a message. Otherwise the Epson holds the job at the device.
  - If it rejects `monochrome` (pure black on photo paper), the add-on prints with `process-monochrome` and shows a note.
- **Busy (0x0506/0x0507):** try again every 15 s, for at most 30 minutes.
- **After sending**, the add-on watches the job for about 40 s. If the printer holds it (`pending-held`), you get a message with the reason instead of "printed".
- **Top/bottom margin:** if the device reports more than 5 mm for the roll, the add-on warns before printing. It still prints. Whether the device reports the menu setting this way over IPP is not yet confirmed at the device; the log shows the value for every roll (`margins_tb`).

## Device settings according to the Epson manual

From the user manual of the SC-T7700D series (CMP0316-06, German edition). These are Epson's statements, not yet checked at the device. Menu names are given as on the German control panel.

| Setting at the device | Where | Why it matters |
|---|---|---|
| **Ränder oben/unten** (top/bottom margins: Standard, 3/3, 15/15, 20/15, 45/15 mm) | Papiereinstellung → Rolle N → Erweiterte Papiereinstellungen (p. 156) | If the menu margin is larger than the job's, the menu wins and that strip stays white. The page is not scaled down (p. 80, 222). "Standard" depends on the paper; factory values are 3 mm or 15 mm. Plans carry 5 mm of margin: with 15 mm, 10 mm are missing at the top and at the bottom. Choose 3/3 for plans. The figure on p. 80 also names 3 or 15 mm left/right, but only top/bottom can be set in the menu. |
| **Papiergröße Prüfen** (check paper size) | same place (p. 156) | When on, the device measures the roll width itself. When off, the width typed in by hand counts, and that is what the add-on reads. When off, the device may also print past the paper edge (p. 222). Leave it on. |
| **Rollenwechsel** (roll switching: Auto, Rolle 1, Rolle 2) | Allgemeine Einstellungen → Druckereinstellungen → Papierquelleneinst. → Einrichtung Rollenpapier (p. 168) | With Auto the device may switch rolls by paper type, width and remaining length. The manual does not say whether it then overrides the roll named in the job. If a plan ends up on the wrong roll, look here. |
| **Typabstimmung** (type matching) | Rollenwechsel → Auto → Papiertyp (p. 101 f.) | With type matching the device only prints on paper that matches the job. With Deaktiv. it prints even if the paper type at the device and in the job differ. |
| **Papiergrößenhinweis / Papiertyphinweis** (paper size / paper type notice) | Druckereinstellungen → Fehlerhinweis (p. 169) | Probably the messages with which the device holds jobs on wrong paper. For the "wrong paper type" test, note how they are set. |
| **Papiereinzug Einst. → Längengenauigkeit priorisieren** (paper feed adjustment, length accuracy) | Papiereinstellung → Rolle N → Druckeinstellungen (p. 155) | For plans true to scale. If a plan's length is off, it is corrected here per paper type, not in Passermark. |
| **Menü PS → Autom. Drehen** (auto rotate) | Druckereinstellungen (p. 174) | The T7700D has PostScript 3 and PDF 1.7 built in. If another route sends PDF, the device may rotate the page by 90° itself. The add-on sends raster and is not affected. |
| **Universaldruckeinstell. → Ziel wählen** (select target: poster/document, GIS, CAD/line drawing, off) | Druckereinstellungen (p. 173) | Colour processing in the device. The manual does not say whether it also applies to IPP raster. Note the setting when comparing colours. |

More: roll width 254 to 1118 mm, shortest length 220 mm (p. 80, 259). Below 1.5 m of paper left the device ejects the roll (p. 62). If the end of the roll runs into the print, the print is distorted (p. 80). If the paper type at the device does not match the paper, colours get uneven and the surface scuffs (p. 61).

## Calibration

From 0.2.0 on the core calibrates (Passermark 1.21.5): per print condition (printer + material + colour/greyscale), with "Anpassung:" (adjustment) in the plan/poster window and "Für dieses Material speichern" (save for this material). The add-on registers its print route with `calibrate=True`. So the core applies the fine correction and the adjustment to every strip the add-on rasterises. The add-on itself no longer lays a curve on top, which would correct twice.

- The table "Kalibrierung je Material" (calibration per material) of 0.1 is gone. Its values stay in the add-on's settings. The core takes them over once as fine correction of the print condition.
- The material is the paper name from the device, e.g. "Plain Paper", "Premium Glossy" or the name of a user paper. It is deliberately not translated.
- If the rolls show "(IPP)" instead of "vom Gerät (Addon)" (from the device, add-on), the core read them itself because the add-on did not reach the device. The paper is then called "stationery" instead of "Plain Paper" and is a different material for the core. Addons → Epson → "Protokoll" (the log) shows why (`rolls: device not reachable` with address and error).

## Known pitfalls

- If the Epson is set to "paper setting mismatch → hold job" (see type matching and error notice above) and the paper type at the device does not match the job, the job is held. The add-on reports this. Releasing or cancelling the job has to be done at the device.
- Several user papers share the media type `com.epson-usersetting`. As materials they only differ if the device reports a name (`media-info`).
- The device address comes from the core (port, registry, administration). A WSD port has no address: then enter the address under "Print route …".

## Test list at the device

Error logs must be on before testing. After the test, send the report as usual; the add-on log `addon-epson-t7700.log` is then included.

1. Install the add-on and read the rolls again: width and paper per roll are correct.
2. Small plan in greyscale on roll 1: prints, no hold, really grey.
3. Large plan that used to be set across the roll and cut off: now lies along the roll, is complete, margins are right. Note the roll's "Ränder oben/unten" at the device first. If the margin warning appears, print once with 15 mm and once with 3/3.
4. Large, complex CAD plan: note the time and the result.
5. Poster in colour: print with "Anpassung:" (adjustment) brightness +20, it must be lighter; afterwards the adjustment is back at 0. Note "Ziel wählen" at the device.
6. Set a wrong paper type at the device: message instead of a silent hold.

## Tests

```
python3 addons/geraete/epson-t7700/tests/test_epson_core.py
python3 addons/geraete/epson-t7700/tests/test_epson_pwg.py
python3 addons/geraete/epson-t7700/tests/test_epson_route.py
python3 addons/geraete/epson-t7700/tests/test_epson_texts.py
```

`test_epson_core.py` loads the add-on through the real framework (`pdfdruck/addons.py`) and prints through the core. With a core older than 1.21.5 it reports "skipped". The other tests run against an API stub (`tests/_stub.py`). In all of them the printer is a fake Epson on localhost (IPP over HTTP).
