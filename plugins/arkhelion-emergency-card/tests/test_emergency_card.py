#!/usr/bin/env python3
"""Offline tests for the Emergency Card skill. Standard library only.

Run from the repository root (or the plugin root):

    python3 -I plugins/arkhelion-emergency-card/tests/test_emergency_card.py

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
SCRIPT_DIR = os.path.join(PKG, "skills", "emergency-card", "scripts")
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
    "card-size-fixed",
    "contact-lines-blank",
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

ROOT = tempfile.mkdtemp(prefix="emergency-card-test-")
SENT = "ZQX-SENTINEL-7731"
MOST_LINES = 6
MOST_CHARS = 60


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


def lines(*texts):
    """Page details with one line per text."""
    return page({"lines": list(texts)})


def fixture(name):
    with open(os.path.join(FIXTURES, name), "rb") as f:
        return f.read()


def parse(data):
    """Check the PDF's whole structure and return what its page draws."""
    p = pagecheck.parse(data, OP)
    p["cards"] = cut_boxes(p["plain"])
    return p


N = r"-?[0-9]+(?:\.[0-9]+)?"
FIG = re.compile(
    r"q (?:%s ){3}RG (%s) w 1 J 1 j (%s) 0 0 (%s) (%s) (%s) cm (.*) S Q" % ((N,) * 6))


def cut_boxes(plain):
    """The card outlines, measured from the page's own drawing: every line
    drawing at scale 1 is a dashed cut line. Returns [(x1, y1, x2, y2, dashes)]
    left to right."""
    boxes = []
    for line in plain.split(b"\n"):
        m = FIG.fullmatch(line.decode("latin-1"))
        if not m or float(m.group(2)) != 1:
            continue
        assert float(m.group(3)) == -1, "a line drawing that is flipped the wrong way"
        x0, top = float(m.group(4)), float(m.group(5))
        steps = re.findall(r"(%s) (%s) ([ml])" % (N, N), m.group(6))
        assert steps and len(steps) == len(m.group(6).split()) // 3, "the cut line is not straight dashes"
        xs = [x0 + float(a) for a, _b, _k in steps]
        ys = [top - float(b) for _a, b, _k in steps]
        dashes = sum(1 for _a, _b, k in steps if k == "m")
        boxes.append((min(xs), min(ys), max(xs), max(ys), dashes))
    return sorted(boxes)


def readable(p):
    """Inside the margins and big enough to read, and every text that sits
    level with the cards sits inside one of them."""
    pagecheck.readable(p, OP)
    cards = p["cards"]
    assert len(cards) == 2, "expected two cards, got %d" % len(cards)
    for size, x, y, s, font in p["texts"]:
        if not cards[0][1] <= y <= cards[0][3]:
            continue
        style = {"SerifD": "title", "Serif": "head", "SansM": "strong", "Mono": "mark"}.get(font, "body")
        right = x + OP.measure(s.rstrip(" "), size, style)
        assert any(c[0] + 8 <= x and right <= c[2] - 8 for c in cards), "text outside the cut line: %r" % s[:30]


def refused(r, text=None):
    assert r.rc == 1, "expected a correction, got rc=%r err=%r" % (r.rc, r.err)
    assert r.err.startswith("The page was not made."), "correction is not plain"
    assert "Traceback" not in r.err and "Error" not in r.err, "correction shows an error dump"
    assert r.files() == [], "a file was left after a refusal"
    assert r.out == "", "printed to stdout on refusal"
    if text is not None:
        assert text in r.err, "correction does not say %r: %r" % (text, r.err)


def card_texts(p, which):
    """The texts drawn inside one card (0 left, 1 right), in order."""
    c = p["cards"][which]
    return [t for t in p["texts"] if c[0] <= t[1] <= c[2] and c[1] <= t[2] <= c[3]]


