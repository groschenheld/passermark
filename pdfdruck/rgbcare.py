# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
"""RGB for RIPs: find and repair what goes wrong with RGB in print – without converting it.

Most RIPs (Fiery, PRISMAsync, plotters) take RGB and convert it themselves; Passermark leaves RGB as it is. What can
still go wrong, and what this module repairs on request:

* RGB without a profile (DeviceRGB): the RIP takes its own source profile – often right, sometimes Adobe RGB for data
  that is sRGB (then too saturated). Repair: mark it as sRGB (``/DefaultRGB`` in the resources, sRGB on DeviceRGB
  images) – the values stay the same, the RIP no longer has to guess.
* grey as RGB (R = G = B, images and colours): the RIP mixes it from all inks – colour casts. Repair: to grey (only
  black ink); images losslessly (JPEG stays JPEG).
* black text as RGB 0/0/0: becomes four-colour black – coloured fringes on small type. Same repair as grey.
* odd profiles: damaged (header) – RGB ones are replaced by sRGB; the same profile embedded many times – merged;
  ICC v4 – only reported (older RIPs may not read it).

No Qt. The sRGB profile is "sRGB-v2-magic" from Compact-ICC-Profiles by Clinton Ingram (CC0 1.0).
"""

from __future__ import annotations

import base64
import hashlib
import io
import zlib
from dataclasses import dataclass, field

from .l10n import tr

SRGB_V2 = base64.b64decode(
    "AAAC4GxjbXMCEAAAbW50clJHQiBYWVogB+IAAwAUAAkADgAdYWNzcE1TRlQAAAAAc2F3c2N0cmwAAAAAAAAAAAAAAAAAAPbWAAEA"
    "AAAA0y1oYW5kk7I0qQ6wIoqY/Zqvo2eJmwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAJZGVzYwAAAPAAAABfY3BydAAA"
    "AQwAAAAMd3RwdAAAARgAAAAUclhZWgAAASwAAAAUZ1hZWgAAAUAAAAAUYlhZWgAAAVQAAAAUclRSQwAAAWgAAAF4Z1RSQwAAAWgA"
    "AAF4YlRSQwAAAWgAAAF4ZGVzYwAAAAAAAAAFc1JHQgAAAAAAAAAAAAAAAHRleHQAAAAAQ0MwAFhZWiAAAAAAAADzVAABAAAAARbJ"
    "WFlaIAAAAAAAAG+gAAA48gAAA49YWVogAAAAAAAAYpYAALeJAAAY2lhZWiAAAAAAAAAkoAAAD4UAALbEY3VydgAAAAAAAAC2AAAA"
    "HAA4AFQAcACMAKgAxADhAQABIgFGAW0BlQHBAfACIAJVAosCxAMBAz8DggPGBA4EWQSnBPkFTAWkBf4GXAa+ByEHigf0CGMI1QlJ"
    "CcMKPwq/C0ILyQxUDOENdA4JDqIPQA/gEIURLRHaEooTPhP2FLIVcRY2Fv0XyhiZGW4aRhsiHAMc5x3QHr0friCkIZ4inCOfJKUl"
    "sSbAJ9Uo7SoKKyssUS18Lqov3jEWMlIzlDTZNiQ3czjGOiA7fDzfPkU/sEEhQpZEEEWPRxJIm0ooS7tNUU7uUI9SNVPgVZBXRVkA"
    "Wr5chF5MYBth72PHZaZniWlxa19tUW9KcUZzSnVRd155cXuIfaZ/yIHwhB6GUIiJisWNCY9RkZ+T85ZLmKubDp14n+eiW6TWp1ap"
    "26xnrvexj7Qqtsy5dLwhvtXBjcRMxxDJ2syrz3/SXNU92CTbEt4E4P7j/OcB6gztHPA081D2c/mb/Mr//w=="
)
NEUTRAL_TOL = 2  # images: R, G, B may differ by this much (of 255) and still count as grey
VEC_TOL = 0.004  # colour operands: difference that still counts as equal
MAX_IMAGE_PX = 40_000_000  # larger images are not decoded for the grey check (repair)
SURVEY_IMAGE_PX = 12_000_000  # the check decodes only images up to this size …
SURVEY_IMAGES = 300  # … and at most this many
TEXT_OPS = ("Tj", "TJ", "'", '"')
SCAN_OPS = "q Q rg RG g k sc scn cs CS Tj TJ ' \" Do"  # all the scan needs (the rest is skipped by pikepdf)


