# Passermark – features and code guide

State: version 1.21.6 (December 2026). Written for a reader who wants to understand the program as a whole –
what it does for the user and how the code is built – before reviewing or changing it.

How this fits with the other documents:

| Document | Content |
|---|---|
| this guide | features, walkthroughs through the code, conventions, where to start reading |
| [architecture.md](architecture.md) | the map: layers, processes, files on disk, error handling, generated module reference |
| [cli-api.md](cli-api.md) | the command line and workflow interface (stable JSON, error codes) |
| [CONTRIBUTING.md](../CONTRIBUTING.md) | how to report bugs, code style, pull requests, translations |
| [translating.md](translating.md) | translating the interface with a spreadsheet |
| READMEs | user-facing feature list and installation |

The interface is German (the source language of all user-visible text); English, Hungarian, Spanish and French
translations exist. Menu names below are given in German as they appear in the program, with the meaning in
English where it is not obvious. A short glossary of prepress terms is at the end.

---

## Part 1 – What the program does

### 1.1 In short

Passermark is a PDF viewer, print tool and prepress toolbox for Linux and Windows, written in Python with
PySide6 (Qt 6). It grew out of daily work in a print shop: open whatever a customer sends, check it, fix it,
impose it and print it on office, production and large-format devices – with the drivers that are already
installed. Every heavy function also runs without the interface (`passermark-cli`), so it can be automated
through workflows and drop folders. Licence: GPL-3.0-or-later.

Three add-on programs (Passermark-GUI, Passerlink, PassCount; separate repositories, not free software) talk
to Passermark only through the command line and the shared print folder.

### 1.2 The main window

Since 1.19 the window follows a design sheet by the author:

```
┌─────────────────────────────────────────────────────────────────────────────────────┐
│ ⚙ Datei Seiten Dokument Ansicht Verwaltung Hilfe     PasserMark     – □ ×          │  title row
├─────────────────────────────────────────────────────────────────────────────────────┤
│ Drucken Öffnen Speichern │ ◀ [3/19] ▶ ≋ │ ▭ ✚ ⌖ ┃ ◐ │ ↺ ↻ ▯ ▯▯ │ − [100 %] + ↔ ⤢      │  toolbar
├────────────┬──┬──────────────────────────────────────────────────────┬──────┐       │
│ Seiten     │  │                                                      │ Werk-│ ┌───┐ │
│ (thumbnails│▐ │                    page view                         │ zeuge│ │ W │ │  tabs in the
│  or check, │  │                                                      │ panel│ │ P │ │  transparent
│  colour,   │  │ ┌────┐                                               │      │ │ P │ │  margin
│  edit)     │  │ │box │ merge / split / edit (folds away)             │      │ └───┘ │
├────────────┴──┴─┴────┴───────────────────────────────────────────────┴──────┘       │
│ ✓ Prüfung OK   Seite 3/19   210 × 297 mm                       ⟳ Aktuell: v1.19.8   │  status bar
└─────────────────────────────────────────────────────────────────────────────────────┘
```

- **Title row** – gear (settings), the menu bar, the document name, the word mark and the window buttons. The
  window is frameless and resized at the edges of the page area or with the grip in the bottom right corner.
  File → Settings → Fenster switches back to the system frame.
- **Toolbar** in groups separated by space: print/open/save; page navigation with a page number field and the
  switch *Sanft scrollen* (smooth/continuous scrolling vs. page by page); tools on the page (trim and bleed
  boxes, colour pipette, measuring, rulers, soft proof); rotate the view and one page / several pages (the arrow
  beside it offers facing pages and grids of 2–4 columns); zoom.
- **Left sidebar** with tabs: *Seiten* (thumbnails with the page context menu), *Prüfung* (preflight findings),
  *Farbe* (colour check), *Bearbeiten* (edit mode). The strip between sidebar and page has the button that
  takes the whole sidebar out into its own window and docks it back (since 1.20.1, `gui/sidebarwin.py`): the
  window shows the panels of the document in front and follows the tabs, closing it docks back, it closes with
  the program; its place is kept over a restart (user setting `sidebar_window`, 1.21.4). With every panel closed
  the button opens the sidebar again. Narrow panels wrap their texts and
  tabs instead of cutting them off.
- **Page view** – single page, continuous, facing pages (with the cover alone) or grid. Rulers in mm, measuring
  with snapping, trim/bleed overlay, soft proof.
- **Tool box** over the bottom left of the page: merge, split, edit; an arrow folds it to a strip.
- **Tabs at the right edge**: *Werkzeuge* opens the tools panel (colour and materials, cutting/separating/
  contours, variable data, document and check – every tool as a button, with a short explanation per group),
  *Plan* and *Poster* open their windows. With the own title bar the tabs stand outside the page area in a
  transparent margin of the window.
- **Status bar**: result of the automatic document check (green/yellow/red, click opens it), page, page size,
  progress of background jobs, update state (click on the symbol checks again).
- **Tabs for documents**: optionally every opened document becomes a tab in the same window; a tab can be
  detached into its own window.

### 1.3 Menus

