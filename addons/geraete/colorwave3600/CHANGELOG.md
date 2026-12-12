# Changes – add-on Canon/Océ ColorWave 3600

**English** · [Deutsch](CHANGELOG.de.md)

## 0.2.5

- Greyscale: `ColorMode monochrome` in the ticket's output block, as the 3600's PostScript driver writes it (Driver
  Express 1.35). The route no longer stops for greyscale. Not checked at the device yet.
- Print quality: according to the driver there is no ticket word for it, only a PostScript command. Not possible
  for PDFs.
- Reading the driver file (0.2.4) stays as a check: the log shows if the installed driver differs from Driver
  Express 1.35. Read only, Windows only, never an abort.

## 0.2.4

- Windows: when reading the rolls the add-on reads, once per printer, the PPD of the installed driver (read only)
  and writes the ticket lines into the log (`driver`). Aim: find the words for print quality and colour mode in the
  job ticket. Nothing changes at the driver or the device.

## 0.2.3

- Confirmed at the device (12 Dec 2026): with the driver form of the ticket the 3600 prints from the chosen roll.
- Several plans as one job with sets prepared: if the route gets `job.parts`, everything goes as one LPR job with
  one data segment per plan, its own roll per block, `Copies` = sets, `Collate on/off`. Takes effect only with a
  change in the core; not checked at the device yet.
- Message after sending names all rolls (“An Rolle 2, 4 gesendet.”). Log with `collate` and all rolls.
- Greyscale: if the PDF from the core is already grey (`job.gray_pdf`, proposal as on the LPR route since 1.21.2),
  the route prints it. Otherwise it still stops. Takes effect only with a change in the core.

## 0.2.2

- The print route “LPR mit Rollenwahl (Job-Ticket)” is on again. Switch off in the settings.
- The ticket now has the form in which Océ's own PostScript drivers embed it (PPD of the Océ VarioPrint
  2090/2100/2110): `%!*OceJobBegin%!`, every ticket line with `%!*Oce` and tabs, CR LF, `BeginTicket 2.1`, data as
  block 1, `%!*OceJobData%!`, no `*OceJobEnd`. The plain form of 0.2.0 can be chosen in the settings (“Form des
  Job-Tickets”). Not confirmed at the device yet.
- Log: `route: send` with `form`.

## 0.2.1

- The print route “LPR mit Rollenwahl (Job-Ticket)” is now off until switched on in the settings (takes effect after
  a restart). Reason: with 0.2.0 the prints did not arrive at the device. The core takes an add-on's route by itself,
  so with the add-on installed nothing printed any more. The cause is still open.
- Log: `registered` shows whether the route is on.

## 0.2.0

- New print route “LPR mit Rollenwahl (Job-Ticket)” for plan and poster: the PDF goes over LPR with an Océ Job
  Ticket in front (`MediaSource roll <n>`, OJT 2.0). This is meant to make the 3600 print from the roll Passermark
  chose instead of the first fitting one. Cause according to the log and the manual: over LPR without a ticket the
  device's defaults apply. Not confirmed at the device yet.
- The core uses the route by itself. Back at the add-on button: “Wie eingestellt”.
- Greyscale over this route stops with a message: the ticket has no colour mode, the device would print in colour.
- Log: ticket, roll, copies and result of every print.

## 0.1.1

- Grammage: your entry in “Grammage per paper” now comes before the device's value. If the 3600 reports the same
  value for every paper, the entry had no effect so far. Whether this caused the plans on 160 g is not confirmed yet.
- Log: a note also when two rolls of the same width have the same grammage, not only when it is missing.

## 0.1.0

First version, needs Passermark 1.21.0 (add-on API 1). Not confirmed at the device yet, only tested against a
simulated device.

- Rolls are read from the device over SNMP (Printer MIB, input table per RFC 3805): width, remaining length, paper,
  grammage. SNMP v2c, otherwise v1. If the device does not answer, Passermark reads the rolls as before.
- Grammage in this order: from the device, from the table “Grammage per paper”, from the paper name
  (“80 g”, “160 g/m²”). With it, plans go to 80 g instead of 160 g when two 914 mm rolls are loaded.
- Settings: SNMP community and grammage per paper. Every paper read stays as a row, also after a restart.
- Log `addon-colorwave3600.log`: raw rows of the device, rolls read with the origin of the grammage, same widths
  without grammage.
- Printing, colour and quality stay with the core.