@dataclass
class RgbFacts:
    """What survey() found. Pages are 1-based."""

    untagged: dict = field(default_factory=dict)  # page -> uses of RGB without a profile (colours, images)
    gray_vec: dict = field(default_factory=dict)  # page -> grey RGB colours (not white)
    black_text: dict = field(default_factory=dict)  # page -> text drawn in RGB black
    gray_img: list = field(default_factory=list)  # [(page, width, height)] RGB images that are grey
    broken: list = field(default_factory=list)  # names/notes of damaged profiles
    v4: int = 0  # ICC v4 profiles (RGB/grey/CMYK) in colour spaces
    duplicates: int = 0  # profiles embedded more than once (extra copies)

    @property
    def any(self) -> bool:
        """Something found that "RGB pflegen" can repair."""
        return bool(
            self.untagged or self.gray_vec or self.black_text or self.gray_img or self.broken or self.duplicates
        )


# ---- helpers ---- #
def _num(x) -> float:
    try:
        return float(x)
    except (TypeError, ValueError):
        return -1.0


def _neutral(vals) -> bool:
    return len(vals) == 3 and min(vals) >= 0 and max(vals) - min(vals) <= VEC_TOL


def _white(vals) -> bool:
    return all(v >= 1 - VEC_TOL for v in vals)


def _black(vals) -> bool:
    return all(0 <= v <= VEC_TOL for v in vals)


def _resources(page, mutate: bool = True):
    """The page's resource dictionary – an inherited one is copied onto the page when it is to be changed."""
    import pikepdf

    res = page.obj.get("/Resources")
    if res is None:
        node = page.obj.get("/Parent")
        while node is not None and res is None:
            res = node.get("/Resources")
            node = node.get("/Parent")
        if not mutate:
            return res
        if res is None:
            res = pikepdf.Dictionary()
        page.obj.Resources = pikepdf.Dictionary({k: v for k, v in res.items()})
        res = page.obj.Resources
    return res


def _has_default_rgb(res) -> bool:
    cs = res.get("/ColorSpace") if res is not None else None
    return cs is not None and "/DefaultRGB" in cs


def _cs_kind(cs) -> str:
    """ "rgb" (DeviceRGB), "icc_rgb" (ICCBased, 3 components), "other"."""
    import pikepdf

    if cs is None:
        return "other"
    if isinstance(cs, pikepdf.Name):
        return "rgb" if str(cs) in ("/DeviceRGB", "/RGB") else "other"
    if isinstance(cs, pikepdf.Array) and len(cs) >= 2 and str(cs[0]) == "/ICCBased":
        try:
            return "icc_rgb" if int(cs[1].get("/N", 0)) == 3 else "other"
        except Exception:  # noqa: BLE001 – unreadable profile stream
            return "other"
    return "other"


