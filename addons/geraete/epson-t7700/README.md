# Add-on: Epson SureColor T7700D (Plan & Poster)

**English** · [Deutsch](README.de.md) · Changes: [CHANGELOG.md](CHANGELOG.md)

Version 0.1.0 · needs Passermark 1.21.0 (add-on API 1) · GPL-3.0-or-later

This add-on prints plans and posters straight to the Epson over IPP, without a printer driver. It reads the rolls and the paper from the device and has a calibration per material. Without the add-on installed, nothing changes in Passermark.

## What the add-on registers

| Hook | Effect |
|---|---|
| `on_rolls` | Rolls read from the device over IPP (`ipps://<address>:631/ipp/print`): width, paper, grammage. If the device does not answer, Passermark reads the rolls as before. |
| `on_plan_defaults` | Plans: short side across the roll (`rotate: short`). If the plan does not fit that way, the core rotates it as usual. This is only a default: the "Lage" (orientation) setting in the dialog still applies, and a saved setting takes precedence. |
| `add_route` "Epson IPP (add-on)" | Own print route next to driver, IPP, LPR and 9100. Chosen under "Print route …". |
| `add_settings` | Quality (high/normal) and calibration per material. |

Margins, roll choice and rotation are decided by the core. The add-on prints exactly the page the core has computed.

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

## Calibration per material

Every material read on a roll gets a row with brightness, contrast and colour temperature (each −50 to +50).

- Out of the box everything is 0. The raster then goes out unchanged.
- Paper white and black never move: no tone on blank paper, no grey instead of black.
- Greyscale jobs only get brightness and contrast. Colour temperature would tint the grey and is not applied there.
- The calibration only works on the "Epson IPP (add-on)" route. Over the Windows driver, LPR and 9100, Passermark prints unchanged as before.

The material name comes from the device, e.g. "Plain Paper", "Premium Glossy" or the name of a user paper. It is deliberately not translated, because it is also the key of the calibration row.

## Known pitfalls

- If the Epson is set to "paper setting mismatch → hold job" and the paper type at the device does not match the job, the job is held. The add-on reports this. Releasing or cancelling the job has to be done at the device.
- Several user papers share the media type `com.epson-usersetting`. For the calibration the add-on can only tell them apart if the device reports a name (`media-info`).
- The device address comes from the core (port, registry, administration). A WSD port has no address: then enter the address under "Print route …".

## Test list at the device

Error logs must be on before testing. After the test, send the report as usual; the add-on log `zusatz-epson-t7700.log` is then included.

1. Install the add-on and read the rolls again: width and paper per roll are correct.
2. Small plan in greyscale on roll 1: prints, no hold, really grey.
3. Large plan that used to be set across the roll and cut off: now lies along the roll, is complete, margins are right.
4. Large, complex CAD plan: note the time and the result.
5. Poster in colour: compare the colour with and without calibration.
6. Set a wrong paper type at the device: message instead of a silent hold.

## Tests

```
python3 addons/geraete/epson-t7700/tests/test_epson_calib.py
python3 addons/geraete/epson-t7700/tests/test_epson_pwg.py
python3 addons/geraete/epson-t7700/tests/test_epson_route.py
python3 addons/geraete/epson-t7700/tests/test_epson_texts.py
```

Until the framework is on main, the tests run against an API stub (`tests/_stub.py`) and a fake Epson on localhost (IPP over HTTP).
