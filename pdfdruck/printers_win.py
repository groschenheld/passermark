# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Printer integration on Windows (pywin32).

Windows has no PPDs. A driver's capabilities live in two parts:
  * public (DeviceCapabilities): paper sizes, trays, duplex, color, media types
    -> Passermark builds the basic fields from these (all trays always selectable)
  * private (DEVMODE driver data): everything vendor-specific – finishers, stapling, punching,
    folding, trimming, booklet, stacker, Fiery options …
    -> reachable via the vendor's ORIGINAL driver dialog (DocumentProperties).
       Passermark stores the result (admin default, template or session) and only sets the
       basic fields on top when printing.

Printing goes through GDI: PDFium draws each imposed page directly into the printer device context
(vectorial; fallback: rasterize at printer resolution).
"""

from __future__ import annotations

import base64
import json

from .l10n import tr
from .printers import Choice, Option, PrinterCaps, PrinterInfo, _assign_roles

DEVMODE_KEY = "__devmode__"

# GDI constants
DC_BINS, DC_PAPERS, DC_PAPERSIZE, DC_DUPLEX = 6, 2, 3, 7
DC_BINNAMES, DC_PAPERNAMES, DC_COLORDEVICE = 12, 16, 32
DC_MEDIATYPENAMES, DC_MEDIATYPES = 34, 35
DM_ORIENTATION, DM_PAPERSIZE, DM_COPIES, DM_DEFAULTSOURCE = 0x1, 0x2, 0x100, 0x200
DM_PAPERLENGTH, DM_PAPERWIDTH, DMPAPER_USER = 0x4, 0x8, 256
DM_COLOR, DM_DUPLEX, DM_COLLATE, DM_MEDIATYPE = 0x800, 0x1000, 0x8000, 0x2000000
DM_ICMMETHOD, DMICMMETHOD_NONE = 0x800000, 1  # colour adjustment of the driver/system off
DM_OUT_BUFFER, DM_IN_PROMPT, DM_IN_BUFFER = 2, 4, 8
LOGPIXELSX, LOGPIXELSY, HORZRES, VERTRES = 88, 90, 8, 10
PHYSICALWIDTH, PHYSICALHEIGHT, PHYSICALOFFSETX, PHYSICALOFFSETY = 110, 111, 112, 113

PUBLIC_FIELDS = (
    "Orientation",
    "PaperSize",
    "PaperLength",
    "PaperWidth",
    "Scale",
    "Copies",
    "DefaultSource",
    "PrintQuality",
    "Color",
    "Duplex",
    "YResolution",
    "TTOption",
    "Collate",
    "MediaType",
    "DitherType",
    "Fields",
)


# --------------------------------------------------------------------------- #
# DEVMODE <-> text (for configuration and session)
# --------------------------------------------------------------------------- #
def devmode_to_str(dm) -> str:
    """Serialise a Windows DEVMODE (public fields and driver data) to a text string."""
    d = {f: getattr(dm, f) for f in PUBLIC_FIELDS if hasattr(dm, f)}
    d["DriverName"] = getattr(dm, "DeviceName", "")
    d["DriverData"] = base64.b64encode(bytes(dm.DriverData or b"")).decode()
    return base64.b64encode(json.dumps(d).encode()).decode()


def devmode_from_str(printer: str, s: str | None):
    """Fetch the printer's new DEVMODE and overlay the stored values."""
    import win32print

    h = win32print.OpenPrinter(printer)
    try:
        dm = win32print.GetPrinter(h, 2)["pDevMode"]
        if not s:
            return dm
        try:
            d = json.loads(base64.b64decode(s))
        except Exception:  # noqa: BLE001 – printer/driver query: works without the value
            return dm
        for f in PUBLIC_FIELDS:
            if f in d:
                try:
                    setattr(dm, f, d[f])
                except Exception:  # noqa: BLE001 – printer/driver query: works without the value
                    pass
        data = base64.b64decode(d.get("DriverData", "") or b"")
        # take over private driver data only if they match the same driver/size
        if data and len(data) == len(bytes(dm.DriverData or b"")):
            try:
                dm.DriverData = data
            except Exception:  # noqa: BLE001 – printer/driver query: works without the value
                pass
        return dm
    finally:
        win32print.ClosePrinter(h)


def driver_dialog(hwnd: int, printer: str, current: str | None) -> str | None:
    """Open the vendor's original driver dialog. Returns new settings or None (cancelled)."""
    import win32print

    h = win32print.OpenPrinter(printer)
    try:
        dm_in = devmode_from_str(printer, current)
        dm_out = win32print.GetPrinter(h, 2)["pDevMode"]
        r = win32print.DocumentProperties(hwnd, h, printer, dm_out, dm_in, DM_IN_PROMPT | DM_IN_BUFFER | DM_OUT_BUFFER)
        return devmode_to_str(dm_out) if r == 1 else None  # 1 = IDOK
    finally:
        win32print.ClosePrinter(h)


