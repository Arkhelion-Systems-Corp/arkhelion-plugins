#!/usr/bin/env python3
"""Symptom Timeline: lay the person's own dates and words onto one PDF page.

How it is called (the only way):

    python3 make_page.py --out-dir DIR < page.json

It reads one JSON object from standard input, like
{"main_thing": "...", "rows": [{"date": "spring 2019?", "what": "..."}],
"something_else": "..."}, checks it, and writes one PDF 1.4 page into DIR.
Every box is optional. It prints one line with the saved path, or a plain
correction, and nothing else.

This file holds only this page's layout. The checking, word wrap, the page
frame, the PDF writing (with its fonts) and the safe file writing are in
onepage.py beside it, shared by every Arkhelion plugin.

The page, top to bottom: the one thing the person most wants the reader to
know, framed and in a stronger weight, because a clinician reads the top of
a page first; then the timeline, a date column on the left and the words
beside it, joined by a thin line with a small ring for each row; then a last
place for "Something else I need to say".

The rows print in the order given, each date exactly as typed, each text
exactly as typed. Nothing is sorted, filled in, parsed, counted or compared.
A row with no date gets a short line to write the date on; a row with no
words gets a line for them. Empty rows to write on by hand follow the given
ones. When the page is full, the room between sections and rows goes first,
then the blank lines; the person's words are never cut (the page is refused
instead).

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

TITLE = "Symptom Timeline"
FILE_STEM = "symptom-timeline"
TOOL = "tools/symptom-timeline"  # the free blank copy of this page on arkhelion.ai
READ_FIRST = OP.READ_FIRST
ATTRIBUTION = OP.ATTRIBUTION
DISCLAIMER = OP.DISCLAIMER
MAX_INPUT_BYTES = OP.MAX_INPUT_BYTES
LEFT, RIGHT, X = OP.LEFT, OP.RIGHT, OP.X
PAGE_H = OP.PAGE_H
FOOTER_Y = OP.FOOTER_Y
LOWEST_LINE = OP.LOWEST_LINE
BODY, LEAD = OP.BODY, OP.LEAD
GRAY = OP.GRAY
measure = OP.measure
wrap = OP.wrap

# Every box, in page order: (key, heading, kind, most items, limit).
FIELDS = (
    ("main_thing", "What I most want you to know", "text", 1, 200),
    ("rows", "My timeline", "pairs", 14, (("date", "Date", 40), ("what", "What happened", 200))),
    ("something_else", "Something else I need to say", "text", 1, 200),
)
FIELD_KEYS = tuple(f[0] for f in FIELDS)
ICONS = {"main_thing": "target", "rows": "time", "something_else": "plus"}
HINT = "In my own words, in the order I gave. Dates as I remember them."
COL_DATE = "WHEN"
COL_WHAT = "WHAT HAPPENED"

STRONG = 13          # the one main thing
DATE_SIZE = 12.5     # dates, in the serif
DATE_W = 104         # the date column, from X
SPINE = X + DATE_W + 12   # the thin line that joins the rows
WORDS_X = SPINE + 14      # the words column starts here
RING = 2.4           # the small ring on the line for each row
FIRST = 20           # heading baseline to its first line
GAPS = (30, 27, 24, 22, 20)    # last line of a section to the next heading
ROW_GAPS = (13, 11, 9, 7)      # last line of a row to the next row's top
BLANK_ROW = 30       # one empty row to write on by hand
MOST_BLANK = 2       # most lines in an empty framed or "something else" box


def _head(key):
    for f in FIELDS:
        if f[0] == key:
            return f[1]
    return key


def _blank(ops, y, n, x0=X):
    for _ in range(n):
        y -= OP.WRITE_GAP
        ops.append(("rule", x0, y, RIGHT, "line", 0.6))
    return y


def _text_box(ops, y, key, value, blank, size=BODY, style="body"):
    """A heading, then the person's text or lines to write on. Returns the
    lowest baseline used."""
    OP.section(ops, y, ICONS[key], _head(key))
    if value is None:
        return _blank(ops, y, blank)
    lead = LEAD + (1 if size > BODY else 0)
    y -= FIRST
    lines = wrap(value, size, RIGHT - X - 12, style)
    for i, line in enumerate(lines):
        ops.append(("text", X, y - lead * i, size, line, style))
    return y - lead * (len(lines) - 1)


def _timeline(ops, y, rows, row_gap, extra):
    """The rows, in the order given, then `extra` empty rows. y is the
    heading's baseline. Returns the lowest baseline or line used."""
    OP.section(ops, y, ICONS["rows"], _head("rows"))
    y -= 18
    ops.append(("text", X, y, BODY, HINT, "muted"))
    y -= 22
    ops.append(("text", X, y, OP.LABEL, COL_DATE, "label"))
    ops.append(("text", WORDS_X, y, OP.LABEL, COL_WHAT, "label"))
    ops.append(("rule", X, y - 7, RIGHT, "rule", 0.6))
    top = y - 7
    y = top - 4
    rings = []
    low = top
    for date, what in list(rows) + [("", "")] * extra:
        if not date and not what:
            # An empty row: a line for the date and a line for the words.
            line_y = y - BLANK_ROW + 6
            ops.append(("rule", X, line_y, SPINE - 10, "line", 0.6))
            ops.append(("rule", WORDS_X, line_y, RIGHT, "line", 0.6))
            rings.append(line_y + 5)
            low = line_y
            y = line_y - 4
            continue
        base = y - 16
        dates = wrap(date, DATE_SIZE, DATE_W, "head") if date else []
        words = wrap(what, BODY, RIGHT - WORDS_X) if what else []
        for i, line in enumerate(dates):
            ops.append(("text", X, base - LEAD * i, DATE_SIZE, line, "head"))
        for i, line in enumerate(words):
            ops.append(("text", WORDS_X, base - LEAD * i, BODY, line))
        if not date:
            ops.append(("rule", X, base - 3, SPINE - 10, "line", 0.6))
        if not what:
            ops.append(("rule", WORDS_X, base - 3, RIGHT, "line", 0.6))
        rings.append(base + 4)
        low = base - LEAD * (max(len(dates), len(words), 1) - 1)
        y = low - row_gap
    if rings:
        # The thin line between the columns, from the column labels down to
        # the last ring, broken around each ring.
        parts = []
        marks = [top] + rings
        for i in range(len(marks) - 1):
            a = marks[i] - ((RING + 2) if i > 0 else 0)
            b = marks[i + 1] + RING + 2
            if a - b > 1:
                parts.append("M0 %.2fV%.2f" % (top - a, top - b))
        if parts:
            ops.append(("figure", SPINE, top, 1, tuple(parts), "rule", 0.6))
        ops.append(("figure", SPINE, top, 1,
                    tuple(("circle", 0, top - r, RING) for r in rings), "muted", 0.9))
    return low


