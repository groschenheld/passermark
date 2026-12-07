# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""PWG raster (PWG 5102.4, ``image/pwg-raster``): the picture format every IPP Everywhere printer takes.

For the direct route when a device does not take PDF or treats it badly (e.g. Epson SC-T without PostScript):
Passermark renders the finished print PDF itself (in strips, constant memory) and sends pictures marked as sRGB or
sGray – the device reproduces sRGB colorimetrically instead of guessing a source profile. Plans are rendered without
smoothing (hard line edges). The page width is rounded down to whole points: a page wider than the roll by a
fraction of a millimetre makes e.g. Epson stop with "paper size/type error". The roll goes into MediaPosition
(roll-1 … = 40 …) – with 0 (automatic) the same Epson reported "paper path mismatch".
"""

from __future__ import annotations

import math
import struct

import numpy as np

HEADER = 1796
BAND = 512  # rows per rendering step
BLOCK = 32  # pixels per run block of the line compression


def media_position(source: str) -> int:
    """PWG MediaPosition of an IPP media-source: roll-1..10 -> 40..49, tray-1..20 -> 20..39, else 0 (automatic)."""
    s = (source or "").strip().lower()
    for prefix, base in (("roll-", 39), ("tray-", 19)):
        if s.startswith(prefix) and s[len(prefix) :].isdigit():
            return base + int(s[len(prefix) :])
    if s == "main-roll":
        return 40
    return 0


def _text(s: str, n: int = 64) -> bytes:
    b = (s or "").encode("ascii", "replace")[: n - 1]
    return b + b"\0" * (n - len(b))


def header(width_px, height_px, dpi, gray, page_pt, pages, position=0, quality=5, media_type="") -> bytes:
    """Page header (1796 bytes, big endian) – 8 bit sRGB (19) or sGray (18), chunky, one plane."""
    k = bytearray(HEADER)
    k[0:64] = _text("PwgRaster")
    k[128:192] = _text(media_type)
    struct.pack_into(">II", k, 276, dpi, dpi)  # HWResolution
    struct.pack_into(">I", k, 324, position)  # MediaPosition
    struct.pack_into(">II", k, 352, page_pt[0], page_pt[1])  # PageSize (pt)
    struct.pack_into(">II", k, 372, width_px, height_px)
    struct.pack_into(">I", k, 384, 8)  # BitsPerColor
    struct.pack_into(">I", k, 388, 8 if gray else 24)  # BitsPerPixel
    struct.pack_into(">I", k, 392, width_px * (1 if gray else 3))  # BytesPerLine
    struct.pack_into(">I", k, 396, 0)  # chunky
    struct.pack_into(">I", k, 400, 18 if gray else 19)  # sGray / sRGB
    struct.pack_into(">I", k, 420, 1 if gray else 3)  # NumColors
    struct.pack_into(">I", k, 452, pages)  # TotalPageCount
    struct.pack_into(">ii", k, 456, 1, 1)  # CrossFeedTransform, FeedTransform
    struct.pack_into(">I", k, 484, quality)  # PrintQuality 3/4/5
    return bytes(k)


def encode_rows(rows: np.ndarray) -> list:
    """PWG line compression of rows (n, width, channels) uint8 -> one byte string per row (without the repeat
    byte). Blocks of BLOCK pixels: all equal -> one run, otherwise BLOCK literal pixels; the rest individually."""
    n, w, c = rows.shape
    nb = w // BLOCK
    parts = [b""] * n
    if nb:
        bl = rows[:, : nb * BLOCK].reshape(n, nb, BLOCK, c)
        same = (bl == bl[:, :, :1, :]).all(axis=(2, 3))
        rec = np.empty((n, nb, 1 + BLOCK * c), np.uint8)
        rec[:, :, 0] = np.where(same, BLOCK - 1, 257 - BLOCK)
        rec[:, :, 1:] = bl.reshape(n, nb, BLOCK * c)
        length = np.where(same, 1 + c, 1 + BLOCK * c)
        keep = np.arange(1 + BLOCK * c)[None, None, :] < length[:, :, None]
        flat = rec[keep].tobytes()
        ends = np.concatenate([[0], np.cumsum(length.sum(axis=1))])
        parts = [flat[ends[i] : ends[i + 1]] for i in range(n)]
    rest = w - nb * BLOCK
    if rest:
        out = []
        for i in range(n):
            t = rows[i, nb * BLOCK :]
            if rest == 1 or (t == t[:1]).all():
                out.append(parts[i] + bytes([rest - 1]) + t[0].tobytes())
            else:
                out.append(parts[i] + bytes([257 - rest]) + t.tobytes())
        parts = out
    return parts


class _Lines:
    """Writes rows with the repeat count (equal rows in a row: one row, up to 256 times)."""

    def __init__(self, out):
        self.out = out
        self.prev = None
        self.rep = 0

    def add(self, band: np.ndarray):
        """Rows of a strip (n, width, channels)."""
        for i in range(band.shape[0]):
            row = band[i]
            if self.prev is not None and self.rep < 255 and np.array_equal(row, self.prev):
                self.rep += 1
                continue
            self.flush()
            self.prev, self.rep = row.copy(), 0

    def flush(self):
        """Write the waiting row with its repeat count."""
        if self.prev is not None:
            self.out.write(bytes([self.rep]) + encode_rows(self.prev[None])[0])
        self.prev, self.rep = None, 0


def write(
    pdf_path: str,
    out,
    dpi: int = 600,
    gray: bool = False,
    source: str = "",
    copies: int = 1,
    crisp: bool = False,
    quality: int = 5,
    media_type: str = "",
    progress=None,
) -> dict:
    """Write the pages of the finished PDF as PWG raster to the binary file ``out`` ("RaS2" + pages; copies as
    repeated pages). crisp: no smoothing (plans: hard edges). -> {"pages", "width_px", "height_px", "dpi"}."""
    import pypdfium2 as pdfium

    doc = pdfium.PdfDocument(pdf_path)
    try:
        sizes = [doc.get_page_size(i) for i in range(len(doc))]
        total = len(sizes) * max(1, copies)
        out.write(b"RaS2")
        pos = media_position(source)
        info = {"pages": total, "dpi": dpi}
        done = 0
        for _copy in range(max(1, copies)):
            for i, (W, H) in enumerate(sizes):
                page_pt = (int(math.floor(W + 1e-6)), int(round(H)))  # never wider than the roll
                wpx = int(page_pt[0] / 72.0 * dpi)
                hpx = int(round(page_pt[1] / 72.0 * dpi))
                out.write(header(wpx, hpx, dpi, gray, page_pt, total, pos, quality, media_type))
                info.update(width_px=wpx, height_px=hpx)
                lines = _Lines(out)
                scale = dpi / 72.0
                page = doc[i]
                try:
                    for r0 in range(0, hpx, BAND):
                        r1 = min(hpx, r0 + BAND)
                        top, bottom = r0 / scale, min(H, r1 / scale)
                        bm = page.render(
                            scale=scale,
                            crop=(0.0, max(0.0, H - bottom), max(0.0, W - wpx / scale), top),
                            grayscale=gray,
                            may_draw_forms=True,
                            no_smoothpath=crisp,
                            no_smoothtext=crisp,
                            no_smoothimage=False,
                        )
                        a = bm.to_numpy()
                        a = a[..., None] if a.ndim == 2 else a[..., :3][..., ::-1]  # BGR(x) -> RGB
                        band = np.full((r1 - r0, wpx, 1 if gray else 3), 255, np.uint8)
                        h, w = min(band.shape[0], a.shape[0]), min(wpx, a.shape[1])
                        band[:h, :w] = a[:h, :w, : band.shape[2]]
                        lines.add(band)
                        if progress is not None:
                            progress((done + r1 / hpx) / total)
                    lines.flush()
                finally:
                    page.close()
                done += 1
        return info
    finally:
        doc.close()


def render_bands(pdf_path: str, page: int, dpi: int, gray: bool, crisp: bool, band_rows: int = BAND):
    """One page as uint8 strips (rows, width, 1|3), top to bottom; width = page width at dpi (add-on API 1).
    crisp: no smoothing (plans: hard edges)."""
    import pypdfium2 as pdfium

    doc = pdfium.PdfDocument(pdf_path)
    try:
        p = doc[page]
        try:
            W, H = p.get_size()
            scale = dpi / 72.0
            wpx, hpx = int(round(W * scale)), int(round(H * scale))
            for r0 in range(0, hpx, max(1, band_rows)):
                r1 = min(hpx, r0 + band_rows)
                top, bottom = r0 / scale, min(H, r1 / scale)
                bm = p.render(
                    scale=scale,
                    crop=(0.0, max(0.0, H - bottom), 0.0, top),
                    grayscale=gray,
                    may_draw_forms=True,
                    no_smoothpath=crisp,
                    no_smoothtext=crisp,
                    no_smoothimage=False,
                )
                a = bm.to_numpy()
                a = a[..., None] if a.ndim == 2 else a[..., :3][..., ::-1]  # BGR(x) -> RGB
                band = np.full((r1 - r0, wpx, 1 if gray else 3), 255, np.uint8)
                h, w = min(band.shape[0], a.shape[0]), min(wpx, a.shape[1])
                band[:h, :w] = a[:h, :w, : band.shape[2]]
                yield band
        finally:
            p.close()
    finally:
        doc.close()


def read(path_or_bytes) -> list:
    """Decode PWG raster (for checks and tests) -> [(header dict, numpy picture)]."""
    import io

    f = io.BytesIO(path_or_bytes) if isinstance(path_or_bytes, bytes) else open(path_or_bytes, "rb")  # noqa: SIM115
    out = []
    with f:
        if f.read(4) != b"RaS2":
            raise ValueError("kein PWG-Raster")
        while True:
            k = f.read(HEADER)
            if len(k) < HEADER:
                break
            W, H = struct.unpack(">II", k[372:380])
            bpp = struct.unpack(">I", k[388:392])[0] // 8
            hd = {
                "dpi": struct.unpack(">I", k[276:280])[0],
                "position": struct.unpack(">I", k[324:328])[0],
                "page_pt": struct.unpack(">II", k[352:360]),
                "color_space": struct.unpack(">I", k[400:404])[0],
                "pages": struct.unpack(">I", k[452:456])[0],
            }
            img = np.empty((H, W, bpp), np.uint8)
            y = 0
            while y < H:
                rep = f.read(1)[0] + 1
                row = bytearray()
                while len(row) < W * bpp:
                    n = f.read(1)[0]
                    row += f.read(bpp) * (n + 1) if n < 128 else f.read((257 - n) * bpp)
                r = np.frombuffer(bytes(row), np.uint8).reshape(W, bpp)
                for _ in range(rep):
                    img[y] = r
                    y += 1
            out.append((hd, img))
    return out
