#!/usr/bin/env python3
"""Shared one page renderer for the Arkhelion plugins. Not run by itself.

A plugin's make_page.py loads this file by its path and gives it the page
title, the boxes the person may fill (with their limits), and a layout
function that turns the checked boxes into drawing steps. This file does the
rest, the same way for every plugin:

- check the input: names, kinds, lengths, characters that can be printed;
- word wrap that gives the person's text back exactly;
- the page frame, in the look of Arkhelion's printed pages (the ARKHELION
  wordmark, a serif title, quiet dividers, line icons, and a footer with
  arkhelion.ai and the free blank copy of the same page);
- a hand written PDF 1.4 writer that embeds its five fonts from fonts/
  beside this file (checked by SHA-256 when this file loads);
- a safe file writer that never replaces a file or follows a link;
- the command line entry point: input on standard input only.

The look follows the approved printed page on arkhelion.ai: ink #2A2723, ink-2 #57524A, white
paper, writing lines at 50% ink and dividers at 28% so both survive a
photocopy, Source Serif 4 Light headings, Source Sans 3 text and Geist Mono
for the wordmark only. The fonts are cut and renamed copies (fonts/OFL.txt).

What it never does, by design (each plugin's tests check each one):
- No network. It imports no networking or process module.
- No temp files, no logs, no extra files. The PDF is built in memory and
  written once. A failed write removes the partial file.
- No input in arguments. Arguments carry only the output folder.
- No echo. Corrections name the box and the item number, never the words.
- No rewording. Text is printed exactly as given. Text that is too long, or
  a character the page cannot print, is refused with a correction. Nothing
  is cut, replaced or moved to a second page.

Every Arkhelion plugin carries a byte for byte copy of this file and of
fonts/, made from one shared master copy, and each plugin's tests pin their
SHA-256. Change the master copy, never one plugin's copy.

Every piece of text is written as a hex string, so no input byte can appear
raw in the PDF. The fonts are read once, when this file loads, so making a
page opens no file but the one it writes.

Standard library only.
"""

import codecs
import hashlib
import json
import math
import os
import re
import stat
import sys
import zlib

# Load the codec now, so making a page opens no module files later.
codecs.lookup("cp1252")

WORDMARK = "ARKHELION"
READ_FIRST = "Please read this first. It is one page."
DISCLAIMER = "Not medical advice."
ATTRIBUTION = "Made by Arkhelion. An AI assistant enters the words you give it."
SITE = "arkhelion.ai"
TAGLINE = "Your life, connected."
MAX_INPUT_BYTES = 64 * 1024
MAX_FILES = 99