| Menu | Content (shortcuts in brackets) |
|---|---|
| **Datei** (file) | Öffnen (Ctrl+O), new window, new tab, detach tab · Speichern (Ctrl+S), Speichern unter (Ctrl+Shift+S), Als Bild exportieren (Ctrl+Alt+E: PNG, JPG, TIFF) · Eigenschaften (Ctrl+D: location, file, document, pages, fonts, check) · Drucken (Ctrl+P) · Einstellungen (Ctrl+,) · Schließen |
| **Seiten** (pages; also the context menu of the thumbnails) | insert pages before/after the selection or at the end, insert blank pages · export the selection as one PDF (Ctrl+E) or as single PDFs · rotate pages permanently, move them forward/back (Alt+↑/↓) · split pages (halves, grid), split spreads · delete (Del) · select all · copy marked text, select the page text |
| **Dokument** (document) | merge documents (Ctrl+M) · repair, optimise, password (Ctrl+Shift+R) · reduce file size · document check (Ctrl+Shift+P) · submenus below |
| ↳ **Dokument-Manipulation** | edit text and layers (Ctrl+T) · CMYK conversion · crop to format · CMYK and crop in one step (Ctrl+Shift+M) · separate objects (single pages without white space) · CutContour for cutting plotters · variable data (Ctrl+Shift+D) · enter data (tables for business cards, Wi-Fi, codes) |
| ↳ **Farbe** (colour) | colour check (Ctrl+Shift+F) · colour pipette (Ctrl+Shift+C) · soft proof on/off (Ctrl+Y) and set up (Ctrl+Shift+Y) · output for the print shop · CMYK conversion · papers and measurements · get standard profiles · colour management explained |
| ↳ **Plan & Poster** | plan printing (Ctrl+Alt+P) · poster printing · hand the document over to plan/poster printing · last prints (history) · rolls of the printers |
| **Ansicht** (view) | page arrangement · rulers (Ctrl+R) · measure (Ctrl+Shift+L) · trim and bleed (Ctrl+Shift+B) · soft proof · sidebar · whole page (Ctrl+1), page width (Ctrl+2), actual size (Ctrl+0) · rotate view |
| **Verwaltung** (administration) | admin defaults (password prompt) · open the preset folder |
| **Hilfe** (help) | command line guide and variable data guide (PDF) · get examples · Windows print test (Windows only) · report a bug (anonymously to the developer or via the GitHub form, see below; also the bug icon right of the menu) · open error logs · check for updates · licences |

Home/End jump to the first/last page; Ctrl+4…7 switch the page arrangement.

### 1.4 Feature areas

**Opening and viewing.** PDFs, images (also HEIC and SVG) at their real size, Office files via LibreOffice,
OnlyOffice or Euro-Office (`convert.py`, `images.py`). SVG is converted to vector PDF with rsvg-convert (bundled
in the AppImage and, if MSYS2 is present at build time, the Windows setup), otherwise Inkscape, otherwise Qt;
the status bar says which path was used, and a hint appears when parts ended up as images (filters, or the Qt
fallback). The page arrangement (single, continuous, facing, grid) is remembered across restarts. Pages are rendered in a separate process; zooming
re-renders sharply, large pages are smoothed in the background. A document is checked automatically after
opening (can be switched off).

**Page operations** (`pageops.py`, `gui/mainfile.py`): insert, blank pages, export, rotate, move, delete,
split into halves or a grid (`split.py`, lossless – content is not rasterised).

**Page tools (1.19.9):** *Endformat und Anschnitt festlegen* (`pageboxes.py`, `gui/pageboxdialog.py`) sets
the trim box (final format, centred on the page) and the bleed box (bleed around it, as far as the page has
content); a recognised format with bleed (216 × 303 → A4 + 3 mm) is suggested, a larger sheet is cut down to
trim + bleed on request. *Text suchen
und ersetzen* (Ctrl+H, `editing.find_text/replace_text`, `gui/findreplacedialog.py`) changes rows in their
original font (hint when a subset font lacks characters). *Vorher/Nachher vergleichen* (`gui/comparedialog.py`)
shows the saved file next to the current state with changed pixels in red.

**Prepress (1.20.0):** *Überdrucken* (`overprint.py`): the check reports white objects set to overprint and
small black text that knocks out; "Überdrucken korrigieren" (also job `preflight_fix`, `"fix": "overprint"`)
changes only those operators. The soft proof and the pipette can simulate overprint (Ghostscript). The
*Ausgabevorschau* (`separations.py`, panel `gui/outputpanel.py`) separates the page with Ghostscript `tiffsep`:
inks on/off with area share, values under the mouse, ink coverage above a limit outlined in red. *Farbregeln*
(`colorrules.py`, `pdffunc.py`, dialog `gui/colorrulesdialog.py`, job `colorrules`): small black text and thin
lines to 100 % K, rename/merge spot colours or convert them to CMYK, unify cut contour names. *Anschnitt
erzeugen* (`bleedgen.py`, `gui/bleeddialog.py`, job `bleed`) mirrors or stretches the page edges and sets
TrimBox/BleedBox; the check warns about text and logos closer than 3 mm to the trim. In the print dialog the
document's own bleed is detected and kept; missing bleed is only added on request (`layout.bleed_fill`).

