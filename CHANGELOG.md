# Changelog – Passermark

**English** · [Deutsch](CHANGELOG.de.md) · [Magyar](CHANGELOG.hu.md) · [Français](CHANGELOG.fr.md) · [Español](CHANGELOG.es.md)

## 1.21.7

- Reset in the print dialog: a yellow field with reset symbol stands directly under the step-and-repeat tab. It resets everything, including step and repeat with step 2; only the printer stays. The Windows print method stays too - it is stored per printer and does not belong to the single job.
- Plan and poster window: the former button "Standard" is now yellow and called "Reset to default"; it also discards the deviations of single plans; printer, files and quantities stay.
- PostScript hint under Windows: when PostScript is chosen, the print dialog asks the driver once in the background. If the driver cannot PostScript, a warning stands under "Print method" that the job goes out as raster; the warning for large jobs then no longer offers "send with PostScript" for such a printer.
- More measuring points in druck-vorschau.log: sending is recorded in parts - prepare, set, save, colour, driver; the sheet overview records the total time from the click to the window and how long the window takes to build with the preview images; also measured: page formats, step and repeat, and the printer change.
- Fixed: "Calibrate ..." in the plan and poster window was always greyed out - the button looked for a document window as parent, which the plan window does not have. It now takes an open document window; when no material is known, it opens the calibration window only with the printer.
- The print dialog shows at every print whether the calibration of the print condition is applied - "Applied at this print ..." or "NOT applied" with the reason. The add-on log notes core-calibration with the condition and whether it took effect.
- With the roll choice "Automatic" the calibration box now shows something too: when all rolls carry the same material, its calibration stands there; otherwise a hint. A roll without material gets no calibration, and the box says so.
- Cancelling the send under Windows: while Passermark sends over the Windows driver, a progress window with Cancel stands open, in plan and poster printing too. On cancel nothing lands in the Windows queue any more, and the log shows cancelled true.

## 1.21.6

- Test charts: ArgyllCMS now generates the test strips, fitting the chosen measuring device, for example i1Pro, i1Pro3+ or ColorMunki. Quick about 250 patches, full about 950, greyscale 50 or 100. Paper A4, A3, Letter or an own roll size width by length; content grey wedge, the ramps of the three channels and red, green and blue, plus evenly spread mixed colours that ArgyllCMS adds. The window shows how many strips per page come out.
- Measuring: "Measure strips ..." opens a terminal window; ArgyllCMS leads through strip by strip and reports a wrongly measured row; afterwards the result comes into the window by itself. For devices without strip mode there is field by field. A broken measurement can be continued.
- The test chart belongs to the print condition: it is saved with it, so everyone measures the same chart; "new create" asks and then deletes reference and correction.
- Printing: the print dialog stands on original size for the test chart; over plan print there is an own entry. Fixed: over plan print the chart would have got the correction; that is now prevented.
- Fixed: the duplex preview in the print dialog always drew the back in the format of the front; mixed formats stood squeezed. The back now has its own format, front and back lie side by side or below each other in the same scale, and the printable area is drawn for each page on its own.
- Print method per printer under Windows: in the print dialog a new line "Print method" stands under the printer; to choose: default from the settings, automatic raster, raster with JPEG, PostScript, vector. Every printer remembers its own method; for all others the default from the settings keeps applying. A printer with direct print shows the line greyed out, because the PDF then goes to the device without a driver. The choice counts everywhere where Passermark prints over the Windows driver, also in plan and poster printing.
- Warning for large jobs: if more than about 1.5 GB of raster data would go to the driver, Passermark asks before sending; then you can send with PostScript (remembered for this printer), raster anyway or abort.
- Fixed: the "Adjustment" row made the print dialog flicker: with a narrow window its fields switched between side by side and below each other, and the dialog rebuilt the layout in a loop - the window was redrawn and the preview recalculated on every switch, ending in "not responding" on large files. The row now keeps a fixed minimum width, the hint text simply wraps, the storage path shows as a tooltip; the same applies to plan and poster printing. The preview also recalculates only when something really changes.
- Fixed: the calibration window from the print dialog hooked itself to the main window as a modal dialog; on GNOME-like window managers it therefore landed in the corner of the main window's screen and dragged the main window along when moved. It now belongs to the window you open it from, comes up centred over it on the same screen, moves on its own and closes with that window. It never grows bigger than the screen; when space is missing the content scrolls. The line "Calibrated at ..." in the print dialog refreshes as soon as you save in the calibration window or close it.
- Material from the device in the calibration window: as soon as a printer is chosen, the window asks in the background what is loaded; the button "Read from device" asks again. Rolls of plotters stand in the material list with their medium, over the add-on, otherwise over IPP or SNMP; on plotters the first roll is preselected. Devices with RIP such as Fiery or PRISMAsync report over IPP what lies in the trays - it stands under the list, with the reason when the device reports nothing. Paper types of the driver also stand in the list, as "Driver - ...". The assignment stays your choice: plan printing ties the calibration to the material of the roll, the normal print dialog to the paper type of the driver, and the name from the tray does not always fit the name in the driver.
- ArgyllCMS folder: under "3 - Measure" stands where ArgyllCMS comes from, next to it the button "ArgyllCMS folder ...". If Passermark does not find it when creating or measuring, the message offers "Choose folder ..." right away; you can choose the folder itself or the bin folder inside, and Passermark remembers the choice. The same applies to the paper measurement.

## 1.21.5

- Print conditions: printer + material + colour or greyscale. For every condition Passermark lays down a file, without admin rights. It is looked for in this order: in the folder from the administration, new field "Calibrations:", for example a network share; in the shared print folder under kalibrierung; otherwise with the user, with the hint "saved only for you".
- "Adjustment" in the print dialog and in the plan/poster window: brightness, contrast, temperature for this one print; afterwards everything stands at 0 again.
- "Save for this material" turns the adjustment into the fine correction of the print condition; it then applies to every print on this material, for everyone.
- Works only where Passermark rasters itself: add-on print routes and Windows in raster mode. On the other ways the field is greyed out, with the reason underneath.
- Add-ons can hand their calibration over: register with calibrate at api.add_route and ask for version 1.21.5 in addon.json; the core takes over the stored values at the first print per material; the add-on no longer needs its own curve and settings table.
- Existing shared folders keep working; run the setup of the shared folder once again so that the folder kalibrierung is created.

## 1.21.4

- Edit log in the result PDF: every edit by Passermark is noted in the PDF - colour rules, bleed, CMYK, repairs, keeping RGB, rasterizing, CutContour, imposing and all other tools, in the program, on the command line and in workflows. An entry says what was done, when and with which version; of the settings only those that deviate from the default are listed.
- Stored in the standard XMP history: Acrobat and other programs show it too, and entries from InDesign and other programs are kept. Shown under Properties in the new tab "Changes" and at inspect.
- No entry when the file stays unchanged. Encrypted PDFs and PDFs with a broken XMP are left alone; a job never fails because of the log. Not yet included are edits directly in the window - text and objects, turning or deleting pages; they do not run through jobs.
- The sidebar can be undocked into its own window: it remembers its place over the restart; when the monitor is unplugged it comes back next to the main window. Own icons for undocking and docking, built in the style of the existing ones.

## 1.21.3

- Sets for add-on print routes: a route can register for sets with api.add_route; Passermark then calls it once per set, and job.parts carries every plan of the print with its PDF, roll, orientation, quantity and title. job.copies tells the number of sets, job.collate whether they are sorted; the copies are made by the device, as with the printer driver. If a plan appears twice in a set, its page is twice in that PDF. Routes without this registration keep running sheet by sheet, nothing changes for them.
- Greyscale for add-on print routes: with the grey option set, Passermark converts every PDF to grey beforehand for greyscale prints, the same way as over LPR since 1.21.2, and marks the job accordingly; if the conversion fails, nothing goes out. Without the option everything stays as before - routes that render their grey themselves do not need Ghostscript for it.
- Compatibility: api.add_route ignores unknown options from now on, later extensions do not break existing add-ons this way. Add-ons that use the new options should ask for version 1.21.3 in their addon.json.

## 1.21.2

- Fixed: greyscale printing over the direct print ways LPR and port 9100 had no effect since 1.20.3 - the job went out in colour. These ways cannot ask the device for greyscale, only IPP can; up to 1.20.2 Passermark rastered to grey beforehand, and that step was lost with the plan & poster rework. Now the PDF is converted to pure grey before sending; lines and text stay vectors, plans stay sharp.
- If the conversion is not available, for example without Ghostscript, the job aborts with a message; it never goes out in colour.
- Colour printing over these ways is unchanged; over the Windows driver, over IPP and over the print route of an add-on greyscale already worked.
- The log print-direkt.log shows gray_pdf: true for grey jobs, and the byte count differs from the colour print - that is how to check at the device whether it took effect.
- Shapes "to the final format": the overfill now reaches beyond the cut there too - as vector, mirrored or stretched beyond the final format, the same way as the generated bleed; new setting "Overfill type" chooses. Mirrored pulls the content at the edge turned around into the overfill, stretched pulls it apart - with text at the edge stretched is the right choice.
- The overfill always reaches at least the set value over the cut line and grows with the shape if it stands out over the final format; real bleed in the file wins; with a fixed overfill colour the result is an even border in that colour; the preview shows the overfill.
- Fixed: with shapes "to the final format" the overfill was missing and existing bleed was even cut off. Around the motif and around the contour the overfill keeps coming from the neighbouring pixels - there the motif usually sits on white ground and mirroring would only pull white outwards; the new setting is therefore only available for "to the final format".

## 1.21.1

- One path for rolls: "Reload rolls" in the plan & poster window, "Rolls ... -> Query" and printing now all go through the same function, which asks the add-on first and then the device as before. The plan window and printing show the same rolls, with every detail the add-on supplies, for example the paper weight; after "Reload rolls" the roll shows "from device (add-on)" and the papers are right away in the calibration.
- Fixed: in 1.21.0 the buttons "Reload rolls" and "Rolls ... -> Query" passed the add-on by and read the rolls without it; printing already asked the add-on.
- Fixed: the settings window of the add-ons was too narrow; the content is now fully visible.
- New test that checks the way over the buttons.

## 1.21.0

