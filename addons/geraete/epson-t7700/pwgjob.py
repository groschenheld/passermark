# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""The print PDF of the core as PWG raster for the Epson (PWG 5102.4, 8 bit sRGB 19 / sGray 18).

Facts found at the device (Epson print program, Nov./Dec. 2026):
  * The raster page is the full roll width, rounded down to whole points: a page a fraction of a millimetre
    wider than the roll makes the Epson stop with "paper type/size error". The plan stays where the core put it
    (Plan & Poster: page = roll width, plan at the edge); a narrower page is filled up with white on the right.
  * MediaPosition = the chosen roll (roll-N -> 39 + N). With 0 (automatic) every job got "paper size or type or
    path mismatch".
  * The roll length is the page length; shortest page 220 mm (shorter pages are filled up with white).
  * Copies are repeated pages in one data stream (the job has copies = 1).
Rendering is done in strips by the core (``api.raster.render_bands``); from 1.21.5 the core applies the
calibration of the print condition (fine correction and quick adjustment) to every strip itself. Rows are
compressed with ``api.pwg.encode_rows``.
"""

from __future__ import annotations

import math

import numpy as np

BAND_ROWS = 512
MIN_LENGTH_MM = 220.0
MAX_LENGTH_MM = 91000.0
PT_PER_MM = 72.0 / 25.4


class Cancelled(Exception):
    """The user cancelled while rasterising."""


def media_position(source: str) -> int:
    """PWG MediaPosition of the roll: roll-1 -> 40, roll-2 -> 41 …; anything else 0."""
    s = (source or "").strip().lower()
    if s.startswith("roll-") and s[5:].isdigit():
        return 39 + int(s[5:])
    return 0


def geometry(page_w_pt: float, page_h_pt: float, roll_width_mm: float, dpi: int) -> dict:
    """Raster page for one PDF page: page_pt (whole points), size in pixels, rows/columns that carry the page."""
    roll_pt = int(math.floor(roll_width_mm * PT_PER_MM + 1e-6)) if roll_width_mm > 0 else 0
    width_pt = roll_pt or int(math.floor(page_w_pt + 1e-6))
    height_pt = max(int(round(page_h_pt)), int(math.ceil(MIN_LENGTH_MM * PT_PER_MM)))
    width_px = int(width_pt / 72.0 * dpi)
    height_px = int(round(height_pt / 72.0 * dpi))
    content_w = min(width_px, int(round(page_w_pt / 72.0 * dpi)))
    content_h = min(height_px, int(round(page_h_pt / 72.0 * dpi)))
    return {
        "page_pt": (width_pt, height_pt),
        "width_px": width_px,
        "height_px": height_px,
        "content_w": content_w,
        "content_h": content_h,
        "cut_mm": round(max(0.0, page_w_pt - width_pt) / PT_PER_MM, 1),
        "filled_mm": round(max(0.0, width_pt - page_w_pt) / PT_PER_MM, 1),
        "length_mm": round(height_pt / PT_PER_MM, 1),
    }


class Rows:
    """Writes rows with the PWG repeat byte: equal rows in a row become one row with a count (up to 256)."""

    def __init__(self, out, encode_rows):
        self.out = out
        self.encode = encode_rows
        self.prev = None
        self.count = 0
        self.data = b""
        self.rows = 0

    def _emit(self, data: bytes, count: int):
        while count > 0:
            k = min(count, 256)
            self.out.write(bytes([k - 1]) + data)
            count -= k

    def add(self, band: np.ndarray):
        """Rows of a strip (n, width, channels) uint8, top to bottom."""
        n = band.shape[0]
        if n == 0:
            return
        self.rows += n
        new = np.ones(n, bool)
        if n > 1:
            new[1:] = (band[1:] != band[:-1]).reshape(n - 1, -1).any(axis=1)
        if self.prev is not None:
            new[0] = not np.array_equal(band[0], self.prev)
        starts = np.flatnonzero(new)
        if starts.size == 0:
            self.count += n
            return
        self.count += int(starts[0])  # rows continuing the waiting run
        self.flush()
        ends = np.append(starts[1:], n)
        enc = self.encode(np.ascontiguousarray(band[starts]))
        for k in range(starts.size - 1):
            self._emit(enc[k], int(ends[k] - starts[k]))
        self.prev = band[starts[-1]].copy()
        self.count = int(ends[-1] - starts[-1])
        self.data = enc[-1]

    def flush(self):
        """Write the waiting run."""
        if self.prev is not None and self.count:
            self._emit(self.data, self.count)
        self.prev, self.count, self.data = None, 0, b""


def _fit(strip: np.ndarray, channels: int) -> np.ndarray:
    a = np.asarray(strip)
    if a.ndim == 2:
        a = a[..., None]
    if a.shape[2] > channels:
        if channels == 1:  # grey wanted, colour delivered: luminance (never happens with a grey render)
            a = np.round(a[..., :3] @ np.array([0.2126, 0.7152, 0.0722])).astype(np.uint8)[..., None]
        else:
            a = a[..., :channels]
    elif a.shape[2] < channels:
        a = np.repeat(a[..., :1], channels, axis=2)
    return a.astype(np.uint8, copy=False)


def page_sizes(pdf_path: str) -> list:
    """Page sizes (pt) of the print PDF."""
    import pypdfium2 as pdfium

    doc = pdfium.PdfDocument(pdf_path)
    try:
        return [doc.get_page_size(i) for i in range(len(doc))]
    finally:
        doc.close()


def write_pages(
    api,
    pdf_path: str,
    out,
    *,
    dpi: int,
    gray: bool,
    crisp: bool,
    roll_width_mm: float,
    source: str,
    media_type: str,
    quality: int,
    copies: int = 1,
    progress=None,
    cancelled=None,
) -> dict:
    """Write header and rows of every page once to ``out`` (without the "RaS2" sync word; the caller sends sync
    word + this ``copies`` times). TotalPageCount in the headers counts all copies.
    -> {"pages", "dpi", "width_px", "height_px", "length_mm", "cut_mm", "filled_mm"}"""
    sizes = page_sizes(pdf_path)
    channels = 1 if gray else 3
    total = len(sizes) * max(1, copies)
    pos = media_position(source)
    info = {"pages": total, "dpi": dpi, "cut_mm": 0.0, "filled_mm": 0.0}
    white = np.full((BAND_ROWS, 1, channels), 255, np.uint8)
    for i, (w_pt, h_pt) in enumerate(sizes):
        g = geometry(w_pt, h_pt, roll_width_mm, dpi)
        if g["length_mm"] > MAX_LENGTH_MM:
            raise ValueError(f"page {i + 1}: {g['length_mm']} mm longer than {MAX_LENGTH_MM} mm")
        info.update(width_px=g["width_px"], height_px=g["height_px"], length_mm=g["length_mm"])
        info["cut_mm"] = max(info["cut_mm"], g["cut_mm"])
        info["filled_mm"] = max(info["filled_mm"], g["filled_mm"])
        out.write(
            api.pwg.header(g["width_px"], g["height_px"], dpi, gray, g["page_pt"], total, pos, quality, media_type)
        )
        rows = Rows(out, api.pwg.encode_rows)
        W, done = g["width_px"], 0
        for strip in api.raster.render_bands(pdf_path, i, dpi, gray, crisp, BAND_ROWS):
            if cancelled is not None and cancelled():
                raise Cancelled()
            a = _fit(strip, channels)
            n = min(a.shape[0], g["content_h"] - done)
            if n <= 0:
                break
            band = np.full((n, W, channels), 255, np.uint8)
            w = min(W, g["content_w"], a.shape[1])
            band[:, :w] = a[:n, :w]
            rows.add(band)
            done += n
            if progress is not None:
                progress((i + done / g["height_px"]) / len(sizes))
        while done < g["height_px"]:  # missing rows (short render) and the fill up to the shortest length
            n = min(BAND_ROWS, g["height_px"] - done)
            rows.add(np.broadcast_to(white[:n], (n, W, channels)))
            done += n
        rows.flush()
        if progress is not None:
            progress((i + 1) / len(sizes))
    return info
