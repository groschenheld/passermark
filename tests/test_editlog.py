# SPDX-License-Identifier: GPL-3.0-or-later
# Passermark – Copyright (C) 2026 Hias
"""Change log in the PDF (1.21.4): every job adds one event to the XMP history (xmpMM:History)."""

import io
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for _v in ("XDG_CONFIG_HOME", "XDG_STATE_HOME", "PDFDRUCK_CONFIG_DIR", "APPDATA"):  # never the real settings
    os.environ[_v] = tempfile.mkdtemp(prefix="pm-editlog-")

import pikepdf  # noqa: E402
from reportlab.pdfgen import canvas  # noqa: E402

from pdfdruck import __version__, core, docinfo, editlog  # noqa: E402

OTHER_XMP = b"""<?xpacket begin="\xef\xbb\xbf" id="W5M0MpCehiHzreSzNTczkc9d"?>
<x:xmpmeta xmlns:x="adobe:ns:meta/">
 <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
  <rdf:Description rdf:about="" xmlns:xmpMM="http://ns.adobe.com/xap/1.0/mm/"
      xmlns:stEvt="http://ns.adobe.com/xap/1.0/sType/ResourceEvent#" xmpMM:DocumentID="uuid:1">
   <xmpMM:History>
    <rdf:Seq>
     <rdf:li><rdf:Description stEvt:action="created" stEvt:when="2026-12-01T10:00:00+01:00"
        stEvt:softwareAgent="Adobe InDesign 20.0"/></rdf:li>
    </rdf:Seq>
   </xmpMM:History>
  </rdf:Description>
 </rdf:RDF>
</x:xmpmeta>
<?xpacket end="w"?>"""


def _pdf(path, xmp=None):
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(200, 200))
    c.setFillColorRGB(1, 0, 0)
    c.rect(0, 0, 200, 200, fill=1, stroke=0)
    c.showPage()
    c.save()
    with pikepdf.open(io.BytesIO(buf.getvalue())) as pdf:
        if xmp is not None:
            pdf.Root.Metadata = pdf.make_stream(xmp, Type=pikepdf.Name.Metadata, Subtype=pikepdf.Name.XML)
        pdf.save(path, fix_metadata_version=False)  # keep the XMP exactly as given
    return path


def _history(path):
    with pikepdf.open(path) as pdf:
        return editlog.history(pdf)


def test_record_without_and_with_existing_metadata():
    with tempfile.TemporaryDirectory() as d:
        p = _pdf(os.path.join(d, "a.pdf"))
        assert _history(p) == []
        assert editlog.record(p, "Farbregeln: black_text=1")
        assert editlog.record(p, "Anschnitt erzeugen: bleed_mm=3")
        h = _history(p)
        assert [e["parameters"] for e in h] == ["Farbregeln: black_text=1", "Anschnitt erzeugen: bleed_mm=3"]
        assert h[0]["softwareAgent"] == f"Passermark {__version__}" and h[0]["action"] == "edited" and h[0]["when"]
        with pikepdf.open(p) as pdf, pdf.open_metadata() as md:  # still valid XMP for other readers
            assert md.get("xmp:MetadataDate")  # pikepdf (and so other readers) still parse it
        # history of another program stays, ours is appended
        q = _pdf(os.path.join(d, "b.pdf"), OTHER_XMP)
        assert editlog.record(q, "RGB pflegen")
        h = _history(q)
        assert h[0]["softwareAgent"] == "Adobe InDesign 20.0" and h[0]["action"] == "created"
        assert h[1]["parameters"] == "RGB pflegen"
        with pikepdf.open(q) as pdf:
            raw = pdf.Root.Metadata.read_bytes()
        assert raw.count(b"xmpMM:History") == 2 and b"uuid:1" in raw  # one History element, open+close tag


def test_encrypted_and_broken_stay_untouched():
    with tempfile.TemporaryDirectory() as d:
        p = _pdf(os.path.join(d, "a.pdf"))
        enc = os.path.join(d, "enc.pdf")
        with pikepdf.open(p) as pdf:
            pdf.save(enc, encryption=pikepdf.Encryption(owner="o", user=""))
        before = open(enc, "rb").read()
        assert not editlog.record(enc, "x")
        assert open(enc, "rb").read() == before
        bad = _pdf(os.path.join(d, "bad.pdf"), b"<x:xmpmeta kaputt")
        assert not editlog.record(bad, "x") and _history(bad) == []
        junk = os.path.join(d, "junk.pdf")
        with open(junk, "wb") as f:
            f.write(b"no pdf")
        assert not editlog.record(junk, "x")


def test_describe_only_what_differs():
    from pdfdruck import bleedgen

    s = bleedgen.BleedSettings()
    text = editlog.describe("bleed", s, {"pages": [0, 2]})
    assert text.startswith(editlog.label("bleed")) and "1, 3" in text
    assert ":" not in text.split("·")[0]  # all defaults: no settings listed
    s.bleed_mm = 5.0
    assert "bleed_mm=5" in editlog.describe("bleed", s)
    assert len(editlog.describe("bleed", s, {"pages": list(range(500))})) <= editlog.MAX_TEXT


def test_jobs_write_the_change_log_and_inspect_shows_it():
    with tempfile.TemporaryDirectory() as d:
        src = _pdf(os.path.join(d, "in.pdf"))
        dst = os.path.join(d, "out.pdf")
        core.run_job("bleed", src, dst, {"bleed_mm": 5})
        h = _history(dst)
        assert (
            len(h) == 1 and h[0]["parameters"].startswith(editlog.label("bleed")) and "bleed_mm=5" in h[0]["parameters"]
        )
        assert _history(src) == []  # the input stays as it was
        dst2 = os.path.join(d, "out2.pdf")
        core.run_job("rgbcare", dst, dst2, {})
        assert [e["parameters"].split(":")[0] for e in _history(dst2)][-1] == editlog.label("rgbcare")
        assert len(_history(dst2)) == 2  # the chain goes on
        info = docinfo.inspect(dst2)
        assert len(info["details"]["history"]) == 2
        assert editlog.label("rgbcare") in docinfo.text_summary(info)


TESTS = [
    test_record_without_and_with_existing_metadata,
    test_encrypted_and_broken_stay_untouched,
    test_describe_only_what_differs,
    test_jobs_write_the_change_log_and_inspect_shows_it,
]

if __name__ == "__main__":
    for t in TESTS:
        t()
        print("ok", t.__name__)
