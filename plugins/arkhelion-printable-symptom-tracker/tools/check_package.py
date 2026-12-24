#!/usr/bin/env python3
"""Check this plugin package before it is exported or zipped.

    python3 -I plugins/arkhelion-appointment-page/tools/check_package.py
    python3 -I plugins/arkhelion-appointment-page/tools/check_package.py --zip OUT.zip

It fails (exit 1) when:
- a file is in the plugin folder but not in PACKAGE_FILES.txt, or the
  other way round, or any entry is a link;
- a file is not plain UTF-8 text, or is 256 KiB or larger. The
  exceptions are the listing icon, .claude-plugin/icon.png, which must be
  the exact Arkhelion icon (SHA-256 pinned below), a square PNG of 512 to
  2048 pixels and under 2 MB, the one sample page picture,
  assets/sample-page.webp, pinned the same way, and the page's font files in
  scripts/fonts/, which must be the exact files pinned below (the site's
  own Source Serif 4, Source Sans 3 and Geist Mono, cut down and renamed
  under their open font licence, whose text is pinned too);
- plugin.json or marketplace.json break the rules in Anthropic's plugin
  docs (names, relative paths, one plugin), or declare hooks, servers,
  commands, agents or settings this package must not have;
- SKILL.md has a bad name or description;
- the README is shorter than 40 words, or any file holds a web link other
  than the one waitlist link and the one link to the matching free page on
  arkhelion.ai in the README, and the home (that same free page),
  privacy and support links in plugin.json.

With --zip it also writes the custom skill ZIP, with the skill folder as the
top level (appointment-page/SKILL.md), and prints its SHA-256. It never
replaces an existing file. Standard library only. No network.
"""

import hashlib
import json
import os
import re
import sys
import zipfile

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "printable-symptom-tracker"  # the skill name; the plugin folder and listing carry the brand
PLUGIN_NAME = "arkhelion-printable-symptom-tracker"
SKILL_DIR = os.path.join("skills", NAME)
VIA_LINK = "https://arkhelion.ai/?via=plugin-printable-symptom-tracker#join"
TOOL_LINK = "https://arkhelion.ai/tools/diary-pages/"  # the matching free page, linked once from the README
TEST_ONLY_LINK = "https://example.invalid/"  # a hostile test string; .invalid never resolves
MANIFEST_LINKS = ("https://arkhelion.ai/privacy/#plugins", "https://arkhelion.ai/support/")  # directory policy 3A, 3B
MAX_BYTES = 256 * 1024
ICON_REL = ".claude-plugin/icon.png"  # the listing icon
ICON_SHA256 = "9f05e5a683ce017a2e423bec9981b538cc3bef51cbf21c1d7fbb47f55798f4a7"  # this plugin's own icon (2026-12-11)
ICON_MAX_BYTES = 2 * 1024 * 1024
SAMPLE_REL = "assets/sample-page.webp"  # the one picture in the README
SAMPLE_SHA256 = "3161f397be12a310b30079edfb14ba1bbdc27e1ede738a96f18bdfea82c9aae3"  # this plugin's own sample page
FONT_DIR = SKILL_DIR.replace(os.sep, "/") + "/scripts/fonts/"
FONT_SHA256 = {  # pinned copies of the shared page fonts
    "ArkPageMono-Regular.ttf": "0d0987ebfcdd6d1cf4bd92f17fb63dac18e4314fc6124db3713fd210a1869cd6",
    "ArkPageSans-Medium.ttf": "fe63c220c18edf56f3a4b055f577aeb3c1081f8f3ff9a48e77befcd25603aea8",
    "ArkPageSans-Regular.ttf": "0b1f7a78aeacad2a9b9d48c4eea06efc2aba5070d1831dae4c0d442eeb721c9e",
    "ArkPageSerif-Light.ttf": "676978e6904ed5b766ffce8bdf8c5a257376e4f09030cc5a7a304092a338ca20",
    "ArkPageSerifDisplay-Light.ttf": "3db61ebba31a5e983b9d1597d58946055718e33a238fd2c3e6cd73a612ef3f9f",
    "OFL.txt": "278dfbf6a07b275445ee3501aeeae255d3fd063c0b9458f20f90c440bbadb53a",
}
NAME_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,62}[a-z0-9])?$")
PATH_RE = re.compile(r"^[A-Za-z0-9._-]+(?:/[A-Za-z0-9._-]+)*$")
JUNK = {".DS_Store", "Thumbs.db", "desktop.ini", "__MACOSX", "__pycache__"}
RESERVED_MARKETPLACES = {
    "claude-code-marketplace", "claude-code-plugins", "claude-plugins-official",
    "anthropic-marketplace", "anthropic-plugins", "agent-skills", "anthropic-agent-skills",
    "claude-community", "claude-plugins-community", "healthcare", "inline", "builtin",
    "skills-dir", "synced", "claude-plugin-test", "npm", "pip", "uv", "cargo", "github", "gh",
}
FORBIDDEN_KEYS = {"hooks", "mcpServers", "lspServers", "commands", "agents", "userConfig",
                  "channels", "settings", "outputStyles", "workflows", "experimental",
                  "dependencies", "monitors", "themes"}
