#!/usr/bin/env python3
"""Offline tests for the Weekly Symptom Journal skill. Standard library only.

Run from the repository root (or the plugin root):

    python3 -I plugins/arkhelion-weekly-symptom-journal/tests/test_weekly_symptom_journal.py

It runs exactly 17 named cases, prints one line per case, and prints
"PASS <passed> of <total>" as its last line. It exits 1 if any case fails
or does not run.

The renderer runs in this process under a guard: a Python audit hook that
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
SCRIPT_DIR = os.path.join(PKG, "skills", "weekly-symptom-journal", "scripts")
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
    "seven-days-always",
    "no-summary-text",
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

ROOT = tempfile.mkdtemp(prefix="weekly-symptom-journal-test-")
SENT = "ZQX-SENTINEL-7731"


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
    """Run the renderer in this process with a fresh out dir, temp dir and cwd."""
    assert GUARD["armed"], "guard must be armed while the renderer runs"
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


def parse(data):
    """Check the PDF's whole structure and return what its page draws."""
    return pagecheck.parse(data, OP)


def readable(p):
    pagecheck.readable(p, OP)


BOX_KEYS = tuple("day_%d" % n for n in range(1, 8))
BOX_HEADS = tuple("Day %d" % n for n in range(1, 8))
BOX_LIMITS = (280,) * 7
WEEKDAYS = ("MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY")
NUMBERED = tuple("DAY %d" % n for n in range(1, 8))
WEEK_LABEL = "WEEK OF"


def fixture(name):
    with open(os.path.join(FIXTURES, name), "rb") as f:
        return f.read()


def fill(*texts):
    """Page details with the texts placed in the days in order."""
    return page({k: t for k, t in zip(BOX_KEYS, texts)})


def one(text):
    return page({BOX_KEYS[0]: text})


def spread(texts):
    """Page details that put each text in its own day, a page at a time."""
    n = len(BOX_KEYS)
    return [fill(*texts[i:i + n]) for i in range(0, len(texts), n)]


def foot():
    return (OP.DISCLAIMER + " " + OP.ATTRIBUTION + "Free blank copy to print: " + OP.SITE + "/"
            + mp.TOOL + OP.TAGLINE)


def given(v):
    return v if isinstance(v, str) and v.strip(" \u00a0") else ""


def expected(data, labels=WEEKDAYS):
    """Every text the page should draw, in drawing order, and nothing else."""
    s = OP.WORDMARK + mp.TITLE + mp.READ_FIRST + WEEK_LABEL + given(data.get("week_of"))
    for label, key in zip(labels, BOX_KEYS):
        s += label + given(data.get(key))
    return s + foot()


def day_labels(p):
    """(y, text) of the seven day labels, top to bottom."""
    names = set(WEEKDAYS) | set(NUMBERED)
    out = [(y, s) for size, x, y, s, font in p["texts"] if font == "SansM" and s in names]
    for size, x, y, s, font in p["texts"]:
        if s in names:
            assert x == OP.LEFT and size == OP.LABEL, "a day label is out of place"
    return out


def refused(r, text=None):
    assert r.rc == 1, "expected a correction, got rc=%r err=%r" % (r.rc, r.err)
    assert r.err.startswith("The page was not made."), "correction is not plain"
    assert "Traceback" not in r.err and "Error" not in r.err, "correction shows an error dump"
    assert r.files() == [], "a file was left after a refusal"
    assert r.out == "", "printed to stdout on refusal"
    if text is not None:
        assert text in r.err, "correction does not say %r: %r" % (text, r.err)


# ------------------------------------------------------------------ cases