def card_words(p, which=0):
    """The person's words on one card: everything between the card's title
    and its contact label, joined. Wrapping keeps every space, so this gives
    each line back exactly."""
    texts = [t[3] for t in card_texts(p, which)]
    start = texts.index(mp.TITLE) + 1
    end = texts.index(mp.CONTACT_LABEL.upper())
    return "".join(texts[start:end])


def squash(s):
    return s.replace(" ", "")


def card_frame():
    """Every text on an empty card, in drawing order."""
    return ([OP.WORDMARK, mp.TITLE, mp.CONTACT_LABEL.upper()]
            + [label.upper() for label, _rise in mp.CONTACT_ROWS])


def frame_joined(words=""):
    """The whole page's text for the given card words."""
    out = OP.WORDMARK + mp.TITLE + mp.LEDE
    for label in mp.COPY_LABELS:
        f = card_frame()
        out += label.upper() + f[0] + f[1] + words + "".join(f[2:])
    out += mp.STEPS_HEAD + "".join("%d%s" % (n, s) for n, s in enumerate(mp.STEPS, 1))
    out += OP.DISCLAIMER + " " + OP.ATTRIBUTION + "More free pages to print: arkhelion.ai/tools" + OP.TAGLINE
    return out


# ------------------------------------------------------------------ cases


def case_empty_page():
    for raw in (b"{}", b"", b"  \n", fixture("empty.json"), page({"lines": None}), page({"lines": []}),
                page({"lines": ["", "   ", None]})):
        r = run(raw)
        assert r.rc == 0, "rc %r: %s" % (r.rc, r.err)
        p = parse(r.pdf())
        readable(p)
        assert p["joined"] == frame_joined(), p["joined"]
        # Each card has lines to write on by hand, and two contact lines.
        for which in (0, 1):
            c = p["cards"][which]
            lines_in = [g for g in p["gray"] if c[0] <= g[0] and g[2] <= c[2]]
            assert len(lines_in) >= 8, "empty card lacks lines to write on: %d" % len(lines_in)
        assert [t[3] for t in p["texts"][:2]] == [OP.WORDMARK, mp.TITLE], "wordmark and title are not first"
        assert p["icons"] == 1 and p["figures"] == 4, (p["icons"], p["figures"])


def case_normal_page():
    raw = fixture("normal.json")
    data = json.loads(raw)
    r = run(raw)
    assert r.rc == 0, r.err
    assert r.out == "Saved one page: %s\n" % os.path.join(r.out_dir, mp.FILE_STEM + ".pdf"), r.out
    assert r.err == "", r.err
    p = parse(r.pdf())
    readable(p)
    words = "".join(data["lines"])
    assert p["joined"] == frame_joined(words), "the page holds something other than the frame and the words"
    # Both cards carry the same words, in the order given, exactly.
    left, right = card_texts(p, 0), card_texts(p, 1)
    shift = p["cards"][1][0] - p["cards"][0][0]
    assert [(t[0], t[1] + shift, t[2], t[3], t[4]) for t in left] == right, "the two cards differ"
    assert card_words(p, 0) == words, "words changed on the card"
    # The first line is in the stronger weight; the rest are not.
    texts = [t for t in left if t[2] < left[1][2]]  # below the card title
    seen = ""
    for t in texts:
        if t[3] == mp.CONTACT_LABEL.upper():
            break
        want = "SansM" if len(seen) < len(data["lines"][0]) else "Sans"
        assert t[4] == want, "wrong weight for %r" % t[3][:20]
        seen += t[3]
    assert pagecheck.footer_link(p, OP) == "arkhelion.ai/tools", "footer does not list the free pages"