# FONTDATA BEGIN (generated from fonts/; do not edit)
FONTS = {
    'SerifD': {
        'file': 'ArkPageSerifDisplay-Light.ttf',
        'name': 'ArkPageSerifDisplay-Light',
        'sha256': '3db61ebba31a5e983b9d1597d58946055718e33a238fd2c3e6cd73a612ef3f9f',
        'bbox': [-171, -259, 899, 892],
        'ascent': 1036,
        'descent': -335,
        'cap': 670,
        'widths': (
            219, 270, 296, 517, 473, 802, 684, 155, 308, 308, 421, 509, 277, 295, 277, 290,
            473, 473, 473, 473, 473, 473, 473, 473, 473, 473, 277, 277, 509, 509, 509, 367,
            818, 626, 562, 604, 658, 559, 533, 640, 729, 329, 340, 622, 535, 848, 701, 663,
            538, 663, 621, 491, 572, 697, 627, 909, 610, 608, 515, 288, 290, 288, 507, 485,
            400, 472, 545, 448, 538, 462, 328, 484, 567, 277, 260, 510, 277, 838, 567, 504,
            546, 520, 389, 401, 308, 562, 479, 728, 471, 482, 425, 333, 282, 333, 509, 0,
            473, 0, 188, 0, 344, 750, 0, 0, 364, 0, 0, 270, 870, 0, 0, 0,
            0, 188, 188, 344, 344, 302, 485, 773, 400, 676, 0, 270, 816, 0, 0, 0,
            219, 270, 473, 473, 473, 473, 282, 473, 400, 758, 319, 452, 509, 295, 458, 400,
            307, 509, 327, 327, 400, 530, 597, 277, 400, 327, 342, 452, 774, 802, 774, 367,
            626, 626, 626, 626, 626, 626, 878, 604, 559, 559, 559, 559, 329, 329, 329, 329,
            658, 701, 663, 663, 663, 663, 663, 509, 663, 697, 697, 697, 697, 608, 550, 565,
            472, 472, 472, 472, 472, 472, 719, 448, 462, 462, 462, 462, 277, 277, 277, 277,
            504, 567, 504, 504, 504, 504, 504, 509, 504, 562, 562, 562, 562, 482, 537, 482,
        ),
    },
    'Serif': {
        'file': 'ArkPageSerif-Light.ttf',
        'name': 'ArkPageSerif-Light',
        'sha256': '676978e6904ed5b766ffce8bdf8c5a257376e4f09030cc5a7a304092a338ca20',
        'bbox': [-178, -254, 951, 895],
        'ascent': 1036,
        'descent': -335,
        'cap': 670,
        'widths': (
            241, 264, 313, 516, 492, 838, 712, 162, 321, 321, 441, 529, 298, 310, 298, 304,
            492, 492, 492, 492, 492, 492, 492, 492, 492, 492, 298, 298, 529, 529, 529, 381,
            822, 655, 604, 637, 706, 599, 576, 681, 787, 364, 361, 662, 573, 895, 731, 703,
            579, 703, 647, 512, 596, 731, 655, 961, 639, 632, 551, 305, 304, 305, 529, 509,
            400, 504, 576, 485, 570, 495, 352, 511, 603, 299, 277, 542, 299, 889, 602, 539,
            576, 549, 410, 427, 328, 594, 496, 761, 507, 498, 454, 346, 284, 346, 529, 0,
            492, 0, 209, 0, 377, 815, 0, 0, 287, 0, 0, 283, 917, 0, 0, 0,
            0, 209, 209, 377, 377, 302, 509, 808, 400, 712, 0, 283, 877, 0, 0, 0,
            241, 264, 492, 492, 493, 492, 284, 483, 400, 758, 336, 476, 529, 310, 458, 400,
            312, 529, 349, 349, 400, 568, 601, 298, 400, 349, 361, 476, 808, 838, 808, 381,
            655, 655, 655, 655, 655, 655, 906, 637, 599, 599, 599, 599, 364, 364, 364, 364,
            706, 731, 703, 703, 703, 703, 703, 529, 703, 731, 731, 731, 731, 632, 596, 577,
            504, 504, 504, 504, 504, 504, 784, 485, 495, 495, 495, 495, 299, 299, 299, 299,
            540, 602, 539, 539, 539, 539, 539, 529, 539, 594, 594, 594, 594, 498, 568, 498,
        ),
    },
    'Sans': {
        'file': 'ArkPageSans-Regular.ttf',
        'name': 'ArkPageSans-Regular',
        'sha256': '0b1f7a78aeacad2a9b9d48c4eea06efc2aba5070d1831dae4c0d442eeb721c9e',
        'bbox': [-177, -250, 883, 880],
        'ascent': 1024,
        'descent': -400,
        'cap': 660,
        'widths': (
            200, 289, 426, 497, 497, 824, 609, 249, 303, 303, 418, 497, 249, 311, 249, 350,
            497, 497, 497, 497, 497, 497, 497, 497, 497, 497, 249, 249, 497, 497, 497, 425,
            847, 543, 588, 571, 615, 527, 494, 617, 652, 263, 479, 579, 486, 727, 647, 664,
            566, 664, 569, 534, 536, 645, 515, 786, 513, 476, 539, 303, 350, 303, 497, 500,
            542, 504, 553, 456, 555, 496, 292, 504, 544, 246, 247, 495, 255, 829, 547, 542,
            555, 555, 347, 419, 338, 544, 467, 719, 446, 467, 425, 303, 241, 303, 497, 0,
            497, 0, 249, 0, 426, 948, 0, 0, 542, 0, 0, 271, 847, 0, 0, 0,
            0, 249, 249, 426, 426, 304, 480, 800, 542, 637, 0, 271, 839, 0, 0, 0,
            200, 289, 497, 497, 497, 497, 241, 497, 542, 744, 345, 429, 497, 311, 423, 542,
            331, 497, 367, 367, 542, 562, 560, 249, 542, 367, 365, 429, 781, 808, 796, 425,
            544, 544, 544, 544, 544, 544, 822, 571, 527, 527, 527, 527, 263, 263, 263, 263,
            639, 647, 664, 664, 664, 664, 664, 497, 664, 645, 645, 645, 645, 476, 583, 576,
            504, 504, 504, 504, 504, 504, 778, 456, 496, 496, 496, 496, 246, 246, 246, 246,
            544, 547, 542, 542, 542, 542, 542, 497, 542, 544, 544, 544, 544, 467, 555, 467,
        ),
    },
    'SansM': {
        'file': 'ArkPageSans-Medium.ttf',
        'name': 'ArkPageSans-Medium',
        'sha256': 'fe63c220c18edf56f3a4b055f577aeb3c1081f8f3ff9a48e77befcd25603aea8',
        'bbox': [-184, -250, 892, 884],
        'ascent': 1024,
        'descent': -400,
        'cap': 660,
        'widths': (
            200, 302, 455, 505, 505, 833, 624, 262, 314, 314, 428, 505, 262, 316, 262, 347,
            505, 505, 505, 505, 505, 505, 505, 505, 505, 505, 262, 262, 505, 505, 505, 435,
            861, 551, 592, 573, 620, 532, 502, 622, 657, 273, 487, 588, 494, 736, 652, 669,
            574, 669, 581, 539, 541, 650, 526, 793, 527, 489, 540, 314, 347, 314, 505, 500,
            546, 510, 558, 459, 559, 501, 304, 512, 551, 254, 255, 508, 263, 836, 553, 546,
            559, 559, 360, 425, 350, 550, 481, 734, 464, 481, 434, 314, 248, 314, 505, 0,
            505, 0, 262, 0, 455, 956, 0, 0, 546, 0, 0, 276, 853, 0, 0, 0,
            0, 262, 262, 455, 455, 315, 480, 800, 546, 649, 0, 276, 834, 0, 0, 0,
            200, 302, 505, 505, 505, 505, 248, 505, 546, 746, 349, 442, 505, 316, 433, 546,
            340, 505, 370, 370, 546, 570, 580, 262, 546, 370, 367, 442, 788, 818, 801, 435,
            551, 551, 551, 551, 551, 551, 828, 574, 532, 532, 532, 532, 273, 273, 273, 273,
            645, 651, 669, 669, 669, 669, 669, 505, 669, 650, 650, 650, 650, 488, 592, 590,
            510, 510, 510, 510, 510, 510, 779, 459, 501, 501, 501, 501, 254, 254, 254, 254,
            548, 553, 546, 546, 546, 546, 546, 505, 546, 550, 550, 550, 550, 481, 559, 481,
        ),
    },
    'Mono': {
        'file': 'ArkPageMono-Regular.ttf',
        'name': 'ArkPageMono-Regular',
        'sha256': '0d0987ebfcdd6d1cf4bd92f17fb63dac18e4314fc6124db3713fd210a1869cd6',
        'bbox': [26, -150, 574, 800],
        'ascent': 1005,
        'descent': -295,
        'cap': 710,
        'widths': (
            600, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
            0, 600, 0, 0, 0, 600, 0, 0, 600, 600, 0, 600, 600, 0, 600, 600,
            0, 0, 600, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
        ),
    },
}
# FONTDATA END

