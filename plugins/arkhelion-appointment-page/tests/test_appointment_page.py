#!/usr/bin/env python3
"""Offline tests for the Appointment Page skill. Standard library only.

Run from the repository root (or the plugin root):

    python3 -I plugins/arkhelion-appointment-page/tests/test_appointment_page.py

It runs exactly 15 named cases, prints one line per case, and prints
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
SCRIPT_DIR = os.path.join(PKG, "skills", "appointment-page", "scripts")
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

ROOT = tempfile.mkdtemp(prefix="appointment-page-test-")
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


def headings():
    return [h for k, h, _kind, _n, _c in mp.FIELDS if k not in mp.STRIP_KEYS]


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
    for raw in (b"{}", b"", b"  \n", page({k: None for k in mp.FIELD_KEYS}), page({"concerns": [], "seeing": ""})):
        r = run(raw)
        assert r.rc == 0, "rc %r: %s" % (r.rc, r.err)
        p = parse(r.pdf())
        readable(p)
        j = p["joined"]
        for want in [mp.TITLE, mp.READ_FIRST, "SEEING", "DATE", mp.ATTRIBUTION, mp.DISCLAIMER] + headings():
            assert want in j, "empty page lacks %r" % want
        # Every box gets at least one line to write on, "seeing" and "date" too.
        assert len(p["gray"]) >= 2 + len(headings()), "empty page lacks writing lines"
        assert [t[3] for t in p["texts"][:2]] == [OP.WORDMARK, mp.TITLE], "wordmark and title are not first"
        assert p["boxes"] == 1, "the main thing is not framed"


def case_normal_page():
    with open(os.path.join(FIXTURES, "normal.json"), "rb") as f:
        raw = f.read()
    data = json.loads(raw)
    r = run(raw)
    assert r.rc == 0, r.err
    assert r.out == "Saved one page: %s\n" % os.path.join(r.out_dir, mp.FILE_STEM + ".pdf"), r.out
    assert r.err == "", r.err
    p = parse(r.pdf())
    readable(p)
    j = p["joined"]
    last = -1
    for key in mp.FIELD_KEYS:
        if key not in data:
            continue
        values = data[key] if isinstance(data[key], list) else [data[key]]
        for v in values:
            at = j.find(v, last + 1)
            assert at > last, "%s value missing or out of order" % key
            last = at
    assert j.index(mp.READ_FIRST) < j.index(data["main_thing"]), "read-first line is not before the boxes"
    assert pagecheck.footer_link(p, OP) == "arkhelion.ai/" + mp.TOOL, "footer does not point to the free page"
    # The one main thing is in the stronger weight, inside its frame.
    strong = [t for t in p["texts"] if t[3] == data["main_thing"]]
    assert strong and strong[0][4] == "SansM", "the main thing is not in the stronger weight"
    assert p["boxes"] == 1, "the main thing is not framed"
    # "Something else I need to say" keeps a line even when the page is full.
    assert "Something else I need to say" in j


def case_one_page_only():
    # Fill the page one long item at a time. Every accepted page is exactly
    # one page; the first one that does not fit is refused, never split.
    base = json.loads(open(os.path.join(FIXTURES, "normal.json"), "rb").read())
    long_item = ("word " * 30)[:118] + "."
    accepted = refused_at = None
    for n in range(1, 30):
        trial = dict(base)
        trial["concerns"] = [long_item] * min(n, 6)
        trial["tried"] = [long_item] * max(0, min(n - 6, 8))
        r = run(page(trial))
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
    for raw in (b"{}", open(os.path.join(FIXTURES, "normal.json"), "rb").read()):
        parse(run(raw).pdf())


    # An ordinary first visit with every box filled fits on one page. The
    # room between list items closes up a little; no word is lost.
    full = {"seeing": "new rheumatologist, first visit", "date": "Thurs Jan 7",
            "main_thing": "I need someone to look at the whole picture, not just one symptom "
                          "at a time, and tell me what we do next.",
            "changed": ["the fatigue is way worse since october, I nap after a shower",
                        "my fingers go white then blue in the cold", "new rash on my cheeks after sun"],
            "concerns": ["joint pain in both hands every morning", "dizzy when i stand up, heart races",
                         "I lose words mid sentence", "hair coming out in clumps",
                         "I'm scared it's getting worse and nobody is connecting it"],
            "daily_life": ["cut my hours to 20 a week", "can't open jars or do buttons some days"],
            "tried": ["ibuprofen (helped a bit, hurt my stomach)", "cutting gluten 3 months, nothing",
                      "compression socks", "PT, 8 sessions"],
            "taking_now": ["vitamin D", "sertraline", "birth control", "ibuprofen when bad"],
            "questions": ["Could the rash and the joint pain be the same thing?",
                          "Which tests have not been done yet?",
                          "What do I do on a day I can't get out of bed?", "Who do I call between visits?"],
            "asking_for": ["a plan written down before I leave", "a referral if you think this isn't yours"],
            "something_else": "My last doctor said it was anxiety. I'd like to not start there."}
    p = parse(run(page(full)).pdf())
    readable(p)
    assert "nobody is connecting it" in p["joined"] and "not start there" in p["joined"]


def case_long_text_refused():
    r = run(page({"questions": ["q" * 161]}))
    refused(r, "'My questions', item 1, is 1 character too long (the most is 160)")
    r = run(page({"seeing": "s" * 70}))
    refused(r, "'Who I am seeing' is 10 characters too long (the most is 60)")
    r = run(page({"questions": ["Why?"] * 9}))
    refused(r, "'My questions' has 9 items. The most is 8.")
    r = run(page({"concerns": ["c" * 201, "ok"], "tried": ["t" * 121]}))
    refused(r, "'What I want to talk about, most important first', item 1,")
    assert "'What I have tried so far', item 1," in r.err, "only the first problem was reported"
    over = {"concerns": ["x " * 99] * 6, "tried": ["y " * 59] * 8, "questions": ["z " * 79] * 8}
    refused(run(page(over)), "more than one page can hold")
    r = run(page({"questions": ["q" * 160]}))
    assert r.rc == 0, r.err
    assert "q" * 160 in parse(r.pdf())["joined"], "a text at the limit was cut"
    r = run(b"{" + b" " * (mp.MAX_INPUT_BYTES + 1) + b"}")
    refused(r, "too large")


def case_unsupported_char_refused():
    # The last four are in Windows-1252 but not in the page's fonts.
    bad = ["\U0001F600", "\u75db", "\u0430", "\u202e", "\u200b", "\x07", "\t", "\n",
           "\r", "\x00", "\u0081", "\x7f", "\u2028", "\ufeff",
           "\u0192", "\u2020", "\u0160", "\u017e"]
    for ch in bad:
        r = run(page({"concerns": ["ok text " + ch + " more"]}))
        refused(r, "'What I want to talk about, most important first', item 1, has a character "
                   "this page cannot print, at character 9.")
        if ch.isprintable() and ch.strip():
            assert ch not in r.err, "correction echoes the character"
    r = run(page({"main_thing": "x\U0001F600"}))
    refused(r, "'The one main thing I need from this appointment' has a character this page "
               "cannot print, at character 2.")
    r = run(b'{"concerns": ["lone \\ud83d half"]}')
    refused(r, "cannot print, at character 6.")
    refused(run(b'{"concerns": ["\xff\xfe"]}'), "UTF-8")
    refused(run(b"not json " + SENT.encode()), "one JSON object")
    refused(run(b"[1, 2]"), "one JSON object with named boxes")
    refused(run(page({"concerns": [3]})), "must be a list of short texts")
    refused(run(page({"date": 2026})), "'Date' must be text")


PUNCT = ("It\u2019s \u201cfine\u201d \u2014 or\u2026 50% (maybe) & <more> #2 @ $5 \u20ac3 \u00a32 "
         "\u00a51 \u00b0C \u00bd \u00bc \u2018x\u2019 \u2022 \u2013 \u00a9 \u00ae \u2122 \u00a7 "
         "\u00b6 \u00e4 \u00e9 \u00f1 \u00fc \u00df \u00f8 \u00c6 \u0153 \u00bf\u00a1 "
         "\\ / | ~ ^ * + = { } [ ] ; : , . ? ! ' \" `  two  spaces")


def case_punctuation_literal():
    parts = [PUNCT[i:i + 60] for i in range(0, len(PUNCT), 60)]
    r = run(page({"concerns": parts[:6], "main_thing": PUNCT[:200]}))
    assert r.rc == 0, r.err
    data = r.pdf()
    p = parse(data)
    readable(p)
    for part in parts[:6]:
        assert part in p["joined"], "punctuation changed: %r" % part
    assert PUNCT[:200] in p["joined"], "main thing changed"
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
    r = run(page({"concerns": HOSTILE[:6], "tried": HOSTILE[6:12]}))
    assert r.rc == 0, r.err
    assert r.files() == [mp.FILE_STEM + ".pdf"], "file name changed: %r" % r.files()
    data = r.pdf()
    p = parse(data)  # also rejects /JS, /URI and any extra object or content
    readable(p)
    for h in HOSTILE:
        assert h in p["joined"], "hostile string not printed literally: %r" % h
        assert h.encode("cp1252") not in p["plain"], "hostile string appears raw: %r" % h
    assert not os.path.exists(os.path.join(r.cwd, "MADEUP")), "a command ran"
    assert os.listdir(r.cwd) == [] and os.listdir(r.tmp) == [], "files appeared"
    assert r.guard_events == [], "guard saw %r" % r.guard_events


def case_stdin_only():
    r = run(page({"concerns": [SENT]}))
    assert r.rc == 0, r.err
    assert SENT in parse(r.pdf())["joined"], "stdin words not on the page"
    allowed = {r.out_dir, mp.FILE_STEM + ".pdf", os.path.join(r.out_dir, mp.FILE_STEM + ".pdf")}
    for path, mode, flags in r.opens:
        assert path in allowed, "opened something other than the output: %r" % (path,)
        if path != r.out_dir:
            assert flags & os.O_CREAT and flags & os.O_EXCL, "output not opened as a new file"
    assert r.opens, "no opens were recorded (the open check is vacuous)"
    # Words left in the environment or in a file nearby are never read.
    os.environ["ARKHELION_PAGE"] = json.dumps({"concerns": [SENT + "-ENV"]})
    try:
        out = fresh("out")
        with open(os.path.join(out, "page.json"), "w") as f:
            json.dump({"concerns": [SENT + "-FILE"]}, f)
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

    refused(run(stdin=Tty(page({"concerns": [SENT]}))), "standard input")


def case_no_argv_input():
    for argv in (
        lambda d: ["--out-dir", d, SENT],
        lambda d: [json.dumps({"concerns": [SENT]})],
        lambda d: ["--out-dir", d, "--concerns", SENT],
        lambda d: [SENT, "--out-dir", d],
        lambda d: [],
        lambda d: ["--out-dir"],
        lambda d: ["--out-dir="],
    ):
        out = fresh("out")
        r = run(page({"concerns": ["from stdin"]}), argv=argv(out), out_dir=out)
        assert r.rc == 2, "argument form was accepted: rc=%r" % r.rc
        assert SENT not in r.err and SENT not in r.out, "argument words were echoed"
        assert "never as arguments" in r.err, r.err
        assert r.files() == [], "a page was made from an argument"
    out = fresh("out")
    r = run(page({"concerns": ["from stdin"]}), argv=["--out-dir=" + out], out_dir=out)
    assert r.rc == 0, r.err
    assert "from stdin" in parse(r.pdf())["joined"]


def case_no_log_input():
    root_handlers = list(logging.getLogger().handlers)
    inputs = [
        page({k: ([SENT] if kind == "list" else SENT) for k, _h, kind, _n, _c in mp.FIELDS}),
        page({"concerns": [SENT + "x" * 300]}),
        page({"concerns": [SENT + "\U0001F600"]}),
        page({"concerns": [SENT + " " + "x " * 95] * 6, "tried": [SENT + " y" * 50] * 8}),
        page({SENT: SENT}),
        b'{"concerns": ["' + SENT.encode() + b'"], "concerns": ["' + SENT.encode() + b'"]}',
        b'{"concerns": ["' + SENT.encode() + b'"',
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
    assert made == 1, "expected exactly one page to be made"
    assert logging.getLogger().handlers == root_handlers, "logging was set up"


def case_temp_files_removed():
    r = run(open(os.path.join(FIXTURES, "normal.json"), "rb").read())
    assert r.rc == 0, r.err
    assert os.listdir(r.tmp) == [] and os.listdir(r.cwd) == [], "temporary files left"
    assert r.files() == [mp.FILE_STEM + ".pdf"], "extra output: %r" % r.files()
    assert not os.path.exists(os.path.join(os.path.dirname(SCRIPT), "__pycache__")), "cache files left"
    r = run(page({"concerns": ["x" * 999]}))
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
    r = run(page({"main_thing": "one/two/escape", "seeing": "/one/x"}), out_dir=out)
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
    assert pagecheck.footer_link(p, OP) == "arkhelion.ai/tools/visit-page"
    assert p["fonts"] == ["SerifD", "Serif", "Sans", "SansM", "Mono"], p["fonts"]
    assert p["icons"] == len(headings()), "a heading lost its icon"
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
