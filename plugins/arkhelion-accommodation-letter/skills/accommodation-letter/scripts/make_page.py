#!/usr/bin/env python3
"""Accommodation Request Page: lay the person's own words onto one PDF page.

How it is called (the only way):

    python3 make_page.py --out-dir DIR < page.json

It reads one JSON object from standard input, like
{"for_role": "Shift supervisor", "asking": "...", "help": "...", "tried": "..."},
checks it, and writes one PDF 1.4 page into DIR. Every box is optional. It
prints one line with the saved path, or a plain correction, and nothing else.

This file holds only this page's layout. The checking, word wrap, the page
frame, the PDF writing (with its fonts) and the safe file writing are in
onepage.py beside it, shared by every Arkhelion plugin.

The page, top to bottom: who it is for, top right; what I am asking for,
framed and in a stronger weight, because the reader should see the request
before the reasons; what part of my work is hard; how it would help; what I
have tried; a last place for "Something else I need to say". Then, by hand:
papers attached, a reply date, and a blank signature line and date line.
Nothing is ever typed on those: the person signs by hand.

A part the person gave shows their words exactly as typed; a part left empty
gets lines to write on. Only that blank space, and the room between
sections, ever shrinks to fit. The page adds no wording of its own beyond
its fixed headings and labels, so it gives no legal advice and does not try
to persuade anyone.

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

TITLE = "Accommodation Request Page"
FILE_STEM = "accommodation-letter"
TOOL = None  # no matching free blank page yet: the footer lists the free pages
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

# Every box, in page order: (key, heading, kind, most items, most characters).
FIELDS = (
    ("for_role", "Who this is for", "text", 1, 60),
    ("asking", "What I am asking for", "text", 1, 400),
    # The Job Accommodation Network (askjan.org) says a request should name
    # the job tasks that are hard. The person's words only, never a reason.
    ("hard", "What part of my work is hard", "text", 1, 250),
    ("help", "How it would help", "text", 1, 250),
    ("tried", "What I have tried", "text", 1, 250),
    # The last place, always printed, for anything that fits no box.
    ("something_else", "Something else I need to say", "text", 1, 200),
)
FIELD_KEYS = tuple(f[0] for f in FIELDS)
MAIN = "asking"            # framed and stronger: the request itself
STRIP_KEY = "for_role"     # drawn top right, as a small label over the words
STRIP_LABEL = "Who this is for"
ICONS = {
    "asking": "flag",
    "hard": "work",
    "help": "next",
    "tried": "tried",
    "something_else": "plus",
}
STRONG = 13          # the request
TOP_GAP = 4          # extra room under the read-first line
STRIP_X = 432        # left edge of "who this is for", clear of the long title
FIRST = 20           # heading baseline to its first line

# By hand, at the foot: a quiet label, two short lines, then the signature.
HAND_WORDS = "To fill in by hand"
SIG_Y = 108                  # the signature line and the date line
SIG_END = LEFT + 300         # the signature line runs from LEFT to here
DATE_START = LEFT + 330      # the date line runs from here to RIGHT
LABEL_Y = SIG_Y - 13         # SIGNATURE and DATE sit under their lines
SIG_TONE, SIG_W = "ink", 0.7  # darker than a writing line: it is for ink
# JAN suggests naming any papers attached and asking for an answer in a
# reasonable time. Both are left blank for the person.
HAND_Y = SIG_Y + 42          # papers attached, and please reply by
HAND_LABELS = (("Papers attached", LEFT, SIG_END), ("Please reply by", DATE_START, RIGHT))
HAND_DIVIDER_Y = HAND_Y + 34
CONTENT_FLOOR = HAND_DIVIDER_Y + 22  # nothing of the person's goes below this
BLANK_FLOOR = HAND_DIVIDER_Y + 30    # a blank line keeps a little more air


def _head(key):
    for f in FIELDS:
        if f[0] == key:
            return f[1]
    return key


def _strip(ops, boxes):
    """Who it is for, top right beside the title, where the free worksheet
    keeps its date. Returns the lowest baseline used."""
    y = OP.MARK_Y
    ops.append(("text", STRIP_X, y, OP.LABEL, STRIP_LABEL.upper(), "label"))
    y -= 17
    if STRIP_KEY in boxes:
        lines = wrap(boxes[STRIP_KEY], BODY, RIGHT - STRIP_X)
        for i, line in enumerate(lines):
            ops.append(("text", STRIP_X, y - LEAD * i, BODY, line))
        return y - LEAD * (len(lines) - 1)
    y -= 4
    ops.append(("rule", STRIP_X, y, RIGHT, "line", 0.6))
    return y


def _blank(ops, y, n, x0=X):
    for _ in range(n):
        y -= OP.WRITE_GAP
        ops.append(("rule", x0, y, RIGHT, "line", 0.6))
    return y


def _hand(ops):
    """The foot of the page, filled in by hand: a quiet label, papers
    attached and a reply date, then the signature line and the date line.
    Nothing is ever typed on any of them."""
    OP.divider(ops, HAND_DIVIDER_Y, HAND_WORDS)
    for words, x0, x1 in HAND_LABELS:
        word = words.upper()
        ops.append(("text", x0, HAND_Y, OP.LABEL, word, "label"))
        ops.append(("rule", x0 + measure(word, OP.LABEL, "label") + 8, HAND_Y - 1.5, x1, "line", 0.6))
    ops.append(("rule", LEFT, SIG_Y, SIG_END, SIG_TONE, SIG_W))
    ops.append(("rule", DATE_START, SIG_Y, RIGHT, SIG_TONE, SIG_W))
    ops.append(("text", LEFT, LABEL_Y, OP.LABEL, "SIGNATURE", "label"))
    ops.append(("text", DATE_START, LABEL_Y, OP.LABEL, "DATE", "label"))


GAPS = (30, 27, 25, 23, 21, 19)   # space between sections, roomiest first


def layout(boxes, blank=None, gap=GAPS[0]):
    """Return (drawing steps, lines over). blank maps an empty box to how
    many lines it gets to write on by hand; only this blank space and the
    room between sections ever change to fit."""
    blank = blank or {}
    ops, y = OP.page_top(TITLE)
    y = min(y, _strip(ops, boxes)) - TOP_GAP

    floor = CONTENT_FLOOR
    for key, head, _kind, _most, _chars in FIELDS:
        if key == STRIP_KEY:
            continue
        value = boxes.get(key)
        floor = CONTENT_FLOOR if value is not None else BLANK_FLOOR
        if key == MAIN:
            # Framed and stronger: the first thing the reader's eye lands on.
            y -= gap + 14
            top = y + 22
            OP.section(ops, y, ICONS[key], head)
            if value is None:
                y = _blank(ops, y, max(blank.get(key, 1), 1))
            else:
                y -= FIRST - 2
                lines = wrap(value, STRONG, RIGHT - X - 12, "strong")
                for i, line in enumerate(lines):
                    ops.append(("text", X, y - (LEAD + 1) * i, STRONG, line, "strong"))
                y -= (LEAD + 1) * (len(lines) - 1)
            ops.append(("box", LEFT - 10, y - 12, RIGHT - LEFT + 20, top - (y - 12), "line", 0.8, 8))
            y -= 12
            continue

        y -= gap
        OP.section(ops, y, ICONS[key], head)
        if value is None:
            # "Something else" always keeps a line: it is asked last.
            y = _blank(ops, y, blank.get(key, 1))
            continue
        y -= FIRST - LEAD
        for line in wrap(value, BODY, RIGHT - X):
            y -= LEAD
            ops.append(("text", X, y, BODY, line))

    _hand(ops)
    OP.page_foot(ops, TOOL)
    over = 0
    if y < floor:
        over = int((floor - y + LEAD - 1) // LEAD)
    return ops, over


# Which empty boxes get more room first when the page has space to spare.
ROOM_ORDER = ("asking", "hard", "help", "tried", "something_else")
MOST_BLANK = 4
# "Something else" may take a little more, so a filled page keeps a real
# place to write instead of an empty gap above the signature.
MOST_BLANK_LAST = 6
WIDER = (36, 34, 32)   # when every blank is full, room between sections may grow


def _layout_fit(boxes):
    """Fit the page by giving up space in this order: room between sections,
    then blank lines in empty boxes (the request and "something else" always
    keep one). The person's own words are never cut; if they still do not
    fit, the page is refused.

    When there is room to spare, it goes to empty boxes a line at a time,
    most useful box first, then to the room between sections."""
    empty = [k for k in ROOM_ORDER if k not in boxes]
    tries = [({k: 1 for k in empty}, gap) for gap in GAPS]
    tries += [({k: 1 if k in (MAIN, "something_else") else 0 for k in empty}, gap) for gap in GAPS]
    for blank, gap in tries:
        ops, over = layout(boxes, blank, gap)
        if not over:
            break
    if over:
        return ops, over
    grown = True
    while grown:
        grown = False
        for key in empty:
            if blank[key] >= (MOST_BLANK_LAST if key == "something_else" else MOST_BLANK):
                continue
            blank[key] += 1
            trial = layout(boxes, blank, gap)
            if trial[1]:
                blank[key] -= 1
                continue
            ops, over = trial
            grown = True
    if gap == GAPS[0]:
        for wide in WIDER:
            trial = layout(boxes, blank, wide)
            if not trial[1]:
                return trial
    return ops, over


SPEC = {"title": TITLE, "stem": FILE_STEM, "fields": FIELDS, "layout": _layout_fit}


def main(argv, stdin, stdout, stderr):
    """argv: arguments without the program name. stdin: a binary stream."""
    return OP.main(argv, stdin, stdout, stderr, SPEC)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], sys.stdin.buffer, sys.stdout, sys.stderr))