**Export as image** (`rasterexport.py`, dialog `gui/exportdialog.py`): pages as PNG, JPG or TIFF, 150 dpi by
default, one file per page (`name-001.png` …) or all pages in one multi-page TIFF; RGB, grey or CMYK (CMYK via
Ghostscript with a chosen profile, JPG/TIFF only), transparent background for PNG, JPG quality, TIFF
compression. Saving stays PDF; the export runs as a background job and is also available as
`passermark-cli export` and as workflow step `export`.

**Printing** – own print dialog with a live preview (`gui/printdialog.py` and the `print*.py` parts):
printer and tray chosen automatically from size and grammage, material, duplex, colour, the driver's own
options (finisher, stapling, folding – with German names for common English driver options, `i18n.py`),
borderless, mirroring, page order, presets and admin defaults. Page handling: scaling, N-up, booklets (saddle
stitch, signatures, perfect binding, creep), poster tiling with overlap and glue lines, step & repeat with marks
and a second step onto a target sheet. Output profile and rendering intent; save as a new PDF instead of
printing. Every print can be logged with its exact settings and reprinted from the log.

**Plan & Poster** (large-format roll printers, own windows `gui/plandialog.py` and parts): print area from the
outer lines of a plan, roll choice (narrowest fitting roll, by grammage/material, or fixed), running metres
per roll with a warning before a roll runs short, scaling, rotation, fold marks to DIN 824, hairline lifting;
posters side by side, wider than the roll in panels, hem, eyelets, registration marks and CutContour for print
& cut on Roland plotters. Rolls are read from the device (IPP, otherwise SNMP) or entered by hand; materials
per user with a colour path. History of the last 50 prints. 1.20.2: the open document can be handed over (menu
Plan & Poster / toolbar button: unchanged the file itself, edited a copy in the cache, kept 14 days –
`maindialogs.handover_copy`); every file in the list is checked after the detection with the profile of the window
(default *plot*, this window only), column *Prüfung* with tool tip, a summary above the list and a question before
printing with errors. Colour profile, intent and "driver colour adjustment off" apply to one print only. Detection,
hairlines and a page picture come from the analysis process (`planprint.item_info`, call `plan_item`), so the
window never waits for a CAD plan; the preview of the print pages is drawn from these pictures (no rendering).
On Windows `printers_win._open_dc` checks the paper the driver really took: turned → the page is turned, too small
→ error instead of a cut-off plan; `druck-windows.log` records page, paper and the DEVMODE fields.
The way to the Windows driver (raster, raster + JPEG, PostScript, vector) is chosen per printer in the print
dialog (*Druckmethode*, setting `win_print_modes`; default File → Settings). Before a raster job of more than about
1.5 GB (`printers_win.raster_estimate`) the print dialog warns and offers PostScript for this printer.
1.21.7: with *PostScript* chosen but a driver without PostScript passthrough the print dialog says that it is sent as
raster (`printers_win.postscript_capable`, asked once in the background and learned from every job; the warning
before a large job then offers no PostScript).
The print dialog times itself (`gui/printdiag.py`, 1.21.6): blocks of the window, slow steps (sheets, preview in
the program or from the render process, sending) go into `druck-vorschau.log`, which bug reports include; the preview is
rendered again only when a setting or its size changed (`_timed_preview`). 1.21.7 adds the page sizes, booklet
spreads, step & repeat (step 2, window, output as a document), the printer change, the sheet overview (whole time and
building the window) and the parts of sending (`printjob.submit_document(timing=…)`: vorbereiten, setzen, speichern,
farbe, treiber – in the lines `senden-ende`/`senden-fehler`).
**Reset to default** (1.21.7): the yellow button under the *Step & Repeat* tab of the print dialog
(`printwidgets.ResetTab`, `_reset_all`) sets everything back – page range, copies, arrangement incl. step & repeat,
driver options, colour/material, presets, quick adjustment; only the printer stays. In the plan and poster window the
yellow *Auf Standard zurücksetzen* (`printwidgets.reset_button`, `_load_standard`) goes back to the saved default and
also drops the deviations of single plans; printer, files and quantities stay.
Cancelling while sending (1.21.7, `progress.py`): print dialog and plan/poster window set `progress.HOOK` while a job
is prepared and sent; imposing (per sheet), Ghostscript (`progress.run`, polled) and Windows spooling (per band) call
`progress.tick()`. The window keeps repainting, and after 0.4 s a small application-modal window with *Abbrechen*
appears (`printwidgets.SendProgress`); cancelling raises `progress.Cancelled`, Windows aborts the job (AbortDoc,
`"cancelled": true` in `druck-windows.log`), the print dialog writes `senden-abgebrochen`. What is already with the
spooler or the printer is cancelled in the print queue.
Calibration in the plan and poster window (1.21.7): *Kalibrieren …* finds an open document window although the window
has none as its parent (it was always greyed there), and opens without a material if none is known. With *Automatisch*
and rolls of one material that material counts; a roll without a material gets no calibration, and the box says so.
The line „Wird bei diesem Druck angewendet …“ (`calib.status_text`) and the line `core-calibration` in the add-on's
log were part of the 1.21.6 package but had not reached main – they are in again.