def case_empty_page():
    for raw in (b"{}", b"", b"  \n", fixture("empty.json"), page({"week_of": None}), page({"day_1": "   "}),
                page({k: None for k in mp.FIELD_KEYS}), page({k: "  " for k in BOX_KEYS})):
        r = run(raw)
        assert r.rc == 0, "rc %r: %s" % (r.rc, r.err)
        p = parse(r.pdf())
        readable(p)
        assert p["joined"] == expected({}), p["joined"]
        # Three lines to write on in each day, and one for the week's date.
        assert len(p["gray"]) == 7 * mp.MOST_LINES + 1, "empty page lacks writing lines: %d" % len(p["gray"])
        assert [t[3] for t in p["texts"][:2]] == [OP.WORDMARK, mp.TITLE], "wordmark and title are not first"
        assert p["boxes"] == 0 and p["icons"] == 0 and p["figures"] == 0, "unexpected drawing"


def case_normal_page():
    raw = fixture("normal.json")
    data = json.loads(raw)
    r = run(raw)
    assert r.rc == 0, r.err
    assert r.out == "Saved one page: %s\n" % os.path.join(r.out_dir, mp.FILE_STEM + ".pdf"), r.out
    assert r.err == "", r.err
    p = parse(r.pdf())
    readable(p)
    assert p["joined"] == expected(data), p["joined"]
    assert p["joined"].index(mp.READ_FIRST) < p["joined"].index(data["day_1"]), "read-first is not before the days"
    filled = [k for k in BOX_KEYS if given(data.get(k))]
    assert 0 < len(filled) < 7, "the sample must leave some day empty"
    # An empty day keeps all its lines; a short day keeps the ones under its words.
    want = mp.MOST_LINES * (7 - len(filled)) + (mp.MOST_LINES - 1) * len(filled)
    assert len(p["gray"]) == want, "writing lines: %d, want %d" % (len(p["gray"]), want)
    assert pagecheck.footer_link(p, OP) == "arkhelion.ai/" + mp.TOOL, "footer does not point to the free page"
    # The person's words are in the body font, at the body size.
    for size, x, y, s, font in p["texts"]:
        if s in [data[k] for k in filled]:
            assert font == "Sans" and size == OP.BODY and x == mp.DAY_X, "a day's words are out of place"


def case_one_page_only():
    # Fill the days one long text at a time. Every accepted page is exactly
    # one page; the first that does not fit is refused, never split or cut.
    long_day = "W" * 280
    accepted = refused_at = None
    for n in range(1, 8):
        r = run(fill(*[long_day] * n))
        if r.rc == 0:
            p = parse(r.pdf())
            readable(p)
            assert p["joined"].count(long_day[:40]) >= n, "a long day was cut"
            # Room goes first, then lines; every empty day keeps one line.
            assert len(p["gray"]) >= (7 - n) + 1, "an empty day lost its last line"
            accepted = n
        else:
            refused(r, "more than one page can hold")
            refused_at = n
            break
    assert accepted and refused_at == accepted + 1, "never reached the one page limit"
    refused(run(fill(*[long_day] * 7)), "more than one page can hold")
    # A week of long, ordinary entries fits.
    for text in ("q" * 280, ("word " * 56)[:279] + "."):
        r = run(fill(*[text] * 7))
        assert r.rc == 0, r.err
        p = parse(r.pdf())
        readable(p)
        assert p["joined"] == expected({k: text for k in BOX_KEYS}), "a long week was changed"
    # One very long day takes the room it needs from the empty days.
    r = run(fill("ok", "ok", long_day))
    assert r.rc == 0, r.err
    readable(parse(r.pdf()))
    for raw in (b"{}", fixture("normal.json")):
        parse(run(raw).pdf())  # one page (parse checks /Count 1)


