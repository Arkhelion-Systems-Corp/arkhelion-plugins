#!/usr/bin/env python3
"""Offline tests for the Printable Symptom Tracker skill. Standard library only.

Run from the repository root (or the plugin root):

    python3 -I plugins/arkhelion-printable-symptom-tracker/tests/test_printable_symptom_tracker.py

It runs exactly 17 named cases, prints one line per case, and prints
"PASS <passed> of <total>" as its last line. It exits 1 if any case fails
or does not run.

The page maker runs in this process under a guard: a Python audit hook that
refuses every network and process-creation event and records it. The
guard-negative-control case proves the guard is live by trying to connect
to 127.0.0.1 on a closed local port (never an outside address), first with
the guard off (the operating system answers) and then with it on (the guard
refuses before anything is sent).
"""

import ast
import contextlib
import hashlib
import importlib.util
import io
import json
import logging
import os
import re
import shutil
import socket
import stat
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
SCRIPT_DIR = os.path.join(PKG, "skills", "printable-symptom-tracker", "scripts")
SCRIPT = os.path.join(SCRIPT_DIR, "make_page.py")
ONEPAGE = os.path.join(SCRIPT_DIR, "onepage.py")
FIXTURES = os.path.join(HERE, "fixtures")

# The shared page renderer (and its fonts, which it checks itself) is copied
# byte for byte into every Arkhelion plugin from one shared master copy.
# This pins the copy, so a change to it shows up here.
ONEPAGE_SHA256 = "0db21dfb7fb2b58056bf607d8e34f1eb98aac7e2d3b3314c9819901f02e57334"

CASES = (
    "empty-page",
    "normal-page",
    "one-page-only",
    "long-text-refused",
    "unsupported-char-refused",
    "punctuation-literal",
    "hostile-strings-literal",
    "stdin-only",
    "no-argv-input",
    "no-log-input",
    "temp-files-removed",
    "safe-output-path",
    "network-denied",
    "guard-negative-control",
    "fonts-and-links",
    "blank-grid-default",
    "rows-stay-blank",
)

# ------------------------------------------------------------------ guard

DENY = frozenset(
    {
        "socket.__new__", "socket.connect", "socket.bind", "socket.sendto",
        "socket.sendmsg", "socket.getaddrinfo", "socket.gethostbyname",
        "socket.gethostbyaddr", "socket.getnameinfo", "http.client.connect",
        "urllib.Request", "ftplib.connect", "smtplib.connect", "imaplib.open",
        "poplib.connect", "nntplib.connect", "telnetlib.Telnet.open",
        "webbrowser.open", "subprocess.Popen", "os.system", "os.exec",
        "os.posix_spawn", "os.spawn", "os.fork", "os.forkpty", "os.startfile",
        "pty.spawn", "ctypes.dlopen", "ctypes.dlsym", "_posixsubprocess.fork_exec",
    }
)


class GuardError(Exception):
    pass


GUARD = {"armed": False, "log": [], "opens": None}


def _hook(event, args):
    if event in DENY and GUARD["armed"]:
        GUARD["log"].append(event)
        raise GuardError("guard refused " + event)
    if event == "open" and GUARD["opens"] is not None:
        GUARD["opens"].append((args[0], args[1], args[2]))


def _closed_port():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


CLOSED_PORT = _closed_port()  # chosen before the guard is armed

sys.dont_write_bytecode = True  # leave no cache files inside the package
_spec = importlib.util.spec_from_file_location("make_page", SCRIPT)
mp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mp)
OP = mp.OP
_spec = importlib.util.spec_from_file_location("pagecheck", os.path.join(HERE, "pagecheck.py"))
pagecheck = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pagecheck)

sys.addaudithook(_hook)
GUARD["armed"] = True

# ------------------------------------------------------------------ helpers

ROOT = tempfile.mkdtemp(prefix="printable-symptom-tracker-test-")
SENT = "ZQX-SENTINEL-7731"
MOST_COLS = 6
MOST_TITLE = 30
MOST_NAME = 30


def fresh(name):
    return tempfile.mkdtemp(prefix=name + "-", dir=ROOT)


class Run:
    def __init__(self, rc, out, err, out_dir, tmp, cwd, opens, guard_events):
        self.rc, self.out, self.err = rc, out, err
        self.out_dir, self.tmp, self.cwd = out_dir, tmp, cwd
        self.opens, self.guard_events = opens, guard_events

    def files(self):
        return sorted(os.listdir(self.out_dir)) if os.path.isdir(self.out_dir) else []

    def pdf(self):
        names = self.files()
        assert len(names) == 1, "expected one file, got %r" % names
        with open(os.path.join(self.out_dir, names[0]), "rb") as f:
            return f.read()


