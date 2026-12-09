# Add-on: Canon/Océ ColorWave 3600 (Plan & Poster)

**English** · [Deutsch](README.de.md) · Changes: [CHANGELOG.md](CHANGELOG.md)

Version 0.1.1 · needs Passermark 1.21.0 (add-on API 1) · GPL-3.0-or-later

This add-on reads the rolls of the ColorWave 3600 itself over SNMP and gives every roll its grammage. With two rolls
of the same width loaded (914 mm 160 g and 914 mm 80 g), a plan then goes to the 80 g roll instead of the first
roll. Printing still goes through the core's driver or LPR. The add-on does not touch colour or quality.
Without the add-on installed, nothing changes in Passermark.

## What the add-on registers

| Hook | Effect |
|---|---|
| `on_rolls` | Rolls over SNMP from the device (Printer MIB, input table per RFC 3805): width, remaining length, paper, grammage. If the device does not answer or reports no roll, Passermark reads the rolls as before. |
| `add_settings` | SNMP community (default `public`) and a table “Grammage per paper”. |

Margins, roll choice and rotation stay with the core.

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
  over SNMP.
- Usual rolls: 914 mm 160 g, 914 mm 80 g, 841 mm 80 g, 594 mm 80 g. They change several times a day.

**Not checked at the device yet**:

- whether the 3600 reports the grammage in column 20;
- how it names its papers and rolls;
- whether it speaks SNMP v2c or only v1. The add-on tries both.

If the device reports the grammage in column 20, the core already reads it too. Then the 160 g problem lies
elsewhere, for example the device not following the driver's roll choice. The log shows which case it is.

## Log

`addon-colorwave3600.log` in the log folder, when error logs are on. On every roll reading:

- the device description (`sysDescr`);
- all raw rows of the input table as the device reports them;
- the rolls read from them, with `weight_from` (`setting`, `device`, `name` or empty).

Also: missing address, no SNMP answer, same widths with a missing or equal grammage.

## Which printers the add-on fits

Printer name or model contains `colorwave 3600`, `colorwave3600` or `cw3600`, case ignored.
Examples: “Colorwave 3600-PS”, “Colorwave 3600-HPGL2”, “Océ ColorWave 3600”.

The core finds the device address as always: own entry under “Rollen …”, administration or printer port.

## Test list at the device

1. Install the add-on: *Addons* → *Quellen …* → Passermark → *Branch …* `geraet/colorwave3600`, or the ZIP with
   *Aus Datei installieren …*. Switch error logs on.
2. Plan & Poster, choose the ColorWave, *Rollen neu lesen*. Expected: four rolls with width. Do the two 914 mm rolls
   show a grammage?
3. If not: *Addons* → ColorWave → *Einstellungen …* → in the table enter 80 for the paper of the 80 g roll and 160
   for the 160 g roll. Read the rolls again.
4. Print a large plan (wider than 841 mm). Expected: 914 mm 80 g.
5. If it still comes out on 160 g although Passermark chose the 80 g roll: the device does not follow the driver's
   roll choice. Send the log (*Addons* → *Protokoll*) with *Fehler melden …*.
6. Change rolls (another paper on another roll), read the rolls again, print again.
