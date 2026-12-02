# SPDX-License-Identifier: GPL-3.0-or-later
"""RGB for RIPs (rgbcare): find RGB without profile, grey/black as RGB, odd profiles – repair without converting."""

import io
import os
import sys
import tempfile
import zlib

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import numpy as np  # noqa: E402
import pikepdf  # noqa: E402
import pypdfium2 as pdfium  # noqa: E402
from PIL import Image  # noqa: E402

from pdfdruck import autofix, preflight, printmat, rgbcare  # noqa: E402


def _jpeg(arr):
    b = io.BytesIO()
    Image.fromarray(arr, "RGB").save(b, "JPEG", quality=95)
    return b.getvalue()


def _img(pdf, data, cs, flt, w=64, h=64):
    return pikepdf.Stream(
        pdf,
        data,
        Type=pikepdf.Name.XObject,
        Subtype=pikepdf.Name.Image,
        Width=w,
        Height=h,
        ColorSpace=cs,
        BitsPerComponent=8,
        Filter=flt,
    )


def sample() -> bytes:
    """Page 1: black RGB text, grey and red RGB areas, white; a grey RGB image (Flate), a coloured and a grey JPEG.
    Page 2: a form with a grey RGB line; two copies of the same profile and a damaged one."""
    pdf = pikepdf.new()
    font = pdf.make_indirect(
        pikepdf.Dictionary(Type=pikepdf.Name.Font, Subtype=pikepdf.Name.Type1, BaseFont=pikepdf.Name.Helvetica)
    )
    g = np.tile(np.linspace(0, 255, 64, dtype=np.uint8), (64, 1))
    gray_rgb = np.stack([g, g, g], axis=2)
    col = np.zeros((64, 64, 3), np.uint8)
    col[..., 0] = 200
    col[..., 2] = g
    rgb = pikepdf.Name.DeviceRGB
    im1 = _img(pdf, zlib.compress(gray_rgb.tobytes()), rgb, pikepdf.Name.FlateDecode)
    im2 = _img(pdf, _jpeg(col), rgb, pikepdf.Name.DCTDecode)
    im3 = _img(pdf, _jpeg(gray_rgb), rgb, pikepdf.Name.DCTDecode)
    p1 = pdf.add_blank_page(page_size=(595, 842))
    p1.obj.Resources = pikepdf.Dictionary(
        Font=pikepdf.Dictionary(F1=font), XObject=pikepdf.Dictionary(Im1=im1, Im2=im2, Im3=im3)
    )
    p1.obj.Contents = pdf.make_stream(
        b"q 0 0 0 rg BT /F1 12 Tf 72 700 Td (Schwarz) Tj ET Q "
        b"0.5 0.5 0.5 rg 72 600 100 50 re f 1 0 0 rg 72 520 100 50 re f 1 1 1 rg 200 520 50 50 re f "
        b"q 100 0 0 100 300 600 cm /Im1 Do Q q 100 0 0 100 300 450 cm /Im2 Do Q q 100 0 0 100 300 300 cm /Im3 Do Q"
    )
    s1 = pdf.make_indirect(pikepdf.Stream(pdf, rgbcare.SRGB_V2, N=3))
    s2 = pdf.make_indirect(pikepdf.Stream(pdf, rgbcare.SRGB_V2, N=3))
    bad = pdf.make_indirect(pikepdf.Stream(pdf, b"kaputt" * 30, N=3))
    green = np.zeros((8, 8, 3), np.uint8)
    green[..., 1] = 180
    mk = lambda st: _img(  # noqa: E731
        pdf, zlib.compress(green.tobytes()), pikepdf.Array([pikepdf.Name.ICCBased, st]), pikepdf.Name.FlateDecode, 8, 8
    )
    form = pikepdf.Stream(
        pdf,
        b"0.2 0.2 0.2 RG 2 w 0 0 m 100 100 l S",
        Type=pikepdf.Name.XObject,
        Subtype=pikepdf.Name.Form,
        BBox=[0, 0, 100, 100],
        Resources=pikepdf.Dictionary(),
    )
    p2 = pdf.add_blank_page(page_size=(595, 842))
    p2.obj.Resources = pikepdf.Dictionary(XObject=pikepdf.Dictionary(Fm1=form, Im4=mk(s1), Im5=mk(s2), Im6=mk(bad)))
    p2.obj.Contents = pdf.make_stream(
        b"q 1 0 0 1 72 600 cm /Fm1 Do Q q 50 0 0 50 300 600 cm /Im4 Do Q "
        b"q 50 0 0 50 360 600 cm /Im5 Do Q q 50 0 0 50 420 600 cm /Im6 Do Q"
    )
    out = io.BytesIO()
    pdf.save(out)
    return out.getvalue()