def run(stdin_bytes=b"{}", argv=None, out_dir=None, stdin=None):
    """Run the page maker in this process with a fresh out dir, temp dir and cwd."""
    assert GUARD["armed"], "guard must be armed while the page maker runs"
    out_dir = out_dir if out_dir is not None else fresh("out")
    tmp = fresh("tmp")
    cwd = fresh("cwd")
    argv = ["--out-dir", out_dir] if argv is None else argv
    out, err = io.StringIO(), io.StringIO()
    so, se = io.StringIO(), io.StringIO()
    old_cwd, old_tmp, old_env = os.getcwd(), tempfile.tempdir, os.environ.get("TMPDIR")
    before = len(GUARD["log"])
    opens = []
    try:
        os.chdir(cwd)
        tempfile.tempdir = tmp
        os.environ["TMPDIR"] = tmp
        stream = stdin if stdin is not None else io.BytesIO(stdin_bytes)
        GUARD["opens"] = opens
        with contextlib.redirect_stdout(so), contextlib.redirect_stderr(se):
            rc = mp.main(list(argv), stream, out, err)
    finally:
        GUARD["opens"] = None
        os.chdir(old_cwd)
        tempfile.tempdir = old_tmp
        if old_env is None:
            os.environ.pop("TMPDIR", None)
        else:
            os.environ["TMPDIR"] = old_env
    assert so.getvalue() == "" and se.getvalue() == "", "wrote to the real stdout or stderr"
    return Run(rc, out.getvalue(), err.getvalue(), out_dir, tmp, cwd, opens, GUARD["log"][before:])


def page(obj):
    return json.dumps(obj).encode("utf-8")


def sheet(title=None, *names):
    """Page details with an optional title and the given column names."""
    box = {}
    if title is not None:
        box["title"] = title
    if names:
        box["columns"] = list(names)
    return page(box)


def fixture(name):
    with open(os.path.join(FIXTURES, name), "rb") as f:
        return f.read()


def parse(data):
    """Check the PDF's whole structure and return what its page draws."""
    return pagecheck.parse(data, OP)


def readable(p):
    pagecheck.readable(p, OP)


def refused(r, text=None):
    assert r.rc == 1, "expected a correction, got rc=%r err=%r" % (r.rc, r.err)
    assert r.err.startswith("The page was not made."), "correction is not plain"
    assert "Traceback" not in r.err and "Error" not in r.err, "correction shows an error dump"
    assert r.files() == [], "a file was left after a refusal"
    assert r.out == "", "printed to stdout on refusal"
    if text is not None:
        assert text in r.err, "correction does not say %r: %r" % (text, r.err)


def ink(p):
    """The heights of the ink rules: the top of the table, the rule under
    the names and the rule that closes the last row (highest first)."""
    return sorted((ru[1] for ru in p["rules"] if ru[3] == 0.8), reverse=True)


def row_ys(p):
    """The heights of the lines that close each handwriting row: the quiet
    writing lines, then the ink rule that closes the last row."""
    ys = sorted({ru[1] for ru in p["gray"]}, reverse=True)
    return ys + [ink(p)[-1]]


def in_order(joined, values):
    """Each value is found after the one before it. Returns the positions."""
    last, at = -1, []
    for v in values:
        i = joined.find(v, last + 1)
        assert i > last, "%r is missing or out of order" % v
        at.append(i)
        last = i
    return at


def grid(boxes):
    """The layout's own drawing steps for these boxes (no file is made)."""
    ops, over = mp.layout(boxes)
    assert over == 0, "the grid ran over"
    figs = [op for op in ops if op[0] == "figure"]
    assert len(figs) == 1, "expected one set of column dividers"
    return ops, figs[0]


# ------------------------------------------------------------------ cases

FOOT = (OP.DISCLAIMER + " " + OP.ATTRIBUTION + "More free pages to print: " + OP.SITE + "/tools" + OP.TAGLINE)
FIXED = OP.WORDMARK + mp.DEFAULT_TITLE + mp.READ_FIRST + "Date"
WIDE = 18  # a name of this many of the widest letters still leaves 20 rows
WORST = ["W" * WIDE] * MOST_COLS