1.20.3 – plan and poster printing itself is as in 1.20.2 (the attempts at roll and driver hand-over for the
ColorWave/Epson were taken back). The plan check gained speed in general: parts a profile switches off entirely
(safety distance, overprint) are skipped, layers are looked up with a filtered content parse (`BDC`/`Do` only).
**Print route** per printer (`printroute.py`, special cases only): print dialog → *Druckweg …* (`gui/routebox.py`,
remembered per printer for the user – setting `print_routes`), for all users in the administration (Druckerstandards,
folded group at the bottom, `printers.<name>.route`). Driver (default) or directly to the device/RIP – IPP, LPR
(RFC 1179) or port 9100. *Automatisch* takes the host from the printer port (`rolls.host_for`) and tries IPPS/IPP,
then the way the system itself sends (`printroute.system_uri`: Windows standard TCP/IP port RAW/LPR with its queue
from the registry, `printers_win.port_route`; CUPS device URI), then LPR, 9100; *Prüfen* asks the address
(Get-Printer-Attributes) and warns when the system printer belongs to a RIP/print server but a bare engine answers.
A direct route is only stored after a successful check. Print and plan/poster windows show a label next to the
printer (`gui/common.show_route`); `printjob.send_prepared` takes the route for every job, a failure is an error –
never a silent fallback to the driver. Greyscale asked for (`printers.wants_gray`) -> IPP `print-color-mode
monochrome`; LPR and port 9100 know no grey mode, so the PDF itself is made grey first (`colorconv.to_gray`, Ghostscript, vectors stay) – without Ghostscript the job stops (1.21.2). **IPP data** (`Route.fmt`): automatic = PDF if the device lists it, otherwise PWG raster; or fixed. PWG
raster (`pwgraster.py`, PWG 5102.4): Passermark renders the PDF in strips and sends sRGB/sGray pictures (the device
reproduces sRGB colorimetrically); width rounded down to whole points; copies as repeated pages. Every IPP job is
checked with Validate-Job first (monochrome refused -> process-monochrome; since 1.21 a refused roll/paper or a refused
grey mode stops the job with the reason, other refused attributes are left out); no `media-size` is sent. Every direct job is logged in `druck-direkt.log` (log folder, part of *Fehler melden*).
**Tools that make a new document** (Werkzeuge panel and menus, background jobs `raster` / `rgbcare` in `core.JOBS`):
*Rastern …* (`preraster.py`: every page as a picture at 150/300/600 dpi, strips rendered in worker processes, grey
strips as DeviceGray, optionally hard edges for plans) – for devices that choke on many vectors, looked at before
printing; *RGB pflegen …* (`rgbcare.fix`: mark RGB without profile as sRGB, neutral grey to DeviceGray, clean up
profiles – no conversion).