FONT_ORDER = ("SerifD", "Serif", "Sans", "SansM", "Mono")
FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")


def _read_font(info):
    """The font file's bytes, or None when it is missing or not the one
    whose widths are above. Read with os calls only, once, at load."""
    try:
        fd = os.open(os.path.join(FONT_DIR, info["file"]),
                     os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0))
    except OSError:
        return None
    try:
        chunks = []
        while True:
            b = os.read(fd, 65536)
            if not b:
                break
            chunks.append(b)
    finally:
        os.close(fd)
    data = b"".join(chunks)
    return data if hashlib.sha256(data).hexdigest() == info["sha256"] else None


FONT_BYTES = {k: _read_font(FONTS[k]) for k in FONT_ORDER}

# ---------------------------------------------------------------- look


def _over(alpha):
    """Ink at alpha, flattened on white paper, so print needs no transparency."""
    return tuple(round(1 + (c - 1) * alpha, 4) for c in INK)


INK = (0.1647, 0.1529, 0.1373)    # #2A2723
INK2 = (0.3412, 0.3216, 0.2902)   # #57524A
LINE = _over(0.50)                # writing lines
RULE = _over(0.28)                # dividers
TONES = {"ink": INK, "muted": INK2, "line": LINE, "rule": RULE}

# style: (font, colour, letter spacing in em)
STYLES = {
    "body": ("Sans", INK, 0.0),       # the person's words
    "strong": ("SansM", INK, 0.0),    # the one main thing, row names
    "muted": ("Sans", INK2, 0.0),     # hints and the read-first line
    "title": ("SerifD", INK, -0.022),
    "head": ("Serif", INK, 0.0),      # section headings
    "num": ("Serif", INK2, 0.0),      # numbers in the gutter
    "label": ("SansM", INK2, 0.14),   # small capitals labels and dividers
    "mark": ("Mono", INK, 0.26),      # the ARKHELION wordmark only
    "tag": ("Serif", INK, 0.0),       # the tagline
}

# Kept for older callers: the body font's widths.
WIDTHS = FONTS["Sans"]["widths"]

# Page geometry, in points. US Letter; the text area also fits inside A4.
PAGE_W, PAGE_H = 612, 792
LEFT, RIGHT = 54, 558
X = LEFT + 24          # content edge: icons and numbers sit in the gutter
MARK_Y = 730           # wordmark baseline
TITLE_Y = 694          # title baseline
TITLE_SIZE = 30
LEDE_Y = 670           # read-first line baseline
LEDE_SIZE = 12.5
LOWEST_LINE = 88       # no content below this baseline
FOOT_RULE = 74
FOOTER_Y = 59          # first footer line; the second is FOOTER_Y2
FOOTER_Y2 = 45
FOOT_SIZE = 9.5
BODY = 12              # the person's words; nothing they wrote is smaller
LEAD = 15              # distance between body lines
HEAD = 16              # section heading size
LABEL = 8.6
ICON = 14
WRITE_GAP = 22         # distance to each blank line left for writing by hand
GRAY = "line"          # older callers: the tone of a writing line

USAGE = (
    "Usage: python3 make_page.py --out-dir DIR < page.json\n"
    "The page details go in through standard input as one JSON object.\n"
)


class Refusal(Exception):
    """A plain correction for the person. Never carries their words."""


# ---------------------------------------------------------------- checking
#
# A box is (key, heading, kind, most items, limit):
#   "text":  one text; limit is the most characters.
#   "list":  a list of texts; limit is the most characters in each.
#   "pairs": a list of rows, each an object with fixed named parts; limit is
#            a tuple of (part key, part heading, most characters).


def _bad_char(text):
    """Position (from 1) of the first character this page cannot print: a
    control character, one outside WinAnsi, or one the fonts do not draw."""
    for i, ch in enumerate(text):
        if ch < " " or ch == "\x7f":
            return i + 1
        try:
            b = ch.encode("cp1252")[0]
        except UnicodeEncodeError:
            return i + 1
        if WIDTHS[b - 32] == 0:
            return i + 1
    return 0


def _check_text(text, where, most, problems):
    """True when the text can be printed as given; else add a correction."""
    pos = _bad_char(text)
    if pos:
        problems.append(
            "%s has a character this page cannot print, at character %d. "
            "Please use plain letters, numbers and common punctuation there, "
            "or put each line in its own item." % (where, pos)
        )
        return False
    if len(text) > most:
        extra = len(text) - most
        problems.append(
            "%s is %d character%s too long (the most is %d). Please shorten it."
            % (where, extra, "" if extra == 1 else "s", most)
        )
        return False
    return True


def _blank(text):
    return not text.strip(" \u00a0")


def _check_pairs(key, head, value, parts, problems):
    """Rows come back as tuples of texts, one per part, in part order. A part
    left out is the empty text. A row with nothing in it keeps its place, as
    an empty row to write on, and counts toward the most rows."""
    if not isinstance(value, list):
        problems.append("'%s' must be a list of rows." % head)
        return []
    names = [p[0] for p in parts]
    kept = []
    for n, row in enumerate(value, 1):
        if not isinstance(row, dict):
            problems.append(
                "'%s', row %d, must be an object with the boxes: %s." % (head, n, ", ".join(names))
            )
            continue
        if any(k not in names for k in row):
            problems.append(
                "'%s', row %d, has a box that is not one of: %s." % (head, n, ", ".join(names))
            )
            continue
        cells, ok = [], True
        for pkey, phead, most in parts:
            v = row.get(pkey)
            if v is None:
                cells.append("")
            elif not isinstance(v, str):
                problems.append("'%s', row %d, '%s' must be text." % (head, n, phead))
                ok = False
            elif _check_text(v, "'%s', row %d, '%s'" % (head, n, phead), most, problems):
                cells.append("" if _blank(v) else v)
            else:
                ok = False
        if ok:
            kept.append(tuple(cells))
    return kept


