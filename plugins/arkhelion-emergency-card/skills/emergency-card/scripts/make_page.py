#!/usr/bin/env python3
"""Emergency Card: put the person's own short lines on a cut out 3 by 5 inch card.

How it is called (the only way):

    python3 make_page.py --out-dir DIR < page.json

It reads one JSON object from standard input, like
{"lines": ["My name is ...", "..."]}, checks it, and writes one PDF 1.4 page
into DIR. Every box is optional. It prints one line with the saved path, or
a plain correction, and nothing else.

This file holds only this plugin's page layout. The checking, word wrap, the
page frame, the PDF writing (with its fonts) and the safe file writing are in
onepage.py beside it, shared by every Arkhelion plugin.

The page, top to bottom: the title and one line on what it is; the same card
twice, side by side, one for a wallet and one for a bag, each exactly 3 by 5
inches inside a dashed cut line with scissors on its top edge; then four
short steps on using the cards; then the footer.

Each card: the ARKHELION wordmark and a serif title, a quiet rule, the
person's lines in the order given, each exactly as typed, at 12 point (the
first line in a stronger weight, because it is the one read first), lines to
write on by hand in the room that is left, and at the bottom a small
capitals "Emergency contact" label with a name line and a phone line, left
blank to fill in by hand.

When the words are long, the room between lines goes first, then the blank
writing lines. Text is never made smaller, cut or moved. When the words
still do not fit the card, the page is refused and says so. A phone number
typed into the lines is refused, so that numbers are never put into a chat.

Standard library only.
"""

import importlib.util
import os
import sys

# A cache file would be an extra file next to the scripts, so write none.
sys.dont_write_bytecode = True

# "python3 -I" drops this folder from the import path, so load the shared
# renderer by its file path instead.
_spec = importlib.util.spec_from_file_location(
    "onepage", os.path.join(os.path.dirname(os.path.abspath(__file__)), "onepage.py")
)
OP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(OP)

TITLE = "Emergency Card"
FILE_STEM = "emergency-card"
TOOL = None  # no matching free blank page yet: the footer lists the free pages
LEDE = "The same card twice: one for your wallet, one for your bag."
READ_FIRST = OP.READ_FIRST
ATTRIBUTION = OP.ATTRIBUTION
DISCLAIMER = OP.DISCLAIMER
MAX_INPUT_BYTES = OP.MAX_INPUT_BYTES
LEFT, RIGHT, X = OP.LEFT, OP.RIGHT, OP.X
PAGE_W, PAGE_H = OP.PAGE_W, OP.PAGE_H
FOOTER_Y = OP.FOOTER_Y
LOWEST_LINE = OP.LOWEST_LINE
BODY, LEAD = OP.BODY, OP.LEAD
GRAY = OP.GRAY
measure = OP.measure
wrap = OP.wrap

# The one box: up to six short lines in the person's own words.
FIELDS = (("lines", "Lines", "list", 6, 60),)
FIELD_KEYS = tuple(f[0] for f in FIELDS)

# The card is 3 by 5 inches (72 points to the inch). Two of them, side by
# side, centered on the page.
CARD_W, CARD_H = 216, 360
CARD_GAP = 40
CARD_XS = ((PAGE_W - 2 * CARD_W - CARD_GAP) / 2.0,
           (PAGE_W + CARD_GAP) / 2.0)
CARD_TOP = 624
CARD_BOTTOM = CARD_TOP - CARD_H
COPY_LABELS = ("For your wallet", "For your bag")
COPY_LABEL_RISE = 14     # small capitals label above each card

PAD = 16                 # inside the cut line
TEXT_W = CARD_W - 2 * PAD
MARK_DROP = 23           # card top to the wordmark baseline
MARK_SIZE = 7
CARD_TITLE_DROP = 46     # card top to the title baseline
CARD_TITLE_SIZE = 18
RULE_DROP = 57           # card top to the quiet rule under the title
FIRST_DROP = 77          # card top to the first line of words
CONTACT_LABEL = "Emergency contact"
CONTACT_ROWS = (("Name", 54), ("Phone", 28))   # label, rise above the card bottom
CONTACT_RISE = 82        # the "Emergency contact" label, above the card bottom
WORDS_FLOOR = CARD_BOTTOM + CONTACT_RISE + 22  # lowest baseline for words or blank lines
ITEM_GAPS = (6, 4, 2, 0)  # room between the person's lines, roomiest first

CUT_TONE = "muted"       # the cut line is darker than the writing lines
CUT_WIDTH = 0.8
DASH = 6
SNIP_AT, SNIP_TO = 10, 30   # the scissors sit on the top edge, here

# Lucide-style scissors on a 24 unit grid, pointing along the top edge.
SCISSORS = (("circle", 6, 6, 3), ("circle", 6, 18, 3), "M20 4L8.12 15.88", "M14.47 14.48L20 20",
            "M8.12 8.12L12 12")
SCISSORS_SCALE = 0.62

STEPS_HEAD = "Before you cut them out"
STEPS = (
    "Write the contact's name and phone on both cards, by hand.",
    "Each card should be 3 by 5 inches. If not, print again at actual size (100%).",
    "Cut along the dashed lines.",
    "Keep one card in your wallet and one in your bag.",
    "Make a new card when anything on it changes.",
)
STEPS_GAP = 46           # card bottom to the steps heading

# A typed phone number, in the shapes people commonly write. Dates and years
# do not match. This cannot catch every shape; the card has no field for a
# number either way, so the blank lines stay the one place for it.
# (onepage.py already imports re; make_page.py imports only what loads it.)
PHONE = OP.re.compile(
    r"(?<!\d)(?:\+?\d{1,3}[ .\-]?)?(?:\(\d{3}\)|\d{3})[ .\-]?\d{3}[ .\-]?\d{4}(?!\d)"
    r"|(?<!\d)\d{3}[ .\-]\d{4}(?!\d)"
    r"|\d{7,}"
)


