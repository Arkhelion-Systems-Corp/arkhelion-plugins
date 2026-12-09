"""Test helper shared by every Arkhelion plugin: read back one page PDF made
by onepage.py and check its whole structure. Standard library only.

Each plugin's tests/ folder carries a byte-identical copy. Nothing here is shipped as part of a
skill; it is only used by the offline tests.

    import pagecheck
    p = pagecheck.parse(pdf_bytes, OP)   # OP is the plugin's onepage module
    pagecheck.readable(p, OP)

parse() returns:
    texts   [(size, x, y, text, font)] in drawing order
    rules   [(x1, y, x2, width)] straight lines
    boxes   number of framed boxes
    icons   number of icons
    figures number of larger line drawings (such as a body outline)
    fonts   font keys used, in object order
    joined  every text joined, in drawing order
    gray    the rules drawn as writing lines (the "line" tone, width 0.6)
    plain   every byte of the file except the compressed font files, for
            checks that a word never appears raw (font data is binary and
            may hold any short run of bytes by chance)
"""

import re
import zlib

FORBIDDEN = (b"/JS", b"/JavaScript", b"/URI", b"/Launch", b"/OpenAction", b"/AA",
             b"/EmbeddedFile", b"/XObject", b"/Annots", b"/AcroForm", b"/GoTo")

N = rb"-?[0-9]+(?:\.[0-9]+)?"
TEXT_OP = re.compile(
    rb"BT /(SerifD|Serif|SansM|Sans|Mono) (" + N + rb") Tf (" + N + rb") (" + N + rb") (" + N + rb") rg"
    rb" (" + N + rb") Tc 1 0 0 1 (" + N + rb") (" + N + rb") Tm <([0-9A-F]*)> Tj ET")
RULE_OP = re.compile(
    rb"(" + N + rb") (" + N + rb") (" + N + rb") RG (" + N + rb") w (" + N + rb") (" + N + rb") m ("
    + N + rb") (" + N + rb") l S")
PATH = rb"(?:(?:" + N + rb" )+[mlc] |h )*(?:(?:" + N + rb" )+[mlc]|h)"
BOX_OP = re.compile(rb"(" + N + rb") (" + N + rb") (" + N + rb") RG (" + N + rb") w " + PATH + rb" S")
ICON_OP = re.compile(
    rb"q (" + N + rb") (" + N + rb") (" + N + rb") RG 1\.4 w 1 J 1 j (" + N + rb") 0 0 (" + N + rb") ("
    + N + rb") (" + N + rb") cm " + PATH + rb" S Q")
FIGURE_OP = re.compile(
    rb"q (" + N + rb") (" + N + rb") (" + N + rb") RG (" + N + rb") w 1 J 1 j (" + N + rb") 0 0 (" + N
    + rb") (" + N + rb") (" + N + rb") cm " + PATH + rb" S Q")