def check(data, fields):
    """Return (boxes, corrections). Boxes keep the exact text given."""
    keys = tuple(f[0] for f in fields)
    if not isinstance(data, dict):
        return {}, ["The page details must be one JSON object with named boxes."]
    problems = []
    unknown = [k for k in data if k not in keys]
    if unknown:
        problems.append(
            "The page has no box with %s of the names given. The boxes are: %s."
            % ("one" if len(unknown) == 1 else "some", ", ".join(keys))
        )
    boxes = {}
    for key, head, kind, most_items, limit in fields:
        value = data.get(key)
        if value is None:
            continue
        if kind == "pairs":
            kept = _check_pairs(key, head, value, limit, problems)
        else:
            if kind == "text":
                if not isinstance(value, str):
                    problems.append("'%s' must be text." % head)
                    continue
                items = [value]
            else:
                if isinstance(value, str):
                    value = [value]
                if not isinstance(value, list) or not all(
                    isinstance(v, str) or v is None for v in value
                ):
                    problems.append("'%s' must be a list of short texts." % head)
                    continue
                items = [v for v in value if v is not None]
            kept = []
            for n, text in enumerate(items, 1):
                where = "'%s', item %d," % (head, n) if kind == "list" else "'%s'" % head
                if _check_text(text, where, limit, problems) and not _blank(text):
                    kept.append(text)
        if len(kept) > most_items:
            problems.append(
                "'%s' has %d items. The most is %d. Please leave some out or put "
                "some together." % (head, len(kept), most_items)
            )
            continue
        if kept:
            boxes[key] = kept[0] if kind == "text" else kept
    return boxes, problems




# ---------------------------------------------------------------- layout


def _style(style):
    return STYLES[style or "body"]


def measure(text, size, style="body"):
    """Width of the text in points, letter spacing included (none after the
    last letter, so right aligned text ends on the margin)."""
    font, _c, track = _style(style)
    w = FONTS[font]["widths"]
    data = text.encode("cp1252")
    width = sum(w[b - 32] for b in data) * size / 1000.0
    if track and data:
        width += track * size * (len(data) - 1)
    return width


def wrap(text, size, width, style="body"):
    """Break text into lines that fit. Joining the lines gives the text back
    exactly: spaces stay at the end of the line they follow, and a word wider
    than a whole line is split between characters, never cut short."""
    lines = []
    cur = ""
    for tok in re.findall(r" +|[^ ]+", text):
        if tok[0] == " ":
            cur += tok
            continue
        if measure((cur + tok).rstrip(" "), size, style) <= width:
            cur += tok
            continue
        if cur.strip(" "):
            lines.append(cur)
            cur = ""
        while measure((cur + tok).rstrip(" "), size, style) > width:
            k = 1
            while k < len(tok) and measure(cur + tok[: k + 1], size, style) <= width:
                k += 1
            lines.append(cur + tok[:k])
            cur = ""
            tok = tok[k:]
        cur += tok
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- frame


def page_top(title, lede=READ_FIRST, corner=None):
    """Wordmark, title and the read-first line. corner, if given, is a short
    label (like "Date") with a line to write on, top right. Returns (steps,
    y of the read-first line)."""
    ops = [
        ("text", LEFT, MARK_Y, 10.5, WORDMARK, "mark"),
        ("text", LEFT, TITLE_Y, TITLE_SIZE, title, "title"),
        ("text", LEFT, LEDE_Y, LEDE_SIZE, lede, "muted"),
    ]
    if corner:
        word = corner.upper()
        x = RIGHT - 150
        ops.append(("text", x, MARK_Y, LABEL, word, "label"))
        ops.append(("rule", x + measure(word, LABEL, "label") + 8, MARK_Y - 1.5, RIGHT, "line", 0.6))
    return ops, LEDE_Y


def section(ops, y, icon, heading, size=HEAD, left=LEFT):
    """A section heading at baseline y: its icon in the gutter, the words at
    the content edge. left moves both, for a second column. Returns y."""
    if icon:
        ops.append(("icon", left, y + 11.5, ICON, icon, "muted"))
    ops.append(("text", left + (X - LEFT), y, size, heading, "head"))
    return y


def divider(ops, y, words):
    """A small capitals label with a quiet rule running to the margin."""
    word = words.upper()
    ops.append(("text", LEFT, y, LABEL, word, "label"))
    ops.append(("rule", LEFT + measure(word, LABEL, "label") + 10, y + 3, RIGHT, "rule", 0.6))
    return y


def page_foot(ops, tool=None):
    """The footer: a quiet rule, the disclaimer and attribution, where to
    find a free blank copy, the web address and the tagline. tool is the
    path of the matching free page on arkhelion.ai (like "tools/visit-page"),
    or None for the list of free pages."""
    ops.append(("rule", LEFT, FOOT_RULE, RIGHT, "rule", 0.6))
    ops.append(("text", LEFT, FOOTER_Y, FOOT_SIZE, DISCLAIMER + " " + ATTRIBUTION, "muted"))
    where = "%s/%s" % (SITE, tool or "tools")
    ops.append(("text", LEFT, FOOTER_Y2, FOOT_SIZE,
                ("Free blank copy to print: " if tool else "More free pages to print: ") + where, "muted"))
    ops.append(("text", RIGHT - measure(TAGLINE, 12, "tag"), FOOTER_Y2, 12, TAGLINE, "tag"))