def _render(data, i):
    return np.asarray(pdfium.PdfDocument(data)[i].render(scale=1).to_pil().convert("RGB")).astype(int)


def test_survey():
    f = rgbcare.survey_bytes(sample())
    assert set(f.untagged) == {1, 2}
    assert f.gray_vec == {1: 2, 2: 1}  # 0/0/0 and 0.5 on page 1 (white does not count), the form line on page 2
    assert f.black_text == {1: 1}
    assert len(f.gray_img) == 2  # the Flate and the JPEG grey image – not the red one
    assert len(f.broken) == 1 and f.duplicates == 1
    assert f.any


def test_fix_keeps_the_look_and_is_idempotent():
    d = sample()
    out, notes = rgbcare.fix(d)
    assert len(notes) == 5  # grey colours, grey images, damaged profile, duplicate, marked as sRGB
    f = rgbcare.survey_bytes(out)
    assert not f.untagged and not f.gray_vec and not f.black_text and not f.gray_img
    assert not f.broken and f.duplicates == 0
    for i in range(2):
        assert np.abs(_render(d, i) - _render(out, i)).max() <= 2  # nothing visible changes
    assert rgbcare.fix(out)[1] == []  # nothing left to do
    with pikepdf.open(io.BytesIO(out)) as pdf:
        res = pdf.pages[0].obj.Resources
        assert "/DefaultRGB" in res.ColorSpace  # tagged, not converted
        x = res.XObject
        assert str(x.Im1.ColorSpace) == "/DeviceGray" and str(x.Im1.Filter) == "/FlateDecode"
        assert str(x.Im3.ColorSpace) == "/DeviceGray" and str(x.Im3.Filter) == "/DCTDecode"  # JPEG stays JPEG
        assert str(x.Im2.ColorSpace[0]) == "/ICCBased"  # the coloured image keeps its values, now sRGB
        content = pdf.pages[0].obj.Contents.read_bytes()
        assert b"0 g" in content and b"0.5 g" in content and b"1 0 0 rg" in content and b"1 1 1 rg" in content


def test_only_tag():
    out, _notes = rgbcare.fix(sample(), tag=True, gray=False, profiles=False)
    f = rgbcare.survey_bytes(out)
    assert not f.untagged and f.gray_vec and f.black_text  # only marked as sRGB, nothing else touched


def test_check_and_profiles():
    d = sample()
    rep = preflight.analyze(d, pdfium_parts=False, profile="plot")
    sev = {i.check: i.severity for i in rep.issues}
    assert sev.get("rgb_gray") == "warning" and sev.get("rgb_black_text") == "warning"
    assert sev.get("rgb_untagged") == "info" and sev.get("icc_problem") == "warning"
    rep = preflight.analyze(d, pdfium_parts=False, profile="screen")
    assert not any(i.check.startswith(("rgb_", "icc_")) for i in rep.issues)


def test_autofix_step():
    d = sample()
    out, notes, after = autofix.run(d, autofix.AutofixSettings(profile="plot", steps=["rgbcare"]))
    assert any("RGB" in n for n in notes)
    assert not any(i.check.startswith(("rgb_", "icc_")) for i in after.issues)
    out2, _n, _a = autofix.run(d, autofix.AutofixSettings(profile="plot", steps=["rgbcare"], rgb_tag=False))
    assert rgbcare.survey_bytes(out2).untagged  # not marked when switched off


def test_material_option_and_print_tagging():
    assert printmat._clean({"name": "Foto", "rgb_tag": 1})["rgb_tag"] is True
    assert printmat._clean({"name": "Plan"})["rgb_tag"] is False
    from pdfdruck import planprint

    path = os.path.join(tempfile.mkdtemp(), "job.pdf")
    with open(path, "wb") as fh:
        fh.write(sample())
    planprint.tag_srgb(path)
    f = rgbcare.survey_bytes(open(path, "rb").read())
    assert not f.untagged and f.gray_vec  # only the marking, no grey conversion when printing


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print("ok", name)
