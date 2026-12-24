#!/usr/bin/env python3
"""Offline tests for the Past Doctors List skill. Standard library only.

Run from the repository root (or the plugin root):

    python3 -I plugins/arkhelion-past-doctors-list/tests/test_past_doctors_list.py

It runs exactly 18 named cases, prints one line per case, and prints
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
SCRIPT_DIR = os.path.join(PKG, "skills", "past-doctors-list", "scripts")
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
    "renderer-copy-matches",
    "order-kept",
    "no-contact-details-asked",
    "fonts-and-links",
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

ROOT = tempfile.mkdtemp(prefix="past-doctors-list-test-")
SENT = "ZQX-SENTINEL-7731"
MOST_ROWS = 12
MOST_WHO = 40
MOST_WHEN = 40
MOST_NOTE = 100
SOMETHING_ELSE = "Something else I need to say"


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


def rows(*pairs):
    """Page details with one row per (when, note) pair; the who box stays empty."""
    return page({"rows": [{"when": d, "note": w} for d, w in pairs]})


def who_rows(*triples):
    """Page details with one row per (who, when, note) triple."""
    return page({"rows": [{"who": a, "when": b, "note": c} for a, b, c in triples]})


def fixture(name):
    with open(os.path.join(FIXTURES, name), "rb") as f:
        return f.read()


def parse(data):
    """Check the PDF's whole structure and return what its page draws."""
    return pagecheck.parse(data, OP)


def readable(p):
    pagecheck.readable(p, OP)


def footer_words():
    """Every text the footer draws, joined, as the page draws it."""
    ops = []
    OP.page_foot(ops, mp.TOOL)
    return "".join(op[4] for op in ops if op[0] == "text")


def refused(r, text=None):
    assert r.rc == 1, "expected a correction, got rc=%r err=%r" % (r.rc, r.err)
    assert r.err.startswith("The page was not made."), "correction is not plain"
    assert "Traceback" not in r.err and "Error" not in r.err, "correction shows an error dump"
    assert r.files() == [], "a file was left after a refusal"
    assert r.out == "", "printed to stdout on refusal"
    if text is not None:
        assert text in r.err, "correction does not say %r: %r" % (text, r.err)


def in_order(joined, values):
    """Each value is found after the one before it. Returns the positions."""
    last, at = -1, []
    for v in values:
        i = joined.find(v, last + 1)
        assert i > last, "%r is missing or out of order" % v
        at.append(i)
        last = i
    return at


# ------------------------------------------------------------------ cases


def case_empty_page():
    blank_row = {"who": "", "when": "", "note": "  "}
    for raw in (b"{}", b"", b"  \n", fixture("empty.json"), page({"rows": None}), page({"rows": []}),
                page({"rows": None, "something_else": ""}),
                page({"rows": [blank_row, {}, {"who": None, "when": None, "note": None}]})):
        r = run(raw)
        assert r.rc == 0, "rc %r: %s" % (r.rc, r.err)
        p = parse(r.pdf())
        readable(p)
        j = p["joined"]
        for want in (mp.TITLE, mp.READ_FIRST, mp.HEADING, "WHO", "WHEN", "NOTE", SOMETHING_ELSE,
                     mp.ATTRIBUTION, mp.DISCLAIMER):
            assert want in j, "empty page lacks %r" % want
        assert len(p["gray"]) >= 30, "empty page lacks lines to write on: %d" % len(p["gray"])
        assert [t[3] for t in p["texts"][:2]] == [OP.WORDMARK, mp.TITLE], "wordmark and title are not first"
        # "Something else" keeps a line to write on, below every row.
        se_y = next(t[2] for t in p["texts"] if t[3] == SOMETHING_ELSE)
        assert [g for g in p["gray"] if g[1] < se_y], "Something else has no line to write on"
        assert min(t[2] for t in p["texts"] if t[3] in ("WHO", "WHEN", "NOTE")) > max(
            g[1] for g in p["gray"] if g[1] > se_y), "a row is above the column labels"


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
    assert j.index(mp.READ_FIRST) < j.index(data["rows"][0]["who"]), "read-first line is not before the rows"
    values = []
    for row in data["rows"]:
        values += [v for v in (row.get("who", ""), row["when"], row["note"]) if v]
    values += [SOMETHING_ELSE, data["something_else"]]
    in_order(j, values)
    assert len(p["gray"]) >= 3, "no empty ruled rows after the given ones"
    # Who is in the stronger weight; when and note in the plain one.
    fonts = {t[3]: t[4] for t in p["texts"]}
    assert fonts["Dr Sample"] == "SansM" and fonts["03/2021"] == "Sans", "column weights changed"
    assert pagecheck.footer_link(p, OP) == "arkhelion.ai/tools", "footer does not point to the free pages"
    assert p["icons"] == 2, "a heading lost its icon"


