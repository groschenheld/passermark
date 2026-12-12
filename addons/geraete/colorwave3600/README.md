# Add-on: Canon/Océ ColorWave 3600 (Plan & Poster)

**English** · [Deutsch](README.de.md) · Changes: [CHANGELOG.md](CHANGELOG.md)

Version 0.2.5 · needs Passermark 1.21.0 (add-on API 1) · GPL-3.0-or-later

This add-on reads the rolls of the ColorWave 3600 itself over SNMP and gives every roll its grammage. With two rolls
of the same width loaded (914 mm 160 g and 914 mm 80 g), Passermark then chooses the 80 g roll. From 0.2.0 the
add-on prints plans and posters itself over LPR and tells the device with an Océ Job Ticket which roll to print
from. With the driver form the 3600 chooses the rolls correctly (12 Dec 2026). Greyscale goes into the ticket as `ColorMode monochrome`; the add-on does not touch print quality (see below).
Without the add-on installed, nothing changes in Passermark.

## What the add-on registers

| Hook | Effect |
|---|---|
| `on_rolls` | Rolls over SNMP from the device (Printer MIB, input table per RFC 3805): width, remaining length, paper, grammage. If the device does not answer or reports no roll, Passermark reads the rolls as before. |
| `add_settings` | SNMP community (default `public`) and a table “Grammage per paper”. |
| `add_route` | Print route “LPR mit Rollenwahl (Job-Ticket)” for plan and poster, only if switched on in the settings. |

Margins, roll choice and rotation stay with the core.

## Print route “LPR mit Rollenwahl (Job-Ticket)”

Why: over LPR without a job ticket the 3600 uses its defaults from WebTools Express (3600 manual, section LPR). With
“Materialquelle: Automatisch” it then prints from the first fitting roll – roll 1 with 160 g – whatever roll
Passermark chose.

So the add-on puts an Océ Job Ticket in front of the PDF. From 0.2.2 laid out as Océ's own PostScript drivers embed
it: token `%!` around the separators, `%!*Oce` and tabs before every ticket line, CR LF, `BeginTicket 2.1`, the data
as block 1. Source: PPD files of the Océ VarioPrint 2090/2100/2110 (OpenPrinting foomatic-db,
`*JCLBegin`/`*JCLToPSInterpreter`). The keywords are in the Océ Job Ticket Interface V2.0, Programmer's Manual.
(Tabs shown as indentation below.)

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

- The roll number comes from the device itself: from the source name the add-on reads over SNMP (“Roll 2”).
- The copies are only in the ticket. The LPR control file has one print line, otherwise they would multiply.
- Queue: from an address `lpd://host/queue`, else `lp`. The 3600 takes any name.
- The route is on, and the core uses it for plan and poster by itself. Switch without a restart at the add-on button
  in the Plan & Poster window: “Wie eingestellt (Treiber oder „Druckweg …“)”. Switch off entirely: *Einstellungen …*
  → untick “Druckweg … anbieten”, restart Passermark.
- *Einstellungen …* → “Form des Job-Tickets”: “Wie der Océ-Treiber” (default) or “Wie im Handbuch (OJT 2.0, wie
  0.2.0)”, the plain form without tokens, with LF and `*OceJobEnd`. Applies from the next print.
- At the device with 0.2.0, manual form (11 Dec 2026): the prints did not arrive.
- At the device with 0.2.2, driver form (12 Dec 2026): the rolls are chosen correctly.

### Several plans as one job (sets)

Publisher Select sends e.g. three plans twice as **one** job; the device shows “Satz 1/2, Seite 1/3”. Passermark
so far sends every print page as a job of its own. The job ticket can do it as Publisher does: one data segment per
plan, every block with its roll, the output takes all blocks `Copies <sets>` times, `Collate on` = by set
(example 2 and “Collate” in the Programmer's Manual). The add-on can do this already (`job.parts`), but it only
takes effect once the core hands all plans of a print in one call (see SCHNIPSEL-7, “Braucht vom Kern”). Not
checked at the device yet.

### Greyscale and print quality

Source: the 3600's PostScript driver (“Driver Express for Adobe PostScript 3” 1.35, driver file `occw36005.ppd` and
ticket writer `ocetdsps.dll`).

- **Greyscale**: the driver writes `ColorMode monochrome` (colour: `ColorMode color`) into the output block of the
  ticket. From 0.2.5 the add-on does the same for greyscale. Not checked at the device yet.
- **Print quality**: the driver does **not** set it in the ticket, only as a PostScript command:
  `<< /PreRenderingEnhance true /PreRenderingEnhanceDetails << /Type 3 /Quality q >> >> setpagedevice` with
  q = 0 print assistant, 9 high speed, 1 economy, 5 production, 3 quality. For a PDF there is no ticket word for it.
  It would only work if the core turned the PDF into PostScript (see SCHNIPSEL-10). Until then the device chooses
  itself (“Druckassistent”).