def lines_over(lowest_baseline):
    """How many lines the content runs past the bottom margin (0 if none)."""
    if lowest_baseline >= LOWEST_LINE:
        return 0
    return int((LOWEST_LINE - lowest_baseline + LEAD - 1) // LEAD)


# ---------------------------------------------------------------- icons
#
# Line icons on a 24 unit grid, drawn at stroke 1.4 with round ends, in the
# hand of the site's own icons. A part is an SVG path (M L H V C A Z, upper
# or lower case), ("circle", cx, cy, r) or ("rect", x, y, w, h, r).

_SAY = "M4 5.5A1.5 1.5 0 0 1 5.5 4h13A1.5 1.5 0 0 1 20 5.5v9a1.5 1.5 0 0 1-1.5 1.5H10l-4 4v-4h-.5A1.5 1.5 0 0 1 4 14.5z"
ICONS = {
    "say": (_SAY, "M8 8.5h8M8 11.5h5"),
    "ask": (_SAY, "M10 8.3a2 2 0 1 1 2.8 1.8c-.5.2-.8.6-.8 1.1v.3", "M12 13.6v.1"),
    "time": ("M6 3v2M6 9v5M6 18v3", ("circle", 6, 7, 2), ("circle", 6, 16, 2), "M11 7h9M11 16h6"),
    "next": (("circle", 12, 12, 8.5), "M8 12h8", "M13 9l3 3-3 3"),
    "target": (("circle", 12, 12, 8.5), ("circle", 12, 12, 4.5), ("circle", 12, 12, 0.6)),
    "calendar": (("rect", 4, 5, 16, 15, 1.5), "M4 9.5h16M8 3v4M16 3v4"),
    "pill": ("M10.6 4.6a4.5 4.5 0 0 1 6.4 6.4l-6.4 6.4a4.5 4.5 0 0 1-6.4-6.4z", "M7.4 7.8l6.4 6.4"),
    "tried": ("M4 7l2 2 3.5-3.5M4 15l2 2 3.5-3.5", "M13 8h7M13 16h7"),
    "day": (("circle", 12, 12, 4), "M12 3v2M12 19v2M3 12h2M19 12h2M5.6 5.6l1.4 1.4M17 17l1.4 1.4M5.6 18.4L7 17M17 7l1.4-1.4"),
    "flag": ("M6 21V4", "M6 4h11l-2.5 4 2.5 4H6"),
    "person": (("circle", 12, 8, 3.5), "M5 20c.8-3.6 3.6-5.5 7-5.5s6.2 1.9 7 5.5"),
    "people": (("circle", 9, 8.5, 3), "M3.5 19c.7-3 2.8-4.6 5.5-4.6s4.8 1.6 5.5 4.6", ("circle", 16.5, 9.5, 2.5), "M16.5 14.4c2.2 0 3.8 1.3 4.3 3.8"),
    "phone": ("M6.5 4h2.8l1.3 3.6-1.9 1.4a11 11 0 0 0 6.3 6.3l1.4-1.9 3.6 1.3v2.8A1.5 1.5 0 0 1 18.5 19 14.5 14.5 0 0 1 5 5.5 1.5 1.5 0 0 1 6.5 4z",),
    "alert": ("M12 4l8.5 15h-17z", "M12 10v4", "M12 16.6v.1"),
    "heart": ("M12 19.5s-7.5-4.4-7.5-9.6A4.1 4.1 0 0 1 12 7.6a4.1 4.1 0 0 1 7.5 2.3c0 5.2-7.5 9.6-7.5 9.6z",),
    "body": (("circle", 12, 4.8, 1.8), "M7 9h10M12 9v5.5M12 14.5l-3 6M12 14.5l3 6"),
    "scale": ("M12 4v16M8 20h8", "M5 8h14", "M5 8l-2.5 5.5a2.6 2.6 0 0 0 5 0z", "M19 8l-2.5 5.5a2.6 2.6 0 0 0 5 0z"),
    "shield": ("M12 3.5l7 2.8v5.4c0 4.4-3 7.4-7 8.8-4-1.4-7-4.4-7-8.8V6.3z", "M9 12l2.2 2.2L15.5 10"),
    "doc": ("M7 3.5h7l4 4V20.5H7z", "M14 3.5v4h4", "M9.5 12h6M9.5 15.5h6"),
    "work": (("rect", 3.5, 7.5, 17, 12, 1.5), "M9 7.5V5h6v2.5", "M3.5 12.5h17"),
    "grid": (("rect", 4, 4, 16, 16, 1.5), "M4 9.5h16M4 14.5h16M9.5 4v16"),
    "book": ("M12 6.5c-2-1.4-4.8-1.8-7.5-1.4v13.4c2.7-.4 5.5 0 7.5 1.4", "M12 6.5c2-1.4 4.8-1.8 7.5-1.4v13.4c-2.7-.4-5.5 0-7.5 1.4", "M12 6.5v13.4"),
    "list": ("M4.5 6.5h.1M4.5 12h.1M4.5 17.5h.1", "M8.5 6.5h11M8.5 12h11M8.5 17.5h11"),
    "card": (("rect", 3, 6, 18, 12, 1.5), "M7 10v4M5 12h4", "M12.5 10.5h5M12.5 13.5h3.5"),
    "plus": (("circle", 12, 12, 8.5), "M12 8.5v7M8.5 12h7"),
    "note": ("M5 19h3.5L19 8.5 15.5 5 5 15.5z", "M13.5 7l3.5 3.5"),
}


def _arc(pts, x1, y1, rx, ry, phi, fa, fs, x2, y2):
    """SVG endpoint arc to cubic Bezier pieces, appended to pts."""
    if rx == 0 or ry == 0:
        pts.append(("l", x2, y2))
        return
    phi = math.radians(phi)
    cp, sp = math.cos(phi), math.sin(phi)
    dx, dy = (x1 - x2) / 2.0, (y1 - y2) / 2.0
    x1p, y1p = cp * dx + sp * dy, -sp * dx + cp * dy
    rx, ry = abs(rx), abs(ry)
    lam = x1p ** 2 / rx ** 2 + y1p ** 2 / ry ** 2
    if lam > 1:
        rx *= math.sqrt(lam)
        ry *= math.sqrt(lam)
    num = rx ** 2 * ry ** 2 - rx ** 2 * y1p ** 2 - ry ** 2 * x1p ** 2
    den = rx ** 2 * y1p ** 2 + ry ** 2 * x1p ** 2
    co = math.sqrt(max(0.0, num / den)) * (-1 if fa == fs else 1)
    cxp, cyp = co * rx * y1p / ry, -co * ry * x1p / rx
    cx = cp * cxp - sp * cyp + (x1 + x2) / 2.0
    cy = sp * cxp + cp * cyp + (y1 + y2) / 2.0

    def ang(ux, uy, vx, vy):
        return math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)

    t1 = ang(1, 0, (x1p - cxp) / rx, (y1p - cyp) / ry)
    dt = ang((x1p - cxp) / rx, (y1p - cyp) / ry, (-x1p - cxp) / rx, (-y1p - cyp) / ry)
    if not fs and dt > 0:
        dt -= 2 * math.pi
    if fs and dt < 0:
        dt += 2 * math.pi
    n = max(1, int(math.ceil(abs(dt) / (math.pi / 2) - 1e-9)))
    d = dt / n
    k = 4.0 / 3.0 * math.tan(d / 4)
    for s in range(n):
        a1, a2 = t1 + s * d, t1 + (s + 1) * d
        e1x, e1y = math.cos(a1), math.sin(a1)
        e2x, e2y = math.cos(a2), math.sin(a2)
        out = []
        for ex, ey in ((e1x - k * e1y, e1y + k * e1x), (e2x + k * e2y, e2y - k * e2x), (e2x, e2y)):
            ex, ey = ex * rx, ey * ry
            out += [cp * ex - sp * ey + cx, sp * ex + cp * ey + cy]
        pts.append(("c",) + tuple(out))