def case_one_page_only():
    # Add one hard to wrap line at a time. Every accepted card is one page;
    # the first that does not fit is refused, never shrunk or split.
    wide = "W" * MOST_CHARS
    accepted = refused_at = None
    for n in range(1, MOST_LINES + 1):
        r = run(lines(*[wide] * n))
        if r.rc == 0:
            p = parse(r.pdf())
            readable(p)
            assert card_words(p) == wide * n, "a word was cut or changed"
            accepted = n
        else:
            refused(r, "do not fit on a 3 by 5 inch card at 12 point or larger")
            refused_at = n
            break
    assert accepted and refused_at == accepted + 1, "never reached the one card limit"
    # Six ordinary lines of up to 60 characters fit: the room between them
    # and the blank lines give way first.
    full = ["I have POTS and faint if I stand still for a long time.",
            "Please lay me flat and raise my legs, then let me rest.",
            "I take my medicine at 8 in the morning and 8 at night.",
            "My medicine and allergy lists are in the front zip pocket.",
            "I can hear you even when I cannot open my eyes or speak.",
            "Please do not leave me alone until my contact arrives."]
    r = run(lines(*full))
    assert r.rc == 0, r.err
    p = parse(r.pdf())
    readable(p)
    assert card_words(p) == "".join(full)
    for raw in (b"{}", fixture("normal.json")):
        parse(run(raw).pdf())


def case_long_text_refused():
    r = run(lines("w" * (MOST_CHARS + 1)))
    refused(r, "'Lines', item 1, is 1 character too long (the most is 60)")
    r = run(lines("ok", "w" * (MOST_CHARS + 11)))
    refused(r, "'Lines', item 2, is 11 characters too long (the most is 60)")
    r = run(lines(*["x"] * (MOST_LINES + 1)))
    refused(r, "'Lines' has %d items. The most is %d." % (MOST_LINES + 1, MOST_LINES))
    r = run(lines("w" * 61, "w" * 62))
    refused(r, "'Lines', item 1,")
    assert "'Lines', item 2," in r.err, "only the first problem was reported"
    r = run(lines(*["q" * MOST_CHARS] * 3))
    assert r.rc == 0, r.err
    assert card_words(parse(r.pdf())) == "q" * MOST_CHARS * 3, "a text at the limit was cut"
    r = run(b"{" + b" " * (mp.MAX_INPUT_BYTES + 1) + b"}")
    refused(r, "too large")
    # The plain message never talks about shrinking, and never echoes words.
    r = run(lines(*["W" * MOST_CHARS] * MOST_LINES))
    refused(r, "do not fit")
    assert "shrink" not in r.err.lower() and "W" * 5 not in r.err, r.err


def case_unsupported_char_refused():
    # The last nine are in Windows-1252 but not in the page's fonts.
    bad = ["\U0001F600", "\u75db", "\u0430", "\u202e", "\u200b", "\x07", "\t", "\n",
           "\r", "\x00", "\u0081", "\x7f", "\u2028", "\ufeff",
           "\u0192", "\u2020", "\u2021", "\u2030", "\u0160", "\u017d", "\u0161", "\u017e", "\u0178"]
    for ch in bad:
        r = run(lines("ok text " + ch + " more"))
        refused(r, "'Lines', item 1, has a character this page cannot print, at character 9.")
        if ch.isprintable() and ch.strip():
            assert ch not in r.err, "correction echoes the character"
    r = run(lines("fine", "x\U0001F600"))
    refused(r, "'Lines', item 2, has a character this page cannot print, at character 2.")
    r = run(b'{"lines": ["lone \\ud83d half"]}')
    refused(r, "cannot print, at character 6.")
    refused(run(b'{"lines": ["\xff\xfe"]}'), "UTF-8")
    refused(run(b"not json " + SENT.encode()), "one JSON object")
    refused(run(b"[1, 2]"), "one JSON object with named boxes")
    refused(run(page({"lines": [3]})), "'Lines' must be a list of short texts")
    refused(run(page({"lines": {"a": 1}})), "'Lines' must be a list of short texts")
    refused(run(page({"notes": "x"})), "no box")
    refused(run(page({"contact": "x"})), "no box")