def case_one_page_only():
    # Add one long row at a time. Every accepted page is exactly one page;
    # the first one that does not fit is refused, never split.
    long_what = ("word " * 40)[:MOST_NOTE - 1] + "."
    long_date = ("date " * 8)[:39] + "."
    accepted = refused_at = None
    for n in range(1, MOST_ROWS + 1):
        r = run(who_rows(*[(long_date, long_date, long_what)] * n))
        if r.rc == 0:
            p = parse(r.pdf())
            readable(p)
            accepted = n
        else:
            refused(r, "more than one page can hold")
            refused_at = n
            break
    assert accepted and refused_at == accepted + 1, "never reached the one page limit"
    # Normal and empty pages are one page too (parse checks /Count 1).
    for raw in (b"{}", fixture("normal.json")):
        parse(run(raw).pdf())


def case_long_text_refused():
    r = run(rows(("d" * 41, "ok")))
    refused(r, "'Rows', row 1, 'When' is 1 character too long (the most is 40)")
    r = run(rows(("ok", "w" * 111)))
    refused(r, "'Rows', row 1, 'Note' is 11 characters too long (the most is 100)")
    r = run(who_rows(("w" * 41, "ok", "ok")))
    refused(r, "'Rows', row 1, 'Who' is 1 character too long (the most is 40)")
    r = run(page({"something_else": "s" * 201}))
    refused(r, "'%s' is 1 character too long (the most is 200)" % SOMETHING_ELSE)
    r = run(rows(*[("d", "w")] * (MOST_ROWS + 1)))
    refused(r, "'Rows' has %d items. The most is %d." % (MOST_ROWS + 1, MOST_ROWS))
    r = run(rows(("ok", "fine"), ("d" * 41, "w" * 101)))
    refused(r, "'Rows', row 2, 'When'")
    assert "'Rows', row 2, 'Note'" in r.err, "only the first problem was reported"
    refused(run(who_rows(*[("w" * 40, "d" * 40, "w " * 49)] * MOST_ROWS)), "more than one page can hold")
    r = run(page({"rows": [{"who": "a" * 40, "when": "d" * 40, "note": "q" * 100}], "something_else": "e" * 200}))
    assert r.rc == 0, r.err
    j = parse(r.pdf())["joined"]
    for whole in ("a" * 40, "d" * 40, "q" * 100, "e" * 200):
        assert whole in j, "a text at the limit was cut"
    r = run(b"{" + b" " * (mp.MAX_INPUT_BYTES + 1) + b"}")
    refused(r, "too large")


# Characters the page cannot print. The last nine are in Windows-1252 but
# not in the page's fonts, so they are refused too.
BAD = ["\U0001F600", "\u75db", "\u0430", "\u202e", "\u200b", "\x07", "\t", "\n",
       "\r", "\x00", "\u0081", "\x7f", "\u2028", "\ufeff",
       "\u0192", "\u2020", "\u2021", "\u2030", "\u0160", "\u017d", "\u0161", "\u017e", "\u0178"]


