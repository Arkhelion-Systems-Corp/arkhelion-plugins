#!/usr/bin/env python3
"""Offline tests for the Doctor Questions Page skill. Standard library only.

Run from the repository root (or the plugin root):

    python3 -I plugins/arkhelion-doctor-questions/tests/test_doctor_questions.py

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
SCRIPT_DIR = os.path.join(PKG, "skills", "doctor-questions", "scripts")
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
    "no-added-questions",
    "answer-space-kept",
    "first-question-first",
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

ROOT = tempfile.mkdtemp(prefix="doctor-questions-test-")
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


def parse(data):
    """Check the PDF's whole structure and return what its page draws."""
    return pagecheck.parse(data, OP)


def readable(p):
    pagecheck.readable(p, OP)


MOST_Q = 8
MOST_LEN = 160


def qs(*questions):
    """Page details with the given questions, in order."""
    return page({"questions": list(questions)})


def fixture(name):
    with open(os.path.join(FIXTURES, name), "rb") as f:
        return f.read()


def refused(r, text=None):
    assert r.rc == 1, "expected a correction, got rc=%r err=%r" % (r.rc, r.err)
    assert r.err.startswith("The page was not made."), "correction is not plain"
    assert "Traceback" not in r.err and "Error" not in r.err, "correction shows an error dump"
    assert r.files() == [], "a file was left after a refusal"
    assert r.out == "", "printed to stdout on refusal"
    if text is not None:
        assert text in r.err, "correction does not say %r: %r" % (text, r.err)


def numbers(p):
    """The place numbers in the gutter, top to bottom, as (y, number)."""
    return [(t[2], int(t[3])) for t in p["texts"]
            if t[4] == "Serif" and abs(t[1] - (OP.LEFT + 6)) < 0.01 and re.fullmatch(r"[1-9]", t[3])]


def head_y(p, words):
    ys = [t[2] for t in p["texts"] if t[3] == words and t[4] == "Serif"]
    assert len(ys) == 1, "heading %r is missing" % words
    return ys[0]


FOOT = (OP.DISCLAIMER + " " + OP.ATTRIBUTION + "Free blank copy to print: arkhelion.ai/"
        + mp.TOOL + OP.TAGLINE)


def expected(given, places):
    """The whole text of a page: the fixed words, the place numbers and the
    given questions, in drawing order. Nothing else may be on the page."""
    out = OP.WORDMARK + mp.TITLE + mp.READ_FIRST + mp.CORNER.upper() + mp.FIRST_HEAD
    out += "1" + (given[0] if given else "")
    if places > 1:
        out += mp.REST_HEAD
        for n in range(2, places + 1):
            out += "%d" % n + (given[n - 1] if n <= len(given) else "")
    return out + mp.ELSE_HEAD + FOOT


def checked(raw):
    """Make the page, check it whole, and return (parsed page, place count)."""
    r = run(raw)
    assert r.rc == 0, "rc %r: %s" % (r.rc, r.err)
    p = parse(r.pdf())
    readable(p)
    nums = numbers(p)
    places = len(nums)
    assert [n for _y, n in nums] == list(range(1, places + 1)), "place numbers are out of order"
    assert 1 <= places <= MOST_Q, "%d places" % places
    return p, places


# ------------------------------------------------------------------ cases


def case_empty_page():
    for raw in (b"{}", b"", b"  \n", fixture("empty.json"), page({"questions": None}), page({"questions": []}),
                page({"questions": [" ", None, ""]}), page({"questions": "  "})):
        p, places = checked(raw)
        assert p["joined"] == expected([], places), "empty page holds more than the fixed words: %r" % p["joined"]
        assert [t[3] for t in p["texts"][:2]] == [OP.WORDMARK, mp.TITLE], "wordmark and title are not first"
        # Like the free blank sheet on the site: at least five places to write in.
        assert places >= 5, "only %d blank places" % places
        assert p["boxes"] == 1, "the first place is not framed"
        assert p["icons"] == 3, "a heading lost its icon"