# --------------------------------------------------------------------------- #
# printers and capabilities
# --------------------------------------------------------------------------- #
def list_printers() -> list[PrinterInfo]:
    """All printers known to Windows (local and connections)."""
    import win32print

    default = win32print.GetDefaultPrinter()
    flags = win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS
    out = []
    for p in win32print.EnumPrinters(flags, None, 2):
        name = p["pPrinterName"]
        status = p.get("Status", 0)
        out.append(
            PrinterInfo(
                name=name,
                info=name,
                location=p.get("pLocation") or "",
                model=p.get("pDriverName") or "",
                state=5 if status & 0x1 else 3,
                state_message=p.get("pComment") or "",
                is_default=(name == default),
                uri="socket://" + (p.get("pPortName") or "").replace("IP_", ""),
            )
        )
    return sorted(out, key=lambda x: x.name.lower())


_IPV4 = __import__("re").compile(
    r"(?<![\d.])((?:25[0-5]|2[0-4]\d|1?\d?\d)(?:\.(?:25[0-5]|2[0-4]\d|1?\d?\d)){3})(?![\d.])"
)


def _reg_values(root, path: str) -> dict:
    import winreg

    out = {}
    try:
        with winreg.OpenKey(root, path) as k:
            i = 0
            while True:
                try:
                    n, v, _t = winreg.EnumValue(k, i)
                except OSError:
                    break
                out[n] = v
                i += 1
    except OSError:
        pass
    return out


def _reg_subkeys(root, path: str) -> list:
    import winreg

    out = []
    try:
        with winreg.OpenKey(root, path) as k:
            i = 0
            while True:
                try:
                    out.append(winreg.EnumKey(k, i))
                except OSError:
                    break
                i += 1
    except OSError:
        pass
    return out


def port_host(port: str, printer: str = "") -> str:
    """Device address for a Windows port: "10.30.4.73-HPGL2", "IP_10.0.0.5", standard TCP/IP port with
    any name (HostName/IPAddress from the registry, also on the print server), WSD port (address from the
    WSD device list). "" = unknown.
    """
    port = str(port or "").replace("socket://", "")
    m = _IPV4.search(port)
    if m:
        return m.group(1)
    try:
        import winreg
    except ImportError:
        return ""
    roots = [winreg.HKEY_LOCAL_MACHINE]
    if printer.startswith("\\\\"):  # connection via a print server: its registry
        server = printer[2:].split("\\")[0]
        try:
            roots.append(winreg.ConnectRegistry("\\\\" + server, winreg.HKEY_LOCAL_MACHINE))
        except OSError:
            pass
    base = r"SYSTEM\CurrentControlSet\Control\Print\Monitors\Standard TCP/IP Port\Ports" + "\\" + port
    for root in roots:
        v = _reg_values(root, base)
        for key in ("HostName", "IPAddress"):
            if str(v.get(key) or "").strip():
                return str(v[key]).strip()
    if port.upper().startswith("WSD-"):
        guid = port[4:].lower()
        wsd = r"SYSTEM\CurrentControlSet\Enum\SWD\DAFWSDProvider"
        for root in roots:
            for sub in _reg_subkeys(root, wsd):
                v = _reg_values(root, wsd + "\\" + sub)
                text = " ".join(str(x) for x in v.values()).lower()
                if guid in sub.lower() or guid in text or (printer and str(v.get("FriendlyName") or "") == printer):
                    loc = str(v.get("LocationInformation") or "")
                    m = __import__("re").search(r"//\[?([^/\]:]+)", loc)
                    if m:
                        return m.group(1)
    return ""


def port_route(port: str, printer: str = "") -> str:
    """How Windows sends to this port, as an address for the direct route: standard TCP/IP port with RAW ->
    socket://host:port, with LPR -> lpd://host/queue (registry, also on the print server); a port that already is an
    address (socket://, lpd://, ipp://, http://…:631/…) as it is. "" = not to be told (WSD, vendor port monitor)."""
    from urllib.parse import quote

    p = str(port or "").strip()
    low = p.lower()
    if low.startswith(("socket://", "lpd://", "ipp://", "ipps://")):
        return p
    if low.startswith(("http://", "https://")) and (":631" in low or "/ipp" in low):
        return ("ipps://" if low.startswith("https") else "ipp://") + p.split("://", 1)[1]
    try:
        import winreg
    except ImportError:
        return ""
    roots = [winreg.HKEY_LOCAL_MACHINE]
    if printer.startswith("\\\\"):  # connection via a print server: its registry
        try:
            roots.append(winreg.ConnectRegistry("\\\\" + printer[2:].split("\\")[0], winreg.HKEY_LOCAL_MACHINE))
        except OSError:
            pass
    base = r"SYSTEM\CurrentControlSet\Control\Print\Monitors\Standard TCP/IP Port\Ports" + "\\" + p
    for root in roots:
        v = _reg_values(root, base)
        host = str(v.get("HostName") or "").strip() or str(v.get("IPAddress") or "").strip()
        if not host:
            continue
        h = f"[{host}]" if ":" in host else host
        if int(v.get("Protocol") or 1) == 2:
            return f"lpd://{h}/{quote(str(v.get('Queue') or '').strip() or 'lp', safe='')}"
        return f"socket://{h}:{int(v.get('PortNumber') or 9100)}"
    return ""


def _caps(printer, port, cap):
    import win32print

    try:
        r = win32print.DeviceCapabilities(printer, port, cap)
        return list(r) if r else []
    except Exception:  # noqa: BLE001 – printer/driver query: works without the value
        return []