def _dashes(length, horizontal, at):
    """One edge of the cut line as short dashes that start and end on the
    corners, so every corner is drawn. at is the other coordinate."""
    n = int((length + 4) // (DASH + 4))
    gap = (length - n * DASH) / float(n - 1)
    out = []
    for i in range(n):
        a = i * (DASH + gap)
        b = a + DASH
        if horizontal and at == 0 and b > SNIP_AT and a < SNIP_TO:
            continue  # room for the scissors
        if horizontal:
            out.append("M%s %sH%s" % (OP._num(a), OP._num(at), OP._num(b)))
        else:
            out.append("M%s %sV%s" % (OP._num(at), OP._num(a), OP._num(b)))
    return out


CUT_PATHS = tuple(
    _dashes(CARD_W, True, 0) + _dashes(CARD_W, True, CARD_H)
    + _dashes(CARD_H, False, 0) + _dashes(CARD_H, False, CARD_W)
)


def _card_words(items, gap):
    """The person's lines as (style, line, baseline drop) for one card, the
    first item in the stronger weight. Returns (rows, lowest drop)."""
    rows = []
    drop = FIRST_DROP
    for n, text in enumerate(items):
        style = "strong" if n == 0 else "body"
        for line in wrap(text, BODY, TEXT_W, style):
            rows.append((style, line, drop))
            drop += LEAD
        drop += gap
    return rows, (drop - LEAD - gap if items else FIRST_DROP - LEAD)


def _card(ops, cx, rows, lowest):
    """One card: cut line, scissors, title, the person's words, blank lines
    and the contact lines."""
    top = CARD_TOP
    tx = cx + PAD
    ops.append(("figure", cx, top, 1, CUT_PATHS, CUT_TONE, CUT_WIDTH))
    ops.append(("figure", cx + SNIP_AT - 1, top + 12 * SCISSORS_SCALE, SCISSORS_SCALE,
                SCISSORS, CUT_TONE, 1.0))
    ops.append(("text", tx, top - MARK_DROP, MARK_SIZE, OP.WORDMARK, "mark"))
    ops.append(("text", tx, top - CARD_TITLE_DROP, CARD_TITLE_SIZE, TITLE, "title"))
    ops.append(("rule", tx, top - RULE_DROP, tx + TEXT_W, "rule", 0.6))
    for style, line, drop in rows:
        ops.append(("text", tx, top - drop, BODY, line, style))
    # Lines to write on by hand fill the room that is left.
    y = top - lowest - OP.WRITE_GAP
    while y >= WORDS_FLOOR:
        ops.append(("rule", tx, y, tx + TEXT_W, "line", 0.6))
        y -= OP.WRITE_GAP
    # The contact, left blank to fill in by hand.
    word = CONTACT_LABEL.upper()
    ly = CARD_BOTTOM + CONTACT_RISE
    ops.append(("text", tx, ly, OP.LABEL, word, "label"))
    ops.append(("rule", tx + measure(word, OP.LABEL, "label") + 8, ly + 3, tx + TEXT_W, "rule", 0.6))
    for label, rise in CONTACT_ROWS:
        word = label.upper()
        ry = CARD_BOTTOM + rise
        ops.append(("text", tx, ry, OP.LABEL, word, "label"))
        ops.append(("rule", tx + 46, ry - 1.5, tx + TEXT_W, "line", 0.6))


def layout(boxes):
    """Return (drawing steps, lines over). The cards are always one page."""
    items = boxes.get("lines", [])
    for n, text in enumerate(items, 1):
        if PHONE.search(text):
            raise OP.Refusal(
                "'Lines', item %d, looks like a phone number. Please leave phone numbers "
                "off the typed lines and write them by hand on the blank lines." % n
            )
    # Give up the room between lines first; never shrink or cut the words.
    for gap in ITEM_GAPS:
        rows, lowest = _card_words(items, gap)
        if CARD_TOP - lowest >= WORDS_FLOOR:
            break
    else:
        over = int((WORDS_FLOOR - (CARD_TOP - lowest) + LEAD - 1) // LEAD)
        raise OP.Refusal(
            "These words do not fit on a 3 by 5 inch card at 12 point or larger, by about "
            "%d line%s. Please make some lines shorter or leave some out, then try again."
            % (over, "" if over == 1 else "s")
        )
    ops, _y = OP.page_top(TITLE, LEDE)
    for cx, label in zip(CARD_XS, COPY_LABELS):
        ops.append(("text", cx, CARD_TOP + COPY_LABEL_RISE, OP.LABEL, label.upper(), "label"))
        _card(ops, cx, rows, lowest)
    # Four short steps for using the cards.
    y = CARD_BOTTOM - STEPS_GAP
    OP.section(ops, y, "list", STEPS_HEAD)
    y -= 5
    for n, step in enumerate(STEPS, 1):
        y -= LEAD + 3
        ops.append(("text", LEFT + 6, y, BODY, "%d" % n, "num"))
        ops.append(("text", X, y, BODY, step))
    OP.page_foot(ops, TOOL)
    return ops, OP.lines_over(y)


SPEC = {"title": TITLE, "stem": FILE_STEM, "fields": FIELDS, "layout": layout}


def main(argv, stdin, stdout, stderr):
    """argv: arguments without the program name. stdin: a binary stream."""
    return OP.main(argv, stdin, stdout, stderr, SPEC)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], sys.stdin.buffer, sys.stdout, sys.stderr))