LINK_RE = re.compile(r"https?://[^\s)\]>\"'`]+")


def listed():
    with open(os.path.join(PKG, "PACKAGE_FILES.txt"), encoding="utf-8") as f:
        lines = [ln.strip() for ln in f]
    return [ln for ln in lines if ln and not ln.startswith("#")]


def on_disk(errors):
    found = []
    for root, dirs, files in os.walk(PKG, followlinks=False):
        for d in list(dirs):
            full = os.path.join(root, d)
            if os.path.islink(full):
                errors.append("link in package: %s" % os.path.relpath(full, PKG))
                dirs.remove(d)
            elif d in JUNK:
                errors.append("junk folder in package: %s" % os.path.relpath(full, PKG))
                dirs.remove(d)
        for name in files:
            full = os.path.join(root, name)
            rel = os.path.relpath(full, PKG).replace(os.sep, "/")
            if os.path.islink(full):
                errors.append("link in package: %s" % rel)
                continue
            found.append(rel)
    return sorted(found)


def read_text(rel, errors):
    with open(os.path.join(PKG, rel), "rb") as f:
        data = f.read()
    if len(data) >= MAX_BYTES:
        errors.append("file too large (256 KiB or more): %s" % rel)
    if b"\x00" in data:
        errors.append("binary file: %s" % rel)
        return ""
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        errors.append("not UTF-8 text: %s" % rel)
        return ""


def check_icon(errors):
    with open(os.path.join(PKG, ICON_REL), "rb") as f:
        data = f.read()
    if hashlib.sha256(data).hexdigest() != ICON_SHA256:
        return errors.append("icon is not this plugin's pinned icon: %s" % ICON_REL)
    if len(data) >= ICON_MAX_BYTES or data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        return errors.append("icon must be a PNG under 2 MB: %s" % ICON_REL)
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    if width != height or not 512 <= width <= 2048:
        errors.append("icon must be square, 512 to 2048 pixels: %s" % ICON_REL)


def check_sample(have, errors):
    """The README shows one real sample page, the exact pinned WebP."""
    if SAMPLE_REL not in have:
        return errors.append("sample page picture missing: %s" % SAMPLE_REL)
    with open(os.path.join(PKG, SAMPLE_REL), "rb") as f:
        data = f.read()
    if hashlib.sha256(data).hexdigest() != SAMPLE_SHA256:
        errors.append("sample page is not this plugin's pinned picture: %s" % SAMPLE_REL)
    if data[:4] != b"RIFF" or data[8:12] != b"WEBP":
        errors.append("sample page must be a WebP: %s" % SAMPLE_REL)
    if len(re.findall(r"!\[[^\]]+\]\(%s\)" % re.escape(SAMPLE_REL), read_text("README.md", errors))) != 1:
        errors.append("README must show the sample page exactly once, with alt text")