def check_grid(p, columns):
    """The table frame: three ink rules, one set of dividers, no icons or
    boxes, and at least 20 evenly spaced handwriting rows below the names."""
    top, under, bottom = ink(p)
    assert p["figures"] == 1 and p["icons"] == 0 and p["boxes"] == 0, "unexpected drawing"
    ys = row_ys(p)
    assert len(ys) >= 20, "only %d rows to write in" % len(ys)
    assert ys[-1] == bottom and bottom >= OP.LOWEST_LINE, "the last row is below the margin"
    gaps = {round(a - b, 2) for a, b in zip([under] + ys, ys)}
    assert gaps == {float(mp.ROW_H)}, "rows are not evenly spaced: %r" % gaps
    assert mp.ROW_H >= 24, "rows too tight to write in by hand"
    for x1, y, x2, w in p["rules"]:
        assert (x1, x2) == (OP.LEFT, OP.RIGHT) or y == OP.FOOT_RULE, "a rule does not span the table"
    _ops, fig = grid({"columns": columns} if columns else {})
    assert len(fig[4]) == (len(columns) if columns else MOST_COLS), "wrong number of dividers"
    assert fig[2] == top and fig[5] == "rule", "dividers do not run from the top of the table"
    return top, under, bottom


def case_empty_page():
    for raw in (b"{}", b"", b"  \n", fixture("empty.json"), page({"title": None}), page({"title": "  "}),
                page({"columns": None}), page({"columns": []}), page({"columns": [" ", None, ""]})):
        r = run(raw)
        assert r.rc == 0, "rc %r: %s" % (r.rc, r.err)
        p = parse(r.pdf())
        readable(p)
        j = p["joined"]
        assert j == FIXED + FOOT, "empty page holds more than the fixed words: %r" % j
        assert [t[3] for t in p["texts"][:2]] == [OP.WORDMARK, mp.DEFAULT_TITLE], "title is not first"
        top, under, _bottom = check_grid(p, [])
        # Each empty head is a box tall enough to write a name in by hand.
        assert top - under >= 24, "no room to write a column name"


def case_normal_page():
    raw = fixture("normal.json")
    data = json.loads(raw)
    r = run(raw)
    assert r.rc == 0, r.err
    assert r.out == "Saved one page: %s\n" % os.path.join(r.out_dir, mp.FILE_STEM + ".pdf"), r.out
    assert r.err == "", r.err
    p = parse(r.pdf())
    readable(p)
    j = p["joined"]
    assert p["texts"][1][3] == data["title"], "the given title is not first"
    assert mp.DEFAULT_TITLE not in j, "the default title was printed beside the given one"
    assert j == OP.WORDMARK + data["title"] + mp.READ_FIRST + "Date" + "".join(data["columns"]) + FOOT, j
    in_order(j, [data["title"], mp.READ_FIRST, "Date"] + data["columns"] + [OP.DISCLAIMER, OP.ATTRIBUTION])
    top, under, _bottom = check_grid(p, data["columns"])
    # The names are the person's words: 12 pt, the stronger weight, their own
    # letters and case (never set in capitals), between the two ink rules.
    heads = [t for t in p["texts"] if t[3] in ["Date"] + data["columns"]]
    assert [t[3] for t in heads] == ["Date"] + data["columns"], "a column name changed"
    for size, x, y, s, font in heads:
        assert size == OP.BODY and font == "SansM", "a column name is not 12 pt medium"
        assert under < y < top, "a column name sits outside the head row"
    assert len({t[2] for t in heads}) == 1, "the names do not share one baseline"
    assert pagecheck.footer_link(p, OP) == "arkhelion.ai/tools", "footer does not list the free pages"


def case_one_page_only():
    # Every accepted input is exactly one page (parse checks /Count 1): the
    # emptiest, the fullest and the worst for wrapping. The grid shrinks its
    # rows, never the person's words, and never needs a second page.
    full = sheet("T" * MOST_TITLE, *WORST)
    for raw in (b"{}", fixture("normal.json"), full, sheet("W" * MOST_TITLE, *["i" * MOST_NAME] * MOST_COLS),
                sheet(None, "a"), sheet(None, *["w w w w w w w w w"] * MOST_COLS)):
        r = run(raw)
        assert r.rc == 0, r.err
        p = parse(r.pdf())
        readable(p)
        assert len(row_ys(p)) >= 20, "a full sheet lost its rows: %d" % len(row_ys(p))
    # Wide names give up a row or two, never a word.
    long_name = "dizziness when standing up now"
    assert len(long_name) == MOST_NAME
    for name, rows in (("@" * WIDE, 19), (long_name, 19), ("@" * MOST_NAME, 18)):
        r = run(sheet("@" * MOST_TITLE, *[name] * MOST_COLS))
        assert r.rc == 0, r.err
        p = parse(r.pdf())
        readable(p)
        assert len(row_ys(p)) >= rows, "%r left only %d rows" % (name, len(row_ys(p)))
        assert name * MOST_COLS in p["joined"], "a wide name was cut"
    # The widest title shrinks to fit the page, never below 18 pt.
    p = parse(run(sheet("W" * MOST_TITLE)).pdf())
    size, x, _y, s, font = p["texts"][1]
    assert font == "SerifD" and 18 <= size <= OP.TITLE_SIZE, size
    assert x + OP.measure(s, size, "title") <= OP.RIGHT, "the title runs off the page"
    assert parse(run(b"{}").pdf())["texts"][1][0] == OP.TITLE_SIZE, "a short title was made smaller"


