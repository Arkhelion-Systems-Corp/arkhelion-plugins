#!/usr/bin/env python3
"""Appointment Page: lay the person's own words onto one PDF page.

How it is called (the only way):

    python3 make_page.py --out-dir DIR < page.json

It reads one JSON object from standard input, checks every box, and writes
one PDF 1.4 page into DIR. Every box is optional. It prints one line with the
saved path, or a plain correction, and nothing else.

This file holds only this page's layout. The checking, word wrap, the page
frame, the PDF writing (with its fonts) and the safe file writing are in
onepage.py beside it, shared by every Arkhelion plugin.

The page, top to bottom: who and when; the one main thing, framed and in a
stronger weight, because a visit is often steered in its first minute; the
person's sections in their own words; and a last place for "Something else I
need to say". An empty section gets lines to write on by hand; only that
blank space ever shrinks to fit.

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

TITLE = "Appointment Page"
FILE_STEM = "appointment-page"
TOOL = "tools/visit-page"  # the free blank copy of this page on arkhelion.ai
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

# Every box, in page order: (key, heading, kind, most items, most characters).
# "text" holds one piece of text. "list" holds a list of short texts.
FIELDS = (
    ("seeing", "Who I am seeing", "text", 1, 60),
    ("date", "Date", "text", 1, 40),
    ("main_thing", "The one main thing I need from this appointment", "text", 1, 200),
    ("changed", "What has changed since last time", "list", 3, 160),
    ("concerns", "What I want to talk about, most important first", "list", 6, 200),
    ("daily_life", "How it affects my days", "list", 3, 160),
    ("tried", "What I have tried so far", "list", 8, 120),
    ("taking_now", "What I take now", "list", 10, 60),
    ("questions", "My questions", "list", 8, 160),
    ("asking_for", "What I am asking for", "list", 3, 160),
    ("something_else", "Something else I need to say", "text", 1, 200),
)
FIELD_KEYS = tuple(f[0] for f in FIELDS)
STRIP_KEYS = ("seeing", "date")  # drawn as labelled lines at the top
ICONS = {
    "main_thing": "target",
    "changed": "time",
    "concerns": "say",
    "daily_life": "day",
    "tried": "tried",
    "taking_now": "pill",
    "questions": "ask",
    "asking_for": "flag",
    "something_else": "plus",
}
STRIP_LABELS = {"seeing": "Seeing", "date": "Date"}
STRONG = 13          # the one main thing
TOP_GAP = 4          # extra room under the read-first line
STRIP_X = 372        # left edge of "seeing" and "date", top right
FIRST = 20           # heading baseline to its first line
GAP = 27             # last line of a section to the next heading
NUM_W = 18           # numbers sit in the gutter; this is the room after them


def _head(key):
    for f in FIELDS:
        if f[0] == key:
            return f[1]
    return key


def _strip(ops, boxes):
    """Who and when, at the top right beside the title, where the free
    worksheet keeps its date: a small label over the words or a line.
    Returns the lowest baseline used."""
    x0, x1 = STRIP_X, RIGHT
    y = OP.MARK_Y
    for key in STRIP_KEYS:
        ops.append(("text", x0, y, OP.LABEL, STRIP_LABELS[key].upper(), "label"))
        y -= 17
        if key in boxes:
            lines = wrap(boxes[key], BODY, x1 - x0)
            for i, line in enumerate(lines):
                ops.append(("text", x0, y - LEAD * i, BODY, line))
            y -= LEAD * (len(lines) - 1)
        else:
            y -= 4
            ops.append(("rule", x0, y, x1, "line", 0.6))
        y -= 21
    return y + 21


def _blank(ops, y, n, x0=X):
    for _ in range(n):
        y -= OP.WRITE_GAP
        ops.append(("rule", x0, y, RIGHT, "line", 0.6))
    return y


PAIR = ("tried", "taking_now")   # short lists, drawn side by side
MID = (LEFT + RIGHT) / 2.0 + 6     # where the second column starts


def _pair(ops, y, boxes, blank, item_gap=3):
    """'What I have tried' and 'What I take now' as two columns."""
    lows = []
    for key, left, right in ((PAIR[0], LEFT, MID - 18), (PAIR[1], MID, RIGHT)):
        x = left + (X - LEFT)
        OP.section(ops, y, ICONS[key], _head(key), left=left)
        cy = y - (FIRST - LEAD)
        value = boxes.get(key)
        if value is None:
            cy = y
            for _ in range(blank.get(key, 1)):
                cy -= OP.WRITE_GAP
                ops.append(("rule", x, cy, right, "line", 0.6))
        else:
            for n, item in enumerate(value):
                for i, line in enumerate(wrap(item, BODY, right - x)):
                    cy -= LEAD
                    if i == 0:
                        ops.append(("text", x - 12, cy, BODY, "•", "muted"))
                    ops.append(("text", x, cy, BODY, line))
                if n < len(value) - 1:
                    cy -= item_gap
        lows.append(cy)
    return min(lows)


def layout(boxes, blank=None, gap=GAP, answers=True, item_gap=3):
    """Return (drawing steps, lines over). blank maps an empty box to how
    many lines it gets to write on by hand; only this blank space ever
    changes to fit."""
    blank = blank or {}
    ops, y = OP.page_top(TITLE)
    y = min(y, _strip(ops, boxes)) - TOP_GAP

    for key, head, kind, _most, _chars in FIELDS:
        if key in STRIP_KEYS or key == PAIR[1]:
            continue  # the second of the pair is drawn beside the first
        y -= gap + (14 if key == "main_thing" else 0)
        value = boxes.get(key)

        if key == "main_thing":
            # Framed and stronger: the first thing a doctor's eye lands on.
            top = y + 22
            OP.section(ops, y, ICONS[key], head)
            if value is None:
                y = _blank(ops, y, max(blank.get(key, 1), 1))
            else:
                y -= FIRST - 2
                lines = wrap(value, STRONG, RIGHT - X - 12)
                for i, line in enumerate(lines):
                    ops.append(("text", X, y - (LEAD + 1) * i, STRONG, line, "strong"))
                y -= (LEAD + 1) * (len(lines) - 1)
            ops.append(("box", LEFT - 10, y - 12, RIGHT - LEFT + 20, top - (y - 12), "line", 0.8, 8))
            y -= 12
            continue

        if key == PAIR[0]:
            y = _pair(ops, y, boxes, blank, item_gap)
            continue

        OP.section(ops, y, ICONS[key], head)
        if value is None:
            # "Something else" always keeps room: it is asked in the room.
            y = _blank(ops, y, blank.get(key, 1))
            continue
        y -= FIRST - LEAD
        if kind == "text":
            for line in wrap(value, BODY, RIGHT - X):
                y -= LEAD
                ops.append(("text", X, y, BODY, line))
            continue
        for n, item in enumerate(value, 1):
            numbered = key in ("questions", "concerns")
            for i, line in enumerate(wrap(item, BODY, RIGHT - X)):
                y -= LEAD
                if i == 0:
                    if numbered:
                        ops.append(("text", LEFT + 6, y, BODY, "%d" % n, "num"))
                    else:
                        ops.append(("text", X - 12, y, BODY, "•", "muted"))
                ops.append(("text", X, y, BODY, line))
            if key == "questions" and answers:
                # A line under each question for the doctor's answer.
                y = _blank(ops, y, 1)
            elif n < len(value):
                y -= item_gap
    OP.page_foot(ops, TOOL)
    return ops, OP.lines_over(y)


# Which empty boxes get more room first when the page has space to spare.
ROOM_ORDER = ("concerns", "questions", "main_thing", "changed", "something_else",
              "daily_life", "asking_for", "tried", "taking_now")
MOST_BLANK = 4
ITEM_GAPS = (3, 0)   # extra room between items in a list; closes up last


GAPS = (27, 25, 23, 21, 19)   # space between sections, roomiest first


def _layout_fit(boxes):
    """Fit the page by giving up space in this order: room between sections,
    then answer lines under questions, then blank lines in empty boxes (the
    main thing and "something else" always keep one), then the small extra
    room between items in a list. The person's own words are never cut; if
    they still do not fit, the page is refused.

    When there is room to spare, it goes to empty boxes a line at a time,
    most useful box first."""
    empty = [k for k in ROOM_ORDER if k not in boxes]
    tries = []
    for answers in (True, False):
        for gap in GAPS:
            tries.append(({k: 1 for k in empty}, gap, answers, 3))
    for item_gap in ITEM_GAPS:
        for gap in GAPS:
            tries.append(({k: 1 if k == "something_else" else 0 for k in empty}, gap, False, item_gap))
    for blank, gap, answers, item_gap in tries:
        ops, over = layout(boxes, blank, gap, answers, item_gap)
        if not over:
            break
    if over:
        return ops, over
    grown = True
    while grown:
        grown = False
        for key in empty:
            if blank[key] >= MOST_BLANK:
                continue
            blank[key] += 1
            trial = layout(boxes, blank, gap, answers, item_gap)
            if trial[1]:
                blank[key] -= 1
                continue
            ops, over = trial
            grown = True
    return ops, over


SPEC = {"title": TITLE, "stem": FILE_STEM, "fields": FIELDS, "layout": _layout_fit}


def main(argv, stdin, stdout, stderr):
    """argv: arguments without the program name. stdin: a binary stream."""
    return OP.main(argv, stdin, stdout, stderr, SPEC)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], sys.stdin.buffer, sys.stdout, sys.stderr))