def _svg(d):
    """An SVG path to a list of ('m'|'l'|'c'|'h', numbers...) steps."""
    toks = re.findall(r"[MmLlHhVvAaCcSsZz]|-?(?:\d+\.?\d*|\.\d+)(?:e-?\d+)?", d)
    steps, i, cmd = [], 0, None
    x = y = sx = sy = 0.0
    while i < len(toks):
        if toks[i].isalpha():
            cmd = toks[i]
            i += 1
            if cmd in "Zz":
                steps.append(("h",))
                x, y = sx, sy
                continue
        def take(n):
            nonlocal i
            v = [float(t) for t in toks[i:i + n]]
            i += n
            return v

        if cmd in "Mm":
            nx, ny = take(2)
            if cmd == "m":
                nx, ny = nx + x, ny + y
            steps.append(("m", nx, ny))
            x, y, sx, sy = nx, ny, nx, ny
            cmd = "L" if cmd == "M" else "l"
        elif cmd in "Ll":
            nx, ny = take(2)
            if cmd == "l":
                nx, ny = nx + x, ny + y
            steps.append(("l", nx, ny))
            x, y = nx, ny
        elif cmd in "Hh":
            (nx,) = take(1)
            x = nx + (x if cmd == "h" else 0)
            steps.append(("l", x, y))
        elif cmd in "Vv":
            (ny,) = take(1)
            y = ny + (y if cmd == "v" else 0)
            steps.append(("l", x, y))
        elif cmd in "Cc":
            v = take(6)
            if cmd == "c":
                v = [v[k] + (x if k % 2 == 0 else y) for k in range(6)]
            steps.append(("c",) + tuple(v))
            x, y = v[4], v[5]
        elif cmd in "Ss":
            v = take(4)
            if cmd == "s":
                v = [v[k] + (x if k % 2 == 0 else y) for k in range(4)]
            last = steps[-1] if steps else None
            if last is not None and last[0] == "c":
                c1x, c1y = 2 * x - last[3], 2 * y - last[4]
            else:
                c1x, c1y = x, y
            steps.append(("c", c1x, c1y) + tuple(v))
            x, y = v[2], v[3]
        elif cmd in "Aa":
            rx, ry, ph, fa, fs, nx, ny = take(7)
            if cmd == "a":
                nx, ny = nx + x, ny + y
            _arc(steps, x, y, rx, ry, ph, int(fa), int(fs), nx, ny)
            x, y = nx, ny
        else:
            raise ValueError("bad icon path")
    return steps


def _circle(cx, cy, r):
    k = 0.5523 * r
    return [("m", cx + r, cy),
            ("c", cx + r, cy + k, cx + k, cy + r, cx, cy + r),
            ("c", cx - k, cy + r, cx - r, cy + k, cx - r, cy),
            ("c", cx - r, cy - k, cx - k, cy - r, cx, cy - r),
            ("c", cx + k, cy - r, cx + r, cy - k, cx + r, cy),
            ("h",)]


def _rrect(x, y, w, h, r):
    k = 0.5523 * r
    return [("m", x + r, y), ("l", x + w - r, y),
            ("c", x + w - r + k, y, x + w, y + r - k, x + w, y + r), ("l", x + w, y + h - r),
            ("c", x + w, y + h - r + k, x + w - r + k, y + h, x + w - r, y + h), ("l", x + r, y + h),
            ("c", x + r - k, y + h, x, y + h - r + k, x, y + h - r), ("l", x, y + r),
            ("c", x, y + r - k, x + r - k, y, x + r, y), ("h",)]