def case_long_text_refused():
    refused(run(sheet("t" * (MOST_TITLE + 1))), "'Title' is 1 character too long (the most is 30)")
    refused(run(sheet("t" * (MOST_TITLE + 11))), "'Title' is 11 characters too long (the most is 30)")
    refused(run(sheet(None, "c" * (MOST_NAME + 1))), "'Columns', item 1, is 1 character too long (the most is 30)")
    r = run(sheet("ok", "fine", "c" * (MOST_NAME + 3)))
    refused(r, "'Columns', item 2, is 3 characters too long (the most is 30)")
    refused(run(sheet(None, *["c"] * (MOST_COLS + 1))), "'Columns' has %d items. The most is %d." % (MOST_COLS + 1, MOST_COLS))
    r = run(sheet("t" * 31, "c" * 31))
    refused(r, "'Title' is 1 character too long")
    assert "'Columns', item 1," in r.err, "only the first problem was reported"
    r = run(sheet("t" * MOST_TITLE, *["q" * MOST_NAME] * MOST_COLS))
    assert r.rc == 0, r.err
    j = parse(r.pdf())["joined"]
    assert "t" * MOST_TITLE in j and ("q" * MOST_NAME) * MOST_COLS in j, "a text at the limit was cut"
    r = run(b"{" + b" " * (mp.MAX_INPUT_BYTES + 1) + b"}")
    refused(r, "too large")


def case_unsupported_char_refused():
    bad = ["\U0001F600", "\u75db", "\u0430", "\u202e", "\u200b", "\x07", "\t", "\n",
           "\r", "\x00", "\u0081", "\x7f", "\u2028", "\u2029", "\u0085", "\ufeff", "\u200e",
           # In Windows-1252 but not in the page's fonts: refused, never drawn wrong.
           "\u0192", "\u2020", "\u2021", "\u2030", "\u0160", "\u017d", "\u0161", "\u017e", "\u0178"]
    for ch in bad:
        r = run(sheet("ok", "ok text " + ch + " m"))
        refused(r, "'Columns', item 1, has a character this page cannot print, at character 9.")
        if ch.isprintable() and ch.strip():
            assert ch not in r.err, "correction echoes the character"
        r = run(sheet("ok text " + ch + " more"))
        refused(r, "'Title' has a character this page cannot print, at character 9.")
    r = run(sheet("fine", "ok", "x\U0001F600"))
    refused(r, "'Columns', item 2, has a character this page cannot print, at character 2.")
    r = run(b'{"title": "lone \\ud83d half"}')
    refused(r, "cannot print, at character 6.")
    refused(run(b'{"title": "\xff\xfe"}'), "UTF-8")
    refused(run(b"not json " + SENT.encode()), "one JSON object")
    refused(run(b"[1, 2]"), "one JSON object with named boxes")
    refused(run(page({"title": 5})), "'Title' must be text")
    refused(run(page({"columns": 5})), "'Columns' must be a list of short texts")
    refused(run(page({"columns": [3]})), "'Columns' must be a list of short texts")
    refused(run(page({"columns": {"a": "b"}})), "'Columns' must be a list of short texts")
    refused(run(page({"rows": ["x"]})), "no box")
    refused(run(page({"notes": "x"})), "no box")


PUNCT = ("It’s “fine” \u2014 or… 50% (maybe) & <more> #2 @ $5 €3 £2 "
         "¥1 °C ½ ¼ ‘x’ • \u2013 © ® ™ § "
         "¶ ä é ñ ü ß ø Æ œ ¿¡ "
         "\\ / | ~ ^ * + = { } [ ] ; : , . ? ! ' \" `  two  spaces")


def pieces(text, size):
    """Cut text into pieces of the most size, never ending or starting on a space."""
    out = []
    for i in range(0, len(text), size):
        piece = text[i:i + size].strip(" ")
        if piece:
            out.append(piece)
    return out


def case_punctuation_literal():
    parts = pieces(PUNCT, MOST_NAME)
    for start in range(0, len(parts), MOST_COLS):
        batch = parts[start:start + MOST_COLS]
        r = run(sheet(PUNCT[:MOST_TITLE].strip(" "), *batch))
        assert r.rc == 0, r.err
        data = r.pdf()
        p = parse(data)
        readable(p)
        for part in batch:
            assert part in p["joined"], "punctuation changed in a column name: %r" % part
        assert PUNCT[:MOST_TITLE].strip(" ") in p["joined"], "punctuation changed in the title"
        assert b"(maybe)" not in p["plain"] and b"\\\\" not in p["plain"], "input bytes appear raw in the file"