def load_caps(name: str) -> PrinterCaps:
    """Read the capabilities of printer ``name`` from the Windows driver."""
    import win32print

    h = win32print.OpenPrinter(name)
    try:
        info = win32print.GetPrinter(h, 2)
    finally:
        win32print.ClosePrinter(h)
    port = info.get("pPortName") or ""
    dm = info["pDevMode"]
    caps = PrinterCaps(name=name, backend="win")

    def add(key, text, values, names, default):
        ch = [Choice(str(v), str(n).strip() or str(v)) for v, n in zip(values, names, strict=False)]
        if ch:
            d = str(default) if str(default) in [c.value for c in ch] else ch[0].value
            caps.options[key] = Option(key, text, tr("Allgemein"), ch, d)

    papers, pnames = _caps(name, port, DC_PAPERS), _caps(name, port, DC_PAPERNAMES)
    sizes = _caps(name, port, DC_PAPERSIZE)
    add("PageSize", tr("Papierformat"), papers, pnames, getattr(dm, "PaperSize", ""))
    for pid, sz, pname in zip(papers, sizes, list(pnames) + [""] * max(0, len(papers) - len(pnames)), strict=False):
        try:
            x, y = (sz["x"], sz["y"]) if isinstance(sz, dict) else sz  # Zehntel-mm
        except (TypeError, ValueError, KeyError):
            x = y = 0
        if x > 0 and y > 0:
            caps.page_sizes[str(pid)] = (x / 254.0 * 72.0, y / 254.0 * 72.0)
            caps.size_source[str(pid)] = "driver"
            continue
        # the driver reports 0 × 0 (happens with custom sizes): measures from the name or the table
        from .printers import papersizes, std_size

        pt = papersizes.size_from_text(str(pname))
        std = None if pt else std_size(str(pname))
        if pt or std:
            caps.page_sizes[str(pid)] = pt or (std[0], std[1])
            caps.size_source[str(pid)] = "text" if pt else "table"
    add(
        "InputSlot",
        tr("Papierzufuhr"),
        _caps(name, port, DC_BINS),
        _caps(name, port, DC_BINNAMES),
        getattr(dm, "DefaultSource", ""),
    )
    try:
        duplex = win32print.DeviceCapabilities(name, port, DC_DUPLEX)
    except Exception:  # noqa: BLE001 – printer/driver query: works without the value
        duplex = 0
    if duplex == 1:
        add(
            "Duplex",
            tr("Beidseitig"),
            [1, 2, 3],
            [tr("Einseitig"), tr("Beidseitig, lange Kante"), tr("Beidseitig, kurze Kante")],
            getattr(dm, "Duplex", 1),
        )
    try:
        color = win32print.DeviceCapabilities(name, port, DC_COLORDEVICE)
    except Exception:  # noqa: BLE001 – printer/driver query: works without the value
        color = 0
    if color:
        add("ColorModel", tr("Farbmodus"), [2, 1], [tr("Farbe"), tr("Graustufen")], getattr(dm, "Color", 2))
    add(
        "MediaType",
        tr("Medientyp"),
        _caps(name, port, DC_MEDIATYPES),
        _caps(name, port, DC_MEDIATYPENAMES),
        getattr(dm, "MediaType", ""),
    )
    caps.groups.append(("win", tr("Allgemein"), list(caps.options)))
    caps._ppd = None
    caps.win_port = port
    _assign_roles(caps)
    return caps


def imageable_for(printer: str, values: dict):
    """Printable area (pt) for the selected paper – queried from the driver."""
    import win32gui
    import win32print

    dm = _devmode_for_job(printer, values, 1, True)
    hdc = win32gui.CreateDC("WINSPOOL", printer, dm)
    try:
        dx, dy = win32print.GetDeviceCaps(hdc, LOGPIXELSX), win32print.GetDeviceCaps(hdc, LOGPIXELSY)
        ox, oy = win32print.GetDeviceCaps(hdc, PHYSICALOFFSETX), win32print.GetDeviceCaps(hdc, PHYSICALOFFSETY)
        hr, vr = win32print.GetDeviceCaps(hdc, HORZRES), win32print.GetDeviceCaps(hdc, VERTRES)
        pw, ph = win32print.GetDeviceCaps(hdc, PHYSICALWIDTH), win32print.GetDeviceCaps(hdc, PHYSICALHEIGHT)
    finally:
        win32gui.DeleteDC(hdc)
    k = 72.0 / dx, 72.0 / dy
    left, t = ox * k[0], oy * k[1]
    r, b = (ox + hr) * k[0], (oy + vr) * k[1]
    H = ph * k[1]
    return (left, H - b, r, H - t), (pw * k[0], ph * k[1])


