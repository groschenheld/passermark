# Changelog – Add-on Epson SureColor T7700D

**English** · [Deutsch](CHANGELOG.de.md)

## 0.1.1

Still needs Passermark 1.21.0. Not yet confirmed at the device.

### Plans

- No orientation default of its own any more (before: "short side across"). The core rotates automatically: least paper, up to 3 mm of edge may be trimmed, the 5 mm margin of plans stays white. So an A2 goes across the 594 roll, an A1 across the 841 roll, an A0 along the 841 roll. "Lage" (orientation) in the dialog and saved settings still take precedence.

## 0.1.0

First version, needs Passermark 1.21.0 (add-on API 1). Not yet confirmed at the device.

### Rolls and paper

- Width, paper and grammage per roll are read from the device over IPP. The order of addresses: an IPP port named in the address itself, ipps on 631 and 443 (as the core does), last plain ipp on 631. This also works with the machine fleet, which speaks only ipp, even when the queue is set up as socket or LPD. Socket and LPD ports are never asked. The port that answered is tried first next time. If the device does not answer at all, Passermark reads the rolls as before.
- Every paper read stays as a row of the calibration in the settings, also after a restart. It is remembered when the rolls are read and before every print over the add-on.

### Plans

- On the Epson, plans go with the short side across the roll by default, so large plans run along the roll. If a plan does not fit that way, it is rotated as usual. "Lage" (orientation) in the dialog and saved settings still take precedence.

### Print route "Epson IPP (add-on)"

- PWG raster goes straight to the device, without a driver, with the settings worked out at the device:
  - no media-size;
  - roll in media-col and in the raster header;
  - margins 3 mm, page = roll width, at least 220 mm long;
  - 600 dpi, quality high.
- Driver, IPP, LPR and 9100 remain available unchanged.
- If the roll or paper type does not match, the message comes before printing instead of a job held at the device. If the printer holds the job anyway, Passermark reports it with the reason.
- If the device reports more than 5 mm top/bottom margin for the roll (menu "Ränder oben/unten"), the add-on warns before printing. According to the Epson manual, that strip otherwise stays white.
- Greyscale on paper without pure black is printed with all inks (process-monochrome), with a note. Greyscale never becomes a colour print.
- If the printer is busy, the job waits and is sent again every 15 s, for at most 30 minutes.

### Calibration per material

- Brightness, contrast and colour temperature per paper read on a roll, neutral out of the box.
- Which row applies is decided by the paper name the add-on reads from the device when printing. This also holds when the core read the rolls itself (e.g. "stationery" there instead of "Plain Paper").
- Paper white and black stay. Greyscale gets no colour temperature.
- Only works on the add-on's print route.

### Log and docs

- Every step goes into the add-on log `addon-epson-t7700.log` when error logs are on: rolls with margins, attributes sent, answers of the printer, job state, missing address.
- README with the device settings from the Epson manual:
  - margins, paper size check, roll switching;
  - error notices, length accuracy;
  - auto rotate, select target.
- Plus a test list for checking on site.
