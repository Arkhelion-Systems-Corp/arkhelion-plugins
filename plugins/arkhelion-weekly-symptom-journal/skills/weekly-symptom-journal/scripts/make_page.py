#!/usr/bin/env python3
"""Weekly Symptom Journal: lay the person's own words for each day onto one PDF page.

How it is called (the only way):

    python3 make_page.py --out-dir DIR < page.json

It reads one JSON object from standard input, like
{"week_of": "Mar 3 to Mar 9", "day_1": "...", "day_3": "..."}, checks it, and
writes one PDF 1.4 page into DIR. Every box is optional. It prints one line
with the saved path, or a plain correction, and nothing else.

This file holds only this page's layout. The checking, word wrap, the page
frame, the PDF writing (with its fonts) and the safe file writing are in
onepage.py beside it, shared by every Arkhelion plugin.

The page, top to bottom: the week's date at the top right, then seven calm
day blocks, Monday to Sunday (or Day 1 to Day 7), each with its name in
small capitals at the left. A day the person filled shows their words
exactly as typed; a day left empty shows lines to write on by hand. The
days sit an even step apart; a day with more words takes the room it needs.
Nothing is summarized, scored, counted or compared, and no day is ever
filled in. When the page is full, the room between days goes first, then
the lines in empty days (each keeps one). Their words are never cut.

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

TITLE = "Weekly Symptom Journal"
FILE_STEM = "weekly-symptom-journal"
TOOL = "tools/diary-pages"  # the free blank diary pages on arkhelion.ai
READ_FIRST = OP.READ_FIRST
ATTRIBUTION = OP.ATTRIBUTION
DISCLAIMER = OP.DISCLAIMER
MAX_INPUT_BYTES = OP.MAX_INPUT_BYTES
LEFT, RIGHT = OP.LEFT, OP.RIGHT
PAGE_H = OP.PAGE_H
FOOTER_Y = OP.FOOTER_Y
LOWEST_LINE = OP.LOWEST_LINE
BODY, LEAD = OP.BODY, OP.LEAD
GRAY = OP.GRAY
measure = OP.measure
wrap = OP.wrap

DAY_LIMIT = 280
FIELDS = (
    ("week_of", "Week of", "text", 1, 30),
    ("day_names", "Day names", "text", 1, 12),
) + tuple(("day_%d" % n, "Day %d" % n, "text", 1, DAY_LIMIT) for n in range(1, 8))
FIELD_KEYS = tuple(f[0] for f in FIELDS)

WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
NUMBERED = tuple("Day %d" % n for n in range(1, 8))
WEEK_LABEL = "Week of"

STRIP_X = 396        # left edge of "Week of", top right, where the free pages keep the date
DAY_X = LEFT + 84    # the day's words and lines start here; its label sits to the left
FIRST_DAY = 636      # baseline of the first day's label
WRITE = OP.WRITE_GAP  # between the lines left to write on by hand
ON_LINE = 1.5        # a label sits just above its first writing line
MOST_LINES = 3       # lines to write on for an empty day, when there is room
ROOM_UNDER = 20      # a line under the person's words needs this much room above it
GAPS = (34, 30, 26, 22, 18, 14)   # least room between days, roomiest first


def _labels(boxes):
    choice = boxes.get("day_names")
    if choice is None or choice.lower() == "weekdays":
        return WEEKDAYS
    if choice.lower() == "numbers":
        return NUMBERED
    # Never repeat the person's words in a correction.
    raise OP.Refusal("'Day names' must be weekdays or numbers.")


def _week(ops, boxes):
    """'Week of' at the top right: a small label over the words or a line."""
    ops.append(("text", STRIP_X, OP.MARK_Y, OP.LABEL, WEEK_LABEL.upper(), "label"))
    y = OP.MARK_Y - 17
    if "week_of" in boxes:
        for i, line in enumerate(wrap(boxes["week_of"], BODY, RIGHT - STRIP_X)):
            ops.append(("text", STRIP_X, y - LEAD * i, BODY, line))
    else:
        ops.append(("rule", STRIP_X, y - 4, RIGHT, "line", 0.6))


def _rules_under(words, lines):
    """Offsets below the label of the lines to write on: all of a day's
    lines when it is empty, else the ones that still have room under the
    person's words (room to add more by hand)."""
    offsets = [ON_LINE + WRITE * i for i in range(lines)]
    if words is None:
        return offsets
    last = LEAD * (len(words) - 1)
    return [o for o in offsets if o >= last + ROOM_UNDER]


def _spans(boxes, lines):
    """Each day's words wrapped (or None), its writing lines, and how far
    its lowest line sits below its label."""
    days = []
    for n in range(7):
        text = boxes.get("day_%d" % (n + 1))
        words = wrap(text, BODY, RIGHT - DAY_X) if text else None
        rules = _rules_under(words, lines)
        low = max([LEAD * (len(words) - 1) if words else 0] + rules)
        days.append((words, rules, low))
    return days


def _pitch(spans, gap):
    """The largest even step between days, so the week reads as seven calm,
    equal blocks. A day whose words need more room takes it; the rest stay
    even. Returns the step for each day (the last has none)."""
    room = FIRST_DAY - LOWEST_LINE - spans[-1]
    lo, hi = 0.0, room
    for _ in range(60):
        mid = (lo + hi) / 2.0
        if sum(max(mid, s + gap) for s in spans[:-1]) <= room:
            lo = mid
        else:
            hi = mid
    return [max(lo, s + gap) for s in spans[:-1]]


def layout(boxes, lines=MOST_LINES, gap=GAPS[0]):
    """Return (drawing steps, lines over). Seven days, always, in order."""
    labels = _labels(boxes)
    ops, _y = OP.page_top(TITLE)
    _week(ops, boxes)
    days = _spans(boxes, lines)
    steps = _pitch([s for _w, _r, s in days], gap) + [0]
    y = FIRST_DAY
    low = y
    for (words, rules, span), label, step in zip(days, labels, steps):
        ops.append(("text", LEFT, y, OP.LABEL, label.upper(), "label"))
        for i, line in enumerate(words or ()):
            ops.append(("text", DAY_X, y - LEAD * i, BODY, line))
        for off in rules:
            ops.append(("rule", DAY_X, y - off, RIGHT, "line", 0.6))
        low = y - span
        y -= step
    OP.page_foot(ops, TOOL)
    return ops, OP.lines_over(low)


def _layout_fit(boxes):
    """Fit the page by giving up room between days first, then lines to
    write on in empty days (each keeps at least one). The person's words
    are never cut; if they still do not fit, the page is refused."""
    for lines in range(MOST_LINES, 0, -1):
        for gap in GAPS:
            ops, over = layout(boxes, lines, gap)
            if not over:
                return ops, over
    return ops, over


SPEC = {"title": TITLE, "stem": FILE_STEM, "fields": FIELDS, "layout": _layout_fit}


def main(argv, stdin, stdout, stderr):
    """argv: arguments without the program name. stdin: a binary stream."""
    return OP.main(argv, stdin, stdout, stderr, SPEC)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], sys.stdin.buffer, sys.stdout, sys.stderr))