def case_unsupported_char_refused():
    for ch in BAD:
        r = run(rows(("ok", "ok text " + ch + " more")))
        refused(r, "'Rows', row 1, 'Note' has a character this page cannot print, at character 9.")
        if ch.isprintable() and ch.strip():
            assert ch not in r.err, "correction echoes the character"
        r = run(rows(("ok text " + ch + " more", "ok")))
        refused(r, "'Rows', row 1, 'When' has a character this page cannot print, at character 9.")
        r = run(who_rows(("ok text " + ch + " more", "ok", "ok")))
        refused(r, "'Rows', row 1, 'Who' has a character this page cannot print, at character 9.")
        r = run(page({"something_else": "ok text " + ch + " more"}))
        refused(r, "'%s' has a character this page cannot print, at character 9." % SOMETHING_ELSE)
    r = run(rows(("fine", "ok"), ("x\U0001F600", "ok")))
    refused(r, "'Rows', row 2, 'When' has a character this page cannot print, at character 2.")
    r = run(b'{"rows": [{"when": "lone \\ud83d half", "note": "x"}]}')
    refused(r, "cannot print, at character 6.")
    refused(run(b'{"rows": [{"note": "\xff\xfe"}]}'), "UTF-8")
    refused(run(b"not json " + SENT.encode()), "one JSON object")
    refused(run(b"[1, 2]"), "one JSON object with named boxes")
    refused(run(page({"rows": [3]})), "'Rows', row 1, must be an object")
    refused(run(page({"rows": "text"})), "'Rows' must be a list of rows")
    refused(run(page({"rows": [{"when": 2026, "note": "x"}]})), "'Rows', row 1, 'When' must be text")
    refused(run(page({"rows": [{"when": "x", "note": "y", "date": "z"}]})), "'Rows', row 1, has a box")
    refused(run(page({"something_else": ["x"]})), "'%s' must be text" % SOMETHING_ELSE)
    refused(run(page({"notes": "x"})), "no box")


PUNCT = ("It\u2019s \u201cfine\u201d \u2014 or\u2026 50% (maybe) & <more> #2 @ $5 \u20ac3 \u00a32 "
         "\u00a51 \u00b0C \u00bd \u00bc \u2018x\u2019 \u2022 \u2013 \u00a9 \u00ae \u2122 \u00a7 "
         "\u00b6 \u00e4 \u00e9 \u00f1 \u00fc \u00df \u00f8 \u00c6 \u0153 \u00bf\u00a1 "
         "\\ / | ~ ^ * + = { } [ ] ; : , . ? ! ' \" `  two  spaces")


def case_punctuation_literal():
    parts = [PUNCT[i:i + 40] for i in range(0, len(PUNCT), 40)][:6]
    r = run(rows(("p", PUNCT[:MOST_NOTE]), *[(part, "ok") for part in parts]))
    assert r.rc == 0, r.err
    data = r.pdf()
    p = parse(data)
    readable(p)
    for part in parts:
        assert part in p["joined"], "punctuation changed in a when: %r" % part
    assert PUNCT[:MOST_NOTE] in p["joined"], "punctuation changed in the words"
    assert b"(maybe)" not in p["plain"] and b"\\\\" not in p["plain"], "input bytes appear raw in the file"
    r = run(page({"rows": [{"who": part, "when": "w", "note": "ok"} for part in parts],
                  "something_else": PUNCT[:200]}))
    assert r.rc == 0, r.err
    j = parse(r.pdf())["joined"]
    for part in parts:
        assert part in j, "punctuation changed in a who: %r" % part
    assert PUNCT[:200] in j, "punctuation changed in Something else"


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
    short = [h for h in HOSTILE if len(h) <= 40][:6]
    r = run(rows(*[("when", h) for h in HOSTILE[:6]]))
    assert r.rc == 0, r.err
    assert r.files() == [mp.FILE_STEM + ".pdf"], "file name changed: %r" % r.files()
    p = parse(r.pdf())  # also rejects /JS, /URI and any extra object or content
    readable(p)
    for h in HOSTILE[:6]:
        assert h in p["joined"], "hostile string not printed literally: %r" % h
        assert h.encode("cp1252") not in p["plain"], "hostile string appears raw: %r" % h
    r2 = run(page({"rows": [{"when": "when", "note": h} for h in HOSTILE[6:]], "something_else": HOSTILE[0]}))
    assert r2.rc == 0, r2.err
    p2 = parse(r2.pdf())
    for h in HOSTILE[6:] + HOSTILE[:1]:
        assert h in p2["joined"], "hostile string not printed literally: %r" % h
        assert h.encode("cp1252") not in p2["plain"], "hostile string appears raw: %r" % h
    r3 = run(who_rows(*[(h, h, "x") for h in short]))
    assert r3.rc == 0, r3.err
    p3 = parse(r3.pdf())
    for h in short:
        assert h in p3["joined"], "hostile who or when not printed literally: %r" % h
        assert h.encode("cp1252") not in p3["plain"], "hostile who or when appears raw: %r" % h
    for rr in (r, r2, r3):
        assert not os.path.exists(os.path.join(rr.cwd, "MADEUP")), "a command ran"
        assert os.listdir(rr.cwd) == [] and os.listdir(rr.tmp) == [], "files appeared"
        assert rr.guard_events == [], "guard saw %r" % rr.guard_events