- The stripes in poster printing fit economy (1 pass); quality has 4. Not confirmed.
- Check: on Windows the add-on reads the installed driver's description file (PPD) once per printer, read only, and
  writes its ticket lines into the log (`driver`). If the driver differs from Driver Express 1.35, it shows there.
  It changes nothing in printing.

The route stops with a message instead of printing wrong:

- **Roll unknown**: the roll was not read from the device (no “Roll N”). Read the rolls again.
- **No device address**: enter it under “Rollen …”.

A failure while sending (device not reachable, queue refused) comes as a message; the add-on stays on.

## Where the grammage comes from

In this order:

1. **From the table “Grammage per paper”** in the add-on's settings. Every paper read on a roll once is a row there,
   also after a restart. 0 means automatic. Your entry comes first, because the device may report the same value for
   every paper.
2. **From the device**, column 20 of the input table (`prtInputMediaWeight`).
3. **From the paper name**, if it holds a number with “g”: “Papier 80 g”, “Bond 80gsm”, “160 g/m²”.

If two rolls of the same width have no grammage or the same one, the core still takes the first roll. The log says
so (“same width, grammage missing or equal”). Remedy: enter the grammage for that paper in the table.

The table is keyed by the paper name, not by the roll number. When a paper moves to another roll, the grammage is
still right.

## What is known about the device

- According to the device's settings summary: **no IPP, no port 9100, LPR on.** So Passermark can read the rolls only
  over SNMP. “Materialquelle: Automatisch”, “Farbmodus: Farbe”, “Ziel für Druckaufträge außer Kraft setzen: Nein,
  gemäß Angabe im Job Ticket”.
- Usual rolls: 914 mm 160 g, 914 mm 80 g, 841 mm 80 g, 594 mm 80 g. They change several times a day.
- Device on site (log, Dec. 2026): `Oce, ColorWave3600 R6.1`. It reports the rolls as “Roll 1” to “Roll 4” and the
  grammage in column 20 correctly. Passermark chose the right roll; the device still printed from the first fitting
  one.
- According to the 3600 manual the device recognises job tickets inside the file (message “Konflikt bei den
  Druckeinstellungen …”).

**Not checked at the device yet**:

- whether the 3600 accepts the ticket in OJT 2.0 format in front of a PDF over LPR. The manual describes older Océ
  devices;
- whether “roll 2” is “Roll 2” on the 3600. According to the manual the device decides how the numbers map.

## Log

`addon-colorwave3600.log` in the log folder, when error logs are on. On every roll reading:

- the device description (`sysDescr`);
- all raw rows of the input table as the device reports them;
- the rolls read from them, with `weight_from` (`setting`, `device`, `name` or empty).

On every print over the route: queue, roll, copies and the whole ticket (`route: send`), then `route: sent` with the
job number or `route: failed` / `route: refused` with the reason.

Also: missing address, no SNMP answer, same widths with a missing or equal grammage.

## Which printers the add-on fits

Printer name or model contains `colorwave 3600`, `colorwave3600` or `cw3600`, case ignored.
Examples: “Colorwave 3600-PS”, “Colorwave 3600-HPGL2”, “Océ ColorWave 3600”.

The core finds the device address as always: own entry under “Rollen …”, administration or printer port.

## Test list at the device

1. Install the add-on: *Addons* → *Quellen …* → Passermark → *Branch …* `geraet/colorwave3600`, or the ZIP with
   *Aus Datei installieren …*. Switch error logs on.
2. Plan & Poster, choose the ColorWave, *Rollen neu lesen*. Expected: four rolls with width and grammage.
3. The add-on button shows “LPR mit Rollenwahl (Job-Ticket)”.
4. 160 g roll in roll 1, 80 g roll of the same width in another roll. Print a large plan (wider than 841 mm) in
   colour. Expected: 914 mm 80 g.
5. Check at the device (WebTools Express → *Aufträge*, control panel): does the job arrive with its name? If nothing prints, or the ticket text is on the paper: the
   device does not take the ticket this way. Then change “Form des Job-Tickets” and print again. Send the log with
   *Fehler melden …*, including the part `addon-colorwave3600.log`.
6. If it comes out on 160 g although the log shows `MediaSource roll` with the number of the 80 g roll: the device
   counts differently. Send the log.
7. Print two copies. Expected: two, not four.
8. Print a plan in greyscale. Expected: stop with a message, no print.
9. Change rolls (another paper on another roll), read the rolls again, print again.