def _path_ops(steps):
    out = []
    for st in steps:
        if st[0] == "h":
            out.append("h")
        else:
            out.append(" ".join(_num(v) for v in st[1:]) + " " + st[0])
    return " ".join(out)


def icon_stream(x, top, size, name, tone):
    parts = ICONS[name]
    steps = []
    for part in parts:
        if isinstance(part, tuple):
            if part[0] == "circle":
                steps += _circle(*part[1:])
            else:
                steps += _rrect(*part[1:])
        else:
            steps += _svg(part)
    s = size / 24.0
    r, g, b = TONES[tone]
    return "q %s %s %s RG 1.4 w 1 J 1 j %s 0 0 %s %s %s cm %s S Q\n" % (
        _num(r), _num(g), _num(b), _num(s), _num(-s), _num(x), _num(top), _path_ops(steps))


# ---------------------------------------------------------------- PDF


def _num(x):
    s = "%.3f" % x
    s = s.rstrip("0").rstrip(".") if "." in s else s
    return "0" if s in ("-0", "") else s


def _rgb(tone):
    if isinstance(tone, str):
        return TONES[tone]
    return (tone, tone, tone)  # older callers: a gray level


def content_stream(ops):
    out = []
    for op in ops:
        kind = op[0]
        if kind == "text":
            x, y, size, s = op[1:5]
            style = op[5] if len(op) > 5 else "body"
            font, (r, g, b), track = _style(style)
            # Tc is part of the graphics state and outlives ET, so it is set
            # on every line, 0 included, or one line's tracking leaks into the next.
            tc = " %s Tc" % _num(track * size)
            out.append(
                "BT /%s %s Tf %s %s %s rg%s 1 0 0 1 %s %s Tm <%s> Tj ET\n"
                % (font, _num(size), _num(r), _num(g), _num(b), tc, _num(x), _num(y),
                   s.encode("cp1252").hex().upper())
            )
        elif kind == "rule":
            x1, y, x2, tone, width = op[1:6]
            r, g, b = _rgb(tone)
            out.append(
                "%s %s %s RG %s w %s %s m %s %s l S\n"
                % (_num(r), _num(g), _num(b), _num(width), _num(x1), _num(y), _num(x2), _num(y))
            )
        elif kind == "box":
            x, y, w, h, tone, width, radius = op[1:8]
            r, g, b = _rgb(tone)
            out.append("%s %s %s RG %s w %s S\n" % (
                _num(r), _num(g), _num(b), _num(width), _path_ops(_rrect(x, y, w, h, radius))))
        elif kind == "icon":
            x, top, size, name = op[1:5]
            out.append(icon_stream(x, top, size, name, op[5] if len(op) > 5 else "muted"))
        elif kind == "figure":
            # A larger line drawing from SVG path data (y down), such as a
            # body outline: ("figure", x, top, scale, (paths...), tone, stroke)
            # where stroke is the line width in points on the page.
            x, top, scale, parts, tone, stroke = op[1:7]
            steps = []
            for part in parts:
                if isinstance(part, tuple) and part and part[0] == "circle":
                    steps += _circle(*part[1:])
                elif isinstance(part, tuple):
                    steps += _rrect(*part[1:])
                else:
                    steps += _svg(part)
            r, g, b = _rgb(tone)
            out.append("q %s %s %s RG %s w 1 J 1 j %s 0 0 %s %s %s cm %s S Q\n" % (
                _num(r), _num(g), _num(b), _num(stroke / float(scale)), _num(scale), _num(-scale),
                _num(x), _num(top), _path_ops(steps)))
        else:
            raise ValueError("unknown drawing step")
    return "".join(out).encode("ascii")


def _fonts_used(ops):
    used = {"Sans"}
    for op in ops:
        if op[0] == "text":
            used.add(_style(op[5] if len(op) > 5 else "body")[0])
    return [k for k in FONT_ORDER if k in used]


def _pdf_str(s):
    return b"<" + s.encode("cp1252").hex().upper().encode("ascii") + b">"


def build_pdf(ops, title):
    """One page PDF 1.4: catalog, pages, page, three objects per font (font,
    descriptor, compressed font file), the content stream, then the info."""
    used = _fonts_used(ops)
    for key in used:
        if FONT_BYTES[key] is None:
            raise Refusal("This page maker is missing its font files, or they were changed. "
                          "Please install the plugin again.")
    stream = content_stream(ops)
    first_font = 4
    content_no = first_font + 3 * len(used)
    font_refs = " ".join("/%s %d 0 R" % (k, first_font + 3 * i) for i, k in enumerate(used))
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R /Lang (en-US) /ViewerPreferences << /DisplayDocTitle true >> >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %d %d] "
         b"/Resources << /Font << %s >> >> /Contents %d 0 R >>"
         % (PAGE_W, PAGE_H, font_refs.encode("ascii"), content_no)),
    ]
    for i, key in enumerate(used):
        info = FONTS[key]
        n = first_font + 3 * i
        widths = " ".join(str(w) for w in info["widths"])
        objects.append((
            "<< /Type /Font /Subtype /TrueType /BaseFont /%s /FirstChar 32 /LastChar 255 "
            "/Widths [%s] /Encoding /WinAnsiEncoding /FontDescriptor %d 0 R >>"
            % (info["name"], widths, n + 1)).encode("ascii"))
        objects.append((
            "<< /Type /FontDescriptor /FontName /%s /Flags 32 /FontBBox [%s] /ItalicAngle 0 "
            "/Ascent %d /Descent %d /CapHeight %d /StemV 80 /FontFile2 %d 0 R >>"
            % (info["name"], " ".join(str(v) for v in info["bbox"]), info["ascent"],
               info["descent"], info["cap"], n + 2)).encode("ascii"))
        raw = FONT_BYTES[key]
        packed = zlib.compress(raw, 9)
        objects.append(b"<< /Length %d /Length1 %d /Filter /FlateDecode >>\nstream\n"
                       % (len(packed), len(raw)) + packed + b"\nendstream")
    objects.append(b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"endstream")
    objects.append(b"<< /Title " + _pdf_str(title) + b" /Author (Arkhelion) /Creator (Arkhelion page maker, "
                   + SITE.encode("ascii") + b") >>")
    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = []
    for i, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += b"%d 0 obj\n" % i + body + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    for off in offsets:
        out += b"%010d 00000 n \n" % off
    out += (
        b"trailer\n<< /Size %d /Root 1 0 R /Info %d 0 R >>\nstartxref\n%d\n%%%%EOF\n"
        % (len(objects) + 1, len(objects), xref)
    )
    return bytes(out)


