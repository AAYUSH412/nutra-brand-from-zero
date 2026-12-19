#!/usr/bin/env python3
"""Scan product names, taglines, label text and web copy for claims FSSAI and Indian law restrict.

  python3 scripts/claims_scan.py --spec spec.json          # product.name, fancy_name, brand, claims
  python3 scripts/claims_scan.py --text "India's #1 libido booster"
  python3 scripts/claims_scan.py copy.txt page.html          # files; one segment per line / sentence
  python3 scripts/claims_scan.py --json ...                   # machine-readable
  python3 scripts/claims_scan.py --strict-body-parts ...      # treat organ/body-part words as BLOCK

Python 3.9+, standard library only. Patterns: data/claims-patterns.json.
Lines that are themselves mandatory statements ("NOT FOR MEDICINAL USE", "Consult a physician
if you are under medical treatment" …) are skipped, so a correct label does not flag itself.
A match is a prompt to look, not a verdict: the report says why and cites the rule.
Exit code 1 when there is at least one BLOCK finding.
"""
import argparse
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data", "claims-patterns.json")
DISCLAIMER = ("A pattern scan, not a legal opinion. Context matters: review every hit, and have claims "
              "reviewed before printing or publishing.")


def load_patterns(path=DATA):
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    safe = [re.compile(p, re.I) for p in d["safe_phrases"]]
    groups = []
    for g in d["groups"]:
        groups.append(dict(g, compiled=[re.compile(p, re.I) for p in g["patterns"]]))
    return safe, groups


def segments_from_text(text):
    text = re.sub(r"<script.*?</script>|<style.*?</style>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", "\n", text)
    text = html.unescape(text)
    out = []
    for line in text.splitlines():
        for part in re.split(r"(?<=[.!?])\s+", line):
            part = part.strip()
            if part:
                out.append(part)
    return out


def scan(segments, strict_body_parts=False, patterns=None):
    safe, groups = patterns or load_patterns()
    hits = []
    for where, seg in segments:
        masked = seg
        for s in safe:
            masked = s.sub(lambda m: " " * len(m.group(0)), masked)
        for g in groups:
            for rx in g["compiled"]:
                for m in rx.finditer(masked):
                    sev = g["severity"]
                    if g["id"] == "body-part" and strict_body_parts:
                        sev = "block"
                    hits.append({"severity": sev, "group": g["id"], "match": seg[m.start():m.end()],
                                 "text": seg, "where": where, "why": g["why"], "source": g["source"]})
    # one hit per (segment, group, match)
    seen, uniq = set(), []
    for h in hits:
        k = (h["where"], h["text"], h["group"], h["match"].lower())
        if k not in seen:
            seen.add(k)
            uniq.append(h)
    return uniq


def spec_segments(spec):
    p = spec.get("product", {})
    segs = []
    for k in ("brand", "name", "fancy_name", "directions"):
        if p.get(k):
            segs.append(("product.%s" % k, p[k]))
    for i, c in enumerate(spec.get("claims") or []):
        segs.append(("claims[%d]" % i, c))
    for i, ing in enumerate(spec.get("ingredients") or []):
        if (ing.get("branded") or {}).get("mark"):
            segs.append(("ingredients[%d].branded" % i, ing["branded"]["mark"]))
    return segs


def report_md(hits):
    order = {"block": 0, "warn": 1, "info": 2}
    lines = ["## Claims scan", ""]
    if not hits:
        lines.append("No restricted wording found by the pattern scan.")
    else:
        lines += ["| | Where | Text | Match | Why | Rule |", "|---|---|---|---|---|---|"]
        for h in sorted(hits, key=lambda x: order[x["severity"]]):
            lines.append("| %s | %s | %s | **%s** | %s | %s |" % (
                h["severity"].upper(), h["where"], h["text"].replace("|", "\\|"), h["match"], h["why"], h["source"]))
    b = sum(1 for h in hits if h["severity"] == "block")
    w = sum(1 for h in hits if h["severity"] == "warn")
    lines += ["", "Blockers: %d · Warnings: %d" % (b, w), "", "_%s_" % DISCLAIMER]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*")
    ap.add_argument("--spec")
    ap.add_argument("--text", action="append", default=[])
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict-body-parts", action="store_true")
    a = ap.parse_args()
    segs = []
    if a.spec:
        with open(a.spec, encoding="utf-8") as f:
            segs += spec_segments(json.load(f))
    for i, t in enumerate(a.text):
        segs.append(("text[%d]" % i, t))
    for path in a.files:
        with open(path, encoding="utf-8", errors="replace") as f:
            for n, s in enumerate(segments_from_text(f.read())):
                segs.append(("%s:%d" % (os.path.basename(path), n + 1), s))
    if not segs:
        ap.error("give --spec, --text or files")
    hits = scan(segs, a.strict_body_parts)
    if a.json:
        print(json.dumps({"hits": hits, "disclaimer": DISCLAIMER}, indent=2, ensure_ascii=False))
    else:
        print(report_md(hits))
    sys.exit(1 if any(h["severity"] == "block" for h in hits) else 0)


if __name__ == "__main__":
    main()