def case_normal_page():
    raw = fixture("normal.json")
    data = json.loads(raw)
    r = run(raw)
    assert r.rc == 0, r.err
    assert r.out == "Saved one page: %s\n" % os.path.join(r.out_dir, mp.FILE_STEM + ".pdf"), r.out
    assert r.err == "", r.err
    p, places = checked(raw)
    j = p["joined"]
    assert j.index(mp.READ_FIRST) < j.index(data["questions"][0]), "read-first line is not before the questions"
    assert j == expected(data["questions"], places), j
    assert places > len(data["questions"]), "no blank place was left to write in"
    assert pagecheck.footer_link(p, OP) == "arkhelion.ai/" + mp.TOOL, "footer does not point to the free page"
    # The questions keep the order given: most important first, as marked.
    ys = [next(t[2] for t in p["texts"] if t[3] == q) for q in data["questions"]]
    assert ys == sorted(ys, reverse=True), "questions are not top to bottom in order"
    flipped = run(qs(*reversed(data["questions"])))
    assert flipped.rc == 0, flipped.err
    assert parse(flipped.pdf())["joined"] != j, "page ignores the order given"


def case_one_page_only():
    # Add one long question at a time. Every accepted page is exactly one
    # page; the first one that does not fit is refused, never split.
    long_q = ("word " * 40)[:MOST_LEN - 1] + "?"
    accepted = refused_at = None
    for n in range(1, MOST_Q + 1):
        r = run(qs(*[long_q] * n))
        if r.rc == 0:
            p = parse(r.pdf())
            readable(p)
            assert mp.ELSE_HEAD in p["joined"], "a full page dropped 'Something else'"
            accepted = n
        else:
            refused(r, "more than one page can hold")
            refused_at = n
            break
    assert accepted and refused_at == accepted + 1, "never reached the one page limit"
    # Eight short questions always fit, and normal and empty pages are one
    # page too (parse checks /Count 1).
    for raw in (b"{}", fixture("normal.json"), qs(*["a short one?"] * MOST_Q)):
        parse(run(raw).pdf())


def case_long_text_refused():
    refused(run(qs("q" * (MOST_LEN + 1))), "'Questions', item 1, is 1 character too long (the most is 160)")
    refused(run(qs("ok", "q" * (MOST_LEN + 11))), "'Questions', item 2, is 11 characters too long (the most is 160)")
    refused(run(qs(*["q"] * (MOST_Q + 1))), "'Questions' has %d items. The most is %d." % (MOST_Q + 1, MOST_Q))
    r = run(qs("ok", "q" * 161, "r" * 162))
    refused(r, "'Questions', item 2,")
    assert "'Questions', item 3," in r.err, "only the first problem was reported"
    r = run(qs("q" * MOST_LEN))
    assert r.rc == 0, r.err
    assert "q" * MOST_LEN in parse(r.pdf())["joined"], "a text at the limit was cut"
    refused(run(qs(*[("word " * 40)[:MOST_LEN - 1] + "?"] * MOST_Q)), "more than one page can hold")
    r = run(b"{" + b" " * (mp.MAX_INPUT_BYTES + 1) + b"}")
    refused(r, "too large")


def case_unsupported_char_refused():
    # The last nine are in Windows-1252 but not in the page's fonts.
    bad = ["\U0001F600", "\u75db", "\u0430", "\u202e", "\u200b", "\x07", "\t", "\n",
           "\r", "\x00", "\u0081", "\x7f", "\u2028", "\u2029", "\u0085", "\ufeff", "\u200e",
           "\u0192", "\u2020", "\u2021", "\u2030", "\u0160", "\u017d", "\u0161", "\u017e", "\u0178"]
    for ch in bad:
        r = run(qs("ok text " + ch + " more"))
        refused(r, "'Questions', item 1, has a character this page cannot print, at character 9.")
        if ch.isprintable() and ch.strip():
            assert ch not in r.err, "correction echoes the character"
    r = run(qs("fine", "x\U0001F600"))
    refused(r, "'Questions', item 2, has a character this page cannot print, at character 2.")
    refused(run(b'{"questions": ["lone \\ud83d half"]}'), "cannot print, at character 6.")
    refused(run(b'{"questions": ["\xff\xfe"]}'), "UTF-8")
    refused(run(b"not json " + SENT.encode()), "one JSON object")
    refused(run(b"[1, 2]"), "one JSON object with named boxes")
    refused(run(page({"questions": 5})), "'Questions' must be a list of short texts")
    refused(run(page({"questions": [3]})), "'Questions' must be a list of short texts")
    refused(run(page({"questions": {"a": "b"}})), "'Questions' must be a list of short texts")
    refused(run(page({"notes": "x"})), "no box")
    refused(run(page({"title": "x"})), "no box")