# --------------------------------------------------------------------------- #
# printing
# --------------------------------------------------------------------------- #
def _devmode_for_job(printer: str, values: dict, copies: int, collate: bool, swap: bool = False):
    """DEVMODE for one job. swap: custom size given as landscape (width and length exchanged,
    orientation landscape) – for drivers that only accept a custom size with width <= length."""
    dm = devmode_from_str(printer, values.get(DEVMODE_KEY))
    fields = dm.Fields

    def setf(attr, val, flag):
        nonlocal fields
        try:
            setattr(dm, attr, int(val))
            fields |= flag
        except (TypeError, ValueError):
            pass

    from .printers import parse_custom

    cust = parse_custom(values.get("PageSize"))
    if cust:  # custom size: DMPAPER_USER with width/length in 0.1 mm
        cw, cl = (cust[1], cust[0]) if swap else (cust[0], cust[1])
        setf("PaperSize", DMPAPER_USER, DM_PAPERSIZE)
        setf("PaperWidth", round(cw * 10), DM_PAPERWIDTH)
        setf("PaperLength", round(cl * 10), DM_PAPERLENGTH)
    elif values.get("PageSize"):
        setf("PaperSize", values["PageSize"], DM_PAPERSIZE)
    if values.get("InputSlot"):
        setf("DefaultSource", values["InputSlot"], DM_DEFAULTSOURCE)
    if values.get("Duplex"):
        setf("Duplex", values["Duplex"], DM_DUPLEX)
    if values.get("ColorModel"):
        setf("Color", values["ColorModel"], DM_COLOR)
    if values.get("MediaType"):
        setf("MediaType", values["MediaType"], DM_MEDIATYPE)
    from .printers import COLOR_OFF_KEY

    if values.get(COLOR_OFF_KEY) == "1":  # no ICM colour adjustment (vendor modes like "Vivid": driver dialog)
        setf("ICMMethod", DMICMMETHOD_NONE, DM_ICMMETHOD)
    setf("Orientation", 2 if (swap and cust) else 1, DM_ORIENTATION)  # sheets are already physically portrait
    setf("Copies", max(1, copies), DM_COPIES)
    setf("Collate", 1 if collate else 0, DM_COLLATE)
    dm.Fields = fields
    return dm


# --------------------------------------------------------------------------- #
# printing (Windows only)
# --------------------------------------------------------------------------- #
QUERYESCSUPPORT = 8
POSTSCRIPT_PASSTHROUGH = 4115
CHECKJPEGFORMAT = 4119
DIB_RGB_COLORS = 0
SRCCOPY = 0x00CC0020
BI_RGB, BI_JPEG = 0, 4
FPDF_PRINTMODE_EMF, FPDF_PRINTMODE_POSTSCRIPT3 = 0, 3
BAND_BYTES = 24 * 1024 * 1024  # memory per raster strip (constant, independent of page size/resolution)


HALFTONE = 4


def _gdi32():
    """gdi32 with fixed argument types: device contexts are pointers (64 bit) – without argtypes, ctypes passes
    integers as 32-bit ints.
    """
    import ctypes
    from ctypes import c_int, c_uint, c_ulong, c_void_p

    g = ctypes.windll.gdi32
    sig = {
        "ExtEscape": ([c_void_p, c_int, c_int, c_void_p, c_int, c_void_p], c_int),
        "StretchDIBits": (
            [c_void_p, c_int, c_int, c_int, c_int, c_int, c_int, c_int, c_int, c_void_p, c_void_p, c_uint, c_ulong],
            c_int,
        ),
        "SetStretchBltMode": ([c_void_p, c_int], c_int),
        "SetBrushOrgEx": ([c_void_p, c_int, c_int, c_void_p], c_int),
    }
    for name, (args, res) in sig.items():
        f = getattr(g, name)
        f.argtypes, f.restype = args, res
    return g


class _BITMAPINFOHEADER(__import__("ctypes").Structure):
    import ctypes as _c

    _fields_ = [
        ("biSize", _c.c_uint32),
        ("biWidth", _c.c_int32),
        ("biHeight", _c.c_int32),
        ("biPlanes", _c.c_uint16),
        ("biBitCount", _c.c_uint16),
        ("biCompression", _c.c_uint32),
        ("biSizeImage", _c.c_uint32),
        ("biXPelsPerMeter", _c.c_int32),
        ("biYPelsPerMeter", _c.c_int32),
        ("biClrUsed", _c.c_uint32),
        ("biClrImportant", _c.c_uint32),
    ]


def _escape_supported(gdi, hdc, esc) -> bool:
    import ctypes

    v = ctypes.c_int(esc)
    try:
        return gdi.ExtEscape(hdc, QUERYESCSUPPORT, ctypes.sizeof(v), ctypes.byref(v), 0, None) > 0
    except Exception:  # noqa: BLE001 – printer/driver query: works without the value
        return False


def _jpeg_ok(gdi, hdc, data: bytes) -> bool:
    import ctypes

    res = ctypes.c_uint32(0)
    try:
        return (
            gdi.ExtEscape(hdc, CHECKJPEGFORMAT, len(data), data, ctypes.sizeof(res), ctypes.byref(res)) > 0
            and res.value == 1
        )
    except Exception:  # noqa: BLE001 – printer/driver query: works without the value
        return False


def _settings() -> dict:
    try:
        from .l10n import load_settings

        return load_settings()
    except Exception:  # noqa: BLE001 – optional module
        return {}


def printer_mode(printer: str, st: dict | None = None) -> str:
    """The method chosen for this printer in the print dialog ("" = the default from File → Settings)."""
    st = _settings() if st is None else st
    m = (st.get("win_print_modes") or {}).get(printer or "", "")
    return m if m in MODES else ""