def case_stdin_only():
    r = run(rows(("when", SENT)))
    assert r.rc == 0, r.err
    assert SENT in parse(r.pdf())["joined"], "stdin words not on the page"
    allowed = {r.out_dir, mp.FILE_STEM + ".pdf", os.path.join(r.out_dir, mp.FILE_STEM + ".pdf")}
    for path, mode, flags in r.opens:
        assert path in allowed, "opened something other than the output: %r" % (path,)
        if path != r.out_dir:
            assert flags & os.O_CREAT and flags & os.O_EXCL, "output not opened as a new file"
    assert r.opens, "no opens were recorded (the open check is vacuous)"
    # Words left in the environment or in a file nearby are never read.
    os.environ["ARKHELION_PAGE"] = rows(("when", SENT + "-ENV")).decode()
    try:
        out = fresh("out")
        with open(os.path.join(out, "page.json"), "w") as f:
            f.write(rows(("when", SENT + "-FILE")).decode())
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

    refused(run(stdin=Tty(rows(("when", SENT)))), "standard input")


def case_no_argv_input():
    for argv in (
        lambda d: ["--out-dir", d, SENT],
        lambda d: [json.dumps({"rows": [{"note": SENT}]})],
        lambda d: ["--out-dir", d, "--rows", SENT],
        lambda d: [SENT, "--out-dir", d],
        lambda d: [],
        lambda d: ["--out-dir"],
        lambda d: ["--out-dir="],
    ):
        out = fresh("out")
        r = run(rows(("when", "from stdin")), argv=argv(out), out_dir=out)
        assert r.rc == 2, "argument form was accepted: rc=%r" % r.rc
        assert SENT not in r.err and SENT not in r.out, "argument words were echoed"
        assert "never as arguments" in r.err, r.err
        assert r.files() == [], "a page was made from an argument"
    out = fresh("out")
    r = run(rows(("when", "from stdin")), argv=["--out-dir=" + out], out_dir=out)
    assert r.rc == 0, r.err
    assert "from stdin" in parse(r.pdf())["joined"]