def _image_gray_array(img_obj, full: bool):
    """Pixels of an RGB image as an array if it is grey (None if not, or not checkable)."""
    import numpy as np
    import pikepdf

    try:
        if img_obj.get("/ImageMask") or img_obj.get("/Decode") is not None:
            return None
        if int(img_obj.get("/BitsPerComponent", 8)) != 8:
            return None
        flt = img_obj.get("/Filter")
        names = [str(f) for f in (flt if isinstance(flt, pikepdf.Array) else [flt] if flt is not None else [])]
        if "/JPXDecode" in names or "/JBIG2Decode" in names:
            return None
        w, h = int(img_obj.get("/Width", 0)), int(img_obj.get("/Height", 0))
        if w * h == 0 or w * h > MAX_IMAGE_PX:
            return None
        pil = pikepdf.PdfImage(img_obj).as_pil_image()
        if pil.mode != "RGB":
            return None
        a = np.asarray(pil)
        s = a if full else a[:: max(1, h // 300), :: max(1, w // 300)]
        s16 = s.astype(np.int16)
        if (
            np.abs(s16[..., 0] - s16[..., 1]).max() > NEUTRAL_TOL
            or np.abs(s16[..., 1] - s16[..., 2]).max() > NEUTRAL_TOL
        ):
            return None
        return a
    except Exception:  # noqa: BLE001 – undecodable image: leave it alone
        return None


# ---- walking pages and forms ---- #
class _Walk:
    """Goes through the content of all pages (and their forms) once; collects facts and, if wanted, edits."""

    def __init__(self, pdf, facts: RgbFacts, gray_vec: bool = False, mutate: bool = False):
        self.pdf = pdf
        self.mutate = mutate  # repair run: inherited resources are copied onto the pages
        self.f = facts
        self.gray_vec = gray_vec  # rewrite grey/black RGB colours to grey
        self.changed_vec = 0
        self.images: dict = {}  # objgen -> (image object, first page)
        self.res_dicts: list = []  # resource dictionaries seen (pages, forms)
        self.icc: list = []  # (array holder, ICCBased array)
        self._forms_done: set = set()
        self._forms_written: set = set()

    def page(self, pno: int, page):
        """Scan (and with gray_vec rewrite) one page with its forms."""
        import pikepdf

        res = _resources(page, self.mutate)
        if res is None:  # page without any resources (only possible when not changing): scan with an empty one
            res = pikepdf.Dictionary()
        self.res_dicts.append(res)
        self._collect_cs(res)
        new = self._stream(page.obj, res, pno, is_page=True)
        if new is not None:
            page.obj.Contents = self.pdf.make_stream(new)

    def _collect_cs(self, res):
        import pikepdf

        cs = res.get("/ColorSpace")
        if cs is not None:
            for k in list(cs.keys()):
                v = cs[k]
                if isinstance(v, pikepdf.Array) and len(v) >= 2 and str(v[0]) == "/ICCBased":
                    self.icc.append(v)

    def _stream(self, obj, res, pno: int, is_page: bool = False):
        """Scan one content stream; returns new content bytes if grey colours were rewritten, else None.
        The scan asks pikepdf only for the few operators that matter (CAD plans have a million path operators);
        a stream is parsed completely only when it is rewritten."""
        import pikepdf

        tagged = _has_default_rgb(res)
        try:
            ops = pikepdf.parse_content_stream(obj, SCAN_OPS)
        except Exception:  # noqa: BLE001 – broken content: nothing to say about it
            return None
        fill = None
        stack: list = []
        rewrite = False
        f = self.f
        xobjs = res.get("/XObject") if res is not None else None
        for operands, op in ops:
            o = str(op)
            if o == "q":
                stack.append(fill)
            elif o == "Q":
                fill = stack.pop() if stack else None
            elif o == "rg" or o == "RG":
                vals = [_num(x) for x in operands]
                if not tagged:
                    f.untagged[pno] = f.untagged.get(pno, 0) + 1
                if _neutral(vals) and not _white(vals):
                    f.gray_vec[pno] = f.gray_vec.get(pno, 0) + 1
                    rewrite = rewrite or self.gray_vec
                if o == "rg":
                    fill = ("rgb", vals)
            elif o in ("g", "k", "sc", "scn", "cs"):
                if o == "cs" and operands and str(operands[0]) in ("/DeviceRGB", "/RGB") and not tagged:
                    f.untagged[pno] = f.untagged.get(pno, 0) + 1
                fill = ("other", None)
            elif o == "CS":
                if operands and str(operands[0]) in ("/DeviceRGB", "/RGB") and not tagged:
                    f.untagged[pno] = f.untagged.get(pno, 0) + 1
            elif o in TEXT_OPS:
                if fill and fill[0] == "rgb" and _black(fill[1]):
                    f.black_text[pno] = f.black_text.get(pno, 0) + 1
            elif o == "Do" and xobjs is not None and operands:
                x = xobjs.get(operands[0])
                if x is not None:
                    self._xobject(x, res, pno, tagged)
        if not rewrite:
            return None
        out = []
        for operands, op in pikepdf.parse_content_stream(obj):
            o = str(op)
            if o == "rg" or o == "RG":
                vals = [_num(x) for x in operands]
                if _neutral(vals) and not _white(vals):
                    out.append(([vals[0]], pikepdf.Operator("g" if o == "rg" else "G")))
                    self.changed_vec += 1
                    continue
            out.append((operands, op))
        return pikepdf.unparse_content_stream(out)

    def _xobject(self, x, res, pno: int, tagged: bool):
        import pikepdf

        sub = str(x.get("/Subtype", ""))
        if sub == "/Image":
            cs = x.get("/ColorSpace")
            kind = _cs_kind(cs)
            if kind == "rgb" and not tagged:
                self.f.untagged[pno] = self.f.untagged.get(pno, 0) + 1
            if isinstance(cs, pikepdf.Array) and len(cs) >= 2 and str(cs[0]) == "/ICCBased":
                self.icc.append(cs)
            if kind in ("rgb", "icc_rgb"):
                key = x.objgen
                if key not in self.images:
                    self.images[key] = (x, pno)
        elif sub == "/Form":
            key = (x.objgen, pno)
            if key in self._forms_done:
                return
            self._forms_done.add(key)
            fres = x.get("/Resources")
            if fres is None:
                fres = res
            else:
                self.res_dicts.append(fres)
                self._collect_cs(fres)
            new = self._stream(x, fres, pno)
            if new is not None and x.objgen not in self._forms_written:
                self._forms_written.add(x.objgen)
                x.write(new)


def _check_profiles(walk: _Walk, f: RgbFacts):
    seen: dict = {}
    streams: dict = {}
    for arr in walk.icc:
        try:
            st = arr[1]
            key = st.objgen
            if key in streams:
                continue
            b = bytes(st.read_bytes())
            streams[key] = b
            n = int(st.get("/N", 0))
            space = b[16:20] if len(b) >= 20 else b""
            want = {1: b"GRAY", 3: b"RGB ", 4: b"CMYK"}.get(n)
            if len(b) < 128 or b[36:40] != b"acsp" or (want and space != want):
                f.broken.append(tr("{0} Komponenten, {1} Byte").format(n, len(b)))
            elif b[8] == 4:
                f.v4 += 1
            h = hashlib.sha1(b).hexdigest()
            if h in seen:
                f.duplicates += 1
            else:
                seen[h] = key
        except Exception:  # noqa: BLE001 – unreadable profile counts as damaged
            f.broken.append(tr("nicht lesbar"))


def _walk_all(pdf, gray_vec: bool = False, mutate: bool = False) -> tuple[RgbFacts, _Walk]:
    f = RgbFacts()
    w = _Walk(pdf, f, gray_vec=gray_vec, mutate=mutate)
    for pno, page in enumerate(pdf.pages, start=1):
        w.page(pno, page)
    return f, w


def survey(pdf, images: bool = True) -> RgbFacts:
    """Facts about RGB in an open pikepdf document (nothing is changed). images=False: no grey check of images
    (it decodes them)."""
    f, w = _walk_all(pdf)
    if images:
        for x, pno in list(w.images.values())[:SURVEY_IMAGES]:
            if int(x.get("/Width", 0)) * int(x.get("/Height", 0)) > SURVEY_IMAGE_PX:
                continue
            if _image_gray_array(x, full=False) is not None:
                f.gray_img.append((pno, int(x.get("/Width", 0)), int(x.get("/Height", 0))))
    _check_profiles(w, f)
    return f


def survey_bytes(data: bytes) -> RgbFacts:
    """survey() of a PDF given as bytes."""
    import pikepdf

    with pikepdf.open(io.BytesIO(data)) as pdf:
        return survey(pdf)


# ---- repair ---- #
@dataclass
class RgbCareSettings:
    """Job "rgbcare" (tool *RGB pflegen …*): which of the three repairs."""

    tag: bool = True  # RGB without profile marked as sRGB
    gray: bool = True  # neutral grey/black from RGB to DeviceGray
    profiles: bool = True  # broken / duplicate / v4 profiles


def fix(data: bytes, tag: bool = True, gray: bool = True, profiles: bool = True) -> tuple[bytes, list]:
    """Repair RGB without converting it -> (result, notes). tag: RGB without profile as sRGB; gray: grey/black RGB
    (colours and images) to grey; profiles: damaged RGB profiles -> sRGB, duplicates merged."""
    import numpy as np
    import pikepdf

    notes: list = []
    with pikepdf.open(io.BytesIO(data)) as pdf:
        f, w = _walk_all(pdf, gray_vec=gray, mutate=True)
        if gray and w.changed_vec:
            notes.append(tr("{0} graue/schwarze RGB-Farbangaben zu Graustufen").format(w.changed_vec))
        srgb = None

        def srgb_stream():
            nonlocal srgb
            if srgb is None:
                for arr in w.icc:  # the same sRGB already in the file: use that one
                    try:
                        if bytes(arr[1].read_bytes()) == SRGB_V2:
                            srgb = arr[1]
                            break
                    except Exception:  # noqa: BLE001
                        continue
            if srgb is None:
                srgb = pdf.make_indirect(pikepdf.Stream(pdf, SRGB_V2, N=3, Alternate=pikepdf.Name.DeviceRGB))
            return srgb

        if gray:
            n_img = 0
            for x, _pno in w.images.values():
                a = _image_gray_array(x, full=True)
                if a is None:
                    continue
                g = np.round(a.astype(np.float32).mean(axis=2)).astype(np.uint8)
                flt = x.get("/Filter")
                was_jpeg = str(flt) == "/DCTDecode" or (
                    isinstance(flt, pikepdf.Array) and [str(v) for v in flt] == ["/DCTDecode"]
                )
                if was_jpeg:
                    from PIL import Image

                    buf = io.BytesIO()
                    Image.fromarray(g, "L").save(buf, "JPEG", quality=95)
                    x.write(buf.getvalue(), filter=pikepdf.Name.DCTDecode)
                else:
                    x.write(zlib.compress(g.tobytes(), 6), filter=pikepdf.Name.FlateDecode)
                if "/DecodeParms" in x:
                    del x["/DecodeParms"]
                x.ColorSpace = pikepdf.Name.DeviceGray
                x.BitsPerComponent = 8
                n_img += 1
            if n_img:
                notes.append(tr("{0} graue RGB-Bilder zu Graustufen (verlustfrei)").format(n_img))
        if profiles:
            canon: dict = {}
            merged = replaced = 0
            for arr in w.icc:
                try:
                    st = arr[1]
                    b = bytes(st.read_bytes())
                    n = int(st.get("/N", 0))
                    bad = len(b) < 128 or b[36:40] != b"acsp" or (n == 3 and b[16:20] != b"RGB ")
                    if bad and n == 3:
                        arr[1] = srgb_stream()
                        replaced += 1
                        continue
                    h = hashlib.sha1(b).hexdigest()
                    if h in canon and canon[h].objgen != st.objgen:
                        arr[1] = canon[h]
                        merged += 1
                    else:
                        canon.setdefault(h, st)
                except Exception:  # noqa: BLE001 – leave an unreadable profile as it is
                    continue
            if replaced:
                notes.append(tr("{0} beschädigte RGB-Profile durch sRGB ersetzt").format(replaced))
            if merged:
                notes.append(tr("{0} mehrfach eingebettete Profile zusammengelegt").format(merged))
        if tag:
            n_res = n_img = 0
            for res in w.res_dicts:
                if _has_default_rgb(res):
                    continue
                if "/ColorSpace" not in res:
                    res.ColorSpace = pikepdf.Dictionary()
                res.ColorSpace.DefaultRGB = pikepdf.Array([pikepdf.Name.ICCBased, srgb_stream()])
                n_res += 1
            for x, _pno in w.images.values():
                if _cs_kind(x.get("/ColorSpace")) == "rgb":
                    x.ColorSpace = pikepdf.Array([pikepdf.Name.ICCBased, srgb_stream()])
                    n_img += 1
            if f.untagged:
                notes.append(
                    tr("RGB ohne Profil als sRGB gekennzeichnet ({0} Seiten, {1} Bilder) – Werte unverändert").format(
                        len(f.untagged), n_img
                    )
                )
            elif n_res:
                pass  # nothing untagged was in use: the default space changes nothing visible
        out = io.BytesIO()
        pdf.save(out)
    return out.getvalue(), notes
