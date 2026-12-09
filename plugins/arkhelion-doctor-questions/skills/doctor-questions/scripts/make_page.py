#!/usr/bin/env python3
"""Doctor Questions Page: lay the person's own questions onto one PDF page.

How it is called (the only way):

    python3 make_page.py --out-dir DIR < page.json

It reads one JSON object from standard input, like
{"questions": ["What could be causing this?", "..."]}, checks it, and writes
one PDF 1.4 page into DIR. Every box is optional. It prints one line with the
saved path, or a plain correction, and nothing else.

This file holds only this page's layout. The checking, word wrap, the page
frame, the PDF writing (with its fonts) and the safe file writing are in
onepage.py beside it, shared by every Arkhelion plugin.

The page, top to bottom: a date line at the top right; the first question,
framed and in a stronger weight, because the person puts the one that
matters most first and a visit may only have time for one; the rest of
their questions, numbered, in the order given, exactly as typed; blank
numbered places after them, up to eight places in all, as many as fit; and
a last place for "Something else I need to say". Every place, given or
blank, has ruled lines under it for the answer. Nothing is suggested,
completed, reordered, reworded or ranked. Only blank space ever shrinks to
fit.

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

TITLE = "My Questions"
FILE_STEM = "doctor-questions"
TOOL = "tools/questions-for-doctor"  # the free blank copy of this page on arkhelion.ai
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

PLACES = 8
QUESTION_MOST = 100

# The one box: a list of questions, in the person's words and order.
FIELDS = (("questions", "Questions", "list", PLACES, QUESTION_MOST),)
FIELD_KEYS = tuple(f[0] for f in FIELDS)

FIRST_HEAD = "My most important question"
REST_HEAD = "My other questions"
ELSE_HEAD = "Something else I need to say"
CORNER = "Date"

STRONG = 13          # the first question, in a stronger weight
FIRST = 20           # heading baseline to its first line
BETWEEN = 16         # last answer line of one place to the next number
TOP = 44             # read-first line to the first heading
ANSWERS = 2          # answer lines under each question, when there is room
MOST_ANSWERS = 3     # the most answer lines the first question grows to
MOST_ELSE = 3        # the most lines "Something else" grows to
GAPS = (32, 29, 26, 24)  # space between sections, roomiest first
TIGHT = (21, 18)         # only once every place is down to one answer line


def _lines(ops, y, n):
    """n writing lines below y; returns the lowest one's y."""
    for _ in range(n):
        y -= OP.WRITE_GAP
        ops.append(("rule", X, y, RIGHT, "line", 0.6))
    return y


def _num(ops, y, n):
    ops.append(("text", LEFT + 6, y, BODY, "%d" % n, "num"))


def layout(given, blanks, gap=GAPS[0], first_answers=ANSWERS, rest_answers=ANSWERS,
           else_lines=2):
    """Return (drawing steps, lines over).

    given: the person's questions, in their order. blanks: how many blank
    places follow them (at least one when nothing is given, so the framed
    first place is always there). Only the space between sections, the
    blank places and the writing lines ever change to fit; the person's
    words are never cut, moved or changed."""
    places = len(given) + blanks
    ops, y = OP.page_top(TITLE, corner=CORNER)

    # Place 1, framed and stronger: the eye lands here first, and the visit
    # may only have time for one question.
    y -= TOP
    top = y + 22
    OP.section(ops, y, "target", FIRST_HEAD)
    if given:
        y -= FIRST + 1
        lines = wrap(given[0], STRONG, RIGHT - X - 12, "strong")
        _num(ops, y, 1)
        for i, line in enumerate(lines):
            ops.append(("text", X, y - (LEAD + 1) * i, STRONG, line, "strong"))
        y -= (LEAD + 1) * (len(lines) - 1)
    else:
        y -= OP.WRITE_GAP + 2
        _num(ops, y, 1)
        ops.append(("rule", X, y - 2, RIGHT, "line", 0.6))
    y = _lines(ops, y, first_answers)
    ops.append(("box", LEFT - 10, y - 14, RIGHT - LEFT + 20, top - (y - 14), "line", 0.8, 8))
    y -= 14

    # Places 2 to 8: the rest in the order given, then blank places.
    if places > 1:
        y -= gap
        OP.section(ops, y, "ask", REST_HEAD)
        y -= FIRST - LEAD
        for n in range(2, places + 1):
            if n > 2:
                y -= BETWEEN
            if n <= len(given):
                for i, line in enumerate(wrap(given[n - 1], BODY, RIGHT - X)):
                    y -= LEAD
                    if i == 0:
                        _num(ops, y, n)
                    ops.append(("text", X, y, BODY, line))
            else:
                y -= OP.WRITE_GAP
                _num(ops, y, n)
                ops.append(("rule", X, y - 2, RIGHT, "line", 0.6))
            y = _lines(ops, y, rest_answers)

    # A last place, always printed: what was not a question but must be said.
    y -= gap
    OP.section(ops, y, "plus", ELSE_HEAD)
    y = _lines(ops, y, else_lines)
    OP.page_foot(ops, TOOL)
    return ops, OP.lines_over(y)


def _layout_fit(boxes):
    """Fit the page by giving up space in this order: room between sections,
    then blank places, then answer lines (the other questions first, the
    first question last), then a line of "Something else". Every place keeps
    at least one answer line and "Something else" keeps one. The person's
    own words are never cut; if they still do not fit, the page is refused.

    When every place fits with room to spare, the first question and
    "Something else" get more lines to write on, one at a time."""
    given = boxes.get("questions", [])
    most_blank = PLACES - len(given)
    least_blank = 0 if given else 1
    tries = []
    for blanks in range(most_blank, least_blank - 1, -1):
        for gap in GAPS:
            tries.append((blanks, gap, ANSWERS, ANSWERS, 2))
    for first, rest, other in ((ANSWERS, 1, 2), (1, 1, 2), (1, 1, 1)):
        for gap in GAPS:
            tries.append((least_blank, gap, first, rest, other))
    for gap in TIGHT:
        tries.append((least_blank, gap, 1, 1, 1))
    for blanks, gap, first, rest, other in tries:
        ops, over = layout(given, blanks, gap, first, rest, other)
        if not over:
            break
    if over or rest < ANSWERS:
        return ops, over
    for _ in range(2 * (MOST_ANSWERS + MOST_ELSE)):
        if first < MOST_ANSWERS and not layout(given, blanks, gap, first + 1, rest, other)[1]:
            first += 1
        elif other < MOST_ELSE and not layout(given, blanks, gap, first, rest, other + 1)[1]:
            other += 1
        else:
            break
    return layout(given, blanks, gap, first, rest, other)


SPEC = {"title": TITLE, "stem": FILE_STEM, "fields": FIELDS, "layout": _layout_fit}


def main(argv, stdin, stdout, stderr):
    """argv: arguments without the program name. stdin: a binary stream."""
    return OP.main(argv, stdin, stdout, stderr, SPEC)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], sys.stdin.buffer, sys.stdout, sys.stderr))