PUNCT = ("It\u2019s \u201cfine\u201d \u2014 or\u2026 50% (maybe) & <more> #2 @ $5 \u20ac3 \u00a32 "
         "\u00a51 \u00b0C \u00bd \u00bc \u2018x\u2019 \u2022 \u2013 \u00a9 \u00ae \u2122 \u00a7 "
         "\u00b6 \u00e4 \u00e9 \u00f1 \u00fc \u00df \u00f8 \u00c6 \u0153 \u00bf\u00a1 "
         "\\ / | ~ ^ * + = { } [ ] ; : , . ? ! ' \" `  two  spaces")


def case_punctuation_literal():
    parts = [PUNCT[i:i + 40] for i in range(0, len(PUNCT), 40)]
    for group in (parts[:3], parts[3:]):
        r = run(lines(*group))
        assert r.rc == 0, r.err
        p = parse(r.pdf())
        readable(p)
        assert card_words(p) == "".join(group), "punctuation changed: %r" % group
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
    for group in (HOSTILE[:3], HOSTILE[3:6], HOSTILE[6:9], HOSTILE[9:]):
        r = run(lines(*group))
        assert r.rc == 0, r.err
        assert r.files() == [mp.FILE_STEM + ".pdf"], "file name changed: %r" % r.files()
        p = parse(r.pdf())  # also rejects /JS, /URI and any extra object or content
        readable(p)
        assert card_words(p) == "".join(group), "hostile strings not printed literally"
        for h in group:
            assert h.encode("cp1252") not in p["plain"], "hostile string appears raw: %r" % h
        runs.append(r)
    for rr in runs:
        assert not os.path.exists(os.path.join(rr.cwd, "MADEUP")), "a command ran"
        assert os.listdir(rr.cwd) == [] and os.listdir(rr.tmp) == [], "files appeared"
        assert rr.guard_events == [], "guard saw %r" % rr.guard_events


def case_stdin_only():
    r = run(lines(SENT))
    assert r.rc == 0, r.err
    assert SENT in parse(r.pdf())["joined"], "stdin words not on the page"
    allowed = {r.out_dir, mp.FILE_STEM + ".pdf", os.path.join(r.out_dir, mp.FILE_STEM + ".pdf")}
    for path, mode, flags in r.opens:
        assert path in allowed, "opened something other than the output: %r" % (path,)
        if path != r.out_dir:
            assert flags & os.O_CREAT and flags & os.O_EXCL, "output not opened as a new file"
    assert r.opens, "no opens were recorded (the open check is vacuous)"
    os.environ["ARKHELION_PAGE"] = lines(SENT + "-ENV").decode()
    try:
        out = fresh("out")
        with open(os.path.join(out, "page.json"), "w") as f:
            f.write(lines(SENT + "-FILE").decode())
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

    refused(run(stdin=Tty(lines(SENT))), "standard input")


def case_no_argv_input():
    for argv in (
        lambda d: ["--out-dir", d, SENT],
        lambda d: [json.dumps({"lines": [SENT]})],
        lambda d: ["--out-dir", d, "--lines", SENT],
        lambda d: [SENT, "--out-dir", d],
        lambda d: [],
        lambda d: ["--out-dir"],
        lambda d: ["--out-dir="],
    ):
        out = fresh("out")
        r = run(lines("from stdin"), argv=argv(out), out_dir=out)
        assert r.rc == 2, "argument form was accepted: rc=%r" % r.rc
        assert SENT not in r.err and SENT not in r.out, "argument words were echoed"
        assert "never as arguments" in r.err, r.err
        assert r.files() == [], "a page was made from an argument"
    out = fresh("out")
    r = run(lines("from stdin"), argv=["--out-dir=" + out], out_dir=out)
    assert r.rc == 0, r.err
    assert card_words(parse(r.pdf())) == "from stdin"