1.21 – **Add-ons** ("Addons", `addons.py`, `gui/addondialog.py`, description: [addons.md](addons.md)):
solutions for single devices that are not part of the program. An add-on is a folder `addons/<kind>/<id>/` in the
repository (`addon.json` marked by `"format": "passermark-addon"` and `"api": 1`, code with `register(api)`); setup
and AppImage never contain it. The tab *Addons* (right edge, after *Poster*; also Plan & Poster → *Addons …* and the
Werkzeuge panel) lists the add-ons of its sources – the Passermark repository (`main`, a test branch can be set) and
GitHub repositories of others added by the user or the administration (one API call for the commit, one for the
file tree per source, no token) – installs one per user by fetching its files one by one and checking each against
the git blob checksum, remembers the source (`.source.json`) and updates it from there when `version` in its
`addon.json` goes up – at the program's update check, by click or automatically per add-on. *Aus Datei installieren
…* takes any ZIP with add-on folders in it (also a delivery with `addons/<kind>/<id>/`; with `.sha256` next to it,
otherwise only after a warning). *Entfernen* removes folder, settings, route choices and log. An add-on
is loaded on first use (imported as `passermark_addons.<id>`); an error while loading or in a hook switches it off
for the session. Hooks (API 1): rolls of the printer (`rolls.live` – used by *Rollen neu lesen*, *Rollen …* and printing – asks first, origin `addon`), defaults
for the plan/poster window (only what the user has not saved as his default), own print routes for plan/poster
(`planprint.submit_run` hands the print page to `addons.Manager.run_route`: check, then send) and a settings
description (window built by the core, e.g. calibration per paper). The plan/poster window shows a badge next to the
printer when an add-on fits; its menu chooses the route (default: the add-on's) and opens the settings. Admin
configuration `addons`: `enabled`, `online`.

**Prepress check** (`preflight.py`, sidebar *Prüfung*): fonts (embedded, subset, Type 3 …), layers,
transparency, page boxes and bleed, protection, PDF/X and output intent, form fields, empty pages, page size
against the default printer, images (resolution, colour space – `imagecheck.py`). Every finding names its
position and can be jumped to; targeted repairs: embed or substitute fonts (also download free fonts), outline
text, fix/remove layers, flatten transparency. Since 1.20.2 the check runs with a **check profile**
(`checkprofile.py`): every finding has a check key, the profile sets its severity or switches it off and holds the
limits (image resolution, minimum text size, hairlines, bleed, safety distance, number of spot colours, page count
as a multiple, total ink coverage). Built-in: standard, offset (based on PDF/X-4), gwg (GWG2015 SheetCmyk), digital, plot, screen; own profiles are JSON files in
the profile folders. The panel chooses the profile; outside the GUI (`analyze()`, CLI `inspect --check`,
workflow conditions) the default is *standard* unless a profile is given. `rep.passed` lists the checks without
a finding. The panel (1.20.2) is built for the narrow sidebar: a compact head (traffic light, summary, icon
buttons for re-check and report), a combo for the view instead of the tab bar, and a single-column tree drawn by
`_FindingDelegate` – groups by kind with icon and counter as overview (only groups with errors open), each finding
with severity stripe, title, pages (right or below), the message in grey and the repair as a link "→ …"
(`editorEvent`), the checks without a finding as a closed group and the empty state "Druckbereit". Clicking a
finding again jumps to its next location; the frame in the view pulses. The report button saves the check report
as PDF (`checkreport.py`: summary set with reportlab, then the original pages with the locations framed and
numbered by a pikepdf overlay in page coordinates) or as text. *Alles reparieren …* (`gui/autofixdialog.py`, job `autofix` in `autofix.py`) plans one step per
finding with an automatic repair, each can be switched off; printing condition for RGB → CMYK and PDF/X-4; the
result opens as an edited document. The ink coverage check (`preflight.measure_tac`)
separates with Ghostscript via the CMYK output intent and locates the areas above `tac_max`. **RGB for RIPs** (`rgbcare.py`, 1.20.3): RGB stays RGB unless converted on purpose; the check reports what goes wrong with it anyway – RGB without profile (the RIP guesses its source profile), grey as RGB (mixed from all inks, casts), black text as RGB (four-colour black), damaged/duplicate/v4 profiles (checks `rgb_untagged`, `rgb_gray`, `rgb_black_text`, `icc_problem`; warnings in Offset, GWG, Digital, Plan). The repair step *RGB pflegen* marks untagged RGB as sRGB (`/DefaultRGB`, the values stay), turns grey/black RGB colours and grey RGB images into grey (images lossless, JPEG stays JPEG), replaces damaged RGB profiles by sRGB (CC0 sRGB v2 profile built in) and merges duplicates. The same repair as a tool: Werkzeuge → *RGB pflegen …* (new document). It takes effect where the PDF itself reaches the device (RIP, hot folder, direct route); through the Windows driver Passermark rasterises, there the driver's RGB setting counts. Dokument → Prüfprofil chooses, *Prüfprofile bearbeiten …* (`gui/checkprofiledialog.py`) edits
("Melden" / "Grenzwerte"), saves as an own profile, imports and exports.

**Colour** (`colorcheck.py`, `cmyk.py`, `colorconv.py`, `proof.py`, `pipette.py`, `colorlab.py`): colour check
against a printing condition with findings and fixes; soft proof in the view (paper white, black ink, gamut and
ink coverage warnings); colour pipette (what is in the PDF at a point and what the printer will put down per
channel); output for the print shop in four steps with the profile always embedded as output intent; own
materials with paper white measured by an X-Rite device through ArgyllCMS, from a measurement file or by hand;
download of standard profiles.

**Document manipulation**: CMYK conversion with preview, crop to format (also "trim edges" and "remove white
space"), separate objects onto pages of their own (`objects.py`), CutContour with generated bleed for cutting
plotters (`cutcontour.py`; a basic shape onto the trim size gets its bleed by mirroring or stretching the page past the trim, as vectors – 1.21.2), reduce file size measure by measure (`shrink.py`), repair/optimise/password
(`repair.py`), merge files of any kind.

**Edit mode** (sidebar *Bearbeiten*, `editing.py`, `editops.py`): change text lines (text, font, size), move,
scale, hide, remove or replace layers and objects with snapping, grid and arrow keys; undo.

**Variable data** (`vdp.py`, `datakinds.py`, dialogs `vdpdialog.py`, `datadialog.py`, `mapdialog.py`):
numbering, text from CSV, QR codes, Code 128, EAN-13 as vectors, image fields, placeholders `{{…}}` in the
PDF, several pages per record, page groups for multi-page templates, step & repeat with a different record per
copy, a data check before generating. "Daten erfassen" builds the table inside the program for typical kinds
(vCard, Wi-Fi, e-mail, event …).

**Automation**: presets (named settings per job), workflows (several jobs in a row with conditions and
variables, JSON), drop folders (`passermark-cli serve`), the shared print folder `/srv/passermark` for all
add-on programs, the print log. See [cli-api.md](cli-api.md).

**Settings and administration.** Personal settings (`gui/settingsdialog.py`): language, check on opening,
print log, error logs, documents as tabs, own title bar, Windows print path. Admin defaults
(`gui/admindialog.py`, written by a root helper after one password prompt): general (incl. updates), printer
defaults, finisher templates, colour management, tray assignment, colour profiles per printer, materials.

**Updates** (`updates.py`, `gui/updatestatus.py`): check against the GitHub releases (stable or test channel),
download with checksum, apply per installation type (AppImage swaps itself, Windows setup runs silently, an
install.sh installation is reinstalled by the root helper from the source package).

**Bug reports** (`bugreport.py`, `gui/crashui.ReportDialog`, receiver at issue.passwright.eu, not part of the repo): Help →
Report a bug, also from the error message and the crash notice. Only on the user's click: either anonymously to
the developer's receiver (description plus, if ticked, the newest error logs – cleaned of user/computer name,
document paths, mail and IP addresses; the user sees and can edit exactly what is sent; a random report number,
no computer ID) or via the GitHub form with version, system and print path filled in. The anonymous way can be
switched off in the administration (`"bug_reports": {"enabled": false}`); its address is `bugreport.REPORT_URL`
or `"bug_reports": {"url": "https://…"}`. The receiver stores files and sends a mail, it keeps no IP addresses. Against abuse (an open-source client cannot carry a secret): a proof of work bound to the content (20 bits, about a second), the same content only once, limits per address (salted hash, daily salt) and per day, storage outside the web root or no service.

**Error logs** (`crashlog.py`, `gui/crashui.py`, `gui/stallwatch.py`): every error and every hang of the
interface ends up in a log file that can be sent along; after a crash the next start points to it. Qt's own
warnings go in as well (they do not keep the file), so an abrupt end by the window system (Wayland/X11 connection
error, Qt ends the process without any Python error) still leaves its reason; such a run is reported at the next
start too.

### 1.5 Starting it

```
passermark [FILES …]            open (several files: one window, or tabs)
passermark --plan / --poster    plan or poster window, optionally with files
passermark --merge FILES        merge dialog
passermark --repair FILES       repair dialog
passermark --print FILES        print without a dialog
passermark --selftest           check that all bundled dependencies load (built program)
passermark-cli …                command line, see cli-api.md
```

Only one instance runs per user; a second start hands its files to it.

---

## Part 2 – How the code works

### 2.1 Repository layout

| Path | Content |
|---|---|
| `pdfdruck/` | the program (package name from the early days). About 70 modules without Qt, ~34 000 lines |
| `pdfdruck/gui/` | the interface (PySide6), about 60 modules, ~28 000 lines, plus `svgicons/` and `fonts/` |
| `pdfdruck/lang/` | translations, one dict per language (`en.py`, `hu.py`, `es.py`, `fr.py`) |
| `admin/` | `passermark-admin`: the Linux root helper (called through pkexec) |
| `data/` | desktop file, program symbol, polkit policy, Nautilus extension, example admin configuration |
| `linux/`, `windows/` | AppImage build, PyInstaller specs, Inno Setup script, Windows build script, drop-folder service/task |
| `docs/` | this guide, architecture, CLI interface, generators for the PDF guides, screenshots |
| `tests/` | ~70 test files, each runnable on its own; `_qtstub/` is a stand-in for Qt |
| `addons/` | add-ons for single devices (`addons/<kind>/<id>/`), never part of the setup – see addons.md |
| `tools/` | module overview generator, third-party licence collector |
| `.github/workflows/` | Linux (tests, ruff, AppImage, release) and Windows (tests, installer, release) |
| `install.sh`, `uninstall.sh` | system installation on Debian/Ubuntu |

Main dependencies: PySide6 ≥ 6.5, pypdfium2 (rendering, page operations), pikepdf (reading and writing PDF
structure), Pillow (+ pillow-heif), numpy, scipy, contourpy (contours), img2pdf, reportlab (vector text and
codes for variable data), pycups (Linux) or pywin32 (Windows). External programs: Ghostscript (separation,
colour conversion, soft proof; bundled in the installer and AppImage), optionally LibreOffice, 7-Zip, ArgyllCMS,
rsvg-convert/Inkscape.

### 2.2 The big picture

Read [architecture.md](architecture.md) for the layer diagram. The three ideas that explain most of the code:

1. **Jobs.** Every heavy function is a *job*: input PDF + a settings dataclass → output PDF, without Qt.
   `core.JOBS` registers ten of them (`impose`, `vdp`, `cutcontour`, `manip`, `repair`, `preflight_fix`,
   `separate`, `split`, `shrink`, `press`); workflows add the steps `print` and `plan`, which print and leave
   the PDF unchanged. The same job runs from a dialog, the command line, a workflow or a drop folder – with the
   same settings, which serialise to JSON (`core.settings_from_dict` / `settings_to_dict`). Every job leaves an
   entry in the output's XMP history (`xmpMM:History`, `editlog.py`, 1.21.4): what was done, with the settings
   that differ from the defaults; shown under Properties → "Änderungen" and in `inspect`.
   Calibration per print condition (`calib.py`, 1.21.5): printer + material + colour/grey, stored without admin
   rights (administration folder `calibration_dir`, otherwise the shared print folder `kalibrierung`, otherwise per
   user). Fine correction + quick adjustment of one print become tone curves – applied only where Passermark makes
   the pixels: add-on routes with `calibrate=True` and Windows in raster mode (job value `calib.ADJUST_KEY`). A PDF
   that goes to CUPS/LPR/IPP as it is gets no curve. Farbe → Kalibrieren … (`gui/calibdialog.py`,
   `calibchart.py`, `argyll.py`, 1.21.6): a strip test chart from ArgyllCMS – quick about 250 patches, full
   about 950 (grey 50/100): Passermark's grey wedge and channel ramps plus targen's even spread, laid out by
   printtarg for the chosen instrument and kept as PDF next to the condition. Printed like a job, in original size
   and without any correction (window flag `_calib_chart`, plan printing via `calib.mark_chart`), measured strip by
   strip with chartread in a terminal window (patch by patch and resume possible) or read from a CGATS file. The
   first measurement becomes the reference, later ones are compared with it (ΔE 2000), and per channel a correction
   curve brings the device back to it (raster paths only; elsewhere: calibrate the device). The print dialog shows
   the state ("Kalibriert am … · ΔE … · Prüfung fällig"). The window asks the device what is loaded (`calib.loaded_media`, in the background):
   rolls via the add-on, IPP or SNMP by their media (plan/poster printing goes by those), sheets per tray via IPP
   (also RIPs) as information, plus the driver's media types (the print dialog goes by those). The ArgyllCMS folder
   can be chosen by hand (setting `argyll_dir`, also used for spotread).
2. **Layers.** A module imports only from its own layer or below. Everything outside `pdfdruck/gui/` and
   `app.py` runs without Qt, which is what makes the command line and most tests possible.
3. **Processes.** pdfium is not thread-safe and heavy work must not freeze the interface, so page rendering
   runs in one render process for the whole program, and long jobs run as `passermark-cli` child processes.
   Admin changes go through a root helper with validated input.

### 2.3 Walkthroughs

**Opening a file and seeing a page**

```
__main__.py            parse arguments; hand over to a running instance (fastipc.py) or start
app.Controller         admin config (config.py), print Session (session.py), single instance server
gui/tabhost.TabHost    the top-level window (frame, tabs, transparent margin)
gui/mainwindow         one MainWindow per document – built from mixins (see 2.4)
gui/fileopen.py        PDF / image / Office → PDF bytes (convert.py, images.py)
gui/pageview.PageView  one widget per page; viewlayout.ViewMode arranges them
gui/renderclient.py    request "page i at scale s" → renderproc.py (own process, own pdfium)
gui/pagewidgets.py     paints the image; smoothing of large pages in a worker thread
gui/maincheck.py       starts the document check in the background → status bar chip
```

**Running a job from a dialog** (e.g. CutContour)

```
gui/objectsdialog.py   builds CutContourSettings from the controls (presets via gui/presetbar.py)
gui/maindialogs.py     start_job(): hands kind + settings to a background job
jobproc.py             writes the settings to a temporary preset and starts
                       `passermark-cli cutcontour in.pdf out.pdf --preset tmp.json --json-progress`
cli.py → core.run_job  the job module (cutcontour.py) does the work, reports progress as JSON lines
gui/jobs.py            progress and cancel in the status bar
gui/maindialogs.py     _open_result_path(): the result opens in a new window or tab
```

**Printing**

```
gui/printdialog.py     PrintSettings + LayoutSettings from the dialog, live preview (gui/printpreview.py)
layout.py              page selection, scaling, N-up, booklet, step & repeat → temporary PDF
printjob.py            colour conversion (colorconv.py), tray choice (trays.py), driver options via roles
printers.py / printers_win.py   CUPS / Windows GDI
printlog.py            one JSON record per job (reprint, PassCount)
```

`printers.PrinterCaps` maps Passermark's own terms (*roles*: `pagesize`, `source`, `media`, `duplex`, `color`,
`quality` …) to whatever a driver calls them; code above that layer never uses driver keywords.

