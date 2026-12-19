#!/usr/bin/env python3
"""Check the plugin folder against directory limits, and the whole repo against a private deny-list.

  python3 tools/check_plugin.py

Limits (Anthropic plugin directory pre-submission checklist, Dec 2026):
- every non-image, non-font file under 256 KiB; at most 512 files in the plugin folder
- no PDFs, ZIPs, .ico or other binaries; no symlinks; no .DS_Store / Thumbs.db / __MACOSX
- Windows-safe names; README >= 40 words outside code blocks; LICENSE present
- both manifests carry the same name and version

Private deny-list: if ~/.config/nutra-brand-from-zero/deny.txt exists (one term per line), the
repo is searched for those terms (case-insensitive). Use it for client names, licence numbers and
addresses that must never be published. The list itself stays outside the repo.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGIN = os.path.join(ROOT, "plugins", "nutra-brand-from-zero")
OK_BINARY = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".ttf", ".otf", ".woff", ".woff2")
BAD_EXT = (".pdf", ".zip", ".ico", ".exe", ".dll", ".so", ".dylib", ".docx", ".xlsx", ".mcpb", ".dxt")
JUNK = (".DS_Store", "Thumbs.db", "desktop.ini")
DENY = os.path.expanduser("~/.config/nutra-brand-from-zero/deny.txt")


def words_outside_code(md):
    md = re.sub(r"```.*?```", " ", md, flags=re.S)
    return len(re.findall(r"[A-Za-z0-9][\w'-]*", md))


def main():
    problems, files = [], []
    for dirpath, dirnames, filenames in os.walk(PLUGIN):
        dirnames[:] = [d for d in dirnames if d != "results"]
        for d in dirnames:
            if d == "__MACOSX" or d == "__pycache__":
                problems.append("junk folder: %s" % os.path.relpath(os.path.join(dirpath, d), ROOT))
        for f in filenames:
            p = os.path.join(dirpath, f)
            rel = os.path.relpath(p, ROOT)
            files.append(rel)
            if os.path.islink(p):
                problems.append("symlink: %s" % rel)
            if f in JUNK:
                problems.append("system file: %s" % rel)
            low = f.lower()
            if low.endswith(BAD_EXT):
                problems.append("binary type held by the directory: %s" % rel)
            if not low.endswith(OK_BINARY) and os.path.getsize(p) > 256 * 1024:
                problems.append("over 256 KiB: %s (%d KiB)" % (rel, os.path.getsize(p) // 1024))
            if re.search(r'[:<>"|?*]|[. ]$', f) or f.split(".")[0].lower() in ("con", "prn", "aux", "nul"):
                problems.append("not Windows-safe: %s" % rel)
    lower = {}
    for rel in files:
        k = rel.lower()
        if k in lower:
            problems.append("names differ only by case: %s / %s" % (lower[k], rel))
        lower[k] = rel
    if len(files) > 512:
        problems.append("plugin has %d files (> 512)" % len(files))
    readme = os.path.join(PLUGIN, "README.md")
    if not os.path.exists(readme) or words_outside_code(open(readme, encoding="utf-8").read()) < 40:
        problems.append("plugin README missing or under 40 words")
    if not os.path.exists(os.path.join(PLUGIN, "LICENSE")):
        problems.append("plugin LICENSE missing")
    a = json.load(open(os.path.join(PLUGIN, ".claude-plugin", "plugin.json")))
    b = json.load(open(os.path.join(PLUGIN, "plugin.json")))
    m = json.load(open(os.path.join(ROOT, ".claude-plugin", "marketplace.json")))
    if (a["name"], a["version"]) != (b["name"], b["version"]):
        problems.append("manifest name/version differ: %s %s vs %s %s" % (a["name"], a["version"], b["name"], b["version"]))
    entry = [p for p in m["plugins"] if p["name"] == a["name"]]
    if not entry:
        problems.append("marketplace has no entry named %s" % a["name"])
    elif entry[0].get("version") and entry[0]["version"] != a["version"]:
        problems.append("marketplace version %s != plugin version %s" % (entry[0]["version"], a["version"]))

    if os.path.exists(DENY):
        terms = [t.strip() for t in open(DENY, encoding="utf-8") if t.strip() and not t.startswith("#")]
        for dirpath, dirnames, filenames in os.walk(ROOT):
            dirnames[:] = [d for d in dirnames if d not in (".git", "results", "node_modules", "out")]
            for f in filenames:
                p = os.path.join(dirpath, f)
                try:
                    text = open(p, encoding="utf-8").read().lower()
                except (UnicodeDecodeError, OSError):
                    continue
                for t in terms:
                    if t.lower() in text:
                        problems.append("deny-list term found in %s" % os.path.relpath(p, ROOT))
                        break
        print("deny-list: %d terms checked" % len(terms))
    else:
        print("deny-list: none at %s (optional)" % DENY)

    print("plugin files: %d" % len(files))
    for p in problems:
        print("PROBLEM: " + p)
    print("OK" if not problems else "%d problem(s)" % len(problems))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