def case_long_text_refused():
    refused(run(one("d" * 281)), "'Day 1' is 1 character too long (the most is 280)")
    refused(run(fill("ok", "w" * 291)), "'Day 2' is 11 characters too long (the most is 280)")
    refused(run(page({"week_of": "w" * 31})), "'Week of' is 1 character too long (the most is 30)")
    refused(run(page({"day_names": "n" * 13})), "'Day names' is 1 character too long (the most is 12)")
    r = run(fill("d" * 281, "ok", "w" * 281))
    refused(r, "'Day 1'")
    assert "'Day 3'" in r.err, "only the first problem was reported"
    r = run(page({"week_of": "q" * 30, "day_1": "q" * 280}))
    assert r.rc == 0, r.err
    j = parse(r.pdf())["joined"]
    assert "q" * 30 in j and "q" * 280 in j, "a text at the limit was cut"
    refused(run(b"{" + b" " * (mp.MAX_INPUT_BYTES + 1) + b"}"), "too large")


def case_unsupported_char_refused():
    # The last nine are in Windows-1252 but not in the page's fonts.
    bad = ["\U0001F600", "\u75db", "\u0430", "\u202e", "\u200b", "\x07", "\t", "\n",
           "\r", "\x00", "\u0081", "\x7f", "\u2028", "\ufeff",
           "\u0192", "\u2020", "\u2021", "\u2030", "\u0160", "\u017d", "\u0161", "\u017e", "\u0178"]
    for ch in bad:
        r = run(one("ok text " + ch + " more"))
        refused(r, "'%s' has a character this page cannot print, at character 9." % BOX_HEADS[0])
        if ch.isprintable() and ch.strip():
            assert ch not in r.err, "correction echoes the character"
    r = run(fill("fine", "x\U0001F600"))
    refused(r, "'%s' has a character this page cannot print, at character 2." % BOX_HEADS[1])
    r = run(page({"week_of": "wk \u0160"}))
    refused(r, "'Week of' has a character this page cannot print, at character 4.")
    r = run(('{"%s": "lone \\ud83d half"}' % BOX_KEYS[0]).encode())
    refused(r, "cannot print, at character 6.")
    refused(run(('{"%s": "\xff\xfe"}' % BOX_KEYS[0]).encode("latin-1")), "UTF-8")
    refused(run(b"not json " + SENT.encode()), "one JSON object")
    refused(run(b"[1, 2]"), "one JSON object with named boxes")
    refused(run(page({BOX_KEYS[0]: 3})), "'%s' must be text" % BOX_HEADS[0])
    refused(run(page({BOX_KEYS[0]: ["x"]})), "'%s' must be text" % BOX_HEADS[0])
    refused(run(page({"notes": "x"})), "no box")
    refused(run(page({BOX_KEYS[0]: "x", "when": "z"})), "no box")


PUNCT = ("It\u2019s \u201cfine\u201d \u2014 or\u2026 50% (maybe) & <more> #2 @ $5 \u20ac3 \u00a32 "
         "\u00a51 \u00b0C \u00bd \u00bc \u2018x\u2019 \u2022 \u2013 \u00a9 \u00ae \u2122 \u00a7 "
         "\u00b6 \u00e4 \u00e9 \u00f1 \u00fc \u00df \u00f8 \u00c6 \u0153 \u00bf\u00a1 "
         "\\ / | ~ ^ * + = { } [ ] ; : , . ? ! ' \" `  two  spaces")


def case_punctuation_literal():
    parts = [PUNCT[i:i + 60] for i in range(0, len(PUNCT), 60)][:len(BOX_KEYS)]
    r = run(fill(*parts))
    assert r.rc == 0, r.err
    p = parse(r.pdf())
    readable(p)
    for part in parts:
        assert part in p["joined"], "punctuation changed: %r" % part
    assert b"(maybe)" not in p["plain"] and b"\\\\" not in p["plain"], "input bytes appear raw in the file"
    r = run(fill(PUNCT[:280]))
    assert r.rc == 0 and PUNCT[:280] in parse(r.pdf())["joined"], "a whole day of punctuation changed"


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
    groups = [HOSTILE[i:i + len(BOX_KEYS)] for i in range(0, len(HOSTILE), len(BOX_KEYS))]
    for raw, group in zip(spread(HOSTILE), groups):
        r = run(raw)
        assert r.rc == 0, r.err
        assert r.files() == [mp.FILE_STEM + ".pdf"], "file name changed: %r" % r.files()
        p = parse(r.pdf())  # also rejects /JS, /URI and any extra object or content
        readable(p)
        for h in group:
            assert h in p["joined"], "hostile string not printed literally: %r" % h
            assert h.encode("cp1252") not in p["plain"], "hostile string appears raw: %r" % h
        runs.append(r)
    assert len(runs) == len(groups), "a hostile page was not made"
    for rr in runs:
        assert not os.path.exists(os.path.join(rr.cwd, "MADEUP")), "a command ran"
        assert os.listdir(rr.cwd) == [] and os.listdir(rr.tmp) == [], "files appeared"
        assert rr.guard_events == [], "guard saw %r" % rr.guard_events


