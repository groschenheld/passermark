# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
"""Page widget painting: smaller than the page image -> scaled copy (cached, large ones smoothed in the
background); larger -> drawn directly, without an enlarged copy of the whole page (memory, crash when zooming in).
Print preview with duplex: the back side keeps its own orientation (portrait front, landscape back).
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "_qtstub"), os.path.join(HERE, "..")]

from pdfdruck.gui import pagewidgets as PW  # noqa: E402

CALLS = []
REQUESTS = []


class Img:
    def __init__(self, w, h):
        self.w, self.h = w, h

    def width(self):
        return self.w

    def height(self):
        return self.h

    def cacheKey(self):
        return 7

    def scaled(self, w, h, *a):
        CALLS.append(("scaled", w, h))
        return Img(w, h)


class Painter:
    class RenderHint:
        SmoothPixmapTransform = 1

    def __init__(self, *a):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: CALLS.append((name,) + tuple(a))


class Pixmap:
    @staticmethod
    def fromImage(img):
        CALLS.append(("pixmap", img.w, img.h))
        return Pixmap()

    def setDevicePixelRatio(self, d):
        pass


class Smoother:
    def request(self, *a):
        REQUESTS.append(a[-2:])


def _paint(width, height, master=(2420, 1512), dpr=1.0):
    CALLS.clear()
    REQUESTS.clear()
    w = PW.PageWidget(0)
    w.view = None
    w.devicePixelRatioF = lambda: dpr
    w.width, w.height = (lambda: width), (lambda: height)
    w.rect = lambda: type("R", (), {"adjusted": lambda s, *a: s})()
    w.master = Img(*master)
    w.paintEvent(None)
    return [c[0] for c in CALLS if c[0] in ("scaled", "pixmap", "drawImage", "drawPixmap")]


def test_smaller_than_page_image_uses_cached_copy():
    old = PW.QPainter, PW.QPixmap, PW._Smoother.get
    PW.QPainter, PW.QPixmap, PW._Smoother.get = Painter, Pixmap, classmethod(lambda c: Smoother())
    try:
        assert _paint(800, 500) == ["scaled", "pixmap", "drawPixmap"]
        assert REQUESTS == [(800, 500)]  # large page image: the clean version comes from the background
    finally:
        PW.QPainter, PW.QPixmap, PW._Smoother.get = old


def test_larger_than_page_image_drawn_directly():
    old = PW.QPainter, PW.QPixmap, PW._Smoother.get
    PW.QPainter, PW.QPixmap, PW._Smoother.get = Painter, Pixmap, classmethod(lambda c: Smoother())
    try:
        assert _paint(9600, 6000) == ["drawImage"]  # no 9600 x 6000 copy, no background job
        assert REQUESTS == []
        assert _paint(4800, 3000, dpr=2.0) == ["drawImage"]  # device pixels count (HiDPI)
    finally:
        PW.QPainter, PW.QPixmap, PW._Smoother.get = old


def test_duplex_back_side_in_its_own_orientation():
    """1.21.6: portrait page 1, landscape page 2, duplex – the back side was squeezed into the front's portrait
    shape; now it is shown landscape, next to or below the front, both at the same scale."""
    from pdfdruck import layout
    from pdfdruck.gui import printwidgets as PV

    class R:
        def __init__(self, x, y, w, h):
            self.v = (x, y, w, h)

    old = PV.QRectF
    PV.QRectF = R
    try:
        p = PV.Preview()
        p.width, p.height = (lambda: 700), (lambda: 500)
        sheet = layout.Sheet(595.3, 841.9, None)
        for side in ("below", "right", "left", "above"):
            p.set_content(object(), sheet, False, object(), side, True)
            f, b = (r.v for r in p._rects())
            assert f[3] > f[2] and b[2] > b[3], (side, f, b)  # front portrait, back landscape
            assert abs(f[2] / 595.3 - b[3] / 595.3) < 1e-6  # same scale
            assert min(f[0], b[0]) >= 16 and max(f[0] + f[2], b[0] + b[2]) <= 700 - 16 + 1e-6
            assert min(f[1], b[1]) >= 14 and max(f[1] + f[3], b[1] + b[3]) <= 500 - 16 + 1e-6
            if side == "below":
                assert b[1] >= f[1] + f[3]
            if side == "left":
                assert b[0] + b[2] <= f[0]
        p.set_content(object(), sheet, True, object(), "left", None)  # no own orientation given: the front's
        f, b = (r.v for r in p._rects())
        assert f[2] > f[3] and b[2] > b[3]
        p.set_content(object(), sheet, False)
        f, b = p._rects()
        assert b is None and f.v[3] > f.v[2]
    finally:
        PV.QRectF = old


if __name__ == "__main__":
    for k, fn in list(globals().items()):
        if k.startswith("test_"):
            fn()
            print("ok", k)