def case_no_log_input():
    root_handlers = list(logging.getLogger().handlers)
    inputs = [
        rows((SENT, SENT)),
        rows((SENT, SENT + "x" * 300)),
        who_rows((SENT, SENT, SENT)),
        rows((SENT, SENT + "\U0001F600")),
        rows(*[(SENT + " d" * 5, SENT + " " + "x " * 95)] * MOST_ROWS),
        rows(*[(SENT, "x")] * (MOST_ROWS + 1)),
        page({"something_else": SENT + "s" * 300}),
        page({SENT: SENT}),
        b'{"rows": [{"note": "' + SENT.encode() + b'"}], "rows": [{"note": "' + SENT.encode() + b'"}]}',
        b'{"rows": [{"note": "' + SENT.encode() + b'"}',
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
    assert made == 2, "expected exactly two pages to be made, got %d" % made
    assert logging.getLogger().handlers == root_handlers, "logging was set up"


def case_temp_files_removed():
    r = run(fixture("normal.json"))
    assert r.rc == 0, r.err
    assert os.listdir(r.tmp) == [] and os.listdir(r.cwd) == [], "temporary files left"
    assert r.files() == [mp.FILE_STEM + ".pdf"], "extra output: %r" % r.files()
    assert not os.path.exists(os.path.join(SCRIPT_DIR, "__pycache__")), "cache files left"
    r = run(rows(("when", "x" * 999)))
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
    r = run(rows(("one/two/escape", "/one/x")), out_dir=out)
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


def case_renderer_copy_matches():
    with open(ONEPAGE, "rb") as f:
        data = f.read()
    # The page maker uses the file next to it, and the shared file stays generic.
    assert os.path.abspath(OP.__file__) == os.path.abspath(ONEPAGE), "loaded another renderer"
    for word in (b"timeline", b"symptom", b"appointment", b"diary", b"doctors"):
        assert word not in data.lower(), "onepage.py names this plugin's job: %r" % word
    assert b"spec_from_file_location" in open(SCRIPT, "rb").read(), "not loaded by file path"


def case_order_kept():
    # Rows out of order stay out of order; nothing is sorted or regrouped.
    given = [("2021", "WHAT-FIRST"), ("2019", "WHAT-SECOND"), ("spring 2019?", "WHAT-THIRD"),
             ("03/2021", "WHAT-FOURTH"), ("2020", "WHAT-FIFTH"), ("yesterday", "WHAT-SIXTH"),
             ("2018", "WHAT-SEVENTH")]
    assert [d for d, _w in given] != sorted(d for d, _w in given), "the sample must be out of order"
    r = run(rows(*given))
    assert r.rc == 0, r.err
    p = parse(r.pdf())
    readable(p)
    values = [v for pair in given for v in pair]
    in_order(p["joined"], values)
    # Each row sits below the one before it on the page.
    ys = []
    for _d, w in given:
        ys.append(next(t[2] for t in p["texts"] if t[3] == w))
    assert ys == sorted(ys, reverse=True) and len(set(ys)) == len(ys), "rows are not top to bottom in order"
    # The same rows the other way make a different page, so order is input, not logic.
    flipped = run(rows(*reversed(given)))
    assert flipped.rc == 0, flipped.err
    assert parse(flipped.pdf())["joined"] != p["joined"], "page ignores the order given"
    # Who, when and note come out in that order along each row, exactly as typed.
    people = [("Dr Zed", "last", "ZNOTE"), ("a nurse", "first", "ANOTE"), ("Dr Moe", "", "MNOTE"),
              ("", "2019", "NO-WHO"), ("Clinic B", "March", "")]
    r = run(who_rows(*people))
    assert r.rc == 0, r.err
    p = parse(r.pdf())
    readable(p)
    j = p["joined"]
    body = "".join(a + b + c for a, b, c in people)
    assert body in j, "row text is not exactly what was given: %r" % j
    want = (OP.WORDMARK + mp.TITLE + mp.READ_FIRST + mp.HEADING + "WHOWHENNOTE" + body
            + SOMETHING_ELSE + footer_words())
    assert j == want, "extra words on the page: %r" % j
    # A row with nothing in it keeps its place: an empty row to write on
    # between the two around it, never dropped, and blank rows count toward
    # the most rows.
    for blank in ({"who": "", "when": "", "note": "  "}, {}, {"who": None, "when": None, "note": None}):
        r = run(page({"rows": [{"who": "b-who", "note": "B"}, blank, {"who": "a-who", "note": "A"}]}))
        assert r.rc == 0, r.err
        p = parse(r.pdf())
        readable(p)
        yb = next(t[2] for t in p["texts"] if t[3] == "B")
        ya = next(t[2] for t in p["texts"] if t[3] == "A")
        between = [g for g in p["gray"] if g[0] == mp.WHO_X and ya < g[1] < yb]
        assert len(between) == 1, "blank row %r lost its place: %d lines between" % (blank, len(between))
    r = run(page({"rows": [{}] * (MOST_ROWS + 1)}))
    assert r.rc != 0 and "The most is %d" % MOST_ROWS in r.err + r.out, "too many blank rows were not refused"
    # Blank rows follow the given ones, to write on by hand.
    r = run(who_rows(("Dr A", "2020", "n")))
    p = parse(r.pdf())
    assert len(p["gray"]) >= 3 * 10, "too few blank rows follow"


def case_no_contact_details_asked():
    skill = os.path.join(PKG, "skills", "past-doctors-list", "SKILL.md")
    with open(skill, encoding="utf-8") as f:
        text = f.read()
    words = re.compile(r"\b(address|addresses|phone|telephone|email|e-mail|mobile|fax|contact|reach)\b", re.I)
    # A refusal, and it must come before the first contact word: a bare "no"
    # or a trailing "if they do not mind" is not a refusal.
    refusal = re.compile(r"\b(never|do not|don't|leave (?:them |it )?out|without)\b", re.I)
    flat = re.sub(r"\s+", " ", text)
    # A quoted line (what Claude says to the person) never names one. Read
    # across line breaks: a prompt that wraps would shift the quote pairs.
    for quoted in re.findall(r'["\u201c]([^"\u201c\u201d]+)["\u201d]', flat):
        assert not words.search(quoted), "SKILL.md asks the person for contact details: %r" % quoted
    # Any sentence that names one says "never", "not" or "leave out" about it.
    # A sentence also ends after a closing quote, so a quoted question does not
    # borrow the next sentence's "never".
    sentences = re.split(r"(?<=[.!?:;]) |(?<=[.!?:;][\"'\u201d\u2019]) ", flat)
    found = 0
    for sentence in sentences:
        if words.search(sentence):
            found += 1
            no = refusal.search(sentence)
            assert no and no.start() < words.search(sentence).start(), \
                "SKILL.md names contact details without refusing them first: %r" % sentence
    assert found >= 1, "SKILL.md never says it does not ask for contact details (the check is vacuous)"
    # The page itself has no box for them either.
    assert mp.FIELD_KEYS == ("rows", "something_else"), mp.FIELD_KEYS
    assert [p[0] for p in mp.FIELDS[0][4]] == ["who", "when", "note"], mp.FIELDS[0][4]
    r = run(who_rows(("Dr A", "2020", "n")))
    j = parse(r.pdf())["joined"]
    for word in ("Address", "ADDRESS", "Phone", "PHONE", "Email", "EMAIL", "Contact", "CONTACT"):
        assert word not in j, "the page has a %s heading" % word


def case_fonts_and_links():
    with open(ONEPAGE, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    assert digest == ONEPAGE_SHA256, "onepage.py changed: sha256 is %s" % digest
    # Every font file is the one the renderer pins, and every one loaded.
    for key in OP.FONT_ORDER:
        info = OP.FONTS[key]
        path = os.path.join(SCRIPT_DIR, "fonts", info["file"])
        with open(path, "rb") as f:
            assert hashlib.sha256(f.read()).hexdigest() == info["sha256"], "font changed: " + info["file"]
        assert OP.FONT_BYTES[key] is not None, "font did not load: " + info["file"]
    assert os.path.isfile(os.path.join(SCRIPT_DIR, "fonts", "OFL.txt")), "font licence missing"
    # There is no matching free page yet, so the footer points to the list of
    # free pages; and the page carries the site's fonts: the title, headings,
    # words, labels and wordmark.
    assert mp.TOOL is None, mp.TOOL
    p = parse(run(b"{}").pdf())
    assert pagecheck.footer_link(p, OP) == "arkhelion.ai/tools"
    assert "More free pages to print" in p["joined"], "footer does not offer the free pages"
    assert p["fonts"] == ["SerifD", "Serif", "Sans", "SansM", "Mono"], p["fonts"]
    assert p["icons"] == 2, "a heading lost its icon"
    # A missing font refuses the page plainly instead of drawing a wrong one.
    saved = OP.FONT_BYTES["Sans"]
    OP.FONT_BYTES["Sans"] = None
    try:
        refused(run(b"{}"), "font files")
    finally:
        OP.FONT_BYTES["Sans"] = saved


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