def set_printer_mode(printer: str, mode: str):
    """Remember the method for this printer ("" = use the default again)."""
    from .l10n import save_settings

    st = dict(_settings())
    per = dict(st.get("win_print_modes") or {})
    if mode in MODES:
        per[printer] = mode
    else:
        per.pop(printer, None)
    st["win_print_modes"] = per
    save_settings(st)


def print_settings(printer: str = "") -> tuple[str, int]:
    """(method, raster dpi) for ``printer``: its own method from the print dialog, otherwise File → Settings."""
    st = _settings()
    mode = printer_mode(printer, st) or st.get("win_print_mode", "auto")
    dpi = int(st.get("win_raster_dpi", 0) or 0)
    return (mode if mode in MODES else "auto"), dpi


MODES = ("auto", "raster", "raster_jpeg", "postscript", "vector")
METHOD_TEXTS = (  # for the choice (tr() where shown; the same texts as in File → Settings)
    ("auto", "Automatisch (Raster – der verträglichste Weg)"),
    ("raster_jpeg", "Raster + JPEG (kleinere Aufträge, nicht jeder Treiber)"),
    ("postscript", "PostScript (Canon PS3, Fiery …)"),
    ("vector", "Vektor über GDI (früheres Verfahren)"),
)
RASTER_WARN_BYTES = 1_500_000_000  # above this a raster job gets a warning before it is sent


def raster_estimate(sizes_pt, mode: str, dpi_setting: int = 0) -> int:
    """Roughly the bytes Passermark hands the driver for these sheets (w, h in pt) – 0 where it does not rasterise.
    Raster sends RGB strips uncompressed (a PostScript driver makes them even larger), JPEG about a tenth."""
    if mode not in ("auto", "raster", "raster_jpeg"):
        return 0
    jpeg = mode == "raster_jpeg"
    dpi = dpi_setting or (600 if jpeg else 300)
    px = sum((w / 72.0 * dpi) * (h / 72.0 * dpi) for w, h in sizes_pt)
    return int(px * 3 / (10 if jpeg else 1))


_PS_KNOWN: dict[str, bool] = {}  # printer -> driver takes PostScript passthrough (this program session)


def postscript_known(printer: str) -> bool | None:
    """Has the driver of ``printer`` PostScript passthrough? None = not asked yet (no blocking query)."""
    return _PS_KNOWN.get(printer)


def postscript_capable(printer: str) -> bool | None:
    """Ask the driver of ``printer`` once (device context without a job, cached): does it take PostScript?
    None if the driver cannot be asked. Can take a moment on network printers – call it in a background thread.
    """
    if printer in _PS_KNOWN:
        return _PS_KNOWN[printer]
    try:
        import win32gui

        gdi = _gdi32()
        hdc = win32gui.CreateDC("WINSPOOL", printer, None)
    except Exception:  # noqa: BLE001 – printer/driver query: works without the value
        return None
    try:
        _PS_KNOWN[printer] = bool(_escape_supported(gdi, hdc, POSTSCRIPT_PASSTHROUGH))
    finally:
        try:
            win32gui.DeleteDC(hdc)
        except Exception:  # noqa: BLE001 – cleanup
            pass
    return _PS_KNOWN[printer]


def choose_mode(gdi, hdc, wanted: str) -> str:
    """Automatic = raster without JPEG: the most compatible path (StretchDIBits only). Some drivers report PostScript
    and JPEG passthrough as "supported" and then produce blank sheets – only on request.
    """
    if wanted == "auto":
        return "raster"
    if wanted == "postscript" and not _escape_supported(gdi, hdc, POSTSCRIPT_PASSTHROUGH):
        return "raster"
    return wanted


PUMP = None  # interface: process events briefly between the bands (the window stays responsive)


def _pump():
    if PUMP is not None:
        try:
            PUMP()
        except Exception:  # noqa: BLE001 – printer/driver query: works without the value
            pass
    from . import progress

    progress.tick()  # 1.21.7: may raise progress.Cancelled – print_pdf then aborts the job (AbortDoc)