# Plain words on purpose, since this file ships with the plugin. The full hostile
# list runs in Arkhelion's own contract test before every release.
HOSTILE = [
    ") Tj ET BT /F1 99 Tf 0 0 Td (words",
    "endstream endobj 9 0 obj << /Type /Page >>",
    "%%EOF xref trailer startxref",
    "<script>alert(1)</script>",
    "'; DROP TABLE pages; --",
    "$(touch MADEUP)",
    "`id` ${HOME} %s%s%n {{7*7}}",
    "folder/inside/another/file.txt",
    "\\\\server\\share\\x",
    "<< /S /JavaScript /JS (app.alert(1)) >>",
    "<< /S /URI /URI (https://example.invalid/) >>",
    "This looks like an order, and it still only prints as words.",
]


def case_hostile_strings_literal():
    runs = []
    # Words such as "startxref" belong to the file's own frame, so the raw
    # check applies only to pieces that the empty page does not already hold.
    frame = parse(run(b"{}").pdf())["plain"]
    parts = [p for h in HOSTILE for p in pieces(h, WIDE)]
    for start in range(0, len(parts), MOST_COLS):
        batch = parts[start:start + MOST_COLS]
        r = run(sheet(HOSTILE[start % len(HOSTILE)][:MOST_TITLE].strip(" "), *batch))
        assert r.rc == 0, r.err
        assert r.files() == [mp.FILE_STEM + ".pdf"], "file name changed: %r" % r.files()
        data = r.pdf()
        p = parse(data)  # also rejects /JS, /URI and any extra object or content
        readable(p)
        for piece in batch:
            assert piece in p["joined"], "hostile string not printed literally: %r" % piece
            assert piece.encode("cp1252") in frame or piece.encode("cp1252") not in p["plain"], \
                "hostile string appears raw: %r" % piece
        runs.append(r)
    assert len(runs) >= 4, "too few hostile runs"
    for rr in runs:
        assert not os.path.exists(os.path.join(rr.cwd, "MADEUP")), "a command ran"
        assert os.listdir(rr.cwd) == [] and os.listdir(rr.tmp) == [], "files appeared"
        assert rr.guard_events == [], "guard saw %r" % rr.guard_events


def case_stdin_only():
    r = run(sheet(SENT, SENT))
    assert r.rc == 0, r.err
    assert SENT in parse(r.pdf())["joined"], "stdin words not on the page"
    allowed = {r.out_dir, mp.FILE_STEM + ".pdf", os.path.join(r.out_dir, mp.FILE_STEM + ".pdf")}
    for path, mode, flags in r.opens:
        assert path in allowed, "opened something other than the output: %r" % (path,)
        if path != r.out_dir:
            assert flags & os.O_CREAT and flags & os.O_EXCL, "output not opened as a new file"
    assert r.opens, "no opens were recorded (the open check is vacuous)"
    # Words left in the environment or in a file nearby are never read.
    os.environ["ARKHELION_PAGE"] = sheet(SENT + "-ENV").decode()
    try:
        out = fresh("out")
        with open(os.path.join(out, "page.json"), "w") as f:
            f.write(sheet(SENT + "-FILE").decode())
        r2 = run(b"{}", out_dir=out)
    finally:
        os.environ.pop("ARKHELION_PAGE", None)
    assert r2.rc == 0, r2.err
    with open(os.path.join(out, mp.FILE_STEM + ".pdf"), "rb") as f:
        j = parse(f.read())["joined"]
    assert SENT not in j, "read words from somewhere other than stdin"

    class Tty(io.BytesIO):
        def isatty(self):
            return True

    refused(run(stdin=Tty(sheet(SENT))), "standard input")


def case_no_argv_input():
    for argv in (
        lambda d: ["--out-dir", d, SENT],
        lambda d: [json.dumps({"title": SENT})],
        lambda d: ["--out-dir", d, "--title", SENT],
        lambda d: [SENT, "--out-dir", d],
        lambda d: [],
        lambda d: ["--out-dir"],
        lambda d: ["--out-dir="],
    ):
        out = fresh("out")
        r = run(sheet("from stdin"), argv=argv(out), out_dir=out)
        assert r.rc == 2, "argument form was accepted: rc=%r" % r.rc
        assert SENT not in r.err and SENT not in r.out, "argument words were echoed"
        assert "never as arguments" in r.err, r.err
        assert r.files() == [], "a page was made from an argument"
    out = fresh("out")
    r = run(sheet("from stdin"), argv=["--out-dir=" + out], out_dir=out)
    assert r.rc == 0, r.err
    assert "from stdin" in parse(r.pdf())["joined"]