def check_fonts(have, errors):
    """The font files and their licence must be the exact pinned files."""
    for name, digest in FONT_SHA256.items():
        rel = FONT_DIR + name
        if rel not in have:
            errors.append("font file missing: %s" % rel)
            continue
        with open(os.path.join(PKG, rel), "rb") as f:
            data = f.read()
        if hashlib.sha256(data).hexdigest() != digest:
            errors.append("font file is not the pinned file: %s" % rel)
        if name.endswith(".ttf") and data[:4] != b"\x00\x01\x00\x00":
            errors.append("font file is not TrueType: %s" % rel)
    for rel in have:
        if rel.startswith(FONT_DIR) and rel[len(FONT_DIR):] not in FONT_SHA256:
            errors.append("unexpected file in the font folder: %s" % rel)


def rel_path_ok(value):
    return isinstance(value, str) and value.startswith("./") and ".." not in value and "\\" not in value


def check_plugin_json(errors):
    p = json.load(open(os.path.join(PKG, ".claude-plugin", "plugin.json"), encoding="utf-8"))
    if not isinstance(p, dict):
        return errors.append("plugin.json is not an object")
    if p.get("name") != PLUGIN_NAME or not NAME_RE.match(p.get("name", "")):
        errors.append("plugin.json name must be %r" % PLUGIN_NAME)
    for key in FORBIDDEN_KEYS & set(p):
        errors.append("plugin.json must not declare %r" % key)
    for key in ("version", "description", "license"):
        if not isinstance(p.get(key), str) or not p[key].strip():
            errors.append("plugin.json needs %r" % key)
    if not isinstance(p.get("author"), dict) or not str(p["author"].get("name", "")).strip():
        errors.append("plugin.json needs author.name")
    if p.get("homepage") != TOOL_LINK:
        errors.append("plugin.json homepage must be the matching free page: %s" % TOOL_LINK)
    if "skills" in p:
        vals = p["skills"] if isinstance(p["skills"], list) else [p["skills"]]
        if not all(rel_path_ok(v) for v in vals):
            errors.append("plugin.json skills paths must start with ./ and stay inside")
    known = {"name", "displayName", "version", "description", "author", "license", "keywords",
             "homepage", "repository", "skills", "icon", "documentationUrl", "supportUrl",
             "privacyPolicyUrl", "termsOfServiceUrl", "$schema", "defaultEnabled", "metadata"}
    for key in set(p) - known:
        errors.append("plugin.json has an unknown key %r" % key)
    return p


def check_marketplace_json(errors):
    m = json.load(open(os.path.join(PKG, ".claude-plugin", "marketplace.json"), encoding="utf-8"))
    if not isinstance(m, dict):
        return errors.append("marketplace.json is not an object")
    name = m.get("name", "")
    if not isinstance(name, str) or not re.match(r"^[A-Za-z0-9][A-Za-z0-9._-]*$", name) or ".." in name:
        errors.append("marketplace.json name is not valid")
    elif name.lower() in RESERVED_MARKETPLACES or name.lower().startswith("claudeai-"):
        errors.append("marketplace.json name is reserved")
    if not isinstance(m.get("owner"), dict) or not str(m["owner"].get("name", "")).strip():
        errors.append("marketplace.json needs owner.name")
    plugins = m.get("plugins")
    if not isinstance(plugins, list) or len(plugins) != 1:
        return errors.append("marketplace.json must list exactly one plugin")
    entry = plugins[0]
    if not isinstance(entry, dict) or entry.get("name") != PLUGIN_NAME:
        errors.append("marketplace entry name must be %r" % PLUGIN_NAME)
    if not isinstance(entry, dict) or entry.get("source") != "./":
        errors.append("marketplace entry source must be ./ (the plugin is the repository root)")
    for key in FORBIDDEN_KEYS & set(entry if isinstance(entry, dict) else {}):
        errors.append("marketplace entry must not declare %r" % key)
    return m