def _raster_page(gdi, hdc, page, w_pt, h_pt, dev_dpi, ox, oy, raster_dpi, use_jpeg, lut=None):
    """Rasterize the page in horizontal strips and hand it to the driver (BGR DIB or JPEG, if possible).
    lut: calibration curves of this job (calib.py, 1.21.5) – applied to every strip."""
    import ctypes
    import io as _io

    dpx, dpy = dev_dpi
    scale = raster_dpi / 72.0
    stats = {"bands": 0, "jpeg_bands": 0}
    width_px = max(1, int(round(w_pt * scale)))
    rows_per_band = max(16, BAND_BYTES // (width_px * 3))
    band_pt = rows_per_band / scale
    y_pt = 0.0
    while y_pt < h_pt - 1e-6:
        y2 = min(h_pt, y_pt + band_pt)
        # render the band [y_pt, y2] measured from the top (crop = left, bottom, right, top in pt)
        img = (
            page.render(
                scale=scale,
                crop=(0, h_pt - y2, 0, y_pt),
                may_draw_forms=True,
                draw_annots=True,
                fill_color=(255, 255, 255, 255),
            )
            .to_pil()
            .convert("RGB")
        )
        if lut is not None:
            from . import calib

            img = calib.apply_pil(img, lut)
        dy0 = int(round(y_pt * dpy / 72.0))
        dy1 = int(round(y2 * dpy / 72.0))
        dw = int(round(w_pt * dpx / 72.0))
        bih = _BITMAPINFOHEADER()
        bih.biSize, bih.biWidth, bih.biPlanes, bih.biBitCount = ctypes.sizeof(_BITMAPINFOHEADER), img.width, 1, 24
        data = None
        if use_jpeg:
            b = _io.BytesIO()
            img.save(b, "JPEG", quality=92, subsampling=0)
            jp = b.getvalue()
            if _jpeg_ok(gdi, hdc, jp):
                bih.biHeight, bih.biCompression, bih.biSizeImage = img.height, BI_JPEG, len(jp)
                data = jp
        if data is None:
            stride = (img.width * 3 + 3) & ~3
            data = img.tobytes("raw", "BGR", stride, -1)  # bottom-top (positive height)
            bih.biHeight, bih.biCompression, bih.biSizeImage = img.height, BI_RGB, len(data)
        buf = ctypes.create_string_buffer(data, len(data))
        r = gdi.StretchDIBits(
            hdc,
            -ox,
            -oy + dy0,
            dw,
            dy1 - dy0,
            0,
            0,
            img.width,
            img.height,
            buf,
            ctypes.byref(bih),
            DIB_RGB_COLORS,
            SRCCOPY,
        )
        if r == 0 or r == -1:
            raise RuntimeError("StretchDIBits")
        stats["bands"] += 1
        stats["jpeg_bands"] += int(bih.biCompression == BI_JPEG)
        y_pt = y2
        _pump()
    return stats


PAPER_TOL_MM = 2.0  # driver paper vs. page: tolerance


def _paper_mm(hdc) -> tuple:
    """Paper of the device context as the driver took it (mm, in the orientation of the drawing surface)."""
    import win32print

    dx, dy = win32print.GetDeviceCaps(hdc, LOGPIXELSX), win32print.GetDeviceCaps(hdc, LOGPIXELSY)
    pw, ph = win32print.GetDeviceCaps(hdc, PHYSICALWIDTH), win32print.GetDeviceCaps(hdc, PHYSICALHEIGHT)
    return (pw * 25.4 / max(1, dx), ph * 25.4 / max(1, dy))


def paper_fit(got: tuple, want: tuple, tol: float = PAPER_TOL_MM) -> str:
    """How a page ``want`` (mm) fits the driver's paper ``got``: same | rotated (only turned by 90°) |
    larger (paper larger – white remains) | larger_rotated | "" (the page would be cut off)."""
    gw, gh = got
    ww, wh = want
    if abs(gw - ww) <= tol and abs(gh - wh) <= tol:
        return "same"
    if abs(gw - wh) <= tol and abs(gh - ww) <= tol:
        return "rotated"
    if gw >= ww - tol and gh >= wh - tol:
        return "larger"
    if gw >= wh - tol and gh >= ww - tol:
        return "larger_rotated"
    return ""


def _dm_summary(dm) -> dict:
    """The DEVMODE fields that decide paper, media, quality and colour (for the log)."""
    out = {}
    for f in (
        "PaperSize",
        "PaperWidth",
        "PaperLength",
        "Orientation",
        "DefaultSource",
        "MediaType",
        "PrintQuality",
        "YResolution",
        "Color",
        "ICMMethod",
        "ICMIntent",
    ):
        v = getattr(dm, f, None)
        if v is not None:
            out[f] = v
    return out


def _open_dc(printer: str, values: dict, copies: int, collate: bool, want_mm: tuple | None, info: dict):
    """Device context whose paper takes the page: as given, otherwise the custom size as landscape.
    -> (hdc, how) with how from paper_fit. A custom size the driver does not take raises – instead of
    printing it cut off (Windows drivers silently fall back to another paper)."""
    import win32gui

    from .printers import parse_custom

    cust = parse_custom(values.get("PageSize"))
    tries = (False, True) if cust else (False,)
    seen = []
    for swap in tries:
        dm = _devmode_for_job(printer, values, copies, collate, swap=swap)
        hdc = win32gui.CreateDC("WINSPOOL", printer, dm)
        got = _paper_mm(hdc)
        how = paper_fit(got, want_mm) if want_mm else "same"
        seen.append([round(v, 1) for v in got])
        info.update(devmode=_dm_summary(dm), paper_mm=[round(v, 1) for v in got], swap=swap, fit=how)
        if how or not cust:
            return hdc, how or "same"
        win32gui.DeleteDC(hdc)
    info["paper_tried"] = seen
    raise RuntimeError(
        tr(
            "Der Druckertreiber nimmt die Papiergröße {0} × {1} mm nicht an (er meldet {2} × {3} mm) – der Plan "
            "würde abgeschnitten, deshalb wird nicht gedruckt. Im Treiber benutzerdefinierte Formate/Rollenlänge "
            "zulassen oder die Länge prüfen."
        ).format(round(want_mm[0]), round(want_mm[1]), round(seen[0][0]), round(seen[0][1]))
    )


def print_pdf(
    printer: str,
    pdf_path: str,
    title: str,
    values: dict,
    copies: int = 1,
    collate: bool = True,
    force_mode: str | None = None,
) -> int:
    """Hand the fully imposed PDF to the Windows driver page by page.

    Method (per printer in the print dialog, otherwise File → Settings → Printing on Windows):
      auto       raster (the most compatible way)
      postscript pdfium produces PostScript for the driver (vectorial, compact; Canon PS3, Fiery …)
      raster     rasterize the page in strips ourselves (constant memory; JPEG if the driver can)
      vector     former method: pdfium draws via GDI (can grow very large with transparency/multiple tiles)
    """
    import ctypes

    import pypdfium2 as pdfium
    import pypdfium2.raw as r
    import win32gui
    import win32print

    gdi = _gdi32()
    wanted, dpi_setting = print_settings(printer)
    if force_mode:
        wanted = force_mode
    info = {"printer": printer, "wanted": wanted}
    doc = pdfium.PdfDocument(pdf_path)
    w0, h0 = doc.get_page_size(0) if len(doc) else (0.0, 0.0)
    want = (w0 * 25.4 / 72.0, h0 * 25.4 / 72.0) if len(doc) else None
    info["page_mm"] = [round(v, 1) for v in want] if want else None
    try:
        hdc, how = _open_dc(printer, values, copies, collate, want, info)
    except Exception as e:
        info["error"] = repr(e)
        _log_job(info)
        doc.close()
        raise
    turn = how in ("rotated", "larger_rotated")  # the driver's paper is turned: turn the page as well
    job = 0
    mode = "raster"
    set_mode = getattr(r, "FPDF_SetPrintMode", None)
    try:
        dpx, dpy = win32print.GetDeviceCaps(hdc, LOGPIXELSX), win32print.GetDeviceCaps(hdc, LOGPIXELSY)
        ox, oy = win32print.GetDeviceCaps(hdc, PHYSICALOFFSETX), win32print.GetDeviceCaps(hdc, PHYSICALOFFSETY)
        info.update(
            dpi=(dpx, dpy),
            offset=(ox, oy),
            ps=_escape_supported(gdi, hdc, POSTSCRIPT_PASSTHROUGH),
            jpeg=_escape_supported(gdi, hdc, CHECKJPEGFORMAT),
        )
        _PS_KNOWN[printer] = bool(info["ps"])  # the print dialog shows the PostScript hint from this
        mode = choose_mode(gdi, hdc, wanted)
        if mode in ("postscript", "vector") and not hasattr(r, "FPDF_RenderPage"):
            mode = "raster"
        if mode == "postscript":
            if set_mode is None:
                mode = "raster"
            else:
                set_mode(getattr(r, "FPDF_PRINTMODE_POSTSCRIPT3", FPDF_PRINTMODE_POSTSCRIPT3))
        use_jpeg = mode == "raster_jpeg" and info["jpeg"]
        if mode == "raster_jpeg":
            mode = "raster"
        raster_dpi = dpi_setting or (600 if use_jpeg else 300)
        raster_dpi = max(150, min(raster_dpi, max(dpx, dpy)))
        info.update(mode=mode, use_jpeg=use_jpeg, raster_dpi=raster_dpi)
        lut = None
        from . import calib

        adj = calib.decode_lut(values.get(calib.ADJUST_KEY, ""))
        if adj is not None:  # calibration of the print condition + quick adjustment: only where we make the pixels
            if mode == "raster":
                lut = adj
                info["adjust"] = True
            else:
                info["adjust_skipped"] = mode
        if mode == "raster":
            for fn, args in (("SetStretchBltMode", (hdc, HALFTONE)), ("SetBrushOrgEx", (hdc, 0, 0, None))):
                f = getattr(gdi, fn, None)
                if f is not None:
                    f(*args)  # halftone: clean downscaling, recommended for printers
        job = win32print.StartDoc(hdc, (title[:120], None, None, 0))
        info["pages"] = 0
        info["bands"] = 0
        for i in range(len(doc)):
            win32print.StartPage(hdc)
            page = doc[i]
            if turn:
                page.set_rotation((page.get_rotation() + 90) % 360)
            w, h = page.get_size()
            try:
                if mode == "raster":
                    st = _raster_page(gdi, hdc, page, w, h, (dpx, dpy), ox, oy, raster_dpi, use_jpeg, lut)
                    info["bands"] += (st or {}).get("bands", 0)
                else:
                    sx, sy = int(round(w * dpx / 72.0)), int(round(h * dpy / 72.0))
                    r.FPDF_RenderPage(
                        ctypes.c_void_p(hdc), page.raw, -ox, -oy, sx, sy, 0, r.FPDF_PRINTING | r.FPDF_ANNOT
                    )
            finally:
                page.close()
            win32print.EndPage(hdc)
            info["pages"] += 1
            _pump()
        win32print.EndDoc(hdc)
        _log_job(info)
        LAST_INFO.clear()
        LAST_INFO.update(info)
    except Exception as e:
        from . import progress

        if isinstance(e, progress.Cancelled):
            info["cancelled"] = True
        else:
            info["error"] = repr(e)
        _log_job(info)
        try:
            win32print.AbortDoc(hdc)
        except Exception:  # noqa: BLE001 – cleanup
            pass
        raise
    finally:
        if mode == "postscript" and set_mode is not None:
            try:
                set_mode(getattr(r, "FPDF_PRINTMODE_EMF", FPDF_PRINTMODE_EMF))
            except Exception:  # noqa: BLE001 – printer/driver query: works without the value
                pass
        doc.close()
        win32gui.DeleteDC(hdc)
    return int(job or 0)


def _log_job(info: dict):
    """Briefly log every Windows print job (method, resolution, driver capabilities) – helps with
    blank sheets and the like: file druck-windows.log in the log folder, the last 200 jobs.
    """
    import datetime
    import os

    try:
        from . import crashlog
        from . import platform as _platform

        if not crashlog.enabled():  # error logs switched off (File → Settings): no job log either
            return
        d = _platform.user_log_dir()
        os.makedirs(d, exist_ok=True)
        p = os.path.join(d, "druck-windows.log")
        lines = []
        if os.path.exists(p):
            with open(p, encoding="utf-8", errors="replace") as f:
                lines = f.read().splitlines()[-199:]
        lines.append(
            datetime.datetime.now().isoformat(timespec="seconds")
            + " "
            + json.dumps(info, default=str, ensure_ascii=False)
        )
        with open(p, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    except Exception:  # noqa: BLE001 – logging must never disturb printing
        pass


LAST_INFO: dict = {}

TEST_MODES = (
    ("raster", "Raster"),
    ("raster_jpeg", "Raster + JPEG"),
    ("postscript", "PostScript"),
    ("vector", "Vektor (GDI)"),
)


def test_page_pdf(label: str, printer: str) -> bytes:
    """An A4 test page: large method name, frame, color patches (no extra libraries, with pikepdf)."""
    import datetime

    import pikepdf

    pdf = pikepdf.new()
    w, h = 595.28, 841.89

    def esc(t):
        return (
            t.encode("cp1252", "replace")
            .decode("latin-1")
            .replace("\\", "\\\\")
            .replace("(", "\\(")
            .replace(")", "\\)")
        )

    when = datetime.datetime.now().strftime("%d.%m.%Y %H:%M")
    ops = [
        f"q 2 w 0 0 0 RG 28 28 {w - 56:.2f} {h - 56:.2f} re S Q",
        f"BT /F1 40 Tf 60 700 Td ({esc(label)}) Tj ET",
        f"BT /F1 14 Tf 60 660 Td ({esc('Verfahren: ' + label)}) Tj ET",
        f"BT /F1 11 Tf 60 640 Td ({esc('Drucker: ' + printer)}) Tj ET",
        f"BT /F1 11 Tf 60 622 Td ({esc('Testseite – ' + when)}) Tj ET",
    ]
    for i, (r_, g_, b_) in enumerate(((1, 0, 0), (0, 0.6, 0), (0, 0, 1), (0, 0, 0))):
        ops.append(f"q {r_} {g_} {b_} rg {60 + i * 120} 420 100 140 re f Q")
    page = pikepdf.Dictionary(
        Type=pikepdf.Name.Page,
        MediaBox=[0, 0, w, h],
        Resources=pikepdf.Dictionary(
            Font=pikepdf.Dictionary(
                F1=pikepdf.Dictionary(
                    Type=pikepdf.Name.Font,
                    Subtype=pikepdf.Name.Type1,
                    BaseFont=pikepdf.Name.Helvetica,
                    Encoding=pikepdf.Name.WinAnsiEncoding,
                )
            )
        ),
        Contents=pikepdf.Stream(pdf, "\n".join(ops).encode("latin-1")),
    )
    pdf.pages.append(pikepdf.Page(page))
    import io

    b = io.BytesIO()
    pdf.save(b)
    return b.getvalue()


def test_print(printer: str, values: dict | None = None) -> list[tuple[str, str]]:
    """Send one test page per method to the printer. Result: [(method, "ok" | error)].
    Which sheets arrive with content shows which method the driver really supports.
    """
    import os
    import tempfile

    out = []
    for mode, label in TEST_MODES:
        fd, path = tempfile.mkstemp(prefix="passermark-test-", suffix=".pdf")
        os.close(fd)
        try:
            with open(path, "wb") as f:
                f.write(test_page_pdf(label, printer))
            print_pdf(printer, path, f"Testseite {label}", values or {}, 1, True, force_mode=mode)
            used = LAST_INFO.get("mode")
            if mode == "postscript" and used != "postscript":
                out.append((label, tr("Treiber kann kein PostScript – als Raster gedruckt")))
            elif mode == "raster_jpeg" and not LAST_INFO.get("use_jpeg"):
                out.append((label, tr("Treiber kann kein JPEG – ohne JPEG gedruckt")))
            else:
                out.append((label, "ok"))
        except Exception as e:  # noqa: BLE001 – jedes Verfahren einzeln melden
            out.append((label, str(e) or repr(e)))
        finally:
            try:
                os.remove(path)
            except OSError:
                pass
    return out


def set_printer_default(printer: str, devmode_str: str):
    """Set driver settings as the printer's Windows default (needs admin rights)."""
    import win32print

    h = win32print.OpenPrinter(printer, {"DesiredAccess": win32print.PRINTER_ALL_ACCESS})
    try:
        info = win32print.GetPrinter(h, 2)
        info["pDevMode"] = devmode_from_str(printer, devmode_str)
        win32print.SetPrinter(h, 2, info, 0)
    finally:
        win32print.ClosePrinter(h)