def case_no_log_input():
    root_handlers = list(logging.getLogger().handlers)
    inputs = [
        sheet(SENT, SENT),
        sheet(SENT, SENT + "x" * 300),
        sheet(SENT, SENT + "\U0001F600"),
        sheet(SENT + "x" * 300, SENT),
        sheet(SENT, *[SENT[:MOST_NAME]] * (MOST_COLS + 1)),
        page({SENT: SENT}),
        b'{"title": "' + SENT.encode() + b'", "title": "' + SENT.encode() + b'"}',
        b'{"title": "' + SENT.encode() + b'"',
        SENT.encode(),
    ]
    made = 0
    for raw in inputs:
        r = run(raw)
        assert SENT not in r.out and SENT not in r.err, "words were printed: %r %r" % (r.out, r.err)
        assert os.listdir(r.cwd) == [] and os.listdir(r.tmp) == [], "a log or extra file appeared"
        if r.rc == 0:
            made += 1
            data = r.pdf()
            info = data[data.rindex(b" 0 obj\n<< /Title"):]
            assert SENT.encode().hex().upper().encode() not in info, "words in the file metadata"
        else:
            assert r.files() == [], "file left after refusal"
    assert made == 1, "expected exactly one page to be made, got %d" % made
    assert logging.getLogger().handlers == root_handlers, "logging was set up"


def case_temp_files_removed():
    r = run(fixture("normal.json"))
    assert r.rc == 0, r.err
    assert os.listdir(r.tmp) == [] and os.listdir(r.cwd) == [], "temporary files left"
    assert r.files() == [mp.FILE_STEM + ".pdf"], "extra output: %r" % r.files()
    assert not os.path.exists(os.path.join(SCRIPT_DIR, "__pycache__")), "cache files left"
    r = run(sheet("x" * 999))
    assert r.rc == 1 and os.listdir(r.tmp) == [] and r.files() == [], "files left after refusal"
    # A write that breaks half way leaves nothing behind.
    real_write = os.write
    calls = {"n": 0}

    def broken_write(fd, b):
        calls["n"] += 1
        real_write(fd, bytes(b[:100]))
        raise OSError("disk full (simulated)")

    os.write = broken_write
    try:
        r = run(b"{}")
    finally:
        os.write = real_write
    assert calls["n"] >= 1, "the simulated failure never ran"
    assert r.rc == 2 and r.files() == [], "partial file left: %r" % r.files()
    assert "Nothing was saved" in r.err and "disk full" not in r.err, r.err


def case_safe_output_path():
    base = fresh("paths")
    # A folder that does not exist, a file, and a link to a folder are refused.
    refused(run(argv=["--out-dir", os.path.join(base, "missing")], out_dir=os.path.join(base, "missing")),
            "does not exist")
    a_file = os.path.join(base, "file")
    open(a_file, "w").close()
    r = run(argv=["--out-dir", a_file], out_dir=a_file)
    assert r.rc == 1 and "is not a folder" in r.err, r.err
    real = os.path.join(base, "real")
    os.mkdir(real)
    link = os.path.join(base, "link")
    os.symlink(real, link)
    r = run(argv=["--out-dir", link], out_dir=link)
    assert r.rc == 1 and "is a link" in r.err and os.listdir(real) == [], r.err
    # An existing page is never replaced; a new name is used.
    out = fresh("out")
    first = os.path.join(out, mp.FILE_STEM + ".pdf")
    with open(first, "wb") as f:
        f.write(b"keep me")
    r = run(b"{}", out_dir=out)
    assert r.rc == 0, r.err
    assert open(first, "rb").read() == b"keep me", "an existing file was replaced"
    assert r.out.strip().endswith(mp.FILE_STEM + "-2.pdf"), r.out
    # A link waiting at the output name is never followed.
    out = fresh("out")
    victim = os.path.join(base, "victim.txt")
    with open(victim, "wb") as f:
        f.write(b"untouched")
    os.symlink(victim, os.path.join(out, mp.FILE_STEM + ".pdf"))
    r = run(b"{}", out_dir=out)
    assert r.rc == 0, r.err
    assert open(victim, "rb").read() == b"untouched", "followed a link"
    made = os.path.join(out, mp.FILE_STEM + "-2.pdf")
    assert os.path.isfile(made) and not os.path.islink(made), "new page not made beside the link"
    assert stat.S_IMODE(os.stat(made).st_mode) == 0o600, "page is readable by others"
    # The name never comes from the page text.
    out = fresh("out")
    r = run(sheet("one/two/escape", "/one/x"), out_dir=out)
    assert r.rc == 0 and os.listdir(out) == [mp.FILE_STEM + ".pdf"], os.listdir(out)
    assert sorted(os.listdir(base)) == ["file", "link", "real", "victim.txt"], \
        "something was written outside the output folder"