def case_no_log_input():
    root_handlers = list(logging.getLogger().handlers)
    inputs = [
        lines(SENT),
        lines(SENT + "x" * 300),
        lines(SENT + "\U0001F600"),
        lines(*[SENT + " x"] * (MOST_LINES + 1)),
        page({SENT: SENT}),
        b'{"lines": ["' + SENT.encode() + b'"], "lines": ["' + SENT.encode() + b'"]}',
        b'{"lines": ["' + SENT.encode() + b'"',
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
    r = run(fixture("normal.json"))
    assert r.rc == 0, r.err
    assert os.listdir(r.tmp) == [] and os.listdir(r.cwd) == [], "temporary files left"
    assert r.files() == [mp.FILE_STEM + ".pdf"], "extra output: %r" % r.files()
    assert not os.path.exists(os.path.join(SCRIPT_DIR, "__pycache__")), "cache files left"
    r = run(lines("x" * 999))
    assert r.rc == 1 and os.listdir(r.tmp) == [] and r.files() == [], "files left after refusal"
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
    out = fresh("out")
    first = os.path.join(out, mp.FILE_STEM + ".pdf")
    with open(first, "wb") as f:
        f.write(b"keep me")
    r = run(b"{}", out_dir=out)
    assert r.rc == 0, r.err
    assert open(first, "rb").read() == b"keep me", "an existing file was replaced"
    assert r.out.strip().endswith(mp.FILE_STEM + "-2.pdf"), r.out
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
    out = fresh("out")
    r = run(lines("one/two/escape", "/one/x"), out_dir=out)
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
    # make_page.py only loads its neighbour by file path (the phone check
    # uses the re module onepage.py already holds).
    assert imports_of(SCRIPT) == {"importlib", "os", "sys"}, imports_of(SCRIPT)
    assert not (imports_of(ONEPAGE) | imports_of(SCRIPT)) & BANNED_MODULES
    r = run(fixture("normal.json"))
    assert r.rc == 0, r.err
    assert r.guard_events == [], "page maker tried %r" % r.guard_events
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
    assert os.path.abspath(OP.__file__) == os.path.abspath(ONEPAGE), "loaded another renderer"
    assert b"spec_from_file_location" in open(SCRIPT, "rb").read(), "not loaded by file path"
    # Every font file is the one the renderer pins, and every one loaded.
    for key in OP.FONT_ORDER:
        info = OP.FONTS[key]
        path = os.path.join(SCRIPT_DIR, "fonts", info["file"])
        with open(path, "rb") as f:
            assert hashlib.sha256(f.read()).hexdigest() == info["sha256"], "font changed: " + info["file"]
        assert OP.FONT_BYTES[key] is not None, "font did not load: " + info["file"]
    assert os.path.isfile(os.path.join(SCRIPT_DIR, "fonts", "OFL.txt")), "font licence missing"
    # There is no matching free blank page yet, so the footer points to the
    # list of free pages. The page carries the site's fonts: the titles, the
    # heading, the words, the labels and the wordmark.
    assert mp.TOOL is None
    p = parse(run(b"{}").pdf())
    assert pagecheck.footer_link(p, OP) == "arkhelion.ai/tools", pagecheck.footer_link(p, OP)
    assert p["fonts"] == ["SerifD", "Serif", "Sans", "SansM", "Mono"], p["fonts"]
    assert p["icons"] == 1, "the steps heading lost its icon"
    # A missing font refuses the page plainly instead of drawing a wrong one.
    saved = OP.FONT_BYTES["Sans"]
    OP.FONT_BYTES["Sans"] = None
    try:
        refused(run(b"{}"), "font files")
    finally:
        OP.FONT_BYTES["Sans"] = saved


def case_card_size_fixed():
    # The page itself says what size to check for, and how to fix it.
    assert any("3 by 5 inches" in s and "100%" in s for s in mp.STEPS), "the size check is gone"
    # Each dashed cut line is 3 by 5 inches (216 by 360 points), within one
    # point, wherever the words are. Both cards sit level, inside the page.
    seen = set()
    for raw in (b"{}", fixture("normal.json"), lines("W" * MOST_CHARS, "short"), lines(*["a b c"] * 6)):
        r = run(raw)
        assert r.rc == 0, r.err
        p = parse(r.pdf())
        readable(p)
        assert len(p["cards"]) == 2, "expected two cards"
        for x1, y1, x2, y2, dashes in p["cards"]:
            w, h = x2 - x1, y2 - y1
            assert abs(w - 216) <= 1 and abs(h - 360) <= 1, "card is %.2f by %.2f points" % (w, h)
            assert abs(w / 72 - 3) < 0.02 and abs(h / 72 - 5) < 0.02, "card is not 3 by 5 inches"
            assert x1 >= OP.LEFT and x2 <= OP.RIGHT, "card outside the margins"
            assert y1 >= OP.LOWEST_LINE and y2 <= OP.LEDE_Y - 20, "card runs into the title or footer"
            assert dashes >= 100, "the cut line is not dashed: %d dashes" % dashes
        a, b = p["cards"]
        assert a[1:4:2] == b[1:4:2] and b[0] - a[2] >= 24, "cards are not level, or too close to cut apart"
        seen.add(tuple(c[:4] for c in p["cards"]))
        # The scissors: two more line drawings, one per card.
        assert p["figures"] == 4, p["figures"]
        texts = [t for t in p["texts"] if t[2] > OP.LOWEST_LINE and t[4] not in ("SansM", "Mono", "Serif")]
        assert min(t[0] for t in texts) >= 12, "text below 12 point"
    assert len(seen) == 1, "card box moved: %r" % seen


def case_contact_lines_blank():
    # Phone numbers typed in any common shape are refused with a plain
    # correction that never repeats the digits.
    for number in ("555-123-4567", "(555) 123 4567", "+1 555 123 4567", "5551234567", "555.123.4567", "555 1234"):
        r = run(lines("Call me on " + number))
        refused(r, "'Lines', item 1, looks like a phone number. Please leave phone numbers off the typed lines "
                   "and write them by hand on the blank lines.")
        assert "555" not in r.err and "123" not in r.err, "correction echoes the number: %r" % r.err
    # Dates, small numbers and years are not phone numbers.
    ok = run(lines("Born 03/12/1985", "Room 12, floor 3", "2 cats at home", "Since 2019"))
    assert ok.rc == 0, ok.err
    # The contact stays blank on both cards: a label, then a name line and a
    # phone line with nothing written on them.
    for raw in (b"{}", fixture("normal.json"), lines("Born 03/12/1985", "Room 12, floor 3")):
        p = parse(run(raw).pdf())
        for which in (0, 1):
            c = p["cards"][which]
            texts = card_texts(p, which)
            names = [t[3] for t in texts]
            k = names.index(mp.CONTACT_LABEL.upper())
            assert names[k:] == ["EMERGENCY CONTACT", "NAME", "PHONE"], names[k:]
            for t in texts[k + 1:]:
                line = [g for g in p["gray"] if abs(g[1] - (t[2] - 1.5)) < 0.01
                        and g[0] > t[1] + OP.measure(t[3], t[0], "label") and abs(g[2] - (c[2] - mp.PAD)) < 0.01]
                assert line, "%s has no blank line beside it" % t[3]
                assert line[0][2] - line[0][0] >= 120, "%s line is too short to write on" % t[3]
            # Nothing of the person's sits in the contact block.
            assert all(t[2] < c[1] + mp.CONTACT_RISE + 8 for t in texts[k:]), "words in the contact block"
            assert all(t[2] > c[1] + mp.CONTACT_RISE + 8 for t in texts[:k]), "words in the contact block"
    # There is no box for contact details at all.
    refused(run(page({"phone": "x"})), "no box")
    refused(run(page({"contact": {"name": "x"}})), "no box")
    refused(run(page({"lines": [{"phone": "x"}]})), "must be a list of short texts")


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
