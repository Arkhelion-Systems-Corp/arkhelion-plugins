#!/usr/bin/env python3
"""Past Doctors List: lay the person's own words onto one PDF page.

How it is called (the only way):

    python3 make_page.py --out-dir DIR < page.json

It reads one JSON object from standard input, like
{"rows": [{"who": "my first doctor", "when": "spring 2019?", "note": "..."}],
 "something_else": "..."}, checks it, and writes one PDF 1.4 page into DIR.
Every box is optional. It prints one line with the saved path, or a plain
correction, and nothing else.

This file holds only this page's layout. The checking, word wrap, the page
frame, the PDF writing (with its fonts) and the safe file writing are in
onepage.py beside it, shared by every Arkhelion plugin.

The page, top to bottom: a table of the clinicians the person has seen,
under small capitals column labels Who, When and Note, one row each, in the
order given, each part exactly as typed; then empty rows to write on by
hand; then a last place for "Something else I need to say", always printed.
Nothing is sorted, ranked, filled in, parsed, counted or compared. The page
has no box for an address or a phone number.

When the page is full it gives up space in this order: room between rows
and sections, then blank lines. The person's words are never cut; if they
still do not fit, the page is refused.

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

TITLE = "Past Doctors List"
FILE_STEM = "past-doctors-list"
TOOL = None  # no matching free page yet: the footer lists the free pages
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
    (
        "rows", "Rows", "pairs", 12,
        (("who", "Who", 40), ("when", "When", 40), ("note", "Note", 100)),
    ),
    ("something_else", "Something else I need to say", "text", 1, 200),
)
FIELD_KEYS = tuple(f[0] for f in FIELDS)

HEADING = "Clinicians I have seen"
COLUMNS = ("Who", "When", "Note")
WHO_W = 136           # the who column, in the stronger weight
WHEN_W = 104          # the when column
COL_GAP = 14          # room between columns
WHO_X = X
WHEN_X = WHO_X + WHO_W + COL_GAP
NOTE_X = WHEN_X + WHEN_W + COL_GAP
NOTE_W = RIGHT - NOTE_X
CELLS = ((WHO_X, WHO_W, "strong"), (WHEN_X, WHEN_W, "body"), (NOTE_X, NOTE_W, "body"))

TOP_GAP = 46          # read-first line to the table heading
LABEL_DROP = 26       # table heading to the column labels
LABEL_RULE = 8        # column labels down to the rule under them
FIRST = 20            # section heading to its first line of words

# Space settings, roomiest first: (room above "Something else", room above
# a row's first line, room below its last line, height of a row to write on).
ROOMS = (
    (34, 20, 10, 30),
    (30, 19, 9, 28),
    (26, 18, 8, 26),
    (22, 17, 7, 25),
    (18, 16, 7, 24),
)
MOST_SE_LINES = 2     # most blank lines under an empty "Something else"


def _write_row(ops, y, height):
    """One empty row to write on by hand: a line under each column."""
    y -= height
    for x, w, _style in CELLS:
        ops.append(("rule", x, y, x + w, "line", 0.6))
    return y


def layout(boxes, extra=0, room=ROOMS[0], se_lines=1):
    """Return (drawing steps, lines over). extra is how many empty rows to
    write on follow the given ones; se_lines is how many blank lines an
    empty "Something else" gets. Only these and room ever change to fit."""
    gap, pad_top, pad_bot, blank_h = room
    ops, y = OP.page_top(TITLE)

    y -= TOP_GAP
    OP.section(ops, y, "list", HEADING)
    y -= LABEL_DROP
    for (x, _w, _style), word in zip(CELLS, COLUMNS):
        ops.append(("text", x, y, OP.LABEL, word.upper(), "label"))
    y -= LABEL_RULE
    ops.append(("rule", X, y, RIGHT, "line", 0.8))

    for row in boxes.get("rows", []):
        if not any(row):
            # A row left empty keeps its place, as a row to write on.
            y = _write_row(ops, y, blank_h)
            continue
        cells = [wrap(text, BODY, w, style) if text else [] for text, (_x, w, style) in zip(row, CELLS)]
        first = y - pad_top
        for (x, _w, style), lines in zip(CELLS, cells):
            for i, line in enumerate(lines):
                ops.append(("text", x, first - LEAD * i, BODY, line, style))
        y = first - LEAD * (max(len(c) for c in cells) - 1) - pad_bot
        ops.append(("rule", X, y, RIGHT, "rule", 0.6))

    for _ in range(extra):
        y = _write_row(ops, y, blank_h)

    # "Something else I need to say": always printed, so it gets asked.
    y -= gap
    OP.section(ops, y, "plus", FIELDS[1][1])
    value = boxes.get("something_else")
    if value is None:
        for _ in range(se_lines):
            y -= OP.WRITE_GAP
            ops.append(("rule", X, y, RIGHT, "line", 0.6))
    else:
        y -= FIRST - LEAD
        for line in wrap(value, BODY, RIGHT - X):
            y -= LEAD
            ops.append(("text", X, y, BODY, line))
    OP.page_foot(ops, TOOL)
    return ops, OP.lines_over(y)


def _layout_fit(boxes):
    """Fit the page by giving up room between rows and sections first; the
    person's own words are never cut, and if they still do not fit the page
    is refused. Room to spare goes to a second line under an empty
    "Something else", then to empty rows to write on, one at a time."""
    for room in ROOMS:
        ops, over = layout(boxes, 0, room, 1)
        if not over:
            break
    if over:
        return ops, over
    extra, se_lines = 0, 1
    if "something_else" not in boxes:
        while se_lines < MOST_SE_LINES and not layout(boxes, extra, room, se_lines + 1)[1]:
            se_lines += 1
    while not layout(boxes, extra + 1, room, se_lines)[1]:
        extra += 1
    return layout(boxes, extra, room, se_lines)


SPEC = {"title": TITLE, "stem": FILE_STEM, "fields": FIELDS, "layout": _layout_fit}


def main(argv, stdin, stdout, stderr):
    """argv: arguments without the program name. stdin: a binary stream."""
    return OP.main(argv, stdin, stdout, stderr, SPEC)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], sys.stdin.buffer, sys.stdout, sys.stderr))