**An update**

```
gui/updatestatus.UpdateController   at start (at most once a day), from Help, or a click on the symbol
updates.check / newest              GitHub releases API, version compare, channel (stable/test)
updates.download                    asset for this installation type + its .sha256, verified
apply                               AppImage: replace file · Windows: Setup.exe /VERYSILENT /AUTOUPDATE ·
                                    install.sh: pkexec passermark-admin update (fetches the checksum itself)
```

### 2.4 The interface code

- **Big windows are classes assembled from mixins.** `MainWindow` combines `mainactions` (actions, menus,
  toolbar), `mainfile` (open/save/page operations), `maincheck` (check, edit mode, rulers, measuring),
  `maincolour` (soft proof, colour panel, pipette) and `maindialogs` (opening the dialogs). The print dialog
  (`print*.py`) and the plan window (`plan*.py`) are built the same way. The parts share the window's
  attributes – a known rough edge (see 2.8).
- **The page view** is split by topic: `pageview` (scroll area, pages, zoom, navigation), `pagegeometry`
  (page ↔ screen), `pageinteraction` (mouse), `pageoverlay` (what is drawn on top), `pagerender`
  (requests to the render process), `pagewidgets` (page widget, rulers, smoother), `viewlayout` (the page
  arrangement as its own object: `SinglePage`, `Continuous`, `Facing`, `Grid` – a new mode is one class),
  `docscroll` (the document scroll bar of the single-page view).
