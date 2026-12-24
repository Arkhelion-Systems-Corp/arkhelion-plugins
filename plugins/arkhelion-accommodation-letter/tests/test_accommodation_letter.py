#!/usr/bin/env python3
"""Offline tests for the Accommodation Request Page skill. Standard library only.

Run from the repository root (or the plugin root):

    python3 -I plugins/arkhelion-accommodation-letter/tests/test_accommodation_letter.py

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
SCRIPT_DIR = os.path.join(PKG, "skills", "accommodation-letter", "scripts")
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
    "no-law-names",
    "signature-line-blank",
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

ROOT = tempfile.mkdtemp(prefix="accommodation-letter-test-")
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


# Every box, in page order, with its heading and limit, read from the page maker.
BOX_KEYS = tuple(f[0] for f in mp.FIELDS)
BOX_HEADS = tuple(f[1] for f in mp.FIELDS)
BOX_LIMITS = tuple(f[4] for f in mp.FIELDS)
SECTION_HEADS = tuple(h for k, h in zip(BOX_KEYS, BOX_HEADS) if k != mp.STRIP_KEY)
HAND_TEXT = (mp.HAND_WORDS.upper() + "".join(w.upper() for w, _a, _b in mp.HAND_LABELS)
             + "SIGNATURE" + "DATE")
FOOT_TEXT = (OP.DISCLAIMER + " " + OP.ATTRIBUTION + "More free pages to print: " + OP.SITE + "/tools"
             + OP.TAGLINE)


def page(obj):
    return json.dumps(obj).encode("utf-8")


def fill(*texts):
    """Page details with the texts placed in the boxes in page order."""
    return page({k: t for k, t in zip(BOX_KEYS, texts)})


def one(text):
    return page({BOX_KEYS[0]: text})


def spread(texts):
    """Page details that put each text in its own box, a page at a time."""
    n = len(BOX_KEYS)
    return [fill(*texts[i:i + n]) for i in range(0, len(texts), n)]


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
    for raw in (b"{}", b"", b"  \n", fixture("empty.json"), page({"for_role": None}), page({"asking": "   "}),
                page({k: None for k in BOX_KEYS}), page({k: "  " for k in BOX_KEYS})):
        r = run(raw)
        assert r.rc == 0, "rc %r: %s" % (r.rc, r.err)
        p = parse(r.pdf())
        readable(p)
        want = (OP.WORDMARK + mp.TITLE + mp.READ_FIRST + mp.STRIP_LABEL.upper() + "".join(SECTION_HEADS)
                + HAND_TEXT + FOOT_TEXT)
        assert p["joined"] == want, p["joined"]
        # A line for who it is for, the two hand lines, and lines under every section.
        assert len(p["gray"]) >= 3 + len(SECTION_HEADS), "empty page lacks lines to write on"
        assert [t[3] for t in p["texts"][:2]] == [OP.WORDMARK, mp.TITLE], "wordmark and title are not first"
        assert p["boxes"] == 1, "the request is not framed"
        assert p["icons"] == len(SECTION_HEADS), "a heading lost its icon"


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
    want = OP.WORDMARK + mp.TITLE + mp.READ_FIRST + mp.STRIP_LABEL.upper() + data.get("for_role", "")
    for key, head in zip(BOX_KEYS, BOX_HEADS):
        if key != mp.STRIP_KEY:
            want += head + data.get(key, "")
    assert j == want + HAND_TEXT + FOOT_TEXT, j
    # The words come in the fixed order, each under its heading.
    in_order(j, [data[k] for k in BOX_KEYS if k in data])
    # The request comes first of the sections, framed and in the stronger weight.
    assert j.index(mp.READ_FIRST) < j.index(data["asking"]), "read-first line is not before the boxes"
    assert j.index("What I am asking for") < min(j.index(h) for h in SECTION_HEADS[1:]), \
        "the request is not the first section"
    strong = "".join(t[3] for t in p["texts"] if t[4] == "SansM" and t[0] == mp.STRONG)
    assert strong == data["asking"], "the request is not in the stronger weight: %r" % strong
    assert p["boxes"] == 1, "the request is not framed"
    # "Something else I need to say" keeps lines to write on when it is left empty.
    assert "Something else I need to say" in j
    assert pagecheck.footer_link(p, OP) == "arkhelion.ai/tools", "footer does not list the free pages"


def case_one_page_only():
    # Fill the boxes with wide text one box at a time. Every accepted page is
    # exactly one page; the first one that does not fit is refused, never split.
    accepted = refused_at = None
    for n in range(1, len(BOX_KEYS) + 1):
        r = run(fill(*["W" * lim for lim in BOX_LIMITS[:n]]))
        if r.rc == 0:
            readable(parse(r.pdf()))
            accepted = n
        else:
            refused(r, "more than one page can hold")
            refused_at = n
            break
    assert accepted and refused_at == accepted + 1, "never reached the one page limit"
    # Ordinary words at every limit, every box filled, still fit on one page.
    r = run(fill(*[(("word " * 90)[:lim - 1] + ".") for lim in BOX_LIMITS]))
    assert r.rc == 0, r.err
    readable(parse(r.pdf()))
    for raw in (b"{}", fixture("normal.json")):
        parse(run(raw).pdf())  # one page (parse checks /Count 1)


def case_long_text_refused():
    for key, head, lim in zip(BOX_KEYS, BOX_HEADS, BOX_LIMITS):
        refused(run(page({key: "w" * (lim + 1)})),
                "'%s' is 1 character too long (the most is %d)" % (head, lim))
    refused(run(page({"asking": "w" * 411})), "'What I am asking for' is 11 characters too long (the most is 400)")
    r = run(page({"for_role": "d" * 61, "help": "w" * 251}))
    refused(r, "'Who this is for'")
    assert "'How it would help'" in r.err, "only the first problem was reported"
    r = run(page({"for_role": "q" * 60, "asking": "q" * 400}))
    assert r.rc == 0, r.err
    j = parse(r.pdf())["joined"]
    assert "q" * 60 in j and "q" * 400 in j, "a text at the limit was cut"
    refused(run(b"{" + b" " * (mp.MAX_INPUT_BYTES + 1) + b"}"), "too large")


LAW = re.compile(r"\b(law|laws|legal|legally|lawful|act|rights?|entitled|entitlement|required|require|must|"
                 r"ada|statute|regulation|regulations|obligat\w*|discriminat\w*|protected|sue|lawsuit|"
                 r"compliance|comply|accommodate|duty|persuade|persuasive)\b", re.I)


def _without(joined, values):
    for v in sorted(values, key=len, reverse=True):
        joined = joined.replace(v, "", 1)
    return joined


def case_no_law_names():
    fixed = parse(run(b"{}").pdf())["joined"]
    assert not LAW.search(fixed), "fixed text holds law or rights words: %r" % LAW.search(fixed)
    data = json.loads(fixture("normal.json"))
    rest = _without(parse(run(fixture("normal.json")).pdf())["joined"], data.values())
    assert not LAW.search(rest), "words beyond the given text: %r" % rest
    # The person's own words stay exactly as typed, even when they name a law.
    own = "My rights under the law, as I understand them."
    r = run(page({"for_role": "Manager", "hard": own, "something_else": own}))
    assert r.rc == 0, r.err
    j = parse(r.pdf())["joined"]
    assert j.count(own) == 2, "the person's own words were changed"
    assert not LAW.search(_without(j, [own, own, "Manager"])), "text added around the person's words"
    # The page makes no persuasive or legal text for any input.
    for vals in ((), ("x",), ("a", "b", "c", "d"), ("a", "b", "c", "d", "e", "f")):
        rest = _without(parse(run(fill(*vals)).pdf())["joined"], vals)
        assert not LAW.search(rest), rest


def case_signature_line_blank():
    inputs = [b"{}", fixture("normal.json"),
              fill("Jordan Smith", "Jordan Smith", "Jordan Smith", "Jordan Smith", "Jordan Smith", "Jordan Smith"),
              fill("Alex Kim, Manager")]
    for raw in inputs:
        r = run(raw)
        assert r.rc == 0, r.err
        p = parse(r.pdf())
        readable(p)
        sig = sorted(ru for ru in p["rules"] if ru[1] == mp.SIG_Y)
        assert len(sig) == 2 and all(ru[3] == mp.SIG_W for ru in sig), \
            "expected a signature line and a date line, got %r" % sig
        assert sig[0][0] == mp.LEFT and sig[1][2] == mp.RIGHT and sig[0][2] < sig[1][0], sig
        # Nothing is printed on or just above either line; the labels sit below.
        for size, x, y, s, font in p["texts"]:
            assert not (mp.SIG_Y - 1 <= y <= mp.SIG_Y + 30), "text on the signature line: %r" % s
        labels = {s: (x, y) for size, x, y, s, font in p["texts"] if s in ("SIGNATURE", "DATE")}
        assert set(labels) == {"SIGNATURE", "DATE"}, labels
        assert all(y < mp.SIG_Y for x, y in labels.values()), labels
        assert labels["SIGNATURE"][0] == sig[0][0] and labels["DATE"][0] == sig[1][0], \
            "labels are not under their lines"
        # Papers attached and a reply date stay blank lines too.
        for words, x0, _x1 in mp.HAND_LABELS:
            assert any(t[3] == words.upper() and t[1] == x0 and t[2] == mp.HAND_Y for t in p["texts"]), words
        assert sum(1 for g in p["gray"] if g[1] == mp.HAND_Y - 1.5) == 2, "hand lines missing"
    # A name has no box to go in, so it cannot reach the signature line.
    for key in ("signature", "name", "date"):
        refused(run(page({key: "Jordan Smith"})), "no box")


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
    r = run(("{\"%s\": \"lone \\ud83d half\"}" % BOX_KEYS[0]).encode())
    refused(r, "cannot print, at character 6.")
    refused(run(("{\"%s\": \"\xff\xfe\"}" % BOX_KEYS[0]).encode("latin-1")), "UTF-8")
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
    r = run(page({"asking": PUNCT[:400]}))
    assert r.rc == 0, r.err
    p = parse(r.pdf())
    assert PUNCT[:400] in p["joined"], "the request changed"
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
        page({key: SENT + "W" * (lim - len(SENT)) for key, lim in zip(BOX_KEYS, BOX_LIMITS)}),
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
    assert not os.path.exists(os.path.join(SCRIPT_DIR, "__pycache__")), "cache files left"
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
    assert os.path.abspath(mp.OP.__file__) == os.path.abspath(ONEPAGE), "loaded another renderer"
    for word in (b"timeline", b"symptom", b"appointment", b"diary", b"journal", b"accommodation"):
        assert word not in data.lower(), "onepage.py names this plugin's job: %r" % word
    assert b"spec_from_file_location" in open(SCRIPT, "rb").read(), "not loaded by file path"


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
    # No free blank copy of this page yet, so the footer lists the free pages;
    # the page carries the site's fonts: title, headings, words, labels, wordmark.
    assert mp.TOOL is None
    p = parse(run(b"{}").pdf())
    assert pagecheck.footer_link(p, OP) == "arkhelion.ai/tools"
    assert p["fonts"] == ["SerifD", "Serif", "Sans", "SansM", "Mono"], p["fonts"]
    assert p["icons"] == len(SECTION_HEADS), "a heading lost its icon"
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
