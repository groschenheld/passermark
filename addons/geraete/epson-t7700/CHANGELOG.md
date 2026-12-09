# Changelog – Add-on Epson SureColor T7700D

**English** · [Deutsch](CHANGELOG.de.md)

## 0.1.0

First version, needs Passermark 1.21.0 (add-on API 1). Not yet confirmed at the device.

- Rolls from the device: width, paper and grammage per roll are read over IPP (ipps, port 631). If the device does not answer, Passermark reads the rolls as before.
- Plans on the Epson go with the short side across the roll by default. The large plan now lies along the roll; if it does not fit that way, it is rotated as usual. "Lage" (orientation) in the dialog and saved settings still take precedence.
- New print route "Epson IPP (add-on)": PWG raster straight to the device, without a driver, with the settings worked out at the device (no media-size, roll in media-col and in the raster header, margins 3 mm, page = roll width, at least 220 mm long, 600 dpi, quality high). Driver, IPP, LPR and 9100 remain available unchanged.
- Roll or paper type does not match: message before printing instead of a job held at the device; if the printer holds the job anyway, Passermark reports it with the reason.
- Greyscale on paper without pure black: printed with all inks (process-monochrome), with a note. Greyscale never becomes a colour print.
- Busy printer: the job waits and is sent again every 15 s, for at most 30 minutes.
- Calibration per material: brightness, contrast and colour temperature per paper read on a roll, neutral out of the box; paper white and black stay; no colour temperature for greyscale; only on the add-on's print route.
- Every step goes into the add-on log `addon-epson-t7700.log` (when error logs are on): rolls, attributes sent, answers of the printer, job state.
- Top/bottom margin: if the device reports more than 5 mm for the roll (menu "Ränder oben/unten"), the add-on warns before printing. According to the Epson manual that strip stays white otherwise. The value is logged for every roll.
- README: device settings from the Epson manual (margins, paper size check, roll switching, error notices, length accuracy, auto rotate, select target) and additions to the test list.
- Calibration: every paper read on a roll stays as a row in the settings, also after a restart. Before, the window only knew the papers of the running session and stayed empty otherwise.
- Address: if the device does not answer on port 631, the add-on tries port 443 (as the core does). The port that answered is tried first next time. A missing address is now logged.
