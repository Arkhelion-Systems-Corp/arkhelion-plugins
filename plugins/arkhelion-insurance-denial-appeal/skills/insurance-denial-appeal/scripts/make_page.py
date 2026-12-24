#!/usr/bin/env python3
"""Insurance Denial Page: lay the person's own words onto one PDF page.

How it is called (the only way):

    python3 make_page.py --out-dir DIR < page.json

It reads one JSON object from standard input, like
{"want": "...", "denied": "...", "dates": "...", "told": "...", "sent": "...",
"something_else": "..."}, checks it, and writes one PDF 1.4 page into DIR.
Every box is optional. It prints one line with the saved path, or a plain
correction, and nothing else.

This file holds only this page's layout. The checking, word wrap, the page
frame, the PDF writing (with its fonts) and the safe file writing are in
onepage.py beside it, shared by every Arkhelion plugin.

The page, top to bottom: what the person is asking for, framed and in a
stronger weight, because whoever reads the page (a reviewer, a phone agent,
a helper) should see the ask before the story; then the facts in their own
words (what was denied, key dates, what they were told, what they have
sent); a last place for "Something else I need to say"; and, under a
divider, blank labeled lines for the dates and numbers on the letter, to
write by hand. An empty box gets lines to write on; only that blank space
and the room between sections ever shrink to fit.

Each text prints exactly as typed. Nothing is argued, advised, filled in,
parsed, counted or compared. Member, claim, policy and reference numbers are
never taken: a run of six or more digits is refused, and the page has the
blank labeled lines for them instead.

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

TITLE = "Insurance Denial Page"
FILE_STEM = "insurance-denial-appeal"
TOOL = None  # no matching free blank page yet; the footer lists the free pages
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

MOST = 400  # most characters in one box
# Every box, in page order: (key, heading, kind, most items, most characters).
FIELDS = (
    ("want", "What I am asking for", "text", 1, MOST),
    ("denied", "What was denied", "text", 1, MOST),
    ("dates", "Key dates", "text", 1, MOST),
    ("told", "What I was told", "text", 1, MOST),
    ("sent", "What I have sent", "text", 1, MOST),
    ("something_else", "Something else I need to say", "text", 1, MOST),
)
FIELD_KEYS = tuple(f[0] for f in FIELDS)
ICONS = {
    "want": "flag",
    "denied": "doc",
    "dates": "calendar",
    "told": "say",
    "sent": "tried",
    "something_else": "plus",
}

# Written by hand only, never typed into the chat. The two dates come first:
# the plan's letter states its own deadline for an appeal, and nothing is
# worked out here; the person copies it from their letter.
HAND_HEAD = "Write these by hand, from your letter"
DATE_LABELS = ("Date the denial letter came", "Appeal due by (see your letter)")
NUMBER_LABELS = ("Member number", "Claim number", "Reference number")
HAND_LABELS = DATE_LABELS + NUMBER_LABELS

STRONG = 13      # what I am asking for
TOP_GAP = 6      # extra room under the read-first line
FIRST = 20       # heading baseline to its first line
GAPS = (30, 28, 26, 24, 22)   # last line of a section to the next heading, roomiest first
HAND_GAP = 26    # last line of the boxes to the hand-written divider
LABEL_DROP = 20  # divider to the first row of labels
WRITE_DROP = 24  # a label to its writing line
ROW_GAP = 22     # a writing line to the next row of labels
COL_GAP = 22     # space between columns of hand-written lines
FOOT_ROOM = 12   # the last hand-written line sits this far above the margin
# The hand-written block keeps one place, just above the footer, like the
# reference block of a form; the boxes above it may run down to BOXES_END.
HAND_Y = LOWEST_LINE + FOOT_ROOM + LABEL_DROP + 2 * WRITE_DROP + ROW_GAP
BOXES_END = HAND_Y + HAND_GAP

MOST_DIGITS = 5


# A whole date in the shapes people type from a letter: 04-20-2026,
# 4/20/2026, 2026-04-20 and April 14 2026 (with or without the comma). The
# year must be 19xx or 20xx, and no digit, or dash with a digit, may touch
# either end, so a longer number never passes as a date.
_MONTH = r"(?:0?[1-9]|1[0-2])"
_DAY = r"(?:0?[1-9]|[12][0-9]|3[01])"
_YEAR = r"(?:19|20)[0-9]{2}"
_NAMES = (r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?"
          r"|sept?(?:ember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)")
_DATE = OP.re.compile(
    r"(?<![0-9])(?<![0-9][-/])(?:"
    + _MONTH + "([-/])" + _DAY + r"\1" + _YEAR
    + "|" + _YEAR + "([-/])" + _MONTH + r"\2" + _DAY
    + r"|\b" + _NAMES + r"\.? " + _DAY + r"(?:st|nd|rd|th)?,? " + _YEAR
    + r")(?![0-9])(?![-/][0-9])", OP.re.IGNORECASE)


def _has_number(text):
    """True when the text holds a run of more than five digits, a single
    space or dash between two digits allowed (like 123 456 or 12-34-56).
    Whole dates are read as dates, not as numbers."""
    text = _DATE.sub("/", text)
    run = 0
    for i, ch in enumerate(text):
        if "0" <= ch <= "9":
            run += 1
            if run > MOST_DIGITS:
                return True
        elif (ch in " -" and run and i + 1 < len(text)
              and "0" <= text[i + 1] <= "9"):
            continue
        else:
            run = 0
    return False


def _blank(ops, y, n, x0=X):
    for _ in range(n):
        y -= OP.WRITE_GAP
        ops.append(("rule", x0, y, RIGHT, "line", 0.6))
    return y


def _hand_lines(ops, y):
    """The dates and numbers from the letter, as small labels over lines to
    write on by hand: the two dates in one row, the three numbers in the
    next. Returns the lowest line."""
    OP.divider(ops, y, HAND_HEAD)
    y -= LABEL_DROP
    for row in (DATE_LABELS, NUMBER_LABELS):
        n = len(row)
        width = (RIGHT - LEFT - COL_GAP * (n - 1)) / float(n)
        for i, label in enumerate(row):
            x0 = LEFT + i * (width + COL_GAP)
            ops.append(("text", x0, y, OP.LABEL, label.upper(), "label"))
            ops.append(("rule", x0, y - WRITE_DROP, x0 + width, "line", 0.6))
        y -= WRITE_DROP + ROW_GAP
    return y + ROW_GAP


def layout(boxes, blank=None, gap=GAPS[0], after=0):
    """Return (drawing steps, lines over). blank maps an empty box to how
    many lines it gets to write on by hand; after is how many lines follow
    the typed words in the last box, for notes from a call. Only this blank
    space and the room between sections ever change to fit."""
    blank = blank or {}
    ops, y = OP.page_top(TITLE)
    y -= TOP_GAP

    for key, head, _kind, _most, _chars in FIELDS:
        y -= gap + (8 if key == "want" else 0)
        value = boxes.get(key)

        if key == "want":
            # Framed and stronger: the first thing a reader's eye lands on.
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
            y -= 16  # clear of the frame before the next heading
            continue

        OP.section(ops, y, ICONS[key], head)
        if value is None:
            y = _blank(ops, y, blank.get(key, 2))
            continue
        y -= FIRST - LEAD
        for line in wrap(value, BODY, RIGHT - X):
            y -= LEAD
            ops.append(("text", X, y, BODY, line))
        if key == "something_else":
            y = _blank(ops, y, after)

    _hand_lines(ops, HAND_Y)
    OP.page_foot(ops, TOOL)
    # Lines over: how far the boxes run into the room kept for the block.
    return ops, OP.lines_over(y - (BOXES_END - LOWEST_LINE))


# Which empty boxes get more room first when the page has space to spare.
ROOM_ORDER = ("told", "denied", "sent", "dates", "something_else", "want")
KEEP_ONE = ("want", "something_else")  # these always keep a line to write on
MOST_BLANK = 4
MOST_AFTER = 2   # lines under typed words in the last box, when there is room


def _refuse_numbers(boxes):
    for key, head, _kind, _most, _chars in FIELDS:
        if key in boxes and _has_number(boxes[key]):
            raise OP.Refusal(
                "'%s' has digits that look like a member, claim, policy or account "
                "number. Please leave numbers out; this page has blank lines to write "
                "them by hand. Whole dates are fine, like April 14, 2026, 4/14/2026 "
                "or 04-14-2026." % head
            )


def _layout_fit(boxes):
    """Fit the page by giving up space in this order: room between sections,
    then blank lines in empty boxes (what I am asking for and "something
    else" always keep one). The person's own words are never cut; if they
    still do not fit, the page is refused.

    When there is room to spare, words typed in the last box get a line under
    them, then empty boxes get more a line at a time, most useful box first."""
    _refuse_numbers(boxes)
    empty = [k for k in ROOM_ORDER if k not in boxes]
    tries = []
    # Words typed in the last box keep a line under them, for notes from a
    # call, unless the page needs that room for typed words.
    for after in ((1, 0) if "something_else" in boxes else (0,)):
        for lines in (2, 1, 0):
            for gap in GAPS:
                tries.append(({k: max(lines, 1) if k in KEEP_ONE else lines for k in empty}, gap, after))
    for blank, gap, after in tries:
        ops, over = layout(boxes, blank, gap, after)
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
            trial = layout(boxes, blank, gap, after)
            if trial[1]:
                blank[key] -= 1
                continue
            ops, over = trial
            grown = True
    while after and after < MOST_AFTER:
        after += 1
        trial = layout(boxes, blank, gap, after)
        if trial[1]:
            break
        ops, over = trial
    return ops, over


SPEC = {"title": TITLE, "stem": FILE_STEM, "fields": FIELDS, "layout": _layout_fit}


def main(argv, stdin, stdout, stderr):
    """argv: arguments without the program name. stdin: a binary stream."""
    return OP.main(argv, stdin, stdout, stderr, SPEC)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], sys.stdin.buffer, sys.stdout, sys.stderr))