def case_stdin_only():
    r = run(one(SENT))
    assert r.rc == 0, r.err
    assert SENT in parse(r.pdf())["joined"], "stdin words not on the page"
    allowed = {r.out_dir, mp.FILE_STEM + ".pdf", os.path.join(r.out_dir, mp.FILE_STEM + ".pdf")}
    for path, mode, flags in r.opens:
        assert path in allowed, "opened something other than the output: %r" % (path,)
        if path != r.out_dir:
            assert flags & os.O_CREAT and flags & os.O_EXCL, "output not opened as a new file"
    assert r.opens, "no opens were recorded (the open check is vacuous)"
    # Words left in the environment or in a file nearby are never read.
    os.environ["ARKHELION_PAGE"] = one(SENT + "-ENV").decode()
    try:
        out = fresh("out")
        with open(os.path.join(out, "page.json"), "w") as f:
            f.write(one(SENT + "-FILE").decode())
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

    refused(run(stdin=Tty(one(SENT))), "standard input")


def case_no_argv_input():
    for argv in (
        lambda d: ["--out-dir", d, SENT],
        lambda d: [json.dumps({BOX_KEYS[0]: SENT})],
        lambda d: ["--out-dir", d, "--" + BOX_KEYS[0], SENT],
        lambda d: [SENT, "--out-dir", d],
        lambda d: [],
        lambda d: ["--out-dir"],
        lambda d: ["--out-dir="],
    ):
        out = fresh("out")
        r = run(one("from stdin"), argv=argv(out), out_dir=out)
        assert r.rc == 2, "argument form was accepted: rc=%r" % r.rc
        assert SENT not in r.err and SENT not in r.out, "argument words were echoed"
        assert "never as arguments" in r.err, r.err
        assert r.files() == [], "a page was made from an argument"
    out = fresh("out")
    r = run(one("from stdin"), argv=["--out-dir=" + out], out_dir=out)
    assert r.rc == 0, r.err
    assert "from stdin" in parse(r.pdf())["joined"]