def layout(boxes, blank=None, gap=GAPS[0], row_gap=ROW_GAPS[0], extra=0):
    """Return (drawing steps, lowest baseline). blank maps an empty text box
    to how many lines it gets; extra is how many empty timeline rows follow
    the given ones."""
    blank = blank or {}
    ops, y = OP.page_top(TITLE)

    # The one main thing: framed and stronger, the first thing read.
    y -= gap + 12
    top = y + 22
    y = _text_box(ops, y, "main_thing", boxes.get("main_thing"),
                  blank.get("main_thing", 1), STRONG, "strong")
    ops.append(("box", LEFT - 10, y - 12, RIGHT - LEFT + 20, top - (y - 12), "line", 0.8, 8))
    y -= 12

    y -= gap + 4
    y = _timeline(ops, y, boxes.get("rows", []), row_gap, extra)

    y -= gap
    y = _text_box(ops, y, "something_else", boxes.get("something_else"),
                  blank.get("something_else", 1))
    OP.page_foot(ops, TOOL)
    return ops, y


def _layout_fit(boxes):
    """Fit the page by giving up space in this order: room between sections
    and rows, then blank lines in the empty boxes (each keeps one). The
    person's own words are never cut; if they still do not fit, the page is
    refused. Room to spare goes to the empty boxes (up to two lines each),
    then to empty timeline rows, as many as fit."""
    empty = [k for k in ("something_else", "main_thing") if k not in boxes]
    blank = {k: 1 for k in empty}
    tries = [(g, r) for g in GAPS for r in ROW_GAPS if ROW_GAPS.index(r) <= GAPS.index(g)]
    for gap, row_gap in tries:
        ops, low = layout(boxes, blank, gap, row_gap)
        if not OP.lines_over(low):
            break
    else:
        return ops, OP.lines_over(low)
    for key in empty:
        while blank[key] < MOST_BLANK:
            blank[key] += 1
            trial = layout(boxes, blank, gap, row_gap)
            if OP.lines_over(trial[1]):
                blank[key] -= 1
                break
            ops = trial[0]
    extra = 0
    while True:
        trial = layout(boxes, blank, gap, row_gap, extra + 1)
        if OP.lines_over(trial[1]):
            break
        extra += 1
        ops = trial[0]
    return ops, 0


SPEC = {"title": TITLE, "stem": FILE_STEM, "fields": FIELDS, "layout": _layout_fit}


def main(argv, stdin, stdout, stderr):
    """argv: arguments without the program name. stdin: a binary stream."""
    return OP.main(argv, stdin, stdout, stderr, SPEC)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], sys.stdin.buffer, sys.stdout, sys.stderr))
