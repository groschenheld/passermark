# Passermark add-ons – API 1

Add-ons are solutions for single devices: an own print route, rolls read from the device, a calibration per paper.
They are **not part of the program**: setup and AppImage contain only `pdfdruck/`. Whoever needs one installs it in
Passermark under *Addons* (tab at the right edge, after *Poster*; also in the menu *Plan & Poster*). Code of the core: `pdfdruck/addons.py`,
`pdfdruck/gui/addondialog.py`; tests: `tests/test_addons.py`, `tests/test_addon_gui.py`.

## How an add-on gets to the users

1. It is developed on a branch of its own, e.g. `geraet/epson-t7700`, in the folder `addons/<kind>/<id>/`.
2. For tests on the device, Passermark can fetch it straight from that branch: *Addons* → *Quellen …* → the
   Passermark source → *Branch …* = `geraet/epson-t7700`. Or as a file: any ZIP that contains the add-on folder
   (e.g. a delivery with `addons/geraete/<id>/`, or `python3 tools/build_addon.py addons/geraete/epson-t7700` →
   ZIP + `.sha256`) → *Aus Datei installieren …*.
3. When it works, the branch is merged into `main`. From then on every Passermark lists it under *Verfügbar*.
4. An update is a commit that raises `version` in `addon.json`. Passermark offers it at its update check (or
   installs it at once if the user switched on *Automatisch aktualisieren* for it). No program release, no tag.

What is on `main` is published. Merge only what has worked on the device.

## Other providers (sources)