- **Window frame and edges**: `tabhost` (frameless, translucent window with a mask; places the tabs of the
  current document in the right margin), `titlebar` (title row, edge grips), `sidepanels` (tabs, tools panel,
  tool box), `updatestatus`.
- **Look**: all colours in `theme.py` (palette, the Qt style sheet, image files the style sheet needs);
  icons from `svgicons/` through `icons.py` (drawn with `currentColor`, coloured per state); fonts from
  `fonts/` (Inter, JetBrains Mono) loaded at start.
- **Narrow panels**: `common.responsive` turns rows of buttons into wrapping rows;
  `common.responsive_panel` (side panels) also breaks button texts into lines, wraps tab bars into rows and
  wraps text in lists and tables.
- **Text**: every user-visible string is German inside `tr("…")`; `tests/test_l10n.py` fails if a
  translation is missing. Translations by others come in as a filled-in table (`langpack.py`,
  [translating.md](translating.md)).

### 2.5 Configuration and files

Two kinds of settings: **admin defaults** (`config.py`, `/etc/passermark/defaults.json` or ProgramData;
validated by `cfgvalidate.py`, written only by the root helper) and **user settings** (`l10n.py`,
`~/.config/passermark/settings.json` or `%APPDATA%\Passermark`). Presets, materials, ICC profiles, logs and the
shared folder are listed in architecture.md → *Files on disk*.