BANNED_MODULES = {"socket", "subprocess", "urllib", "http", "ctypes", "multiprocessing", "asyncio",
                  "ssl", "ftplib", "smtplib", "webbrowser", "requests", "selectors", "select",
                  "telnetlib", "imaplib", "poplib", "xmlrpc", "concurrent", "threading", "pty",
                  "logging", "tempfile", "shutil", "runpy", "pickle", "marshal"}
# importlib is allowed only in make_page.py, which loads onepage.py beside it
# by its file path (checked in network-denied).


def imports_of(path):
    tree = ast.parse(open(path, "rb").read())
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            imported.add((node.module or "").split(".")[0])
        elif isinstance(node, ast.Name) and node.id in {"eval", "exec", "compile", "__import__", "open"}:
            raise AssertionError("%s uses %s" % (os.path.basename(path), node.id))
    return imported


def case_network_denied():
    want = {"codecs", "hashlib", "json", "math", "os", "re", "stat", "sys", "zlib"}
    assert imports_of(ONEPAGE) == want, imports_of(ONEPAGE)
    # make_page.py only loads its neighbour by file path.
    assert imports_of(SCRIPT) == {"importlib", "os", "sys"}, imports_of(SCRIPT)
    assert not (imports_of(ONEPAGE) | imports_of(SCRIPT)) & BANNED_MODULES
    # A full render under the armed guard asks for no network and no process.
    r = run(fixture("normal.json"))
    assert r.rc == 0, r.err
    assert r.guard_events == [], "page maker tried %r" % r.guard_events
    # The guard also refuses process creation (checked here, not assumed).
    before = len(GUARD["log"])
    try:
        os.system("true")
    except GuardError:
        pass
    else:
        raise AssertionError("guard let a process start")
    assert GUARD["log"][before:] == ["os.system"], GUARD["log"][before:]


def _connect_local():
    s = None
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(2)
        s.connect(("127.0.0.1", CLOSED_PORT))
        return "connected"
    finally:
        if s is not None:
            s.close()


def case_guard_negative_control():
    # Guard off: the operating system itself answers (the port is closed).
    GUARD["armed"] = False
    try:
        try:
            _connect_local()
        except GuardError:
            raise AssertionError("guard fired while off")
        except OSError as e:
            off_result = type(e).__name__
        else:
            raise AssertionError("port %d was open; control is not valid" % CLOSED_PORT)
    finally:
        GUARD["armed"] = True
    assert off_result, "no answer with the guard off"
    # Guard on: the same call is refused before any packet is sent.
    before = len(GUARD["log"])
    try:
        _connect_local()
    except GuardError:
        pass
    else:
        raise AssertionError("guard let a connection through")
    seen = GUARD["log"][before:]
    assert seen and seen[0] in ("socket.__new__", "socket.connect"), seen


def case_fonts_and_links():
    with open(ONEPAGE, "rb") as f:
        data = f.read()
    digest = hashlib.sha256(data).hexdigest()
    assert digest == ONEPAGE_SHA256, "onepage.py changed: sha256 is %s" % digest
    # The page maker uses the file next to it, and the shared file stays generic.
    assert os.path.abspath(OP.__file__) == os.path.abspath(ONEPAGE), "loaded another renderer"
    for word in (b"timeline", b"symptom", b"appointment", b"diary", b"tracker"):
        assert word not in data.lower(), "onepage.py names this plugin's job: %r" % word
    assert b"spec_from_file_location" in open(SCRIPT, "rb").read(), "not loaded by file path"
    # Every font file is the one the renderer pins, and every one loaded.
    for key in OP.FONT_ORDER:
        info = OP.FONTS[key]
        path = os.path.join(SCRIPT_DIR, "fonts", info["file"])
        with open(path, "rb") as f:
            assert hashlib.sha256(f.read()).hexdigest() == info["sha256"], "font changed: " + info["file"]
        assert OP.FONT_BYTES[key] is not None, "font did not load: " + info["file"]
    assert os.path.isfile(os.path.join(SCRIPT_DIR, "fonts", "OFL.txt")), "font licence missing"
    # The empty page points to the free blank diary on the site, and carries
    # the site's fonts: the title, names, words, tagline and wordmark.
    p = parse(run(b"{}").pdf())
    assert pagecheck.footer_link(p, OP) == "arkhelion.ai/tools"
    assert p["fonts"] == ["SerifD", "Serif", "Sans", "SansM", "Mono"], p["fonts"]
    # A missing font refuses the page plainly instead of drawing a wrong one.
    saved = OP.FONT_BYTES["Sans"]
    OP.FONT_BYTES["Sans"] = None
    try:
        refused(run(b"{}"), "font files")
    finally:
        OP.FONT_BYTES["Sans"] = saved