PUNCT = ("It\u2019s \u201cfine\u201d \u2014 or\u2026 50% (maybe) & <more> #2 @ $5 \u20ac3 \u00a32 "
         "\u00a51 \u00b0C \u00bd \u00bc \u2018x\u2019 \u2022 \u2013 \u00a9 \u00ae \u2122 \u00a7 "
         "\u00b6 \u00e4 \u00e9 \u00f1 \u00fc \u00df \u00f8 \u00c6 \u0153 \u00bf\u00a1 "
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
    parts = pieces(PUNCT, 60)
    r = run(qs(*parts))
    assert r.rc == 0, r.err
    p = parse(r.pdf())
    readable(p)
    for part in parts:
        assert part in p["joined"], "punctuation changed in a question: %r" % part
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
    for batch in (HOSTILE[:6], HOSTILE[6:]):
        r = run(qs(*batch))
        assert r.rc == 0, r.err
        assert r.files() == [mp.FILE_STEM + ".pdf"], "file name changed: %r" % r.files()
        p = parse(r.pdf())  # also rejects /JS, /URI and any extra object or content
        readable(p)
        for h in batch:
            assert h in p["joined"], "hostile string not printed literally: %r" % h
            assert h.encode("cp1252") not in p["plain"], "hostile string appears raw: %r" % h
        assert not os.path.exists(os.path.join(r.cwd, "MADEUP")), "a command ran"
        assert os.listdir(r.cwd) == [] and os.listdir(r.tmp) == [], "files appeared"
        assert r.guard_events == [], "guard saw %r" % r.guard_events


def case_stdin_only():
    r = run(qs(SENT))
    assert r.rc == 0, r.err
    assert SENT in parse(r.pdf())["joined"], "stdin words not on the page"
    allowed = {r.out_dir, mp.FILE_STEM + ".pdf", os.path.join(r.out_dir, mp.FILE_STEM + ".pdf")}
    for path, mode, flags in r.opens:
        assert path in allowed, "opened something other than the output: %r" % (path,)
        if path != r.out_dir:
            assert flags & os.O_CREAT and flags & os.O_EXCL, "output not opened as a new file"
    assert r.opens, "no opens were recorded (the open check is vacuous)"
    # Words left in the environment or in a file nearby are never read.
    os.environ["ARKHELION_PAGE"] = qs(SENT + "-ENV").decode()
    try:
        out = fresh("out")
        with open(os.path.join(out, "page.json"), "w") as f:
            f.write(qs(SENT + "-FILE").decode())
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

    refused(run(stdin=Tty(qs(SENT))), "standard input")


def case_no_argv_input():
    for argv in (
        lambda d: ["--out-dir", d, SENT],
        lambda d: [json.dumps({"questions": [SENT]})],
        lambda d: ["--out-dir", d, "--questions", SENT],
        lambda d: [SENT, "--out-dir", d],
        lambda d: [],
        lambda d: ["--out-dir"],
        lambda d: ["--out-dir="],
    ):
        out = fresh("out")
        r = run(qs("from stdin"), argv=argv(out), out_dir=out)
        assert r.rc == 2, "argument form was accepted: rc=%r" % r.rc
        assert SENT not in r.err and SENT not in r.out, "argument words were echoed"
        assert "never as arguments" in r.err, r.err
        assert r.files() == [], "a page was made from an argument"
    out = fresh("out")
    r = run(qs("from stdin"), argv=["--out-dir=" + out], out_dir=out)
    assert r.rc == 0, r.err
    assert "from stdin" in parse(r.pdf())["joined"]


def case_no_log_input():
    root_handlers = list(logging.getLogger().handlers)
    inputs = [
        qs(SENT),
        qs(SENT + "x" * 300),
        qs(SENT + "\U0001F600"),
        qs(*[SENT] * (MOST_Q + 1)),
        page({SENT: SENT}),
        b'{"questions": ["' + SENT.encode() + b'"], "questions": ["' + SENT.encode() + b'"]}',
        b'{"questions": ["' + SENT.encode() + b'"',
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
    r = run(qs("x" * 999))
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
    r = run(qs("one/two/escape", "/one/x"), out_dir=out)
    assert r.rc == 0 and os.listdir(out) == [mp.FILE_STEM + ".pdf"], os.listdir(out)
    assert sorted(os.listdir(base)) == ["file", "link", "real", "victim.txt"], \
        "something was written outside the output folder"


def case_no_added_questions():
    # The output holds only the given text plus the fixed words: the
    # wordmark, title, read-first line, date label, the three headings, the
    # place numbers and the footer. No question is ever suggested,
    # completed, reordered, reworded or ranked.
    for given in ([], ["Only one?"], ["B second", "A first", "C third"], ["z"] * MOST_Q,
                  ["Is it this?", "Could it be that?", "What next?"]):
        p, places = checked(qs(*given))
        assert places >= len(given), "a question lost its place"
        assert p["joined"] == expected(given, places), "extra words on the page: %r" % p["joined"]
    # The same holds with a question left blank or missing: nothing fills the gap.
    p, places = checked(page({"questions": ["First", None, " ", "Second"]}))
    assert p["joined"] == expected(["First", "Second"], places), "a blank was filled"
    # The fixed words never hold a question of their own.
    fixed = expected([], MOST_Q)
    assert "?" not in fixed and "ask" not in fixed.lower(), "the fixed words hold a question"


def case_answer_space_kept():
    # Every place, given or blank, has its own ruled answer lines under it;
    # a blank place also has a line to write the question on.
    for raw, roomy in ((b"{}", True), (fixture("normal.json"), True), (qs("one"), True),
                       (qs(*["a question?"] * MOST_Q), False), (qs("short", "w " * 49, "short"), True)):
        p, places = checked(raw)
        given = json.loads(raw).get("questions", []) if raw.strip() else []
        slots = numbers(p)
        floor = head_y(p, mp.ELSE_HEAD)
        for i, (y, n) in enumerate(slots):
            lo = slots[i + 1][0] if i + 1 < len(slots) else floor
            lines = [g for g in p["gray"] if lo < g[1] < y + 1]
            if n == 1:
                lines = [g for g in lines if g[1] > head_y(p, mp.REST_HEAD)] if places > 1 else lines
            for g in lines:
                assert g[2] - g[0] > 400, "an answer line is too short to write on"
            if n > len(given):
                assert [g for g in lines if y - 8 < g[1] < y], "blank place %d has no question line" % n
                lines = [g for g in lines if not y - 8 < g[1] < y]
            want = 2 if roomy else 1
            assert len(lines) >= want, "place %d has %d answer lines" % (n, len(lines))
        # "Something else I need to say" always keeps a line.
        assert [g for g in p["gray"] if g[1] < floor], "'Something else' has no line"
        assert min(g[1] for g in p["gray"]) >= OP.LOWEST_LINE - 0.01, "a line below the margin"


def case_first_question_first():
    # The person puts the one that matters most first. It is printed first,
    # framed and in a stronger weight; the order is never changed.
    data = json.loads(fixture("normal.json"))["questions"]
    for given in (data, list(reversed(data)), ["Only one?"]):
        p, _places = checked(qs(*given))
        assert p["boxes"] == 1, "the first question is not framed"
        first = [t for t in p["texts"] if t[3] == given[0]]
        assert first and first[0][4] == "SansM" and first[0][0] == mp.STRONG, "first question is not stronger"
        assert head_y(p, mp.FIRST_HEAD) > first[0][2], "the first question is not under its heading"
        for q in given[1:]:
            t = next(t for t in p["texts"] if t[3] == q)
            assert t[4] == "Sans" and t[0] == OP.BODY, "another question is in the stronger weight"
            assert t[2] < first[0][2], "a later question is above the first"
    # The heading of the framed place stays even on a blank page.
    p, _places = checked(b"{}")
    assert mp.FIRST_HEAD in p["joined"] and p["boxes"] == 1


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
    # The empty page points to the free blank page on the site, and carries
    # the site's fonts: the title, headings, words, labels and wordmark.
    p = parse(run(b"{}").pdf())
    assert pagecheck.footer_link(p, OP) == "arkhelion.ai/tools/questions-for-doctor"
    assert p["fonts"] == ["SerifD", "Serif", "Sans", "SansM", "Mono"], p["fonts"]
    assert p["icons"] == 3, "a heading lost its icon"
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