### 2.6 Errors

A broken PDF or a driver quirk must never take the interface down, so errors are caught widely – but none
disappears silently: each `except Exception` shows the error, logs it (`log.warning(..., exc_info=True)` into
the error log) or states in a comment why it is expected. ruff rule BLE001 enforces this. Details in
architecture.md → *Error handling*.

### 2.7 Tests, style, build

- **Tests**: `python3 tests/test_<name>.py`, no test framework. To run all:
  `for f in tests/test_*.py; do python3 "$f" > /dev/null || echo "FAIL $f"; done`.
  GUI tests use the Qt stand-in in `tests/_qtstub`: they check wiring and logic, not what appears on screen;
  every real-Qt change is checked by hand with screenshots.
- **Style**: `ruff format` (120 columns) and `ruff check` (rules E, W, F, B, UP, SIM, BLE), both enforced in
  CI. Comments and docstrings English, user text German, log messages German.
- **Build**: PyInstaller for the AppImage (`linux/build-appimage.sh`) and Windows (`windows/build.ps1`,
  Inno Setup). Pushing a tag `vX.Y.Z` makes the workflows publish AppImage, Setup.exe and a source package, each
  with a `.sha256` – the update function relies on them.
- **Delivery**: changes are developed outside the repository and committed by the author himself; the version
  is in `pdfdruck/__init__.py`.

### 2.8 Known gaps and rough edges

From architecture.md and the test notes, so they are not mistaken for intent:

- Mixins share window state freely; separating them into own objects is planned where the redesign touches
  them anyway.
- A few imports go against the layer rule (done inside functions to avoid cycles); many imports inside
  functions are historical rather than deliberate.
- Many `except Exception` could catch narrower types.
- `LayoutSettings` / `ManipSettings` still have hand-written `from_dict` / `to_dict`.
- The CI runs a hand-picked list of test files, not all of them; newer ones (e.g. `test_updates.py`,
  `test_viewlayout.py`, `test_panels.py`) only run locally.
- No real-Qt tests (offscreen); Ghostscript-based checks are tested with stand-ins outside CI; printing is
  tested against fake printers.

### 2.9 Where to start reading

For a review, this order gives the most understanding per hour:

1. `core.py` and one small job end to end: `split.py` (short) or `cutcontour.py` (typical).
2. `cli.py` and `workflow.py` – the public interface.
3. `layout.py` → `printjob.py` → `printers.py` – the print path and the role idea.
4. `app.py`, `gui/mainwindow.py` and `gui/mainactions.py` – how the interface is put together.
5. `gui/pageview.py` with `gui/viewlayout.py` and `gui/renderclient.py` / `renderproc.py` – the view.
6. `preflight.py` – the largest piece of domain logic.

---

## Glossary

| German (in the program) | Meaning |
|---|---|
| Anschnitt | bleed – image area beyond the trim that is cut off |
| Endformat | trim size, final format after cutting |
| Passermarken | registration marks |
| Schnittmarken / Falzmarken | crop marks / fold marks |
| Nutzen, Step & Repeat | copies of one item on a sheet |
| Ausschießen | imposition |
| Broschüre, Rückendrahtheftung, Klebebindung, Bundzuwachs | booklet, saddle stitch, perfect binding, creep |
| Druckbedingung, Ausgabeprofil, Output Intent | printing condition, output (ICC) profile, embedded target profile |
| Farbauftrag | total ink coverage |
| Papierweiß | paper white (measured colour of the paper) |
| Softproof | on-screen simulation of the print |
| Dokumentprüfung (Preflight) | checking a file for print readiness |
| Rolle, Laufmeter | roll, running metres used on a roll |
| Plandruck / Posterdruck | printing building plans / posters on roll printers |
| CutContour | named spot colour that a cutting plotter follows |
| Fach, Fachwahl | tray, tray selection |
| Druckprotokoll | print log |
| Ablauf, Hotfolder / Überwachungsordner | workflow, drop folder |
| Verwaltung | administration (admin defaults) |
