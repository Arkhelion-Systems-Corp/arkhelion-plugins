#!/usr/bin/env python3
"""Printable Symptom Tracker: one blank sheet to fill in by hand.

How it is called (the only way):

    python3 make_page.py --out-dir DIR < page.json

It reads one JSON object from standard input, like
{"title": "My week", "columns": ["Headache", "Sleep"]}, checks it, and
writes one PDF 1.4 page into DIR. Every box is optional. It prints one line
with the saved path, or a plain correction, and nothing else.

This file holds only this plugin's page layout. The checking, word wrap, the
page frame, the PDF writing (with its fonts) and the safe file writing are in
onepage.py beside it, shared by every Arkhelion plugin.

The page is a printed table: the title, then a head row closed in ink above
and below, holding Date and one column for each name given (up to six), then
ruled rows for handwriting down to the bottom margin, the last one closed in
ink, with quiet dividers between the columns. With no names, the six empty
heads are boxes to write names into by hand. The only words of the person's
that print are the title and the column names, exactly as given, in their
own letters and case (never set in capitals, which would change them). No
row ever holds a word, and nothing is totalled, scored or read back.

A blank tracker has no "main thing" and no "something else" box: it holds no
sentences of the person's, only names over empty rows.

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

DEFAULT_TITLE = "Symptom Tracker"
FILE_STEM = "symptom-tracker"
TOOL = None  # no blank copy of this page on the site: the footer lists the free pages
READ_FIRST = OP.READ_FIRST
ATTRIBUTION = OP.ATTRIBUTION
DISCLAIMER = OP.DISCLAIMER
MAX_INPUT_BYTES = OP.MAX_INPUT_BYTES
LEFT, RIGHT = OP.LEFT, OP.RIGHT
PAGE_H = OP.PAGE_H
FOOTER_Y = OP.FOOTER_Y
LOWEST_LINE = OP.LOWEST_LINE
GRAY = OP.GRAY
measure = OP.measure

MOST_COLUMNS = 6
TITLE_MOST = 30  # the title shrinks to fit; 30 of the widest letters still fit
NAME_MOST = 30

# Both boxes are optional. The title is one text; the columns are a list.
FIELDS = (
    ("title", "Title", "text", 1, TITLE_MOST),
    ("columns", "Columns", "list", MOST_COLUMNS, NAME_MOST),
)
FIELD_KEYS = tuple(f[0] for f in FIELDS)

DATE_LABEL = "Date"
DATE_W = 68        # the Date column; the named columns share the rest
PAD = 7            # from a column's divider to its name
PAD_R = 4          # the least room between a name and the next divider
HEAD_TOP = 42      # from the read-first line to the first column-name line
HEAD_RULE = 10     # from the lowest column-name baseline to the rule under it
HEAD_ABOVE = 16    # from the first column-name baseline to the top of the dividers
ROW_H = 25         # one handwriting row: roomier than a ruled line


def _title_size(title):
    """The site's title size, made smaller only when the title would run off
    the page. Never below 18 pt: 30 of the widest letters fit there."""
    size = OP.TITLE_SIZE
    while size > 18 and measure(title, size, "title") > RIGHT - LEFT:
        size -= 1
    return size


def columns(names):
    """The left edge of every column, Date first, then the right margin.
    With no names, six empty columns to name by hand."""
    count = len(names) if names else MOST_COLUMNS
    width = (RIGHT - LEFT - DATE_W) / float(count)
    return [LEFT] + [LEFT + DATE_W + width * i for i in range(count)] + [RIGHT]


def layout(boxes):
    """Return (drawing steps, lines over). The grid never overflows: names
    of up to three lines leave 20 or more rows, and the widest possible
    names (five lines) leave 18. Only blank rows ever give way."""
    title = boxes.get("title", DEFAULT_TITLE)
    ops, y = OP.page_top(title)
    ops[1] = ("text", LEFT, OP.TITLE_Y, _title_size(title), title, "title")
    names = list(boxes.get("columns", []))
    edges = columns(names)
    cells = []
    for i, text in enumerate([DATE_LABEL] + names):
        x0 = edges[i] + (PAD if i else 0)
        cells.append((x0, OP.wrap(text, OP.BODY, edges[i + 1] - PAD_R - x0, "strong")))
    tallest = max(len(lines) for _x, lines in cells)
    # Names share one baseline over the rule, like a printed table; a name
    # that wraps grows upward. They are the person's words, so they keep
    # their own letters and case at the body size.
    base = y - HEAD_TOP - OP.LEAD * (tallest - 1)
    for x0, lines in cells:
        for n, line in enumerate(lines):
            ops.append(("text", x0, base + OP.LEAD * (len(lines) - 1 - n), OP.BODY, line, "strong"))
    rule_y = base - HEAD_RULE
    ops.append(("rule", LEFT, rule_y, RIGHT, "ink", 0.8))
    # Rows run to the bottom margin. The last line closes the table in ink,
    # so it never reads as one more row against the footer's quiet rule.
    rows = int((rule_y - LOWEST_LINE) // ROW_H)
    for n in range(1, rows + 1):
        last = n == rows
        ops.append(("rule", LEFT, rule_y - ROW_H * n, RIGHT, "ink" if last else "line", 0.8 if last else 0.6))
    # The table is closed in ink above the names too, with quiet dividers
    # between the columns from there to the last row: with no names given,
    # each head is a box to write a name in by hand.
    top = base + OP.LEAD * (tallest - 1) + HEAD_ABOVE
    ops.append(("rule", LEFT, top, RIGHT, "ink", 0.8))
    depth = top - (rule_y - ROW_H * rows)
    parts = tuple("M%s 0V%s" % (OP._num(x - LEFT), OP._num(depth)) for x in edges[1:-1])
    ops.append(("figure", LEFT, top, 1, parts, "rule", 0.6))
    OP.page_foot(ops, TOOL)
    return ops, OP.lines_over(min(base, top - depth))


SPEC = {"title": DEFAULT_TITLE, "stem": FILE_STEM, "fields": FIELDS, "layout": layout}


def main(argv, stdin, stdout, stderr):
    """argv: arguments without the program name. stdin: a binary stream."""
    return OP.main(argv, stdin, stdout, stderr, SPEC)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], sys.stdin.buffer, sys.stdout, sys.stderr))
