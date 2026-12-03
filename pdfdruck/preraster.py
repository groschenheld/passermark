# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
# License, version 3 or (at your option) any later version.
# It is provided WITHOUT ANY WARRANTY. See the file LICENSE.
"""Rasterise a PDF: every page becomes a picture (in strips) at a fixed resolution – tool *Rastern …*.

For devices that choke on CAD plans with tens of thousands of vectors, hatches and transparency: the printer's own
interpreter is slow, runs out of memory and cancels the job. Passermark renders on the PC (several strips at once in
worker processes) and makes a new, plain picture PDF that can be looked at and checked before it is printed. Strips
without colour are stored as grey (a third of the size), all lossless (Flate). The colours are those of the screen
rendering (pdfium) – fine for plans; for colour-critical posters better not.
"""

from __future__ import annotations

import math
import os
import time
import zlib
from dataclasses import dataclass

DPI_CHOICES = (150, 300, 600)
BAND_PX = 1024  # rows per strip
PARALLEL_MIN_PX = 40_000_000  # below this one process is quicker than starting workers


@dataclass
class RasterSettings:
    """Job "raster": resolution, only grey, hard edges (no smoothing – plans)."""

    dpi: int = 300
    gray: bool = False
    crisp: bool = False


def _render_band(
    path: str, index: int, scale: float, top_pt: float, rows: int, gray: bool = False, crisp: bool = False
) -> tuple:
    """Rows from top_pt down (displayed page, pt), rendered at ``scale`` -> (width, height, grey, Flate data)."""
    import numpy as np
    import pypdfium2 as pdfium

    doc = pdfium.PdfDocument(path)
    try:
        page = doc[index]
        try:
            W, H = page.get_size()
            bottom = min(H, top_pt + rows / scale)
            crop = (0.0, max(0.0, H - bottom), 0.0, max(0.0, top_pt))
            bm = page.render(
                scale=scale,
                crop=crop,
                may_draw_forms=True,
                grayscale=gray,
                no_smoothpath=crisp,
                no_smoothtext=crisp,
            )
            a = bm.to_numpy()
        finally:
            page.close()
    finally:
        doc.close()
    if a.ndim == 2:
        a = a[..., None]
    rgb = a[..., :3][..., ::-1] if a.shape[2] >= 3 else a[..., :1]  # BGR(x) -> RGB
    grey = rgb.shape[2] == 1 or bool(
        np.array_equal(rgb[..., 0], rgb[..., 1]) and np.array_equal(rgb[..., 1], rgb[..., 2])
    )
    raw = np.ascontiguousarray(rgb[..., 0] if grey else rgb).tobytes()
    return rgb.shape[1], rgb.shape[0], grey, zlib.compress(raw, 6)


def _jobs(sizes: list, scale: float, band: int) -> list:
    out = []
    for i, (_w, h) in enumerate(sizes):
        total = max(1, math.ceil(h * scale))
        for y in range(0, total, band):
            rows = min(band + 1, total - y)  # one row more: the next strip covers it (no seam)
            out.append((i, y / scale, rows))
    return out


def raster_pdf(
    src: str,
    dst: str,
    dpi: int = 300,
    workers: int | None = None,
    progress=None,
    gray: bool = False,
    crisp: bool = False,
) -> dict:
    """Write ``dst``: the pages of ``src`` as pictures at ``dpi``. -> {"pages", "strips", "seconds", "bytes"}.
    progress(done, total) per strip if given. gray: grey pictures only (the job asked for greyscale)."""
    import pikepdf
    import pypdfium2 as pdfium

    t0 = time.time()
    scale = max(50, int(dpi)) / 72.0
    doc = pdfium.PdfDocument(src)
    try:
        sizes = [doc.get_page_size(i) for i in range(len(doc))]
    finally:
        doc.close()
    jobs = _jobs(sizes, scale, BAND_PX)
    pixels = sum(w * h for w, h in sizes) * scale * scale
    n = workers if workers is not None else max(1, min(6, (os.cpu_count() or 2) - 1))
    results = [None] * len(jobs)
    if n > 1 and len(jobs) > 1 and pixels >= PARALLEL_MIN_PX:
        import multiprocessing as mp
        from concurrent.futures import ProcessPoolExecutor, as_completed

        with ProcessPoolExecutor(max_workers=min(n, len(jobs)), mp_context=mp.get_context("spawn")) as ex:
            futs = {
                ex.submit(_render_band, src, i, scale, top, rows, gray, crisp): k
                for k, (i, top, rows) in enumerate(jobs)
            }
            for done, f in enumerate(as_completed(futs), 1):
                results[futs[f]] = f.result()
                if progress is not None:
                    progress(done, len(jobs))
    else:
        for k, (i, top, rows) in enumerate(jobs):
            results[k] = _render_band(src, i, scale, top, rows, gray, crisp)
            if progress is not None:
                progress(k + 1, len(jobs))
    pdf = pikepdf.new()
    k = 0
    for i, (W, H) in enumerate(sizes):
        page = pdf.add_blank_page(page_size=(W, H))
        xobjects, ops = pikepdf.Dictionary(), []
        while k < len(jobs) and jobs[k][0] == i:
            _i, top, _rows = jobs[k]
            w, h, grey, data = results[k]
            img = pikepdf.Stream(pdf, data)
            img.Type = pikepdf.Name.XObject
            img.Subtype = pikepdf.Name.Image
            img.Width, img.Height = w, h
            img.ColorSpace = pikepdf.Name.DeviceGray if grey else pikepdf.Name.DeviceRGB
            img.BitsPerComponent = 8
            img.Filter = pikepdf.Name.FlateDecode
            name = f"/S{k}"
            xobjects[name] = img
            hp = h / scale
            ops.append(f"q {W:.4f} 0 0 {hp:.4f} 0 {H - top - hp:.4f} cm {name} Do Q")
            k += 1
        page.Resources = pikepdf.Dictionary(XObject=xobjects)
        page.Contents = pdf.make_stream("\n".join(ops).encode())
    pdf.save(dst)
    return {
        "pages": len(sizes),
        "strips": len(jobs),
        "dpi": int(dpi),
        "seconds": round(time.time() - t0, 1),
        "bytes": os.path.getsize(dst),
    }
