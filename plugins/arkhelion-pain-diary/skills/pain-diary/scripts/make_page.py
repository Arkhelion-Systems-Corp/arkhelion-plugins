#!/usr/bin/env python3
"""Pain Diary Page: one blank page with a body outline to mark by hand.

How it is called (the only way):

    python3 make_page.py --out-dir DIR < page.json

It reads one JSON object from standard input, like
{"title": "...", "labels": ["...", "..."]}, checks it, and writes one PDF 1.4
page into DIR. Every box is optional. It prints one line with the saved path,
or a plain correction, and nothing else.

This file holds only this page's layout. The checking, word wrap, the page
frame, the PDF writing (with its fonts) and the safe file writing are in
onepage.py beside it, shared by every Arkhelion plugin.

The page, top to bottom: the person's title at the top right (or a line to
write one on); on the left, a front and a back body outline to mark by hand,
with a small place under them for the person's own marks; on the right, four
blocks of dated lines, each under one of the person's labels (or a line to
write a label on). It prints no pain scale, no numbers and no faces, and it
never scores, totals or reads anything.

The outline is one smooth closed line drawn with the renderer's "figure"
step. Its shape is fixed: half a body is given as points below, mirrored
into a whole one, and joined with gentle curves. It never depends on the
input. When the page is full, the room between the blocks shrinks first,
then the blank writing lines; the person's words are never cut.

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

TITLE = "Pain Diary Page"
FILE_STEM = "pain-diary"
TOOL = None  # no blank copy of this page on the site: the footer lists the free pages
READ_FIRST = OP.READ_FIRST
ATTRIBUTION = OP.ATTRIBUTION
DISCLAIMER = OP.DISCLAIMER
MAX_INPUT_BYTES = OP.MAX_INPUT_BYTES
LEFT, RIGHT, X = OP.LEFT, OP.RIGHT, OP.X
PAGE_H = OP.PAGE_H
FOOTER_Y = OP.FOOTER_Y
LOWEST_LINE = OP.LOWEST_LINE
BODY, LEAD = OP.BODY, OP.LEAD
measure = OP.measure
wrap = OP.wrap

# The person's own words: an optional title and up to four line labels.
FIELDS = (
    ("title", "Title", "text", 1, 60),
    ("labels", "Line labels", "list", 4, 60),
)
FIELD_KEYS = tuple(f[0] for f in FIELDS)
BLOCKS = 4  # blocks of dated lines; a block with no label gets a line for one

# ---------------------------------------------------------------- outline
#
# Half of a standing body, seen from the front, arms a little away from the
# sides: (across from the middle, down from the top of the head), in units
# where the body is 200 tall. It runs from the top of the head, down the
# outside of the arm, round the hand, up the inside of the arm, down the
# side and the outside of the leg, round the foot and up the inside of the
# leg to the middle. The other half is its mirror image, so the outline is
# exactly symmetric. A point marked True is a corner (the armpit and the
# crotch); every other point is passed through with a smooth curve.

HALF = (
    (0.0, 0.0, False),     # top of the head
    (6.2, 1.7, False),
    (8.9, 6.6, False),
    (9.3, 12.0, False),
    (8.8, 17.2, False),
    (7.3, 21.3, False),    # jaw
    (5.3, 24.0, False),
    (4.9, 26.6, False),    # neck
    (5.1, 29.6, False),
    (7.2, 32.2, False),
    (12.6, 34.3, False),
    (19.8, 36.3, False),   # top of the shoulder
    (23.6, 39.4, False),
    (25.2, 45.0, False),
    (25.7, 55.0, False),
    (26.3, 66.0, False),
    (27.0, 78.0, False),   # elbow
    (28.0, 89.0, False),
    (28.8, 98.0, False),   # wrist
    (29.4, 104.0, False),
    (29.5, 111.0, False),  # hand
    (28.6, 116.6, False),
    (26.6, 119.4, False),  # fingertips
    (24.6, 117.6, False),
    (23.9, 111.5, False),
    (23.8, 104.5, False),
    (23.1, 98.0, False),
    (22.1, 89.0, False),
    (21.1, 78.0, False),   # inside of the elbow
    (20.3, 67.0, False),
    (19.6, 58.0, False),
    (18.7, 51.5, True),    # armpit
    (18.0, 58.0, False),
    (17.3, 67.0, False),
    (16.9, 76.0, False),   # waist
    (17.2, 85.0, False),
    (17.8, 93.0, False),
    (18.0, 100.0, False),  # hip
    (17.7, 109.0, False),
    (16.7, 121.0, False),
    (15.2, 133.0, False),
    (14.5, 142.0, False),  # knee
    (14.8, 151.0, False),
    (14.6, 160.0, False),  # calf
    (13.0, 172.0, False),
    (10.9, 185.0, False),  # ankle
    (11.7, 191.0, False),
    (13.2, 196.0, False),
    (12.2, 199.4, False),  # toes
    (9.0, 200.0, False),
    (6.2, 199.4, False),
    (5.2, 196.2, False),
    (5.5, 190.0, False),   # inside of the ankle
    (5.2, 181.0, False),
    (4.6, 163.0, False),
    (4.2, 151.0, False),
    (3.7, 142.0, False),   # inside of the knee
    (3.3, 131.0, False),
    (2.5, 119.0, False),
    (1.4, 109.0, False),
    (0.0, 104.5, True),    # crotch
)
UNITS_H = 200.0
UNITS_HALF_W = max(p[0] for p in HALF)


def _loop():
    """The whole outline as a closed list of (x, y, corner), x from the
    middle. The left half mirrors the right half."""
    right = list(HALF)
    left = [(-x, y, c) for x, y, c in reversed(HALF[1:-1])]
    return right + left


def _unit(dx, dy):
    d = (dx * dx + dy * dy) ** 0.5
    return (dx / d, dy / d) if d else (0.0, 0.0)


def _smooth_path(points):
    """A closed SVG path through every point. At a smooth point the curve's
    direction halves the turn between the two segments, and each handle is a
    third of its segment long, so the line never swings past a point. At a
    corner the curve leaves along the segment itself."""
    n = len(points)
    tangents = []
    for i in range(n):
        x0, y0, _c0 = points[i - 1]
        x1, y1, c1 = points[i]
        x2, y2, _c2 = points[(i + 1) % n]
        a = _unit(x1 - x0, y1 - y0)
        b = _unit(x2 - x1, y2 - y1)
        if c1:
            tangents.append((a, b))  # arrive along one side, leave along the other
        else:
            t = _unit(a[0] + b[0], a[1] + b[1])
            tangents.append((t, t))
    parts = ["M%.2f %.2f" % (points[0][0], points[0][1])]
    for i in range(n):
        x1, y1, _c = points[i]
        x2, y2, _c2 = points[(i + 1) % n]
        d = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5 / 3.0
        out = tangents[i][1]
        into = tangents[(i + 1) % n][0]
        parts.append("C%.2f %.2f %.2f %.2f %.2f %.2f" % (
            x1 + out[0] * d, y1 + out[1] * d, x2 - into[0] * d, y2 - into[1] * d, x2, y2))
    parts.append("Z")
    return " ".join(parts)


def _shifted(dx):
    return [(x + dx, y, c) for x, y, c in _loop()]


# One path in units, with the middle of the body at x = UNITS_HALF_W, so the
# whole drawing starts at x = 0.
BODY_PATH = _smooth_path(_shifted(UNITS_HALF_W))

FIG_SCALE = 1.86                             # points per unit
FIG_H = UNITS_H * FIG_SCALE                  # 372 points tall
FIG_W = 2 * UNITS_HALF_W * FIG_SCALE         # about 111 points wide
FIG_STROKE = 1.0                             # line width on the page, in points
FIG_TONE = "muted"                           # darker than the writing lines
FIG_GAP = 18                                 # between the front and the back
COL_L = LEFT                                 # the outline column
COL_R = LEFT + 2 * FIG_W + FIG_GAP + 2       # its right edge
FRONT_X = LEFT + 1
BACK_X = FRONT_X + FIG_W + FIG_GAP
NOTE_L = 318                                 # the notes column: icons here
NOTE_X = NOTE_L + (X - LEFT)                 # and words and lines from here

# ---------------------------------------------------------------- layout

STRIP_X = 372        # left edge of the title, top right
HEAD_GAP = 40        # read-first line (or the title) to the two headings
HINT = 19            # heading baseline to its hint
DATE_LINE = 64       # the short line after DATE
MARK_BOX = 12        # the small square where the person draws a mark
MARK_ROWS = 3
LABEL_AFTER = 4      # a little more room under each block's label


def _strip(ops, boxes):
    """The person's title at the top right, where the free page keeps its
    date: a small label over their words, or a line to write one on.
    Returns the lowest baseline used."""
    y = OP.MARK_Y
    ops.append(("text", STRIP_X, y, OP.LABEL, "TITLE", "label"))
    y -= 17
    if "title" in boxes:
        lines = wrap(boxes["title"], BODY, RIGHT - STRIP_X)
        for i, line in enumerate(lines):
            ops.append(("text", STRIP_X, y - LEAD * i, BODY, line))
        return y - LEAD * (len(lines) - 1)
    y -= 4
    ops.append(("rule", STRIP_X, y, RIGHT, "line", 0.6))
    return y


def _small_caps(ops, x, y, word, right):
    """A small capitals label with a quiet rule running to right."""
    ops.append(("text", x, y, OP.LABEL, word, "label"))
    ops.append(("rule", x + measure(word, OP.LABEL, "label") + 10, y + 3, right, "rule", 0.6))


def _outlines(ops, y):
    """The left column: heading, hint, the two outlines and a place for the
    person's own marks. y is the heading baseline. Returns the lowest
    baseline used."""
    OP.section(ops, y, "body", "Where I feel it")
    ops.append(("text", X, y - HINT, BODY, "Shade or mark the outline by hand.", "muted"))
    cap_y = y - 52
    top = cap_y - 12
    for word, fx, sides in (("FRONT", FRONT_X, ("R", "L")), ("BACK", BACK_X, ("L", "R"))):
        mid = fx + FIG_W / 2.0
        ops.append(("text", mid - measure(word, OP.LABEL, "label") / 2.0, cap_y, OP.LABEL, word, "label"))
        ops.append(("figure", fx, top, FIG_SCALE, (BODY_PATH,), FIG_TONE, FIG_STROKE))
        # Which side is which, beside the head: seen from the front, the
        # person's right is on the reader's left.
        side_y = top - 15 * FIG_SCALE
        for word2, sign in zip(sides, (-1, 1)):
            w = measure(word2, OP.LABEL, "label")
            sx = mid + sign * 21 * FIG_SCALE - w / 2.0
            ops.append(("text", sx, side_y, OP.LABEL, word2, "label"))
    y = top - FIG_H - 30
    # The person's own marks: a small square to draw one in, and a line to
    # say what it stands for. Nothing is printed in them.
    _small_caps(ops, COL_L, y, "MY MARKS", COL_R)
    for _ in range(MARK_ROWS):
        y -= OP.WRITE_GAP
        ops.append(("box", COL_L + 1, y - 1, MARK_BOX, MARK_BOX, "line", 0.6, 2))
        ops.append(("rule", COL_L + MARK_BOX + 10, y, COL_R, "line", 0.6))
    return y


def _notes(ops, y, labels, entries, lines, gap):
    """The right column: heading, hint, then the blocks of dated lines.
    y is the heading baseline. Returns the lowest baseline used."""
    OP.section(ops, y, "calendar", "Dated notes", left=NOTE_L)
    ops.append(("text", NOTE_X, y - HINT, BODY, "A date, then a few words.", "muted"))
    y -= HINT
    for n in range(BLOCKS):
        y -= gap
        if n < len(labels):
            for i, line in enumerate(wrap(labels[n], BODY, RIGHT - NOTE_X)):
                if i:
                    y -= LEAD
                ops.append(("text", NOTE_X, y, BODY, line, "strong"))
        else:
            # No label: a line to write one on, like the date's.
            ops.append(("text", NOTE_X, y, OP.LABEL, "ABOUT", "label"))
            ax = NOTE_X + measure("ABOUT", OP.LABEL, "label") + 8
            ops.append(("rule", ax, y - 1.5, RIGHT, "line", 0.6))
        y -= LABEL_AFTER
        for _ in range(entries):
            y -= OP.WRITE_GAP
            ops.append(("text", NOTE_X, y, OP.LABEL, "DATE", "label"))
            dx = NOTE_X + measure("DATE", OP.LABEL, "label") + 8
            ops.append(("rule", dx, y - 1.5, dx + DATE_LINE, "line", 0.6))
            for _ in range(lines):
                y -= OP.WRITE_GAP
                ops.append(("rule", NOTE_X, y, RIGHT, "line", 0.6))
    return y


def layout(boxes, entries=2, lines=1, gap=30):
    """Return (drawing steps, lines over, lowest baseline of the outline
    column, lowest baseline of the notes) for one try. entries is how many
    dated entries each block gets, lines how many writing lines each entry
    gets, and gap the room above each block."""
    ops, y = OP.page_top(TITLE)
    y = min(y, _strip(ops, boxes)) - HEAD_GAP
    left = _outlines(ops, y)
    right = _notes(ops, y, boxes.get("labels", []), entries, lines, gap)
    OP.page_foot(ops, TOOL)
    return ops, OP.lines_over(min(left, right)), left, right


# Writing room per block, roomiest first: (dated entries, lines per entry).
ROOM = ((2, 2), (2, 1), (1, 2), (1, 1))
MIN_GAP, MAX_GAP = 16, 40   # room above each block of dated lines


def _layout_fit(boxes):
    """Fit the page by giving up space in this order: room between the
    blocks, then blank writing lines. The notes end level with the outline
    column when they can. The person's words are never cut; if they still
    do not fit, the page is refused (the boxes' limits keep that from
    happening)."""
    for entries, lines in ROOM:
        _ops, _over, left, natural = layout(boxes, entries, lines, 0)
        floor = left if left >= LOWEST_LINE else LOWEST_LINE
        spare = natural - floor
        if spare >= BLOCKS * MIN_GAP:
            gap = min(MAX_GAP, spare / float(BLOCKS))
            ops, over, _l, _r = layout(boxes, entries, lines, gap)
            return ops, over
    ops, over, _l, _r = layout(boxes, 1, 1, MIN_GAP)
    return ops, over


SPEC = {"title": TITLE, "stem": FILE_STEM, "fields": FIELDS, "layout": _layout_fit}


def main(argv, stdin, stdout, stderr):
    """argv: arguments without the program name. stdin: a binary stream."""
    return OP.main(argv, stdin, stdout, stderr, SPEC)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], sys.stdin.buffer, sys.stdout, sys.stderr))