# ---------------------------------------------------------------- output


def write_output(out_dir, data, stem):
    """Write data as a new file inside out_dir and return its path.

    The folder must already exist and must not be a link. The file name is
    fixed (never taken from the page text), a file that is already there is
    never replaced, a link is never followed, and the file is readable by
    its owner only. A failed write removes the partial file."""
    try:
        st = os.lstat(out_dir)
    except OSError:
        raise Refusal("The output folder does not exist. Please give a folder that does.")
    if stat.S_ISLNK(st.st_mode):
        raise Refusal("The output folder is a link. Please give the real folder.")
    if not stat.S_ISDIR(st.st_mode):
        raise Refusal("The output folder is not a folder. Please give a folder.")
    nofollow = getattr(os, "O_NOFOLLOW", 0)
    cloexec = getattr(os, "O_CLOEXEC", 0)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | nofollow | cloexec | getattr(os, "O_BINARY", 0)
    use_dir_fd = os.open in os.supports_dir_fd and hasattr(os, "O_DIRECTORY")
    dfd = None
    if use_dir_fd:
        dfd = os.open(out_dir, os.O_RDONLY | os.O_DIRECTORY | nofollow | cloexec)
    try:
        for n in range(1, MAX_FILES + 1):
            name = stem + ("" if n == 1 else "-%d" % n) + ".pdf"
            try:
                if dfd is not None:
                    fd = os.open(name, flags, 0o600, dir_fd=dfd)
                else:
                    fd = os.open(os.path.join(out_dir, name), flags, 0o600)
            except FileExistsError:
                continue
            try:
                view = memoryview(data)
                while view:
                    view = view[os.write(fd, view):]
                os.fsync(fd)
            except BaseException:
                os.close(fd)
                if dfd is not None:
                    os.unlink(name, dir_fd=dfd)
                else:
                    os.unlink(os.path.join(out_dir, name))
                raise
            os.close(fd)
            return os.path.join(out_dir, name)
    finally:
        if dfd is not None:
            os.close(dfd)
    raise Refusal(
        "There are already %d pages with this name in the output folder. "
        "Please give another folder." % MAX_FILES
    )


# ---------------------------------------------------------------- main


def _no_dupes(pairs):
    seen = {}
    for k, v in pairs:
        if k in seen:
            raise Refusal("A box name is given twice. Please give each box once.")
        seen[k] = v
    return seen


def _out_dir(argv):
    if len(argv) == 1 and argv[0].startswith("--out-dir="):
        value = argv[0][len("--out-dir="):]
    elif len(argv) == 2 and argv[0] == "--out-dir":
        value = argv[1]
    else:
        return None
    return value or None


def main(argv, stdin, stdout, stderr, spec):
    """argv: arguments without the program name. stdin: a binary stream.
    spec: title, stem (the file name start), fields, and layout, a function
    from the checked boxes to (drawing steps, lines over)."""
    if argv in (["--help"], ["-h"]):
        stdout.write(USAGE)
        return 0
    out_dir = _out_dir(argv)
    if out_dir is None:
        stderr.write(
            "The only option is --out-dir DIR. The page details go in through "
            "standard input, never as arguments.\n" + USAGE
        )
        return 2
    try:
        isatty = getattr(stdin, "isatty", None)
        if isatty is not None and isatty():
            raise Refusal("Please pass the page details through standard input.")
        raw = stdin.read(MAX_INPUT_BYTES + 1)
        if len(raw) > MAX_INPUT_BYTES:
            raise Refusal("The page details are too large for one page.")
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            raise Refusal("The page details must be UTF-8 text.")
        if text.strip() == "":
            data = {}
        else:
            try:
                data = json.loads(text, object_pairs_hook=_no_dupes)
            except ValueError:
                raise Refusal("The page details must be one JSON object.")
        boxes, problems = check(data, spec["fields"])
        if problems:
            stderr.write("The page was not made. Please fix this, then try again:\n")
            for p in problems[:12]:
                stderr.write("- %s\n" % p)
            return 1
        ops, over = spec["layout"](boxes)
        if over:
            stderr.write(
                "The page was not made. This is more than one page can hold, by "
                "about %d line%s. Please make some items shorter or leave some out, "
                "then try again.\n" % (over, "" if over == 1 else "s")
            )
            return 1
        path = write_output(out_dir, build_pdf(ops, spec["title"]), spec["stem"])
    except Refusal as r:
        stderr.write("The page was not made. %s\n" % r)
        return 1
    except Exception:
        stderr.write("Something went wrong and the page was not made. Nothing was saved.\n")
        return 2
    stdout.write("Saved one page: %s\n" % path)
    return 0