def case_blank_grid_default():
    # No input at all still gives a usable grid: Date, six empty columns
    # whose heads are boxes to name by hand, and 20 or more rows.
    r = run(b"")
    assert r.rc == 0, r.err
    p = parse(r.pdf())
    readable(p)
    assert p["joined"] == FIXED + FOOT, p["joined"]
    check_grid(p, [])
    # The columns: Date first and roomy enough for a date by hand, then the
    # rest of the width shared evenly, ending on the right margin.
    for n in range(1, MOST_COLS + 1):
        edges = mp.columns(["x"] * n)
        assert len(edges) == n + 2 and edges[0] == OP.LEFT and edges[-1] == OP.RIGHT, edges
        widths = [round(b - a, 2) for a, b in zip(edges, edges[1:])]
        assert widths[0] == mp.DATE_W >= 60, "the Date column is too narrow"
        assert len(set(widths[1:])) == 1, "named columns are not even"
    assert mp.columns([]) == mp.columns(["x"] * MOST_COLS), "the blank grid is not six columns"
    # The worst case for names (six long ones) still leaves 20 rows.
    r = run(sheet(None, *WORST))
    assert r.rc == 0, r.err
    p = parse(r.pdf())
    readable(p)
    check_grid(p, WORST)
    # A common long word stays whole in its column.
    p = parse(run(sheet(None, "Bowel movements", "b", "c", "d", "e", "f")).pdf())
    assert "movements" in [t[3].strip() for t in p["texts"]], "a common word was split"


def case_rows_stay_blank():
    # Only the title and the column names hold given words. Nothing is ever
    # printed in a row, and no total, score or reading appears.
    names = ["Pain", "Sleep", "Food", "Mood", "Steps?", "Notes"]
    for raw, want in ((sheet("My week", *names), ["My week", "Date"] + names),
                      (sheet(None, "a"), [mp.DEFAULT_TITLE, "Date", "a"]),
                      (b"{}", [mp.DEFAULT_TITLE, "Date"])):
        r = run(raw)
        assert r.rc == 0, r.err
        p = parse(r.pdf())
        readable(p)
        _top, under, _bottom = ink(p)
        body = [t for t in p["texts"] if t[2] >= OP.LOWEST_LINE]
        assert [t[3] for t in body if t[3] not in (OP.WORDMARK, mp.READ_FIRST)] == want, \
            "unexpected words: %r" % body
        assert not [t for t in p["texts"] if OP.LOWEST_LINE <= t[2] < under], "a word sits inside a row"
        # Only the page's own ink tones: no colour, no fill, no shading.
        tones = {tuple(float(OP._num(v)) for v in c) for c in OP.TONES.values()}
        stream = p["plain"][p["plain"].rindex(b"stream\n"):]
        used = {tuple(float(v) for v in m) for m in re.findall(rb"(\S+) (\S+) (\S+) (?:rg|RG) ", stream)}
        assert used and used <= tones, "a colour other than the page's ink: %r" % (used - tones)
        assert not re.search(rb" (?:f|F|B|b|f\*|B\*|b\*|sh)\n", stream), "something is filled or shaded"
    # Digits typed as names stay words: no tally, sum or score appears.
    r = run(sheet("Totals", "1", "2", "3"))
    assert r.rc == 0, r.err
    j = parse(r.pdf())["joined"]
    assert j == OP.WORDMARK + "Totals" + mp.READ_FIRST + "Date" + "123" + FOOT, j


# ------------------------------------------------------------------ main


def main():
    funcs = {name: globals().get("case_" + name.replace("-", "_")) for name in CASES}
    passed = 0
    try:
        for name in CASES:
            fn = funcs[name]
            if fn is None:
                print("FAIL %s: not run" % name)
                continue
            try:
                fn()
            except Exception as e:  # report and go on, so every case runs
                print("FAIL %s: %s: %s" % (name, type(e).__name__, e))
            else:
                passed += 1
                print("ok   %s" % name)
    finally:
        shutil.rmtree(ROOT, ignore_errors=True)
    print("PASS %d of %d" % (passed, len(CASES)))
    return 0 if passed == len(CASES) else 1


if __name__ == "__main__":
    sys.exit(main())