def case_no_log_input():
    root_handlers = list(logging.getLogger().handlers)
    k = BOX_KEYS[0]
    inputs = [
        one(SENT),
        one(SENT + "x" * 400),
        one(SENT + "\U0001F600"),
        page({key: "W" * lim for key, lim in zip(BOX_KEYS, BOX_LIMITS)}),
        page({SENT: SENT}),
        ('{"%s": "%s", "%s": "%s"}' % (k, SENT, k, SENT)).encode(),
        ('{"%s": "%s"' % (k, SENT)).encode(),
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
    assert not os.path.exists(os.path.join(os.path.dirname(SCRIPT), "__pycache__")), "cache files left"
    r = run(one("x" * 999))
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
    r = run(fill("one/two/escape", "/one/x"), out_dir=out)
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
    r = run(open(os.path.join(FIXTURES, "normal.json"), "rb").read())
    assert r.rc == 0, r.err
    assert r.guard_events == [], "renderer tried %r" % r.guard_events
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
    assert os.path.abspath(mp.OP.__file__) == os.path.abspath(ONEPAGE), "loaded another renderer"
    for word in (b"timeline", b"symptom", b"appointment", b"diary", b"journal", b"accommodation"):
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
    # The empty page points to the free diary pages on the site, and carries
    # the site's fonts: the title, the tagline, words, labels and wordmark.
    p = parse(run(b"{}").pdf())
    assert pagecheck.footer_link(p, OP) == "arkhelion.ai/tools/diary-pages"
    assert p["fonts"] == ["SerifD", "Serif", "Sans", "SansM", "Mono"], p["fonts"]
    # A missing font refuses the page plainly instead of drawing a wrong one.
    saved = OP.FONT_BYTES["Sans"]
    OP.FONT_BYTES["Sans"] = None
    try:
        refused(run(b"{}"), "font files")
    finally:
        OP.FONT_BYTES["Sans"] = saved


def case_seven_days_always():
    pages = [b"{}", one(SENT), fixture("normal.json"), page({k: "x" for k in BOX_KEYS}), page({"week_of": "May 1"}),
             fill(*["q" * 280] * 7)]
    for raw in pages:
        r = run(raw)
        assert r.rc == 0, r.err
        p = parse(r.pdf())
        readable(p)
        labels = day_labels(p)
        assert [s for _y, s in labels] == list(WEEKDAYS), "days missing or out of order: %r" % labels
        ys = [y for y, _s in labels]
        steps = {round(a - b, 1) for a, b in zip(ys, ys[1:])}
        assert len(steps) == 1, "days are not an even step apart: %r" % steps
    # A day with more words takes more room; the others stay even.
    r = run(fill("ok", "ok", "W" * 280))
    ys = [y for y, _s in day_labels(parse(r.pdf()))]
    steps = [round(a - b, 1) for a, b in zip(ys, ys[1:])]
    assert steps[2] > steps[0] and len(set(steps[:2] + steps[3:])) == 1, steps
    # Day 1 to Day 7 when the person asks; never mixed.
    for raw in (page({"day_names": "numbers"}), page({"day_names": "Numbers"}),
                page({"day_names": "numbers", "day_3": "x"})):
        r = run(raw)
        assert r.rc == 0, r.err
        p = parse(r.pdf())
        assert [s for _y, s in day_labels(p)] == list(NUMBERED)
        assert not any(w in p["joined"] for w in WEEKDAYS), "weekday names on a numbered page"
    r = run(page({"day_names": "numbers", "day_3": "x"}))
    assert parse(r.pdf())["joined"] == expected({"day_3": "x"}, NUMBERED)
    r = run(page({"day_names": "weekdays"}))
    assert r.rc == 0 and parse(r.pdf())["joined"].count("MONDAY") == 1
    r = run(page({"day_names": "fortnights"}))
    refused(r, "'Day names' must be weekdays or numbers")
    assert "fortnights" not in r.err, "correction echoes the words"


def case_no_summary_text():
    summary = re.compile(r"summar|total|average|pattern|trend|score|overall|worse|better|improv|week was|"
                         r"most days|every day|compare|\d+ (days|times)|claim|benefit", re.I)
    fixed = parse(run(b"{}").pdf())["joined"]
    assert fixed == expected({}), fixed
    assert not summary.search(fixed), "fixed text holds summary words: %r" % fixed
    for raw in (fixture("normal.json"), page({"week_of": "wk 5", "day_2": "Tired. Slept badly."})):
        j = parse(run(raw).pdf())["joined"]
        rest = j
        for v in sorted((v for v in json.loads(raw).values() if given(v)), key=len, reverse=True):
            rest = rest.replace(v, "", 1)
        assert rest == fixed, "words beyond the given text and fixed text: %r" % rest
    # An empty day stays empty: no filler, no "nothing noted".
    j = parse(run(page({"day_4": "only this"})).pdf())["joined"]
    assert j == expected({"day_4": "only this"}), j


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