- Add-ons: solutions for single devices, for example a dedicated print route, rolls straight from the device or a calibration per paper; they are not part of the installation and are only installed where they are needed. New "Add-ons" tab on the right after "Poster", also reachable through the plan & poster menu and the tools panel.
- Install with one click: available add-ons come from the Passermark repository on GitHub, every file is checked against its checksum, no token or account needed. Updates are checked together with the program update check, asked about once per new version and, on request, applied per add-on automatically; the settings are kept.
- More sources under Add-ons -> "Sources ...": GitHub repositories of other vendors, with a warning that add-ons contain program code; every add-on is updated only from the source it comes from. Install from file: any ZIP with an add-on folder containing addon.json, several add-ons in one ZIP too; if no checksum file sits next to it, a notice comes first.
- Removing is complete: files, settings, print route choice and log; the settings can be kept on request. Per add-on there are on/off, settings and its own log (addon-<id>.log); a faulty add-on is switched off for the session, Passermark keeps running.
- Plan & poster: with an add-on installed for the chosen printer, the window shows a badge next to the printer; there you choose the print route (the add-on's or "as configured") and open the add-on settings. An add-on can supply rolls from the device and set defaults, for example the orientation; what you saved as your own default wins. Without an add-on everything behaves as in 1.20.3.
- Direct printing: when the device rejects the roll, the paper type or the greyscale mode, Passermark aborts with a message; before, the job was sent anyway and hung at the device or came out in colour.
- Tools: new group "plan and poster" with "printer rolls" and "add-ons".
- Administration: new configuration key addons; enabled turns add-ons off completely, online only the GitHub query, user_sources decides whether users may add their own sources, sources prescribes sources for all users; add-ons for all users go into the administration folder under addons/.
- Smaller: the RGB tool is uniformly called "Tidy up RGB" in English everywhere.
- For developers: docs/addons.md (structure, addon.json, interface API 1), docs/addon.schema.json (JSON schema for editors), tools/build_addon.py (packs an add-on as a ZIP with .sha256) and tools/run_tests.sh (also runs the add-on tests); the setup and the AppImage now ship the standard modules that add-ons may use.
## 1.20.3

- Report a bug: reachable through the bug icon next to "Help"; anonymously (logs cleaned, editable preview) to issue.passwright.eu or through the pre-filled GitHub form; can be turned off in the administration.
- RGB for RIPs: new check points for RGB without a profile, grey or black as RGB and suspicious profiles; "care for RGB" is part of "fix everything" and now also a tool that creates a new document.
- Tool "rasterise ...": 150, 300 or 600 dpi, greyscale only and hard edges optional; creates a new document you can look at before printing, also from the command line.
- Print route straight to the device (IPP, LPR or port 9100) only as a special case behind the "print route ..." button.
- Faster check on CAD plans: the layers check now reads only the commands it needs.
- Fixed on Windows: saving in the installed administration no longer aborts, and the "error logs off" switch now also applies to druck-windows.log.
- Plan & poster: unchanged, as in 1.20.2.
## 1.20.2

- Check profiles: the check runs with a profile that decides per finding whether it is reported as an error, a warning, a note or not at all, with limits (resolution, smallest type, line width, bleed, ink coverage, PDF/X version ...). Built in: standard, offset (along PDF/X-4), GWG sheetfed offset (GWG2015), digital, large format and screen; own profiles in the profile editor, with import and export as JSON, chosen in the check panel or under Document -> check profile. Command line and workflows always check with "standard" unless told otherwise, so the result stays reproducible.
- New check points: ink coverage above the limit (the areas are found with Ghostscript), PDF/X version too old, Courier as a possible substitute font, own resolution limits for line art.
- Check panel, rebuilt for the narrow side bar: findings grouped by kind, serving as an overview, only groups with errors are expanded; every finding shows pages, message and a repair link; the view is chosen from a drop-down list; clicking a finding again jumps to the next spot.
- Check report as PDF: summary first, then the affected original pages with framed, numbered spots; also from the CLI with inspect --report.
- Fix everything: repairs layers, HDR pages, fonts, gradients, spot colours -> CMYK, RGB -> CMYK, overprint and bleed in one go and finally marks the file as PDF/X-4; every step can be switched off beforehand, and afterwards you see what is left to do by hand; also available as the job autofix for workflows and the CLI.
- Plan & poster: the open document can be handed over directly, edited or not, via the "Plan & poster" button or the menu; every file in the list is checked, a "check" column shows the result per plan, and Passermark asks before printing when something is wrong; colour profile, intent and driver colour adjustment can be chosen for a single print, for testing, and are never saved.
- Printing: new switch "turn the driver's colour adjustment off (this print only)", via ICM on Windows and the matching driver option on Linux; a plan print no longer changes the colour profile for later normal prints.
- Fixed: "text smaller than ..." now shows the page of the smallest text; when a too coarse image had already been reported on a page, further, only slightly too coarse images on it are now reported too.
## 1.20.1

- Undock the side bar: the button to the left of the page moves pages, check, colour, output preview and editing into their own window; the page itself gets wider. A second click or closing the window docks the bar back, with the same tab in front.
- The window always shows the document that is in front and follows the document tabs; check results, colour settings and thumbnails are kept. Size and position are remembered until the program ends, keyboard shortcuts also work while the side bar window has the focus.
## 1.20.0

- Overprint check and fix: the check reports white overprinting objects as an error (they disappear in print) and small knock-out black text up to 12 pt as a warning (risk of misregistration), both with their location; "Fix overprint" (Check -> transparency) changes exactly these spots and needs no Ghostscript; soft proof and colour picker simulate overprint (on by default).
- Output preview (Colour -> output preview, Ctrl+Alt+Y): separations to show and hide every ink including spot colours, and ink coverage with a limit - areas above the limit are outlined in red, with the maximum value and the share of the page above the limit; under the mouse the per-ink values and their sum.
- Colour rules (Colour -> colour rules): small text and thin lines in RGB, grey or four-colour black become 100 % K; spot colours can be renamed, merged ("HKS 43 K" / "HKS43K") or converted to CMYK; cut contours are unified under one name (default CutContour), optionally set to overprint.
- Create bleed (Pages -> create bleed): the margins are mirrored or stretched (default 3 mm), everything stays vector; trim and bleed box are set correctly afterwards, existing bleed is kept and only what is missing is added.
- Safety margin in the check: text and logos closer than 3 mm to the trim are a warning with their locations; the hint "not enough bleed" now points to "create bleed".
- Bleed in the print dialog: with bleed present, a hint shows pages and size and "use existing bleed" is preselected; missing bleed is only added on request ("add missing bleed when printing", off by default, mirror or stretch); crop marks always sit on the trim size.
- CLI: the new jobs colour rules and create bleed, overprint as a preflight fix, and the print settings doc_bleed, bleed_fill and bleed_mode.
- Fixed: squeezed windows are as high as their content needs; no crash when printing ("_FitHeight"); form labels no longer disappear in narrow windows; bleed of 0 mm behaves the same with and without crop marks; soft proof and CMYK preview also work with Pillow 10.2 (Ubuntu 24.04); Ctrl+Alt+Y brings the output preview to the front; two actions no longer share one internal name.
## 1.19.9

- Set page boxes (Pages menu): display area, bleed, trim and object box as distances from the sheet edge in millimetres, for all or for the selected pages; "Bleed = trim + 3 mm" with one click.
- Find and replace (Ctrl+H) replaces text in the original font, with a notice when characters are missing from the embedded subset.
- Compare before and after: the saved file next to the current state, changes marked in red, with a percentage.
- CMYK images with an embedded profile open as a PDF with that profile as the output intent.
- Narrow windows: side panels and windows with settings on the right (print dialog, variable data, separate objects, CutContour ...) get narrow instead of cutting things off, labels move above the fields, texts and headings wrap, buttons line up in equal columns; the tools bar narrows down to its symbols.
- Fixed: measuring with Ctrl snaps to image and vector edges again, and the crosshair shows on the page under the mouse; the soft proof works without changing anything in the dialog first (Windows in particular); no crash when closing while a colour check or a repair is still running; only opening another file counts for the last used folder.
## 1.19.8

- File → Export as image (Ctrl+Alt+E): pages as PNG, JPG or TIFF, one file per page or a multi-page TIFF; RGB, greyscale or CMYK with a print profile, transparent background for PNG. Also on the command line (`passermark-cli export`) and as a workflow step.
- SVG opens as a vector PDF via rsvg-convert (now bundled in the AppImage); the status bar says what opened it, and a notice appears when parts were rasterised.
- Colour: existing CMYK is read with the profile the file is separated for (output intent) instead of Ghostscript's default SWOP; the colour preview shows before and after with the same profile and says which case applies; the document properties show output intent, colour spaces and embedded profiles.
- File dialogs start in the last used folder (kept across restarts), the page arrangement survives a restart, and the status bar shows the running version ("Current: v1.19.8").
## 1.19.7

- Passermark can update itself: a tag v… now starts the Linux and Windows builds automatically, and both attach their files with checksums to the release. A tag with a suffix like v1.19.8-test1 becomes a pre-release.
- The release text comes from the matching ## 1.19.x section of the changelogs (English and German); the update dialog shows exactly this text. Write the section before tagging.
- If an installation cannot update itself, the dialog now says why: the release files are still building, or Passermark runs from a source folder.

## 1.19.6

- Anyone can translate Passermark with a table, without touching code. Under File → Settings → Language, "Export translation template …" writes the table with all texts (CSV or JSON); with a language selected, its previous translation is already included. "Import translation …" checks the file and installs it for the user; broken placeholders like {0} are rejected with the affected texts.
- Imported translations are stored as JSON and never execute code.
- New CLI commands: passermark-cli lang list, export, import, check, install, remove.

## 1.19.5

- The view returns to the same page and position after pages are reordered, and also when switching between one and several pages and back.
- The scrollbar of the document overview shows the scroll indicator again; so do the bars in the side panels (Tools, Preflight …).
- Right toolbar: when made narrower the text wraps into two lines first, only then the headings hide; the "?" keeps title and explanation in its tooltip.
- Preflight, Edit and Colour panels: button texts wrap instead of being cut off; tabs run over several rows instead of disappearing behind arrows; lists and tables wrap their text. The counts in the tabs, e.g. "Text (12)", keep updating.
## 1.19.4

- Passermark now ships its own fonts: Inter for the interface and JetBrains Mono for measurements and formats. The look no longer depends on the fonts installed on the machine.
## 1.19.3

### Redesign of the main window
- New look with an optional own title bar: the tabs sit in the border at the top right, the tool box at the bottom left of the page area, collapsible with an arrow, its state remembered across restarts. The groups of the tool bar explain themselves with tool tips; clicks on the empty border go to the window behind it. With the system frame everything stays as before.
- Update check in the Help menu ("Nach Aktualisierungen suchen ..."): the icon spins during the search and shows a red exclamation mark when a new version is available. Pre-release versions only appear with the admin setting. New program icon.
## 1.18.19 – 1.18.37

### New view modes: facing and grid
- Facing pages like an open book (page 1 alone on the right, then 2|3, 4|5 …) and a grid with 2, 3 or 4 columns for an overview.
- Chosen via the new button next to the zoom and via View → Page arrangement; shortcuts Ctrl+4 single page, Ctrl+5 continuous, Ctrl+6 facing, Ctrl+7 grid. Ctrl+4 now selects single page instead of toggling it.
- Fit to width / fit to page adapts to the arrangement; a fixed zoom is kept while paging and switching modes.
- Single-page view now has one scrollbar for the whole document; dragging it flips through the pages.

### Fixes
- Crash when downloading a free font.
- Preflight: fonts and transparencies inside embedded objects were sometimes missed, with results varying between runs; such findings can now appear where they were missing before.
- Jump to another page while editing when the page number field had gained focus unnoticed.
- Admin settings with a wrong type now give a clear message instead of a program error.
- Uncaught errors are logged as a note without a crash message at the next start; if the render process dies, its last output is captured in the log.
- "Landscape"/"Portrait" in the sheet preview info line now follows the interface language.
- Soft proof renders text noticeably smoother.

### Internal
- Code cleanup: long functions split up, comments and docstrings in English, all GUI colours in one theme module, caught errors classified, and the viewer module split into view and main window parts. No further functional changes.
## 1.18.18

### Own window for plan and poster printing
- Plan and poster each open their own window, with minimize/maximize and their own taskbar entry. If it is already open, a second call only brings it to the front. The program does not end until the last window is closed.
- No more handover: the document open in the main window no longer lands in plan or poster printing. Files get in only via "add ...", by dragging them in, or at start.
- `passermark --plan [files]` and `--poster [files]` open only that window; if Passermark is already running, the files go to the open window. On Windows the installer creates two start menu entries, on Linux there are two quick actions in the program entry; the AppImage picks them up automatically.
- After printing the window stays open instead of closing: the list is emptied, the settings return to the default, the print is in the history. Esc no longer closes the window, so a full list is not lost by accident.

### Production and quality printing
- The window has a new "Quality" toggle. Plan starts with production printing (the driver's lowest quality level), poster with quality printing (the highest level).
- A material of the same category with its own quality takes precedence, as does a driver option set by hand.
- The levels are ordered by their names (draft/fast up to high/best), by dpi values, or via 3/4/5 with IPP. If they cannot be classified, the driver value stays.
- The quality option is now also recognized by its display name, e.g. "Print quality"; the dry run with `--dry-run` shows whether the driver offers one.
- For the CLI and workflows the setting is called `quality_mode` (`production` or `quality`).
## 1.18.17

### History of the last prints in plan & poster
- Every print is saved: files, quantities, orientation per file, printer and all settings. The PDFs are saved with it, so an earlier print still opens even when the original is gone or moved. At most the last 50 prints are kept, older ones drop out on their own.
- Reopen: in the dialog via the new "History" button or in the main menu under "Plan & Poster -> Last prints". The current list in the dialog is replaced by the earlier print.
- "Clean up history ..." is in the dialog and in the menu; it asks before deleting and shows the count and the space needed.
- After a print the dialog returns to your default as usual. But if you open an earlier print and close without printing, it remembers that print's settings as last used.

## 1.18.16

### Media type for posters
- If the device reports a medium for the roll and there is no matching media type in the driver, Passermark no longer demands a specific one. "Auto" or the driver default goes out, never again the media type from the material – the device then simply takes the chosen roll. (Closes the gap in the 1.18.15 fix for devices that report their own media names which do not occur in the driver; some IPP drivers report the roll with such a name, and before, the device kept waiting for a medium that is not loaded.)

### Dry run shows what goes to the device
- `passermark-cli plan`/`poster ... --dry-run --json` now shows per job `options` (all driver values, exactly as they would be sent) and `roll_media` (what the device reports for the roll). Before, this was not visible in the dry run.
## 1.18.15

### Poster printing: the media must match the device
- If the device reports the medium of the loaded roll, the job now demands exactly that one. Before, the media type from the material went along with the job (import, by hand) – if it did not match the name at the device, the device waited for a medium that is not loaded at all. Plans were not affected (without material).

### Plan and poster printing: back to the default after printing
- After printing, the next opening shows the default settings again; only the printer stays as it was. Closing without printing remembers the settings as before.
- "Save as default" sets your own default – per plan and poster printing, without the deviations of individual plans; copies are always 1.
- "Default" resets all fields to it immediately.

## 1.18.14

### Colour eyedropper
- New in the "Colour" menu, as a button in print preparation and edit mode, and with Ctrl+Shift+C: one click on the page opens a small window.
- "Object": text, area, contour, image (with pixel size and ppi) or paper.
- "In the PDF": the colour as it stands there – CMYK with total coverage, RGB with hex code, grey, spot colour with name and tint, for images the pixel value.
- "In print": C, M, Y and K in percent plus total coverage, computed with the print condition chosen at the top of the window (as in the colour check). For RGB it shows how much CMYK comes out of it. A value above the limit turns red.
- "Take as CMYK" / "Take as RGB": the colour is then already entered under Edit -> "Colour ...". "Copy" puts all values on the clipboard as text.
- Esc ends the eyedropper; after that you are back in the mode you were in before.

### Moving in edit mode
- The edit window has a new "Move" section.
- "Snap": edges and centre of the selection snap to the page edge, final format, bleed, page centre, other objects and the grid while dragging; a dashed guide line shows where. With Shift held you drag freely.
- "Grid": width in mm, measured from the top left corner of the page; 0 switches the grid off.
- "Rulers" turn on automatically in edit mode and can be switched off there.
- The status bar shows the offset and the position left and top in mm while dragging.
- "Step by step": enter a value in mm, pt or px, then move with the buttons <- -> ^ v or the arrow keys; Shift moves ten times as far. This works for text, objects and layers, also with a rotated view. "px" here is 1/72 inch, so the same as pt.
## 1.18.13

### Object editing: no more text loss
- "Delete object" and "Scale/Move" used to rewrite the whole page – with some PDFs text got lost in the process. Now only the chosen object is changed in the page content; the rest of the page stays untouched. The result is pixel-identical to the old way, just without the text loss.

### Borderless printing
- In the print dialog there is a new line under the paper format: "Margin: ☐ Print borderless". It only appears for devices whose driver offers borderless – no matter how the driver solves it: as its own paper variant (on Windows too), as its own driver option, or for IPP queues without PPD via margin 0.
- If the driver offers a setting for how far the image is pulled over the edge, it sits right next to it.
- PDFs with bleed: the final format sits exactly on the sheet, the real bleed runs over the edge; the expansion can then go to the smallest step. Without bleed the page simply fills the whole sheet.
- Formats without a borderless variant: the checkbox is locked, with a notice. Switching to a format that has borderless keeps borderless on.
- In workflows: `borderless: true` in the print step. `passermark-cli caps PRINTER` shows under borderless what your device offers.

### Document check
- The hairline warning (thinner than 0.1 mm) is back – it had accidentally been missing since 1.18.2.
## 1.18.12

### Variable data: image fields
- New "+ Image" button – the content is the path to the image file, usually from a column like `{{photo}}`. The matching column (image, photo, logo, file …) is guessed when creating the field.
- Paths: absolute or relative to the CSV's folder; `\` works like `/`, case does not matter. If the extension is missing, it searches by itself – `.png`, `.jpg`, `.tif`, `.pdf` and more.
- Formats: PNG, JPG, TIFF (CMYK too), BMP, GIF, WebP and PDF (first page). PDF images stay vector, JPEGs go into the PDF unchanged, portrait-stored phone photos are put upright, and an image used several times is stored only once in the PDF.
- Fitting: fit, fill (overhang cut off) or distort; alignment and rotation as with text fields.
- Fallback image: steps in when the column is empty or the file is missing or broken. Without a fallback an empty field stays empty.
- "Check data" reports with the row in the CSV: missing and unreadable images (without a fallback generating aborts, with one it is just a notice), where a fallback was used, empty image fields and too low a resolution – below 150 ppi at print size.
- In workflows and on the command line: `kind: image`, with `fit` and `fallback` – see docs/cli-api.md.

### Translations
- Added: two texts missing since 1.18.10/11 (the "printer not found" message and the note on "Embed only").

## 1.18.11

### Print materials: colour path, origin and import
- New "Colour" column per material with three paths: **Convert** – Passermark converts into the profile, the default and as before. **Embed only** – nothing is converted; the material's profile, otherwise the printer's, goes along as output intent, applied by the device or RIP. **None** – the file goes out unchanged.
- Every material shows source, date and "checked": created by hand, adopted from the device or imported, with the date of the last change. Adopted entries are unchecked until you tick them – the list then shows ⚠ "unchecked", the dialog gives a notice.
- **"Adopt from device"** creates the reported media – loaded ones and those from the catalogue – as materials; afterwards they no longer appear twice in the list.
- **"Import …"** takes materials from CSV (separator semicolon, comma or tab) or JSON. Columns are recognised by name, e.g. Name/Material, grammage/gsm, media type, quality and profile; identical names are skipped.
- Command line: `passermark-cli materials list` and `materials import FILE [--printer PRINTER] [--dry-run]`.
- Fixed: notes and cutting values were lost when saving in the material dialog.

## 1.18.10

### Error logs can be turned off
- File → Settings has the new group "Error logs" – on by default.
- Off means: no log file, no window on unexpected errors or after a crash, no list of stutters. Applies from the next start.

### Checking the variable data
- The variable data window has the new "Check data" button. Before "Generate" the check runs automatically and asks "Generate anyway?" on findings.
- Checked are: text too long or too tall for its field (measured with the field's font), empty columns, placeholders that exist neither as column nor as variable, invalid EAN-13 and codes without content.
- Every finding shows its row in the CSV, e.g. "Row 3 · Field 1: text too long: 95.5 mm wide, field 50 mm".
- In a workflow or on the command line the result appears as a notice. With invalid codes it now aborts with the complete list, previously only with the first error.

### Format against the device
- The document check compares the pages with the paper formats of the default printer. The finding is called "Printer".
- If the driver supports custom sizes, it is only a note. Roll devices report when a page is wider than every roll.
- On the command line via `passermark-cli inspect FILE.pdf --check --printer PRINTER`.

## 1.18.9

### Print log: order variables
- For a print from a workflow – plan and poster printing included – the print log now records "vars" as well: order, item, qty, product and shop, the way they are passed in.
- Only those five values are recorded, as plain text with at most 120 characters. Customer name, e-mail and meta_… never make it into the log.
- printlog.csv has two new columns: order and item. For an existing CSV only the header line is extended; the old lines stay untouched.
- Prints without a workflow remain as before – no vars there.
- Command line: passermark-cli run takes the values as --var order=… --var item=… --var qty=… --var product=…, optionally --var shop=….

## 1.18.8

### Material list: the device's media catalogue
- When querying the rolls, Passermark now reads the device's complete media catalogue along (IPP media-col-database).
- In the material list the loaded media appear as "(device)", all other set-up media as "(device, not loaded)" – your own materials follow.
- If you pick a medium that is not loaded, Passermark sends its media type to the driver. The dialog reports that it is set up on the device but not loaded – load the roll or choose another one.
- `passermark-cli rolls PRINTER` shows the list under "Set up on the device, not loaded:" – with `--json` as `catalog`.
- Limitation: the catalogue is only available via IPP. Devices that speak SNMP only report the loaded rolls.

## 1.18.7

### Settings per plan
- With individual plans or posters selected, changes apply only to those: material, roll, position on the roll, rotation, print area, margin, scaling and overspill.
- With nothing or everything selected, they apply to all. Above the settings it says when only the selection is affected; in the list, plans with deviations show ✎ with what differs (e.g. "✎ 200 % · matte poster paper 180 g").
- A plan with its own material or its own roll is placed on its own.
- Scaling: in percent, "short edge to … mm" or "long edge to … mm" – the other edge follows in proportion.

### Materials
- The media of the loaded rolls now appear in the material list automatically, marked "(device)"; your own materials are added to them.
- A material from the device picks exactly the roll with that medium.
- "Media type" is gone from the dialog.

### Shipping
- "One job, one sheet per copy" is the new default. Optionally one job per copy or a copy count.

### Preview and dry run
- Under the list every printed sheet is rendered small, with size, roll and "×3 ✂" – for multi-page plans and posters too.
- In the dry run the cutting line now also appears in the text output.

### Command line and print log
- `--copies-mode sheets|jobs|count`; `scale_mode`/`scale_mm` for scaling; `overrides` per page number for deviations of individual plans.
- The print log saves the overrides – reprinting comes out the same.

## 1.18.5

### Plan and poster printing: automatic cutting
- Plan and poster printing was not cut automatically despite the correct setting – the error is fixed.

## 1.18.6

### Roll detection improved
- Roll detection is improved – rolls from the device are recognised more reliably.

## 1.18.4

### Shared print folder
- One implementation in the root helper (`passermark-admin shared-folder`): it creates the group and the folder, sets `root:passermark` with 2775 and the default ACL, and adds the users to the group. Symbolic links are rejected for security reasons.
- Set-up runs through three routes: install.sh (adds the `acl` package, the installing user and the service user `passermark`), Administration → General → “Set up shared print folder …” (password prompt, with a status display, works in the AppImage too), and `passermark-cli shared-folder [--user NAME] [--status]`.
- Without `acl`, a file another program creates with a strict umask does get the group but is not writable for it — which is why `acl` is now in install.sh.
- The Windows setup creates the three subfolders (`hotfolder`, `ausgabe`, `archiv`) with Modify permission for users; the rest of ProgramData it leaves to the administrators — the admin presets, colour profiles and workflows live there.
- The watcher service runs with `UMask=0007`; `serve --init --system` creates the example folder under `/srv/passermark/hotfolder/beispiel`.
- `serve --check` and the output folders in plan printing report folders under `/home`; the folder picker starts in the shared hotfolder.
- The manual (docs/cli-api.md) has a section of its own on this.
- Deliberately not included: on first AppImage start Passermark does not ask for the folder itself — that would be a nuisance on every workstation. Set-up goes through the button in the administration.

## 1.18.3

### Print log: pages sent (out_pages)
- Passermark now writes `out_pages` to the log: the pages sent per copy.
- With duplex and copies this gives the sheets – whatever the page handling does.
- In older log entries the value is missing.
- The manual has been extended.

## 1.18.2

### Document check: page boxes, bleed, protection, PDF/X, form fields
- **Page boxes:** `UserUnit ≠ 1` is an error; a CropBox smaller than the MediaBox or outside it as well (the ColorWave case); a TrimBox outside the visible area or larger than the BleedBox; rotated pages and mixed formats as a hint.
- **Bleed:** when the content reaches the trim edge but the page has less than 2 mm of bleed, a finding is reported. The check runs on a rough preview – plans without bleed stay clean; it only reports when content really reaches the edge.
- **Protection:** “printing not allowed” is an error; only low resolution is a warning.
- **PDF/X:** the file calls itself PDF/X but has no output intent for it; an output intent without an embedded profile; pages without a TrimBox.
- **Form fields:** the check reports how many of them are not printed. Passermark prints the form values itself anyway – a warning only appears when a field really is not printed; the hint about NeedAppearances is for handover and hotfolders.
- **Empty pages** are reported.
- Mixed formats are a hint only, not a warning – for plan sets, different formats are normal.
- The check report now lists the page boxes and the bleed of the first page.
- **For workflows** there are two new check values: `blank_pages` and `print_allowed`.

### Command line: plan
- `passermark-cli plan` now takes `--roll` (supply, device name or width, e.g. `--roll 914`), `--align center|left|right` and `--no-split`.

### Manual
- The manual (docs/cli-api.md) has been extended in German and English: plan and poster printing (fixed roll, material by name, position on the roll, one job per copy, poster defaults), a new section on the check, and two examples.

## 1.18.1

### Message while reading rolls
- The message now sits in its own line under the printer bar – no longer between the printer selection and the buttons.
- It grows to at most 3 lines, anything beyond scrolls; selecting text and copying it with Ctrl+C works.
- The message in the “Rolls …” window (up to 5 lines, including the “check device” result) and the warnings under “running metres per roll” (up to 4 lines) now behave the same way.

### Responsive
- Long roll, material and printer names no longer widen the selection lists: they are shortened, and opened up you see the full text.
- In tight spaces a field in the settings slips under its label instead of overlapping its neighbour.
- The right column with running metres and settings scrolls; the divider between the plan list and the settings can be dragged, and neither side collapses completely.
- The window can be shrunk down to 640 × 420.

## 1.18.0

### Plan & Poster workspace
- A new workspace for plan printing and poster printing – also as a step in a workflow and via `passermark-cli plan` and `passermark-cli poster`. With `--dry-run` only the running metres are calculated.

### Rolls read from the device
- Via IPP, otherwise via SNMP; SNMP tries v2c and falls back to v1. Supplies of type “other” with a width count as a roll; the community is set per device.
- Roland devices are queried separately; otherwise you enter the rolls by hand.
- On Windows the device address comes from the port (IP, TCP/IP or WSD port) or is entered by hand.
- “Check device” (probe) queries ports, IPP and SNMP and saves everything as a JSON report. It only reads, nothing is printed.

### Print area
- With two outer lines the plan is trimmed to the outer one; otherwise the content gets a 5 mm margin – overridable per plan.

### Roll choice
- Automatic: the narrowest fitting roll, chosen by plan paper grammage or material – materials are now also matched by name.
- Fixed: every roll that was read is selectable, even without a registered material.
- The roll's media type is passed on to the driver.
- Position on the roll: centred or at the edge (left or right); the printed page is always as wide as the roll. Plans default to “at the edge”, posters to “centred”.

### Copies and running metres
- Sorted or unsorted, by the list or by roll width. “Cut individually” is the default: each copy becomes its own job (1/3, 2/3 …).
- Running metres live per roll, a warning when the remaining length does not suffice – and they are written to the print log.

### Plan tools
- Scaling, rotation, overspill strips (mirrored, blank or a single colour), cut marks, hairline lifting, fold marks to DIN 824.

### Poster tools
- Side by side onto the roll is optional and now off by default.
- Anything wider than the roll is cut off or split into panels with overlap.
- Hem, eyelet marks, CutContour and registration marks for print & cut with the Roland.

### Materials for Plan & Poster
- Plan printing or quality printing; per material grammage, media type, quality, ink amount and profile. Stored per user, with defaults from the admin.

### Miscellaneous
- Hotfolder output, e.g. for VersaWorks.
- Clearer error messages when the device is not found.

## 1.17.1

### Merge via right-click (Windows)
- The Explorer starts one Passermark process per selected file (MultiSelectModel=Player). Without a running instance, several of them became servers at the same time, because on Windows `listen()` does not fail when someone is already listening on the name – each process got only part of the files. From around the third or sixth attempt it worked, because an instance was already open by then.
- There is now a startup lock (a named mutex on Windows, `flock` otherwise), before Qt even loads: exactly one process becomes the main instance; the others wait and pass their files on to it.
- In addition, startup on Windows checks before `listen()` whether a server is already running. Files are only collected once the event loop runs.
- Tested with 10 processes started in parallel on Linux: one server, all files in. The mutex part for Windows is untested.

### Insert blank page
- In the context menu of the page sidebar and in the Pages menu: “Insert blank page – before selection” and “Insert blank page – after selection” (Ctrl+Alt+I).
- The new page takes over the format, rotation and trim/bleed box of the neighbouring page. Translated in all languages.

### Jank
- The mouse-wheel guard (combo, spin and slider fields) ran as a filter over every event of the app – almost all of the 0.4–0.5 s when opening tabs and windows came from there. Now the `wheelEvent` of these fields is replaced directly; at startup Passermark checks whether that works and falls back to the old filter otherwise.
- The driver dialog (4–6 s) was not a real hang but the open Windows dialog; it is no longer logged.
- While rasterising during printing (2–5.7 s) the window now keeps drawing between the strips – printing does not get faster by that.
- `load_settings` re-reads the file only when it has changed.
- First window: the preflight loads urllib/SSL only when they are needed.
- Not tackled (would need a move to a background thread or process): `get_page` in `page_doc_bleeds` (1–1.5 s), `paintEvent` and the preflight analysis call in the editing panel.

### CLI: crash on characters the console cannot show
- The crash reports (“→”, cp1252) still came from 1.10.4 – `emit` was already fixed. All CLI output is now sanitised: characters the console cannot display are replaced instead of crashing the program.

## 1.17.0

### Colour menu
- A new **Colour** main menu (between Document manipulation and View) brings everything colour together: colour check, soft proofing (Ctrl+Y, configured as before with Ctrl+Shift+Y), export for the press, CMYK conversion, papers and measurements, get standard profiles, and the short guide “Colour management in brief”.
- The print preparation workspace has the same functions as buttons in the toolbar.
- Soft proofing moves from the View menu to the Colour menu; Ctrl+Y stays.
- If ArgyllCMS (spotread) for measuring is missing, the help menu shows a link with installation help.

### Colour check (Ctrl+Shift+F)
- A side panel like the preflight, only for paper: pick the print condition at the top (material or system profile); below, Passermark shows what is in the document – RGB images per page, the highest ink coverage per page, spot colours and the output intent. For the print condition you see the profile or material and the ΔE2000 to the paper white.
- Findings are in plain text, each with its own button: convert, embed the output intent, re-separate, measure paper, get matching profiles, or document check. Findings are clickable like in the preflight (◀ ▶, red frame).
- Checked: RGB present; ink coverage above the profile's limit; output intent missing or not matching the print condition; spot colours present (hint only).

### Export for the press
- A wizard in four steps: pick the print condition (material or system profile), convert as recommended, check (before and after), save.
- The ICC profile is always embedded as output intent.
- If the file contains RGB, Passermark always asks: convert, or pass it on with its profile? There is no preselection.
- Optionally Passermark creates a package `…_Druckerei.zip`: PDF, the ICC profiles used and a report (print condition, intent, paper white, warnings).
- The result is PDF/X-4-capable by Passermark's rules: RGB settled, output intent in place, ink coverage within the limit. The file is not flagged as PDF/X-4 and not validated.
- Deliberately not included: a soft proof before/after comparison in the wizard – the result can be viewed with “Open in Passermark”.

### CLI: press
- `passermark-cli press in.pdf out.pdf` does the press export for workflows and watchers too: print condition, conversion as recommended, output intent always embedded.
- If the file contains RGB and `rgb` is not set, the job aborts instead of guessing.
- The CLI manual has its own section on press.

### Papers and measurements
- Own materials without admin rights: they live in `~/.config/passermark/materials.json` and are saved immediately. The materials from the administration stay; both show up everywhere.
- The “Measure paper …” button creates the paper and starts the measurement right away. “Find device” finds the X-Rite device via ArgyllCMS (spotread); if ArgyllCMS is missing, installation help is offered (Linux package, Windows download).
- Tooltips explain paper white, ΔE, intent and output intent.
- In the admin dialog, the empty material list now explains the four steps (create the paper, measure the paper white, assign a profile, pick it), instead of being greyed out and saying nothing.
- Still deliberately not included: creating own profiles from a test chart.

### Standard profiles
- “Get standard profiles” loads PSO Coated v3, PSO Uncoated v3 (FOGRA52), FOGRA39/47, SC-B, GRACoL and SWOP from registry.color.org into your own ICC folder.
- They are not bundled: according to the registry, the ECI profiles may only be passed on with ECI's permission – using and embedding them is free.
- The profile suggestions also show standard profiles that are not installed yet; “Apply” fetches and assigns them.

## 1.16.5

### Workflows: conditions
- **"if" on every step:** a step only runs when its condition holds.
- **Branches:** `{"choose": [{"if": …, "steps": […]}, {"else": …}]}` runs exactly the branch whose condition is true.
- **"fail" and "stop":** `fail` rejects the file (exit code 1, error code `rejected`), `stop` ends the workflow without an error. Both can give a message, with placeholders such as `${pages}` or `${format}`.
- `check` reports typos in a condition, with the exact position.
- Conditions can check: number of pages, format, dimensions, bleed, file size, file name, errors and warnings from the preflight, RGB, spot colours, missing fonts, transparency, layers and `var.NAME`.

### serve: --init and rejected files
- `passermark-cli serve --init` (or `--init --system`, for everybody) creates a template `watch.json`, an example workflow and the folder `hotfolder/beispiel`. Nothing that already exists is ever overwritten.
- The watcher moves files rejected by a condition to `failed/`, together with the log.
- The Linux install script and the Windows setup run `serve --init --system` once after installing, if nothing is there yet.

### Step & repeat: step 2 when printing directly
- The second mounting is now also applied when printing directly from the print dialog – not only with `passermark-cli impose`. Nine business cards on half SRA3, mounted twice, now arrive on SRA3 when printing directly too.

### Preflight: clickable findings
- Every finding names its position in plain words ("page 2 – bottom right, 40 × 20 mm").
- A click jumps to the spot and frames it in red; ◀ ▶ walks through the findings.

### Print log
- Per user in the settings, or forced by the admin (`print_log`: `force`, `dir`, `keep_days`).
- Every job writes a JSON with the exact settings, plus a `printlog.csv`. Default folder: `printlog`.
- `passermark-cli reprint <log.json>` prints the job again. If the original has changed in the meantime, there is a warning.

### Soft proofing
- In the view under View → Soft proof (Ctrl+Y), or with the button in the toolbar. Set up with Ctrl+Shift+Y; changes apply immediately and the setting is remembered.
- The print condition is a material (per printer), a profile from the administration or a CMYK profile from the system. Plus intent and BPC.
- Choose: simulate paper colour, simulate black printing ink, use the material's measured paper white.
- Warnings for the gamut (colours that cannot be printed turn magenta) and for the ink coverage above an adjustable limit in %.
- With a CMYK profile and Ghostscript the page is truly separated, as in the CMYK conversion: existing CMYK stays, RGB and grey are converted. Without Ghostscript, or with an RGB printer profile, the screen image is used as an approximation. The bottom right always says what is currently being simulated.
### Materials
- Administration → new tab "Materials", stored with admin rights like the profiles.
- Per paper: name, grammage, surface, rendering intent, notes and the profile per printer (or for all printers).
- Grammage and surface are pre-filled from the name, e.g. "uncoated 120 g".
- Paper white in three ways: with the measuring device via ArgyllCMS (spotread), with calibrating and several measurements that are averaged – the spread is shown; from a measurement file (CGATS from i1Profiler or ArgyllCMS, the field without colour is taken); or by hand as L*a*b*.
- Profile suggestions rank the profiles by ΔE2000 to the paper white, with the same surface and printer, with a score and a reason. "Apply" assigns the profile; a system profile is imported in the process.
- If nothing fits well, there is a hint, e.g. FOGRA52 from eci.org or measure your own profile.
- When a profile is removed, the materials lose that assignment automatically.
- Deliberately not included: creating a profile from a test chart; materials in the command line (printing continues with the printer profile from the administration).
- install.sh optionally adds argyll to the apt packages (otherwise there is no measuring device under Linux).
### Material in the print dialog
- Picking a material sets profile and intent, and shows the ΔE value from the paper white to the profile. Changing the profile by hand deselects the material again.
### Material in the CMYK conversion
- The material sets the destination profile and intent. The method is recommended according to the file: if the file was already created for this profile, CMYK stays. If it was created for something else (e.g. FOGRA39), everything is separated anew, with that source profile if it is installed. The colour preview takes the measured paper white.
## 1.15.1
### Step & repeat: rotation
- If the grid does not fit on the sheet in either orientation, the orientation with the smallest overhang wins now. Only after that "prefer unrotated" counts.
- Portrait data is now rotated and placed exactly like landscape data.
- Changed the same way in step 2 and for the case that an item does not even fit on the sheet on its own.
- If everything fits, it stays unrotated. "Rotate items: 0°" and "90°" still force the rotation.

### Paper sizes
- The dimensions now always come from the printer first, in this order: `*PaperDimension`, else `<</PageSize[b h]>>` from the PPD, else from the name or display text (e.g. "8K 270 x 390 mm") – only then the table.
- One table of formats (papersizes.py) instead of three. New in it: SRA4, SRA2, SRA0–1, the RA series, A7–A10, ISO-B, C0–C10. The existing values all stayed the same.
- A comma instead of a dot in the PPD is recognised: the dimensions are still taken over, and it is reported.
- When the printable area is missing, Passermark takes the margins the printer has on its other formats. For borderless formats it is the whole sheet.
- The warning in the print dialog names the cause and prints the finished PPD lines with the correct pt values.
- IPP and Windows printers fall back to name and table when the driver reports nothing or 0 × 0.
- `caps --json` now shows where every format gets its dimensions from, and any PPD errors.

### Save as PDF
- With "Like the document" there is no wrong A4 warning any more. SRA4 and SRA2 are in the list now too.

### Readable JSONs
- Presets save only what differs from the default. A booklet preset is then e.g. only `{"handling": "booklet", "sheet": "A3"}`.
- In the preset line's menu there is the checkmark "Save all settings". It applies to all dialogs.
- `passermark-cli tidy file.json` shortens existing presets and workflows. `--print` only shows, `--full` writes a preset completely again.
- Two things tidy deliberately does not shorten: workflow steps with `preset` (a default value there can override the preset on purpose) and `layout` in the print step (missing values there come from the administration setting, not from the program default).

## 1.15.0
### Drop folders: passermark-cli serve (watcher)
- `passermark-cli serve` watches folders and sends every file through the assigned workflow. The assignment is in `watch.json` (taken from `--config`, else your own, else the one for everybody).
- After processing the result goes to `output/`, the original to `processed/`; on errors the original goes to `failed/` with a `.log` next to it. Each of these settings can also be set to `""` (do not keep the result / delete the original). A workflow that only prints keeps no result by default.
- Reliable: a file is only taken once it has been unchanged for `settle` seconds; half-copied files (`.part`, `.tmp`) are never touched. Every file is first moved to `.passermark/` – two watchers on the same folder never process the same file twice, and after a crash left-behind files come back on the next start. Results never land back in the input folder and are never overwritten (`-1`, `-2` …).
- Options: `--check`, `--once` (exit code 1 when a file fails), `--json`, `--quiet`, `--log`.
- As a service: `linux/passermark-watch.service` with its own user without rights (the steps are in the file); for Windows `windows/watch-task.ps1`, which creates a task at system start.

### Workflow folders: ablaeufe → workflows
- The folder is now called `workflows`; an old `ablaeufe` folder is renamed automatically on the first call. If the rights are missing, Passermark simply keeps reading the old folder.
- **Shared workflow folders:** new in the administration under General → "More workflow folders", e.g. a network share. Order: own → shared → for all; the first workflow with the name wins. Who may place workflows there is governed by the folder rights (e.g. a group with write access) – nobody needs admin rights for that. `workflows --dirs` shows which folder (user / shared / system) a workflow comes from.

### Print step
- **`"paper": "auto"`:** with page handling "size", the print step picks the paper to fit the page, for booklets for two pages side by side (A5 → A4). If the printer has no fitting paper, an error lists the available sizes; with step & repeat or poster there is a clear error – the paper must be given there. An empty `paper` works as before (the printer's default).

### Also fixed
- Page specs outside the document (e.g. `pages: "1-2"` with a one-page PDF) now give "page 2 does not exist …" instead of "list index out of range".

## 1.14.2
### File → Properties … (Ctrl+D)
- Five tabs:
  - **File:** name, folder ("Open folder", "Copy path"), size, modified on, status (saved / modified / in memory only / scratch). For merged, converted or image-created documents "Created from:" with the source files; for results "Result of …".
  - **Document:** PDF version, title, author, subject, keywords, created with / PDF produced with, created on / modified on; encryption with method, allowed and denied permissions; output intent, layers, form fields, comments and stamps, bookmarks, attachments, JavaScript, fast web view.
  - **Pages:** table per page with format, orientation, rotation, trim size and bleed, plus an overview of the formats above.
  - **Fonts:** name, type, embedded, subset, pages. Fonts that are not embedded are highlighted in yellow.
  - **Check:** errors, warnings and notes with pages.
- The window opens immediately; the document details are read in the analysis process and arrive shortly after – the program does not freeze, not even with large files. For modified documents the current state is shown, not the file on disk. The details are the same as in `passermark-cli inspect`, which now also delivers the additional document details.

### Command line guide (Help, German and English)
- New sections on workflows (with workflow folders), printing (with finishers), `inspect` and the interface for other programs; also added: the command overview, new tips and the outlook chapter (watcher, planned for 1.15).
- All examples really run as tests, including the workflow JSONs shown; only the printing example is checked and not executed when no printer is set up.
- The guide is currently available in German and English; Hungarian, Spanish and French show the English one as before.

## 1.14.1
### Command line: printing
- **`print` step in workflows:** printer, paper, tray, media, duplex (`none` | `long` | `short`), colour (`color` | `gray`), copies, collation and page range – plus all print-dialog options (step & repeat, booklet, poster etc.), the printer's admin colour profile and raw driver options directly. `dry_run` sends nothing and only shows what would be sent.
- Printing uses the same path as the print dialog: with automatic tray selection and the Windows vendor settings.
- Values are accepted as driver value, as display name or as a unique part of it; if something does not match, the error message lists all possible values.
- The PDF stays unchanged after printing – continue, save or print again with different settings. Without `output` it only prints.
- **New commands:** `printers` (printers with status and default printer) and `caps <printer>` (all driver options with choices, paper sizes and which option is responsible for paper, tray, media, duplex, colour, output tray and the finishers – stapling, punching, folding, saddle stitch, cutting, offset).
- Internally: the print session now lives without Qt in `pdfdruck/session.py` so the CLI can use it; the program gets it via `gui/common.py` as before.
- Test package: workflows 30 and 31 are dry runs and take part in "run all tests"; in the separate folder `ablaeufe-echt-drucken/` there are two workflows that really print (not run automatically).

## 1.14.0
### Command line: workflows
- **Several jobs in a row as a versioned JSON file** ("workflow", format version 1): steps run one after the other, each one works with the result of the previous step. The output is only written when everything succeeded.
- **New commands:** `run` (execute a workflow, also with several inputs – images and Office files are converted and merged with the PDFs beforehand), `check` (validate without executing, all errors at once), `schema` (JSON Schema of the workflow file or of a single job), `inspect` (document information: pages, formats, trim size/bleed, preflight findings – with `--check`), `version --json` (version, API and format version, available jobs).
- **Variables** in the output path: `${…}` from `--var`, built-in `${input}`, `${dir}`, `${stem}`, `${date}` and `${workflow_dir}`.
- **Typos are errors:** unknown settings and wrong types are reported instead of silently falling back to a default value.
- **For other programs:** stable JSON events (`start` → `step` → `progress` → `step_done` → `done`) and fixed error codes (`usage`, `not_found`, `invalid`, `failed`, `cancelled`) with step and job; the API and format version are in `version --json`. The interface is documented in [docs/cli-api.md](docs/cli-api.md) (English, with a German summary) – the binding contract for add-on programs, linked from all READMEs.

## 1.13.2
### Print dialog: preview in the background
- **Preview without waiting:** the sheet is mounted and drawn in the render process now – the dialog no longer waits for it. With a large file the preview takes 0.001 s in the main window instead of freezes of up to 6 s before. If something is changed while a computation is still running, only the newest state is drawn to the end.
- The waiting time remains: the preview is still not finished for 2–5 s, because drawing the page itself takes that long. The dialog stays usable during that time.
- **Multiple copies (e.g. step & repeat):** the page is rendered only once instead of once per copy – roughly twice as fast. The image deviates minimally because it is a raster image; only with very fine patterns a slight moiré is visible. Printing still uses the original.
- **Without multiple copies** the preview is pixel-identical to before (compared for single pages, 9 on 1, booklet, press sheets and duplex).
- **Trim size/bleed** now comes from the page data without loading the pages – the values are the same as before.
- **Sheet overview** is computed in the background as well.
- **Still in the main window:** switching to "Booklet as press sheets" still takes about 0.9 s; generating the press sheets has not been moved out.
- **Page view:** large page images are scaled coarsely immediately when zooming; the clean image follows in the background. The upper limit for the page image is unchanged at 16 megapixels.

### Merging on Windows
- **One window:** if several files arrive at the same time, they all land in the same window. Tested with 12 simultaneously started calls: 1 window, 12 files, sorted by name.
- **New buttons:** "Add folder …", move up/down and "Sort by name". Files can also be dragged in; the window shows how many are in it.
- **For many plans:** best use "Send to → Passermark – merge" – it passes all files at once and is created once on the first start. Alternatively add the whole folder in the window.
- **Sidebar:** selected pages can be moved. The yellow bar shows where they will land; at the edge the sidebar scrolls on automatically.

## 1.13.1
### Speed fix
- Minor speed improvements in the new view (rendering).

## 1.13.0
### Faster view (render overhaul)
- **Rendering in a separate process:** pages are rendered by a background process (`passermark-cli render-server`); the user interface never waits for it. Only one request is in flight at a time, so fast page flipping no longer piles up outdated requests. If the process crashes it restarts; if it cannot start at all (or the PDF is password-protected), the view renders inside the program as before.
- **One page image per page:** each page is rendered once at roughly twice the viewing size; zoom levels up to that size and the thumbnails are only scaled from it. A page's images are unpacked once instead of once per zoom level and once per thumbnail.
- **Strong zoom renders only the visible part,** pixel-exact even in a rotated view. At 400 % the page is briefly blurry and then sharp (previously upscaled and blurry).
- **Saving over the same file works on Windows now:** the file is read into memory and released on disk.
- **Edit mode:** while dragging, the object moves along semi-transparently; after applying, the old images stay as placeholders and are renewed in the background, the edited page first. Previously everything turned white and all thumbnails were re-rendered in the main window.
- **Automatic check reads unchanged files directly** – no re-save in the main window needed when opening.
- Troubleshooting: with `PASSERMARK_RENDER=local` everything renders as before – a quick way to narrow down whether the new render process is the cause.
- Known limitation: releasing an object in edit mode still takes about 1 s on heavy pages (the safety check compares the page before and after). Elements used on several pages can change everywhere through an edit, so after editing all pages are re-rendered in the background, the edited one first.

## 1.12.6
### Preflight adjustments
- Small adjustments to the "Reduce file size" function (`shrink`) and the preflight checks; translations completed; CLI manual (DE/EN) updated.

## 1.12.5
### Licences
- Installer and AppImage now include all third-party licence notices (Python packages, Qt LGPL-3.0, Ghostscript AGPL-3.0 with source reference, bundled system libraries), viewable via the new menu entry Help → Licences.
- READMEs: new section on third-party licences, with source code available on request.
### Docs
- The CLI manual (DE/EN) is updated with `shrink` and `flatten_softmask`.

## 1.12.4
### Reduce file size (new)
- Available from the "File size" tab or Document → "Reduce file size …", also for files that are not flagged as too large.
- Every measure can be switched on and off individually:
  - **Lossless, on by default:** rewrite (drops old saved versions), remove unused resources, merge duplicates (fonts, images, ICC profiles), remove editing data and thumbnails, recompress images losslessly (also removes ZIP around JPEG when smaller).
  - **Off by default:** 16 → 8 bit, remove attachments, remove hidden layer content.
  - **Optional downsampling:** to 300/240/150/100 dpi with threshold and JPEG quality, measured at the largest placement. Soft masks are scaled along.
- The result opens in a new window and the original stays unchanged. If the result is not smaller, the file is kept as is.
- CLI: `passermark-cli shrink in.pdf out.pdf [--set downsample=true --set target_dpi=150 …]`
- Example: a 34 MB file with the same CMYK profile embedded 90 times went down to 0.5 MB, pixel-identical.

## 1.12.3
### Preflight
- **New tab "File size":** shows where the bytes go: images, fonts, colour profiles, Illustrator/Photoshop editing data, thumbnails, attachments, page content.
  - It also lists old saved versions, duplicates, and the largest images with their effective dpi.
  - Warns about very large files (more than 20 MB per A4 area) and large duplicates.

## 1.12.2
### Preflight
- **Transparent gradients (soft mask in pattern):** detected and repairable. Some RIPs/plotters print them as a black area that covers the images beneath. The new repair "Convert transparent gradients to images (300 dpi)" renders only the affected gradients, together with what lies beneath, as an opaque image. Text and vectors on top stay intact. No Ghostscript needed.
- **HDR photos (gain map):** a phone HDR photo opened with both images is now detected in the check. Repair: "Remove HDR auxiliary pages …", with the size selectable and an optional gain-map merge.
- **New tab "Images & Colours":**
  - Colour space per image and page (RGB, CMYK, grey, spot colours), including the exact ICC profile name and the output intent.
  - Effective resolution per placement, also for images used several times or inside forms.
  - Recommended maximum size at 300 and 150 dpi, plus the maximum scale per page.
  - Warnings for low resolution and info for RGB content and spot colours.

## 1.12.1
- **Edit mode: several objects and lines at once.** "Scale / move …", "Delete object", "Apply" (font
  and size) and "Delete line" now act on all selected objects or lines, no longer only on one. With
  several lines selected the text field is locked – changing text works with one line only
- **Edit mode: change colour.** New "Colour …" button for text lines and vector objects, either
  CMYK (default, for print) or RGB; for vectors fill and stroke separately selectable. Black
  0/0/0/100 stays pure black. The colour is set directly in the page content – everything outside
  the selection stays untouched, including objects that only inherited their colour
- **Edit mode: overview.** The tabs show the count ("Text (12)", "Objects (40)"); in the "Objects"
  tab a filter for vectors or images is available, with the count per kind. With an active filter a
  click on the page selects only that kind
- **HDR photos from phones (iPhone, Android) are recognised.** Such JPGs contain a grey
  luminance map for HDR screens next to the photo. Previously that became a second page in a
  different size – with wrong colours at the plotter. Now a hint appears on opening; "Repair"
  produces one page with the unchanged photo, size selectable (like the auxiliary image or as
  stored in the photo). The luminance map can optionally be computed in. Without a prompt (command
  line, direct printing) the file is repaired automatically
- **Fixed: font size of text on a path.** After changing it, the list kept showing the old size and
  every further change enlarged again (24 → 36 → 54 pt). The actual size is shown now; short arcs
  with few letters are recognised as path text as well. "Apply" without a change leaves the page
  untouched
- **Fixed: Z-order.** "One step forward" on the topmost object falsely reported "structure of the
  page not recognised" – now everything simply stays as it is
- **Fixed: dragging text with the mouse** aborted with an error message on some PDFs (e.g. from
  Chrome)
- Translations for the items arrangement in the print dialog added (English, Hungarian, Spanish,
  French)

## 1.11.3
- **VDP dialog facelift.** Variable data uses the same look as the print dialog: four numbered,
  collapsible sections (fields, data, numbering, output) plus a collapsed "Guide" section on top.
  Field explanations are tooltips now and only appear under the fields via the new "Show help
  texts" switch. The outdated output hint points to the print dialog's Step & Repeat order now.
  The CollapsibleSection widget lives in common.py, shared by both dialogs.
- **Print dialog without tabs.** The mode selector at the top ("What should be printed?") now leads
  through the whole dialog in a single, continuous column: preset, mode, mode panel, scaling
  ("How onto the sheet?"), crop marks, paper/output, finisher, colour management. Old tab
  navigation is gone.
- **Step & Repeat is a mode of its own.** "Nutzen" joins the mode selector next to single sheets,
  multiple per sheet, booklet and poster – with an explanation text like the other modes. The old
  checkbox is replaced by the mode button; the S&R panel appears exactly where the other mode
  panels are.
- **"How onto the sheet?"** scaling and orientation are now one group: fit/original size/shrink/
  custom, rotation, auto-rotate, centring, margins. The scaling choice (fit/actual/…) is
  visible and effective in every print mode: fit = the mode's default, original size/shrink/custom
  override the mode scaling – the mode fields (tile scaling, Nutzen scale, poster) remain alongside.
- **Mirror and driver options collapsible.** Both sections stay visible with a clear title and can
  be folded open only when needed – all options unchanged.
- **Booklet binding: "Standard" first.** The classic saddle stitch ("all sheets nested together,
  folded once") now leads the binding list under the clear name "Standard" – the "sheets per
  signature" spinner only appears for grouped signatures, so it can no longer suggest a wrong
  setting.
- **Uniform collapsible sections.** Every block of the new column – preset, mode selection
  ("What should be printed?"), "How onto the sheet?", crop marks, paper/output, finisher, colour
  management, mirror, driver – carries the same collapsible header in the same size. The mode
  buttons sit one below the other so every label stays readable, and the mode panel shrinks to the
  visible mode (no empty placeholder space any more). Switching away from "Nutzen" always works.
- **Localisation:** 26 new/reworked messages per language (EN/DE/ES/FR/HU); missing 1.11.1 strings
  in ES/FR/HU/EN message catalogues were backfilled. Old presets remain fully compatible
  (handling "size"/"multiple"/"sr" still load).

## 1.11.2
- **Step 2: mount the sheet again.** The finished step-1 sheet is mounted a second time onto a freely
  chosen target format (device formats or custom sizes in mm) – row by row, always centred, content
  unchanged; the result can be output as a new document via a button (new tab), the preview shows it
  like step 1 and the dialog closes afterwards. Rotation and orientation from step 1 also apply to
  step 2. Grid: 0 × 0 = automatic (as many as fit).
- **Use existing crop marks.** With documents that have a trim size (TrimBox), the outer sides of the
  item block show the real document edge – existing crop marks stay visible; own marks remain
  switchable via a checkbox as before.
- **Mount the grid exactly.** A defined grid (e.g. 3 × 3) always stays exact in step 1 and step 2 – if it
  does not fit the sheet, it is clipped symmetrically at the edge with a warning, never aborted.
- **Target format planned without margins:** e.g. two A4 sheets from step 1 fit neatly onto one A3.
- Step-1 print path and orientation unchanged.

## 1.11.1
- **Custom paper sizes: only "Save as PDF" any more.** Self-defined sizes are no longer sent to printers –
  Windows drivers and spoolers often reject custom sizes (blank sheets, aborts); with "Save as PDF" (★)
  they remain fully usable
- **Crop: two new modes.** "Trim edges": trim the page on all four sides in mm, without a target format;
  "Remove white space": detects the visible content (JPEG noise included), the new page size results from
  the content frame ± margin (negative allowed), the content stays 1:1 (only moved)

## 1.11.0
- **Variable data – windows (page groups).** For templates with several pages every field belongs to a
  window (e.g. "front sides (name), back sides (QR code)"); windows can be created, renamed and removed –
  their fields then move to the first window. Page selection per window: all pages, odd (front sides),
  even (back sides) or ranges ("1,3-5 or odd 1-50"); without its own selection the "all pages" base layer
  applies. Record distribution "sheet by sheet" (first all pages with record 1) or "page by page" (first
  page 1 with all records); display "{0} records → {1} pages" and warning "– {0} pages without a window!"
- **VDP preview:** trim size green, bleed red; adjustable inner frame (guide line) between trim and bleed
- **Page indicator "current / total"** in the toolbar; type a page number and press Enter to jump to it
- **Rulers, measuring and trim-size overlay permanently in the main toolbar** – in every workspace, not
  only under "View & Print"
- **Trim size and bleed in the main view:** inner boundary (trim size) green instead of red, bleed as a
  subtle red dotted line instead of a solid red area
- **Measuring with snapping:** hold Control and the crosshair snaps magnetically to trim and inner lines
  (page edge, trim size, bleed) as well as image edges and vector lines – never to text. The preview
  crosshair sticks to the edge until the mouse pulls clearly away; Shift still locks horizontal/vertical/45°

## 1.10.7
- **CutContour: basic shapes without computation.** New placement "On the trim size (without computation)":
  rectangle, rounded rectangle, circle … are placed directly onto the trim size (TrimBox, otherwise the page) –
  no rendering, no motif detection, no worker processes, within fractions of a second. Distance, size, offset
  and dragging with the mouse work as before. Computation only happens with "Contour" or when the shape is
  placed around the motif or per object. Command line: `--set fit=trim`
- **Default in CutContour:** rectangle on the trim size (as long as no own last-used settings are stored)

## 1.10.6
- **Fix Windows: CutContour got stuck at 0 %** (since 1.10.5). Switching the command-line output to UTF-8 is
  removed again; the fix for "Split pages" remains (progress messages as plain ASCII)
- CutContour: no more error when a preview computation catches up while the window is being closed
  ("expected LP_struct_fpdf_document_t … NoneType")

## 1.10.5
- **Fix Windows:** "Split pages" (and every job whose message contains characters like "→") aborted with
  `UnicodeEncodeError … cp1252`. The command line now switches its output to UTF-8 itself; the progress
  messages to the user interface are plain ASCII
- `SECURITY.md`, `CONTRIBUTING.md` and GitHub templates for bug reports and feature requests included in the
  package

## 1.10.4
- README bilingual: `README.md` (English) and `README.de.md` (German), up to date (split pages, variable data,
  enter data, all command-line jobs) and with a note about the project status
- Example configuration `data/defaults.example.json` with neutral printer names

## 1.10.3
- **Split pages via right-click:** select pages in the sidebar → right-click → **Split** →
  "Split vertically in half" / "Split horizontally in half" – immediately, only the selected pages, no
  comparison page needed. "Grid / more options …" opens the dialog with the selection preset

## 1.10.2
- **Variable data – front and back:** new "Pages per record" (under 2.): 2 = pages 1+2 → record 1, 3+4 →
  record 2 … – regardless of whether the template has 2 pages or already all cards (e.g. 200 pages for 100
  business cards). Fields "Only on these pages" now know **odd** and **even**, also combined with ranges
  ("odd 1-50"). Example 7: business card with name on the front and QR business card on the back
- **More variables:** {{datum}}, {{zeit}}, {{jahr}}, {{monat}}, {{tag}}, {{wochentag}}, {{kw}}, {{datum_iso}},
  {{datum:FORMAT}}, {{seite}}, {{seiten}}, {{vorlagenseite}}, {{datensatz}}, {{datensaetze}}, {{datei}},
  {{zufall}}, {{zufall:N}}, {{code:N}}, {{uuid}}. The **?** button next to the content shows all of them with
  an example value, double-click inserts one. CSV columns of the same name take precedence
- Double-clicking a column **replaces** an unchanged {{nr}} instead of leaving it in front
- **Split pages** (Pages → Split pages …, Edit workspace): split in half vertically/horizontally or a grid,
  all/current/selected pages or a range, only spreads, order right→left; with a preview of the cut lines.
  **Split spreads** with one click for wrongly exported booklets. Lossless (content is not copied or
  rasterised), rotated pages the way you see them; with a trim size the split happens inside it and the bleed
  stays outside. Command line: job `split`
- **Sidebar:** the thumbnails rotate along with "Rotate view left/right"
- **Fixed: opening from outside landed in a locked window** (Windows, right-click/double-click while a tool is
  open in a window) – now its own window. Cause: opening in the empty start window left behind an invisible
  empty tab; the empty window is now used itself. Results from a locked window also open in their own window

## 1.10.1
- **Use your own CSV with different column names directly:** Variable data → Open CSV recognises what the
  table fits ("The table fits: QR – business card"), **Create fitting field** creates the QR code with that
  type. The columns are mapped automatically – including English, Hungarian, Spanish, French names and the
  headers of contact exports from **Outlook, Google and Thunderbird**. The CSV stays unchanged
- **Map columns …** in the QR field with a type: choose the column per entry, "leave empty" or automatic;
  with a preview of the finished content. Below the type it says what comes from where and what is missing.
  The mapping is saved in the preset (`qr_map`) and also applies on the command line
- Enter data: a CSV with foreign column names no longer gets duplicate columns; the header shows the mapping
  ("First Name → First name"). `datencheck` recognises foreign column names as well
- Example folder: `kontakte-outlook.csv` (this is what an Outlook export looks like); guide extended with
  "Your own CSV with different column names"

## 1.10.0
- **Enter data** (Variable data workspace, Document manipulation menu, or in the Variable data dialog under
  2.): build the data table directly in Passermark. The fitting columns per type – **QR business card
  (vCard), Wi-Fi access, e-mail, web address, phone call, SMS, event, location**, free QR text, **Code 128**,
  **EAN-13**, text with own columns. Every row is checked immediately (required entries, EAN check digit,
  umlauts in Code 128, date …), on the right the finished code of the selected row. Paste from Excel with
  Ctrl+V, duplicate rows, fill a column with a number series (also creates the rows), own columns. Save as CSV
  (UTF-8 with BOM, semicolon – Excel reads umlauts correctly)
- **"Use in variable data"** adopts the table as data source and creates the fitting field
- **QR field "Type of QR code":** content as entered or composed from the table columns (vCard, Wi-Fi,
  mailto, tel, SMS, event, geo). The CSV stays readable; Passermark builds the code content when generating
- **Quiet zone:** QR code and Code 128 now have a white border in the field (can be switched off). Without
  it, codes close to other content were hard to read. *Existing presets: the QR code becomes slightly smaller
  in the field because of this*
- **EAN-13 with 13 digits and a wrong check digit is now an error** (with the correct number in the message) –
  previously the last digit was silently replaced
- Command line: `datenarten`, `datenvorlage <type> [file.csv]`, `datencheck <file.csv> [type]` (return code 1
  on problems); in the preset `qr_type` per QR field
- Examples 5 (business card from contact list) and 6 (Wi-Fi access); guide "Variable data" with a new section
  "Enter data", CLI guide extended
- Tests now really read back the generated codes: QR and EAN-13 with OpenCV (if installed), Code 128 with an
  own reader including checksum
- Fixed: variable data used "one copy of the whole document per record" without choosing the distribution
  instead of "the next record on every page"

## 1.9.5
- **Variable data examples in the program:** template, CSV, 4 presets (QR with number, QR from CSV, Code 128,
  EAN-13) and finished result PDFs are included in the program package. *Help → Get variable data examples …*
  (also in the Variable data workspace) copies them to `~/Passermark-Beispiele/vdp`, registers the presets
  "Beispiel 1" to "Beispiel 4" with the full CSV path and opens the template
- **New guide "Variable data" (PDF)** for the user interface and the command line, with all four examples step
  by step: *Help → Variable data – guide (PDF)*
- Command line: `passermark-cli beispiele [folder]`; a relative `csv_path` in the preset is also searched next
  to the preset file
- Command line guide: VDP texts brought up to date (next record on every page, workspace)
- Windows/Linux build: the whole folder `pdfdruck/docs` is included

## 1.9.4
- **Fixed: Code 128 – plaintext line distorted.** The readable line below the barcode was stretched together
  with the bars to the field size; now it sits below it in the set font size
- Example package "passermark-vdp-beispiele": template, CSV, presets and finished PDFs for QR code, Code 128
  and EAN-13

## 1.9.3
- **Fixed: variable data placed the same values on every page** (number 1, same name, {{i}} = 1) – one record
  always applied to one copy of the *whole* document. New and default: **every page gets the next record**
  (page 1 → record 1, page 2 → 2 …; with a one-page template one page per record). The previous distribution
  remains available as "One copy of the whole document per record" (e.g. front and back of a card). The choice
  is now the first question under "2. Where do the data come from?"
- Without a CSV the count at the start is the document's page number; page and record in the preview are
  linked (page 3 shows record 3)

## 1.9.2
- **Variable data easier to understand:** every setting with a heading and a short explanation above it,
  groups in the order of work (1. fields, 2. data, 3. numbering, 4. output), quick instructions at the top;
  position/size, counting with labelled individual fields (left, top, width, height – first number, step,
  digits); display of where a continue-counting counter currently stands; CSV "Remove"
- **Reset everything** (button at the top): one text field with the number, no CSV, numbering from 1
- Variable data only remember the last settings until the program ends – after a restart the dialog starts
  fresh. Keep permanently: save as a preset
- A new EAN-13 field starts with a valid example number instead of {{nr}}

## 1.9.1
- **Windows with many options are no longer cut off:** Variable data, CutContour, Separate objects and the
  print dialog have a movable divider between preview and settings; the settings area scrolls vertically and –
  if narrower than its content – horizontally as well. The same in CMYK/crop and in the admin dialog. Dialogs
  never open larger than the screen
- Variable data: button "Open CSV …" (was cut off in a narrow window – only the save button of the code log
  remained visible, now "Save as…"); Enter in an input field no longer accidentally starts "Generate"

## 1.9.0
- **Variable data** (Document manipulation → Variable data …, Ctrl+Shift+D; own workspace): place fields on
  the template and position them with the mouse – **text**, **QR code**, **Code 128**, **EAN-13**, all as
  vectors. Content as a template: `{{Spalte}}` from a CSV file, `{{nr}}` (number), `{{i}}` (running). Font,
  size, colour, alignment, rotation, only on certain pages. Preview with a real result for every record.
  Result as a new tab
- **Numbering:** start, step, digits (with zeros), prefix/suffix, check digit (Luhn, GS1/EAN, mod 11),
  backwards for tear-off pads, **continue counting** across jobs (counter name)
- **CSV:** delimiter and encoding (UTF-8/Windows) are detected; insert columns by double-click; record range;
  order per record all pages or per page all records
- **Placeholders `{{…}}` in the PDF** (e.g. from InDesign) are taken as the field position, the placeholder
  text removed
- **Code log** as CSV (output page, record, all values)
- **Step & repeat with its own record per copy:** print dialog → Step & repeat → "Next page per copy", order
  sheet by sheet or **cut and stack** (each stack in sequence)
- Command line: job `vdp` (fields most conveniently as a preset from the program), `impose` with
  `sr_sequence` and `sr_stack`; guide with case examples
- Trim size/bleed of the template is kept in variable data (for imposing afterwards)
- New dependency: reportlab (text, QR and barcodes as vectors) – included in setup and AppImage

## 1.8.5
- **Custom paper sizes in the print dialog:** next to "Paper size" the button *Custom sizes …* – create or
  delete name, width × height in mm. The sizes stay stored and are available for all printers and for "Save as
  PDF" (marked with ★). They are spooled as a custom size: CUPS `PageSize`/`media` = `Custom.WxHmm`, Windows
  custom paper (DMPAPER_USER with width/length). Whether a device accepts the size is up to its driver; the
  print margins are taken from the printer's standard size
- Print presets with a custom size remember the size (for `passermark-cli impose`: `sheet=custom`)

## 1.8.4
- **Fixed: crash message after closing** a window/tab ("expected LP_struct_fpdf_document …" in the page view) –
  the view no longer accesses the closed document
- **CutContour circle:** side handles scale evenly (previously briefly an oval, then it jumped back; the
  fields stayed e.g. at 60 × 120). For the circle there is now only one diameter (height follows width)
- CutContour: the ↺ button next to "Size" resets size and position (automatically from the motif, centred)
- **Crop to format:** new "Trim white margin first" (mm, command line `crop_inset_mm`) – first the template is
  shrunk all around by this value, then scaled and cropped as set

## 1.8.3
- **Fixed: step & repeat "bleed against bleed" left gaps between objects** – for single objects from CutContour
  or "Separate objects" the whole page including the white margin was placed. Now these pages carry their trim
  size: CutContour = cut line (bleed = overfill), Separate objects = object (bleed = margin). When imposing,
  the bleeds lie against each other
- Step & repeat "bleed against bleed" with bleed 0: the bleed from the document (BleedBox) is adopted – an
  explicitly set value takes precedence. "With margin" 0 places the trim sizes (cut lines) directly next to
  each other

## 1.8.2
- **Dialogs now lock only their own window:** print dialog, CutContour, CMYK … open – in the other Passermark
  windows you can keep paging, zooming, working. (Tabs in the same window belong to that window and stay
  locked; "Open in own window" detaches a tab)
- Booklet: "Sheets per section" is always adjustable; changing the number automatically enables "Grouped
  sections" (with saddle stitching the number otherwise had no effect). Added a test for 24 pages with 3
  sheets per section

## 1.8.1
- **Tabs:** whatever the program creates or opens becomes a tab in the same window – open button with a
  document open, drag & drop, results (CutContour, CMYK/crop, Separate objects …), "Open in Passermark now"
  after "Save as PDF", the guide. Starting the program without a file and double-click or "Open with" in the
  file manager still open a standalone window. Every tab is a full window with its own menus, bars and
  sidebars; with only one document the tab bar is hidden
- Tabs: move by dragging, close with ×, right-click → "Open in own window" / "Close others"; File → New tab
  (Ctrl+Shift+N), detach tab into own window, New window (Ctrl+N). Closing a window with several tabs asks
  for every unsaved document
- Can be switched off: File → Settings → Window → "Open things from within the program as tabs in the same
  window"

## 1.8.0
- **Binding schemes** (print dialog → booklet): *binding* saddle stitching (all sheets nested into each other),
  grouped sections (e.g. 4 sheets = 16 pages per section, sections one after another) or single sheets stacked
  (perfect binding). The preview labels "Section x · Sheet y – front/back"
- **Blank pages:** padded to a multiple of 4 – at the end or before the last page (the back of the cover stays
  at the rear); optionally with a note text
- **Shingling** (mm per sheet, ≈ paper thickness): inner sheets are shifted towards the fold
- **Marks:** fold marks, registration marks, collation marks at the spine (staircase when gathering); space is
  reserved for them at the sheet edge
- **Sheet overview …:** all sheets as miniatures, double-click jumps to the preview
- **Command line `impose`:** impose like in the print dialog as a PDF (booklet/sections, step & repeat,
  "Several", poster), sheet format with `sheet` (e.g. SRA3). Print presets from the program apply directly and
  remember the paper format (`--preset "Name"`); existing print presets from 1.7 are adopted. The guide gained
  case examples
- **Bleed from the document is detected** (TrimBox/BleedBox, e.g. from InDesign/Affinity/Scribus with "use
  bleed"): the view shows the trim size as a red line, the bleed area tinted red, the BleedBox dashed (not
  printed; View → Show trim size and bleed, Ctrl+Shift+B); the status bar names trim size and bleed. When
  imposing (step & repeat, booklet, cut marks, bleed) the trim size is placed and scaled – cut marks sit at
  the trim size, the bleed genuinely comes from the document; only if more bleed is set than present, the
  remainder is mirrored at the page edge. Normal printing ("Size") still prints the whole page
- **Fixed: launching Passermark a second time (start menu, icon) did nothing** while a window was already
  open – the running instance now opens a new, empty window. New: File → New window (Ctrl+N)
- Print dialog: the preset line sits above the tabs (applies to General and More options)
- Test: a folding simulation (fold, nest, stack sections) verifies for all binding types, binding left/right
  and blank-page sections that the pages come out as 1…N

## 1.7.1
- **Crop to format now scales** (default): the fitting edge is scaled exactly onto the target format, the
  overhang of the other edge cut off equally on both sides – A4 → A6 = 50 %, a narrow poster fills the width
  and loses equally much at top and bottom. Smaller pages are scaled up. Content stays vector. Previously
  only cutting took place; that remains available as an option (uncheck "Scale until the format is completely
  filled" or `--set crop_scale=false`) for files that already come in final size with bleed.
- Command line/chains: `preflight_fix --set fix=flatten_layers` no longer aborts on files without layers but
  passes the file through unchanged (note "No layers")

## 1.7.0
- **Workspaces:** second bar below the tool bar – *View & Print*, *Print preparation*, *Edit*, *Automation*.
  To its right the tools of the chosen area (e.g. check, CMYK, crop, CutContour, separate objects, repair).
  Print preparation opens the preflight, Edit the sidebar; leaving the area ends the edit mode. The last chosen
  area applies at the next start. The menus stay complete.
- **Presets:** in the CutContour, CMYK/crop windows and in the print dialog the line *Preset* at the top –
  select, *Save…*, delete, export/load as file, defaults. Print presets cover page handling, Several,
  booklet, poster, step & repeat and more options (without printer and tray).
  Storage: Linux `~/.config/passermark/presets/`, Windows `%APPDATA%\Passermark\presets\`
- CutContour remembers the last used settings (without the shape's offset)
- **Command line:** `--preset NAME` finds a preset stored in the program; `passermark-cli presets [job]`
  lists them. Guide extended.
- **Save as PDF with password** (print dialog, destination "Save as PDF"): check *Protect PDF with password*
  (AES-256, enter the password twice)
- **Windows setup:** optional *make passermark-cli available in every command prompt* (search path PATH;
  removed again on uninstall)
- Keyboard shortcuts without double assignments: Measure is now Ctrl+Shift+L (Ctrl+Shift+M = CMYK and crop),
  Edit text and layers Ctrl+T (Ctrl+E = export selection), select page text Ctrl+Alt+A (Ctrl+Shift+A = select
  all pages); a test checks this from now on
- Own icons for CutContour, CMYK, crop, Separate objects, Edit, Check, Repair, Measure and others (previously
  some icons were assigned twice)

## 1.6.7
- **Time-budget tests in the GitHub build** (tests/test_performance.py): CutContour (contour + overfill,
  rectangle), object detection, PDF build-up and booklet are measured – relative to a calibration task on
  the same machine, so differently fast build machines do not raise false alarms. From 1.6× slower than
  before a yellow build warning, from 3× the build fails. Reference values in tests/perf_baseline.json
  (re-measure: `python3 tests/test_performance.py --messen`)

## 1.6.6
- **Fixed: blank sheets when printing under Windows** (various devices). "Automatic" now always rasterises
  without JPEG (300 dpi) – the most compatible way. PostScript and JPEG pass-through are reported as
  supported by some drivers and then deliver blank sheets; both are only available on request
  (File → Settings)
- New: **Help → Test Windows printing** – a labelled test page per method (raster, raster + JPEG, PostScript,
  vector); shows what the driver really can do
- Windows printing: the device context is passed as a 64-bit pointer (previously ctypes default int),
  halftone mode when rasterising; every job is recorded in `druck-windows.log` in the log folder (method,
  resolution, driver capabilities)
- **Fixed: reddish rectangle over the object (CutContour)** when a program or printer driver does not evaluate
  the transparency of the overfill/edge images (among others the Windows PostScript path): invisible areas
  are now paper white or show the original motif instead of the first spot colour

## 1.6.5
- **Error log:** every error lands in a file ready to send along (with versions and system details) – Linux
  `~/.local/state/passermark/logs`, Windows `%LOCALAPPDATA%\Passermark\logs`; Help → Open error logs
  - unexpected error: message with the log path, Passermark keeps running
  - hard crash (e.g. in a library): one-time message with the log at the next start
  - errors in background jobs including details; errors in threads
  - without errors the log is deleted on exit; at most 10 are kept
- Parallel computing: memory budget according to the machine's actual RAM (40 %, at least 1 GB)

## 1.6.4
- CutContour with **several pages: whole pages in parallel** – each worker processes one complete page
  (rendering and detection included); no more stalling between pages. One page: objects still in parallel
- Memory protection: number of simultaneous pages according to estimated memory requirement (e.g. A4: up to
  8, A0: 1 – then objects in parallel)
- Progress with several pages: "3 of 12 pages done"; result bit-identical to serial processing

## 1.6.3
- **Parallel computing:** CutContour distributes a page's objects over several cores (all but one, at most
  8); result bit-identical to serial processing. Workers are started once per job and used for all pages;
  small tasks stay serial (not worth it there). Limit with the environment variable `PASSERMARK_WORKERS`
  (1 = not parallel)
- Progress per object ("Page 1/1 · object 12/40")
- Cancel also terminates the workers
- Internal: object computation as its own function; program entry points call
  `multiprocessing.freeze_support()`

## 1.6.2
- **No more freezing:** CutContour, Separate objects and CMYK/crop compute as a separate process in the
  background. The window stays usable; progress and a cancel button (✕) at the bottom of the status bar;
  several jobs at once possible; the result opens in a new window as usual
- A crash during computation no longer takes the program down – you get an error message with details
- Closing a window cancels running jobs and cleans up
- Guide: corrected the example "PDF/A with password" (PDF/A forbids encryption) – split into "PDF/A" and
  "Protect with password"; the example test now creates an input for every example (build failure under
  Linux)

## 1.6.1
- **Guide for the command line** (PDF, 6 pages) with case examples for all jobs, presets and whole folders
  (Linux and Windows); in the program under **Help → Command line – guide**
- The guide's case examples are tested automatically (tests/test_cli_howto.py) – the guide cannot silently
  go stale; generate with `python3 docs/make_cli_howto.py`

## 1.6.0
- **Command line** `passermark-cli`: CutContour, Separate objects, CMYK/crop, Repair and preflight fixes
  without the GUI; settings via `--preset file.json` and `--set key=value` (nested too), `--pages`, progress
  bar, Ctrl+C aborts cleanly, `--json-progress` for programs. Linux: `passermark-cli` (install.sh),
  AppImage: `… --cli`, Windows: `passermark-cli.exe`
- Internal: core interface `core.py` (input PDF + settings → output PDF, progress, cancel, atomic writing) –
  the foundation for jobs in their own process, presets and watchers

## 1.5.3
- CutContour computes faster (approx. 17–20 %), result bit-identical to 1.5.2: motif detection computes with
  integers, spot colour search only in the border strip, unnecessary distance calculations dropped (among
  others one per object during smoothing, one when exempting below 0.08 mm)

## 1.5.2
- CutContour basic shapes: **handles** on the shape in the preview – corner handles scale evenly from the
  centre, side handles only width or height, a **move handle** above the shape moves it
- Size only in **mm** ("Size (W × H)", "auto" = from the motif plus distance); percentage dropped. An entered
  size applies exactly as the cut line; dragging the handles writes the mm values into the fields
- New: **offset (X / Y)** in mm, with a reset button
- Fixed: after scaling with the mouse, entered sizes had no effect (hidden percentage factor)
- Display at the bottom: current shape size in mm, live while dragging

## 1.5.1
- CutContour with a basic shape (rectangle, circle, heart …): **one shape around the whole motif** instead of
  one per detected part; sits centred, size changes from the centre. Option "One shape per object" for
  sticker sheets
- CutContour: **drag the shape larger/smaller with the mouse** in the preview (live display in %, applied on
  release)
- The circle encloses the motif (larger side as diameter) instead of cutting through wide motifs

## 1.5.0
- **Rulers and measuring** (View → Show rulers, Ctrl+R; View → Measure, Ctrl+Shift+M, also in the tool bar):
  rulers in mm at the top and left edge of the view, stay put while scrolling, origin = top left page corner,
  mouse position marked; measure: 1st click start, 2nd click end, Shift snaps horizontally/vertically/45°,
  Esc cancels; result (length, ΔX, ΔY, angle) at the bottom right of the status bar; measured in real page
  dimensions, independent of zoom and rotation

## 1.4.7
- CutContour: the preview refreshes automatically with every setting – previously it kept showing the old
  contour after a shape change (rectangle, circle, heart …) until you pressed "Refresh preview"
- CutContour: the preview computes in the background, the window stays usable ("Computing preview …"); quick
  consecutive changes trigger only one computation
- New test (tests/test_cut_dialog.py): a shape change changes the preview

## 1.4.6
- Fixed: the program did not start under Python 3.10/3.11 (e.g. Ubuntu 22.04) – syntax in convert.py that is
  only allowed from Python 3.12; the AppImage build checks this as a first step now
- AppImage: an installed Ghostscript takes precedence, the bundled one serves as fallback; if it fails to
  start during the build it is removed with a warning (the build does not abort)
- **Ready-made programs via GitHub:** Windows Setup.exe and Linux AppImage are built on every push, published
  as releases for tags `v*`; dependencies (Python, Qt, all packages, Ghostscript) are included
- Self-test of the finished program file in the build (`--selftest`); `--version`
- Ghostscript is found alongside the program file (installer/AppImage bundle it)
- AppImage: saving admin defaults via pkexec with the same hardened helper
- Fixed: admin window not scrollable on small screens (tabs scroll, the window adapts)
- Fixed: touchpad scrolling (page change/zoom) under Windows
- `uninstall.sh`, `.gitignore`; installer script UTF-8 with BOM; `build.ps1` pure ASCII; README in English

## 1.4.5
- **Windows printing redone** (as pdfToolkit 1.4.3): PostScript directly for PS drivers, otherwise own
  strip-wise rasterising with JPEG – fixes long spooling and aborts (especially with step & repeat);
  settings under File → Settings → "Printing under Windows". Linux printing unchanged
- Fixed: possible crashes – document checking used pdfium in a background thread at the same time as the
  view (pdfium is not thread-safe); those parts now run in the main thread

## 1.4.4
- **Cause found** (on a Chrome PDF): pdfium cannot rewrite pages with **Type3 fonts** – previously all text
  disappeared. Editing now gets by without regenerating the page at all:
  - Move/scale: the line is lifted out of its text block (the line matrix is carried along), even when many
    lines share one block
  - Change text/font: first directly; if the page loses content, the old line is removed and the new one
    placed on top at the same spot and in the same colour
  - Delete: only the line's text operators are removed
- The coordinate system is carried along (Chrome: scale 0.24 + mirrored; CAD: 0.12) – when moving text and
  layers, when replacing layers and for the CutContour line (original content is wrapped in q/Q)
- Lines are detected better (also with a font change inside the line and individually placed letters)
- Post-check more sensitive (also on pages with little text)
- New tests: Chrome-like Type3 file, CAD layer in a scaled coordinate system

## 1.4.3
- Fixed: after moving/scaling with the mouse, changing text or switching fonts, all texts of the page could
  disappear
  - Moving/scaling text now changes only the affected text blocks in the PDF (q/cm/Q), the rest of the page
    stays byte-identical; pdfium's page regeneration only as a fallback
  - every text edit runs on a copy and is **post-checked** (characters and pixels outside the edited line);
    if anything is missing, nothing is applied and a message with details appears
  - the view releases its open pages before editing
- Start test much stricter (missing own methods show up immediately) and now also checks changing text,
  switching fonts and deleting – all other lines stay intact

## 1.4.2
- Fixed: "don't know how to encode value np.float64" when scaling layers (reference "centre of the layer")
- Fixed: mouse selection in edit mode found nothing when the lists had not been loaded on activation
- **Move and scale with the mouse:** grab an object (text line/layer) and drag; scale at the four corner
  handles (opposite corner stays fixed); dashed preview, matching cursors, undo
- Moving/scaling text lines keeps font, colour and layer
- Finer layer detection; the start test now also checks mouse operation

## 1.4.1
- Fixed: the program did not start (name conflict in the page view caused by the new text selection)
- Fixed: Ctrl+C (copy text) would have raised an error (missing import)
- New start test (tests/test_gui_smoke.py): program start, window, text selection, edit mode – without a
  screen

## 1.4.0
- **Edit mode** (Document manipulation → Edit text and layers, Ctrl+E): sidebar "Edit"
  - **Text:** list the page's lines or click them on the page; change text, font (original, standard fonts,
    own file) and size, delete a line
  - **Layers:** list or click on the page (repeated clicking cycles through overlapping ones); show/hide,
    remove, scale/move (including "bring back onto the page"), replace by a page of another PDF; undo
- **Select text** in the page view (drag, double-click = word, Ctrl+C copies)
- Font download: own buttons under the table, visible error messages, fallback to the fontsource CDN
- Translations: missing texts added (print dialog, admin, merge, file filters, messages), "&" spelled out in
  translations, German driver terms (German-installed PPDs) are translated

## 1.3.2
- Fixed: the "Download free font" dialog did not open
- Flatten layers / recommended fixes: if view and print differ, Passermark asks which state should apply
  ("as printed" / "as on screen") – instead of silently taking the print state
- Embedding: warning when no substitute has been chosen for a missing font (otherwise Ghostscript would pick
  its own)
- CAD standard fonts (ISOCPEUR & co.) without osifont: narrow fallback font (DejaVu Sans Condensed)
- Fonts with their own glyph names (without embedding) are recognised as not repairable

## 1.3.1
- Font download: commercial fonts are redirected to their free, metrically identical twin (Arial → Arimo,
  Times New Roman → Tinos, Courier New → Cousine, Calibri → Carlito, Cambria → Caladea, Georgia → Gelasio);
  the dialog suggests it and explains why
- Unknown name: suggestions of similar free fonts ("Did you mean …") instead of just "404"

## 1.3.0
- **New name: Passermark** (previously pdfToolbox – name clash with a commercial preflight product); own
  paths (/etc/passermark, /usr/local/lib/passermark), runs alongside pdfToolkit/pdfToolbox
- **Document check (preflight)** on opening: fonts (embedding, type, Unicode, strange characters), layers
  (view/print, misaligned), transparencies; status button, sidebar "Check", report
- Fixes: adopt layer state, flatten the visible state, remove layers, embed fonts with a metrically
  compatible substitute / own file / download (fontsource.org), text to paths, reduce transparencies
- install.sh: free substitute fonts (Liberation, Carlito, Caladea, URW, DejaVu)

## 1.2.5
- CutContour: **overfill can be switched off** ("generate" or 0 mm) – the motif stays unchanged (no overfill,
  no cut-out), only the cut line; with a positive "distance to motif" white margins appear

## 1.2.4
- CutContour colours: **unmixing** instead of RGB distance – edge pixels are interpreted as a mix of spot
  colour + background or spot colour + spot colour (light pink = red, not green); fixes wrongly coloured
  wedges in the overfill
- Overfill colour comes from this mapping; inside the cut shape always fully opaque
- Cut-out: tiny holes closed (no white dots), tighter tolerance (no light streak)
- New: **overfill colour can be fixed** (even margin) for motifs where the automatic does not fit
- New (optional): **clean mixed edges in the motif** (narrow seams up to ~1 mm between spot colours)

## 1.2.3
- CutContour overfill in **spot colours**: colour = computationally nearest spot colour of the object (exact
  original tone), no more pale mixed tones from anti-aliasing/scaled rasters
- **Light halo removed:** for motifs with a background the mixed fringe at the edge is exempted (flat motifs:
  adaptively up to 1.5 mm, photos: 0.25 mm) – the spot-coloured overfill sits there
- **Inner cut with overfill:** cut-out holes are exempted in the original, the overfill runs over the inner
  cut line; small inner areas (white lettering) remain

## 1.2.2
- Fixed: error "don't know how to encode value np.float64" with "every object as its own page" + overfill
  (page dimensions are now passed to pikepdf as plain numbers)
- Fixed: overfill invisible for motifs with a background (white page, raster image) – the original is
  clipped to the object shape (background punched out), inner areas like white lettering remain; the preview
  likewise

## 1.2.1
- Separate objects: the **margin takes effect immediately** (negative too, also on hand-drawn frames) –
  previously only after "re-detect"; dashed preview of the margin; the other sliders re-detect automatically
- CutContour: the **overfill fills the whole area inside the cut line** (space between object and line,
  indentations) plus overfill beyond the line – border colours (multi-coloured too) pulled outwards, sits
  behind the object; colours taken from the core (no mixed colours from anti-aliasing)
- Error messages in the object dialogs with "Details" (trace to copy)

## 1.2.0
- CutContour: **sticker shapes** rectangle, rounded rectangle, circle, oval, hexagon, octagon, heart, star,
  crest, arch – at object size, scalable (%) or fixed size (mm); distance negative too
- CutContour: the **overfill follows the object** (no frames in empty areas); a cut on the motif always lies
  inside the overfill
- CutContour: output optionally **every object as its own page** with a margin (default 6 mm), neighbours
  hidden
- Detection: a motif filling the whole page is detected as one object (the contour previously hung on the
  page edge); auto mode detects the background also on partially transparent pages
- Separate objects: margin **negative** too (inwards)

## 1.1.0
- **Separate objects:** detect objects (business cards, photos on scans …) and open them as single pages
  without white space; vector exactly via transparency, raster via background colour; editable frame
- **CutContour** for cutting plotters (Roland VersaWorks): spot colour "CutContour", distance, smoothing for
  weeding, automatically generated overfill (the cut always lies inside it), inner contours, preview
- **Open SVG/SVGZ** (vectorial, true size; rsvg-convert > Inkscape > Qt), also via right-click and merge
- Transparency in WebP/GIF/HEIC is preserved (instead of being flattened onto white)
- New dependencies: scipy, contourpy, librsvg2-bin

## 1.0.1
- Document manipulation now as its own menu next to "Document" (CMYK conversion, crop, both); no longer in
  the print dialog
- The result opens in a new window, stored only temporarily in the cache (deleted on exit)
- Fixed: cropping had no effect when printing – the cropped file itself is now printed (end-to-end test:
  crop -> cache -> print, margin disappears)
- Menu "Document": merge and repair/optimize

## 1.0.0 (October 2026)
First version of Passermark, built on pdfToolkit 1.4.0 (all features adopted).

- **Document manipulation** (tab in the print dialog and Document menu):
  - CMYK conversion: RGB→CMYK with unchanged CMYK, complete re-separation (source → destination profile),
    greyscale; intent, BPC, grey/black with K only, Output Intent
  - Colour preview before/after from real CMYK values, individual separations, total area coverage (TAC),
    paper white
  - Crop to target format with the overhang cut off equally on both sides, portrait/landscape follows the
    page
- Independently installable alongside pdfToolkit (own paths, admin helper, polkit rule, single instance)
- Own icon; all texts in German, English, Hungarian, Spanish, French