def _objects(data):
    """Check the header, xref and object list; return {number: body}."""
    assert data.startswith(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n"), "not PDF 1.4"
    assert data.endswith(b"%%EOF\n"), "no end marker"
    m = re.search(rb"startxref\n(\d+)\n%%EOF\n$", data)
    assert m, "no startxref"
    xref = int(m.group(1))
    assert data[xref:xref + 5] == b"xref\n", "startxref points at the wrong place"
    head = re.match(rb"xref\n0 (\d+)\n0000000000 65535 f \n", data[xref:])
    assert head, "bad xref header"
    count = int(head.group(1))
    pos = xref + head.end()
    offsets = []
    for n in range(1, count):
        entry = data[pos:pos + 20]
        assert re.fullmatch(rb"\d{10} 00000 n \n", entry), "bad xref entry"
        off = int(entry[:10])
        assert data[off:].startswith(b"%d 0 obj\n" % n), "xref offset %d is wrong" % n
        offsets.append(off)
        pos += 20
    trailer = data[pos:]
    assert trailer.startswith(b"trailer\n<< /Size %d /Root 1 0 R /Info %d 0 R >>\n" % (count, count - 1)), \
        "bad trailer"
    bodies = {}
    ends = offsets[1:] + [xref]
    for n, (off, end) in enumerate(zip(offsets, ends), 1):
        chunk = data[off:end]
        start = len(b"%d 0 obj\n" % n)
        assert chunk.endswith(b"\nendobj\n"), "object %d is not closed" % n
        bodies[n] = chunk[start:-len(b"\nendobj\n")]
    return bodies


def _stream(body):
    m = re.match(rb"<< /Length (\d+)( /Length1 (\d+) /Filter /FlateDecode)? >>\nstream\n", body)
    assert m, "bad stream head"
    length = int(m.group(1))
    raw = body[m.end():m.end() + length]
    rest = body[m.end() + length:]
    assert rest in (b"endstream", b"\nendstream"), "stream length is wrong"
    if m.group(2):
        out = zlib.decompress(raw)
        assert len(out) == int(m.group(3)), "font length is wrong"
        return out, True
    return raw, False


def parse(data, OP):
    """Check the whole PDF and return what is drawn on its page."""
    bodies = _objects(data)
    count = len(bodies)
    assert bodies[1] == (b"<< /Type /Catalog /Pages 2 0 R /Lang (en-US) "
                         b"/ViewerPreferences << /DisplayDocTitle true >> >>"), "catalog"
    assert bodies[2] == b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>", "one page only"
    page = re.fullmatch(
        rb"<< /Type /Page /Parent 2 0 R /MediaBox \[0 0 612 792\] /Resources << /Font << "
        rb"((?:/\w+ \d+ 0 R ?)+) >> >> /Contents (\d+) 0 R >>", bodies[3])
    assert page, "page object"
    refs = re.findall(rb"/(\w+) (\d+) 0 R", page.group(1))
    fonts = [r[0].decode() for r in refs]
    assert fonts == [k for k in OP.FONT_ORDER if k in fonts], "fonts out of order"
    assert count == 3 + 3 * len(fonts) + 2, "unexpected object count"
    for i, (key, num) in enumerate(refs):
        n = 4 + 3 * i
        assert int(num) == n, "font reference"
        info = OP.FONTS[key.decode()]
        assert bodies[n].startswith(
            b"<< /Type /Font /Subtype /TrueType /BaseFont /%s /FirstChar 32 /LastChar 255 /Widths ["
            % info["name"].encode()), "font object"
        widths = re.search(rb"/Widths \[([0-9 ]+)\]", bodies[n]).group(1).split()
        assert [int(w) for w in widths] == list(info["widths"]), "font widths"
        assert b"/FontFile2 %d 0 R" % (n + 2) in bodies[n + 1], "font descriptor"
        font, packed = _stream(bodies[n + 2])
        assert packed and font == OP.FONT_BYTES[key.decode()], "embedded font is not the shipped font"
    content_no = int(page.group(2))
    assert content_no == count - 1, "content object"
    stream, packed = _stream(bodies[content_no])
    assert not packed, "content stream should be plain"
    assert bodies[count].startswith(b"<< /Title <") and b"/Author (Arkhelion)" in bodies[count], "info"
    # Forbidden keys: everywhere except inside the compressed font files.
    plain = b"".join(v for k, v in bodies.items() if k < 4 or k >= content_no)
    for i in range(len(fonts)):
        plain += bodies[4 + 3 * i] + bodies[5 + 3 * i]
    for bad in FORBIDDEN:
        assert bad not in plain, "forbidden PDF key %r" % bad
    texts, rules, boxes, icons, figures, gray = [], [], 0, 0, 0, []
    line_tone = tuple(float(OP._num(v)) for v in OP.TONES["line"])
    assert stream.endswith(b"\n"), "stream end"
    for line in stream.split(b"\n")[:-1]:
        t = TEXT_OP.fullmatch(line)
        if t:
            font = t.group(1).decode()
            assert font in fonts, "text uses a font the page does not carry"
            texts.append((float(t.group(2)), float(t.group(7)), float(t.group(8)),
                          bytes.fromhex(t.group(9).decode()).decode("cp1252"), font))
            continue
        r = RULE_OP.fullmatch(line)
        if r:
            g = [float(v) for v in r.groups()]
            rules.append((g[4], g[5], g[6], g[3]))
            assert g[5] == g[7], "a rule that is not level"
            if tuple(g[:3]) == line_tone and g[3] == 0.6:
                gray.append((g[4], g[5], g[6], g[3]))
            continue
        if BOX_OP.fullmatch(line):
            boxes += 1
            continue
        if ICON_OP.fullmatch(line):
            icons += 1
            continue
        if FIGURE_OP.fullmatch(line):
            figures += 1
            continue
        raise AssertionError("unexpected content in the page: %r" % line[:60])
    return {"texts": texts, "rules": rules, "boxes": boxes, "icons": icons, "figures": figures, "fonts": fonts,
            "joined": "".join(t[3] for t in texts), "gray": gray, "plain": plain}


def readable(p, OP):
    """Every text sits inside the margins and is big enough to read."""
    for size, x, y, s, font in p["texts"]:
        style = {"SerifD": "title", "Serif": "head", "SansM": "strong", "Mono": "mark"}.get(font, "body")
        width = OP.measure(s.rstrip(" "), size, style)
        assert x >= OP.LEFT - 0.01 and x + width <= OP.RIGHT + 0.6, "text off the side: %r" % s[:30]
        if y < OP.LOWEST_LINE - 0.01:
            assert y in (OP.FOOTER_Y, OP.FOOTER_Y2), "text below the bottom margin: %r" % s[:30]
            assert size >= OP.FOOT_SIZE, "footer too small"
        elif font == "SansM" and size < 9.5:
            pass  # small capitals labels
        elif font == "Mono":
            pass  # the wordmark
        else:
            assert size >= 12, "text smaller than 12 pt: %r" % s[:30]
        assert y <= OP.PAGE_H - 40, "text above the top margin"
    j = p["joined"]
    assert j.startswith(OP.WORDMARK), "the wordmark is not first"
    for want in (OP.DISCLAIMER, OP.ATTRIBUTION, OP.SITE, OP.TAGLINE):
        assert want in j, "the footer lacks %r" % want
    assert j.endswith(OP.TAGLINE), "the footer is not last"


def footer_link(p, OP):
    """The arkhelion.ai address printed in the footer."""
    for size, x, y, s, font in p["texts"]:
        if y == OP.FOOTER_Y2 and "arkhelion.ai/" in s:
            return s[s.index("arkhelion.ai/"):]
    return None