Anyone can publish add-ons in a GitHub repository of their own: a folder (default `addons`) with one folder per
add-on – `addons/<id>/` or `addons/<kind>/<id>/` – each with its `addon.json`. Users add it under *Addons →
Quellen … → Hinzufügen …* as `owner/repository` or `https://github.com/owner/repository[/tree/<branch>/<folder>]`
(Passermark warns that add-ons contain code running with the user's rights). An installed add-on remembers its
source (`.source.json` in its folder) and is only updated from there; the same id in another source is shown but
not offered as an update. The administration can preset sources for everyone and switch user sources off (below).

## Removing

*Entfernen* removes an add-on without a trace: its folder, its settings, its switches, the route choices of the
printers and its log (the settings can be kept on request). Copies put there by the administration stay.

## Folder

```
addons/geraete/epson-t7700/
  addon.json        description (required)
  addon.py          entry: def register(api)
  …                 more modules of the add-on – import them relatively (from . import route)
  lang/en.json      translations of the add-on's texts: {"German text": "translation"} (en, hu, fr, es)
  README.md         known traps, settings at the device, test list
  tests/test_*.py   tests – run by tools/run_tests.sh (with the repository on the Python path), not installed
```

Allowed file names: letters, digits, `.`, `_`, `-`, at most six folder levels; no links. At most 300 files and
30 MB. `tests/` and `__pycache__/` are never installed.

## addon.json

```json
{
  "$schema": "https://raw.githubusercontent.com/groschenheld/passermark/main/docs/addon.schema.json",
  "format": "passermark-addon",
  "api": 1,
  "id": "epson-t7700",
  "name": "Epson SureColor T7700D",
  "version": "0.1.0",
  "requires": "1.21.0",
  "kind": "device",
  "description": "Plan- und Posterdruck direkt per IPP, Rollen vom Gerät, Kalibrierung je Material",
  "match": {"printer": ["EPSON SC-T77*"], "ipp_model": ["*T7700*", "*T7770*"]},
  "entry": "addon.py",
  "author": "Hias",
  "homepage": "https://github.com/groschenheld/passermark",
  "license": "GPL-3.0-or-later"
}
```

- `format` + `api`: what makes the file a Passermark add-on – without them Passermark ignores it.
  `$schema` is optional and lets editors check the file (`docs/addon.schema.json`).
- `id`: lower-case letters, digits, `-`; the same as the folder name.
- `version`: `major.minor.patch`. Raising it is what makes Passermark offer the update.
- `requires`: lowest Passermark version. A newer Passermark is needed → not loaded, not offered as update.
- `author`, `homepage` (https only), `license` (SPDX id): optional, shown in the *Addons* window.
- `match`: patterns with `*`/`?`, case ignored; `printer` against the printer name, `ipp_model` against the
  printer's model (CUPS `printer-make-and-model`) or name.

## The API object (`register(api)`)

Only use what `api` offers; never import `pdfdruck` – its insides may change, API 1 stays.

| | |
|---|---|
| `api.version`, `api.id` | Passermark version, own id |
| `api.tr(text)` | translation from `lang/<code>.json` (German text if none) |
| `api.log(msg, **data)` | line in `addon-<id>.log` (log folder, last 500 lines; only with error logs on) |
| `api.settings()` / `api.save_settings(d)` | own settings, per user (JSON) |
| `api.device_uri(printer)` | device address as the core finds it (own entry, administration, port) – host or URI |
| `api.Roll` | roll type of the core: `width_mm`, `name`, `weight`, `media`, `origin`, `device` (IPP `media-source`) … |
| `api.raster.render_bands(pdf, page, dpi, gray, crisp, band_rows)` | uint8 numpy strips (rows, width, 1/3), top down |
| `api.pwg.header(...)`, `api.pwg.encode_rows(rows)` | PWG raster as in `pwgraster.py` |
| `api.RouteResult(ok, message, job_id)`, `api.Notice(level, text)` | answers (plain dicts work as well) |

Hooks – all optional; returning `None` lets the core go on as usual:

| | |
|---|---|
| `api.on_rolls(fn)` · `fn(printer) -> [Roll] \| None` | rolls of the printer (plan/poster, *Rollen neu lesen*) |
| `api.on_plan_defaults(fn)` · `fn(printer, kind) -> dict \| None` | defaults for the plan/poster window (fields of `PlanSettings`, e.g. `{"rotate": "short"}`); only what the user has not saved as his own default |
| `api.add_route(key, label, send, check=None, sets=False, gray_pdf=False, calibrate=False)` | own print route for plan and poster; `sets=True`: one set in one call (from 1.21.3), `gray_pdf=True`: greyscale arrives as grey PDFs (from 1.21.3), `calibrate=True`: the core applies its calibration to `api.raster.render_bands` (from 1.21.5); unknown options are ignored |
| `api.add_settings(spec)` | settings window (see below) |

`send(job) -> RouteResult` and `check(job) -> [Notice]`; a `Notice` with level `error` stops the print with its
text. `job` (read only): `pdf_path` (the print page as the core would give it to the driver: page = roll width,
plan at the edge), `printer`, `roll` (the chosen `Roll`), `pieces` ([(across, along, rotated)]), `copies`,
`color` (`gray`/`color`), `kind` (`plan`/`poster`), `title`, `material`, `progress(f)`, `cancelled()`.
Margins, roll choice and rotation stay with the core.

From 1.21.3 also: `collate` (bool), `gray_pdf` (True if the core already made the PDFs grey – only for routes
with `gray_pdf=True`; if that conversion fails, nothing is sent) and `parts`:
- route without `sets`: `parts` is `None`; one call per print page, `copies` = copies of that page.
- route with `sets=True`: one call for one set. `parts` = [part] in print order, each with `pdf_path` (the
  page, already repeated `copies` times inside – the quantity of that plan within a set), `roll`, `pieces`,
  `copies`, `title`, `material`. `job.copies` = number of sets, `job.collate` = set by set or not; the device
  makes the copies. `job.pdf_path`/`roll`/`pieces` are those of the first part.

An add-on that uses these options should set `"requires": "1.21.3"`: older cores do not know them.

From 1.21.5, `calibrate=True`: the core keeps a calibration per print condition (printer + roll media + colour/grey,
`calib.py`) plus a quick adjustment for one print (brightness, contrast, colour temperature). For a route with
`calibrate=True` every strip from `api.raster.render_bands` already has it applied, and `job.calibrated` says whether
anything was changed. The add-on must then not apply curves of its own. Values the add-on kept in its settings
under `table[<media>]` (`brightness`, `contrast`, `temperature`) are taken over once as the fine correction of that
print condition. Set `"requires": "1.21.5"`.

Settings description:

```python
api.add_settings(
    {
        "title": "Kalibrierung je Material",
        "table": {
            "rows": "media",
            "columns": [
                {"key": "brightness", "label": "Helligkeit", "type": "int", "min": -50, "max": 50, "default": 0},
                {
                    "key": "temperature",
                    "label": "Farbtemperatur",
                    "type": "int",
                    "min": -50,
                    "max": 50,
                    "default": 0,
                    "color_only": True,
                },
            ],
        },
        "fields": [
            {"key": "quality", "label": "Qualität", "type": "choice", "choices": [["5", "Hoch"]], "default": "5"}
        ],
    }
)
```

Field types: `int`, `bool`, `choice`, `text`. Stored as `settings()[key]` and
`settings()["table"][<Roll.media>][<column key>]`; the table has a row per paper seen at `on_rolls`.

## Rules

- Libraries: only what Passermark ships – numpy, pypdfium2, pikepdf, Pillow, PySide6 and the standard library. The
  frozen builds (Setup.exe, AppImage) contain only the standard modules Passermark uses plus the list
  `ADDON_STDLIB` in `windows/passermark.spec` and `linux/passermark.spec`; an add-on that needs another one asks for
  it there (it reaches the users with the next program version).
- Colour never changes unasked, greyscale never prints in colour, the device is only addressed directly because
  the user installed the add-on.
- An exception in `register` or a hook switches the add-on off for the session; Passermark goes on without it.
- Licence: in the Passermark repository GPL-3.0-or-later, SPDX header as in the core.
- Something missing in the API: report it ("Braucht vom Kern"), do not change the core from an add-on branch.

## Administration

Admin configuration `addons`: `{"enabled": false}` switches add-ons off completely, `{"online": false}` only the
lists from GitHub (*Aus Datei installieren …* stays), `{"user_sources": false}` stops users adding sources,
`{"sources": [{"repo": "firma/addons", "ref": "main", "path": "addons"}]}` adds sources for everyone. Add-ons for everyone: the administration puts the folder into
`<admin folder>/addons/<id>/` (Linux `/etc/passermark/addons`, Windows `%ProgramData%\Passermark\addons`); a
user's newer copy wins.