def check_skill(errors):
    rel = SKILL_DIR.replace(os.sep, "/") + "/SKILL.md"
    text = read_text(rel, errors)
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return errors.append("SKILL.md has no front matter")
    fields = {}
    for line in m.group(1).split("\n"):
        k, sep, v = line.partition(":")
        if not sep:
            errors.append("SKILL.md front matter line is not key: value")
            continue
        fields[k.strip()] = v.strip()
    if set(fields) != {"name", "description"}:
        errors.append("SKILL.md front matter must hold only name and description")
    if fields.get("name") != NAME:
        errors.append("SKILL.md name must match its folder %r" % NAME)
    desc = fields.get("description", "")
    if not desc or len(desc) > 1024:
        errors.append("SKILL.md description must be 1 to 1024 characters")


def check_links_and_readme(files, errors):
    for rel in files:
        text = read_text(rel, errors)
        for link in LINK_RE.findall(text):
            if rel == "README.md" and link in (VIA_LINK, TOOL_LINK):
                continue
            if rel.startswith("tests/") and link == TEST_ONLY_LINK:
                continue
            if rel == ".claude-plugin/plugin.json" and link in MANIFEST_LINKS + (TOOL_LINK,):
                continue
            if rel == "tools/check_package.py" and link in (VIA_LINK, TOOL_LINK, TEST_ONLY_LINK) + MANIFEST_LINKS:
                continue
            errors.append("web link not allowed in %s" % rel)
    readme = read_text("README.md", errors)
    if readme.count(VIA_LINK) != 1:
        errors.append("README must hold the waitlist link exactly once")
    if readme.count(TOOL_LINK) != 1:
        errors.append("README must link the matching free page exactly once: %s" % TOOL_LINK)
    prose = re.sub(r"```.*?```", " ", readme, flags=re.S)
    if len(re.findall(r"[A-Za-z0-9']+", prose)) < 40:
        errors.append("README must have at least 40 words outside code blocks")


def build_zip(out):
    if os.path.lexists(out):
        raise SystemExit("refusing to replace %s" % out)
    src = os.path.join(PKG, SKILL_DIR)
    entries = []
    for root, _dirs, files in os.walk(src):
        for name in files:
            full = os.path.join(root, name)
            entries.append((NAME + "/" + os.path.relpath(full, src).replace(os.sep, "/"), full))
    with open(out, "xb") as raw, zipfile.ZipFile(raw, "w", zipfile.ZIP_DEFLATED) as z:
        for arc, full in sorted(entries):
            info = zipfile.ZipInfo(arc, date_time=(1980, 1, 1, 0, 0, 0))
            info.external_attr = (0o644 << 16)
            info.compress_type = zipfile.ZIP_DEFLATED
            with open(full, "rb") as f:
                z.writestr(info, f.read())
    with open(out, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest(), [a for a, _ in sorted(entries)]


def main(argv):
    errors = []
    want = listed()
    have = on_disk(errors)
    for rel in want:
        if not PATH_RE.match(rel) or ".." in rel.split("/"):
            errors.append("bad path in PACKAGE_FILES.txt: %s" % rel)
    for rel in sorted(set(have) - set(want)):
        errors.append("not in the package manifest: %s" % rel)
    for rel in sorted(set(want) - set(have)):
        errors.append("listed but missing: %s" % rel)
    for rel in have:
        if os.path.basename(rel) in JUNK:
            errors.append("junk file in package: %s" % rel)
    check_plugin_json(errors)
    check_marketplace_json(errors)
    check_skill(errors)
    if ICON_REL in have and ICON_REL in want:
        check_icon(errors)
    check_sample(have, errors)
    check_fonts(have, errors)
    # Pinned files are checked by their hash above: the fonts are binary and
    # the licence text keeps its authors' own web addresses, as it must.
    check_links_and_readme([r for r in have if r in want and r not in (ICON_REL, SAMPLE_REL)
                            and not r.startswith(FONT_DIR)], errors)
    if errors:
        for e in errors:
            print("FAIL " + e)
        print("PACKAGE NOT OK (%d problems)" % len(errors))
        return 1
    print("PACKAGE OK (%d files)" % len(have))
    if argv[:1] == ["--zip"] and len(argv) == 2:
        digest, names = build_zip(argv[1])
        for n in names:
            print("  " + n)
        print("ZIP %s sha256=%s" % (argv[1], digest))
    elif argv:
        print("usage: check_package.py [--zip OUT.zip]")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
