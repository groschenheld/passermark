# Add-on: Canon/Océ ColorWave 3600 (Plan & Poster)

**English** · [Deutsch](README.de.md) · Changes: [CHANGELOG.md](CHANGELOG.md)

Version 0.2.0 · needs Passermark 1.21.0 (add-on API 1) · GPL-3.0-or-later

This add-on reads the rolls of the ColorWave 3600 itself over SNMP and gives every roll its grammage. With two rolls
of the same width loaded (914 mm 160 g and 914 mm 80 g), Passermark then chooses the 80 g roll. From 0.2.0 the
add-on prints plans and posters itself over LPR and tells the device with an Océ Job Ticket which roll to print
from. The add-on does not touch colour or quality; its route refuses greyscale (see below).
Without the add-on installed, nothing changes in Passermark.

## What the add-on registers

| Hook | Effect |
|---|---|
| `on_rolls` | Rolls over SNMP from the device (Printer MIB, input table per RFC 3805): width, remaining length, paper, grammage. If the device does not answer or reports no roll, Passermark reads the rolls as before. |
| `add_settings` | SNMP community (default `public`) and a table “Grammage per paper”. |
| `add_route` | Print route “LPR mit Rollenwahl (Job-Ticket)” for plan and poster. |

Margins, roll choice and rotation stay with the core.

## Print route “LPR mit Rollenwahl (Job-Ticket)”

Why: over LPR without a job ticket the 3600 uses its defaults from WebTools Express (3600 manual, section LPR). With
“Materialquelle: Automatisch” it then prints from the first fitting roll – roll 1 with 160 g – whatever roll
Passermark chose.

So the add-on puts an Océ Job Ticket in front of the PDF (Océ Job Ticket Interface V2.0, Programmer's Manual):

```
*OceJobBegin
BeginTicket 2.0
JobName "…"
UserName "…"
BeginOutput
MediaSource roll 2
Copies 1
EndOutput
EndTicket
*OceJobData
<PDF>
*OceJobEnd
```

- The roll number comes from the device itself: from the source name the add-on reads over SNMP (“Roll 2”).
- The copies are only in the ticket. The LPR control file has one print line, otherwise they would multiply.
- Queue: from an address `lpd://host/queue`, else `lp`. The 3600 takes any name.
- The core uses this route for plan and poster by itself once the add-on is installed. Switch at the add-on button in
  the Plan & Poster window: “Wie eingestellt (Treiber oder „Druckweg …“)”.

The route stops with a message instead of printing wrong:

- **Greyscale**: OJT 2.0 has no colour mode. The 3600 would print with its setting “Farbmodus: Farbe”.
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
2. Plan & Poster, choose the ColorWave, *Rollen neu lesen*. Expected: four rolls with width and grammage. The add-on
   button shows “LPR mit Rollenwahl (Job-Ticket)”.
3. 160 g roll in roll 1, 80 g roll of the same width in another roll. Print a large plan (wider than 841 mm) in
   colour. Expected: 914 mm 80 g.
4. Check at the device: does the job arrive with its name? If nothing prints, or the ticket text is on the paper: the
   device does not take the ticket this way. Send the log with *Fehler melden …*.
5. If it comes out on 160 g although the log shows `MediaSource roll` with the number of the 80 g roll: the device
   counts differently. Send the log.
6. Print two copies. Expected: two, not four.
7. Print a plan in greyscale. Expected: stop with a message, no print.
8. Change rolls (another paper on another roll), read the rolls again, print again.
