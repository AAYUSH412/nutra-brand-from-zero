#!/usr/bin/env python3
"""Search the FSSAI schedule tables for an ingredient. Python 3.9+, standard library only.

  python3 scripts/find_ingredient.py "withania somnifera"
  python3 scripts/find_ingredient.py ashwagandha piperine --json

Searches every file in references/schedules/ (2016 and 2022 frameworks) and prints each matching
entry with all its rows (plant row + part rows), so the part and the daily range are visible.
Matching is case-insensitive on any cell. Several terms are searched separately.

Always confirm the final row against the official PDF named at the top of each schedule file.
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCHED = os.path.join(os.path.dirname(HERE), "references", "schedules")


def parse_entries(path):
    """Group table rows by their S. No. Returns list of (number, [cells-rows])."""
    entries, cur_no, cur_rows, section = [], None, [], ""
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        if line.startswith("#") or line.startswith("**"):
            section = line.strip("#* ").strip()
        if not line.startswith("|") or line.startswith("| ---") or line.startswith("|---"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not cells or cells[0].lower().startswith(("s.", "sl", "s no", "sr", "no")):
            continue
        m = re.match(r"^\\?\[?(\d+)\.?\]?$", cells[0])
        no = m.group(1) if m else None
        if no is not None and no != cur_no:
            if cur_rows:
                entries.append((cur_no, cur_rows, section))
            cur_no, cur_rows = no, []
        cur_rows.append(cells)
    if cur_rows:
        entries.append((cur_no, cur_rows, section))
    return entries


def search(term):
    t = term.lower().strip()
    results = []
    if not os.path.isdir(SCHED):
        print("schedules folder not found: %s" % SCHED, file=sys.stderr)
        return results
    for fname in sorted(os.listdir(SCHED)):
        if not fname.endswith(".md"):
            continue
        for no, rows, section in parse_entries(os.path.join(SCHED, fname)):
            blob = " ".join(" ".join(r) for r in rows).lower()
            if t in blob:
                results.append({"file": fname, "no": no, "section": section, "rows": rows})
    return results


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("terms", nargs="+")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    out = {t: search(t) for t in a.terms}
    if a.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return
    for term, hits in out.items():
        print("\n=== %s: %d entr%s" % (term, len(hits), "y" if len(hits) == 1 else "ies"))
        if not hits:
            print("  NOT FOUND in any schedule. Try the Latin name, a synonym, or the common name.")
            print("  Unlisted ingredients need FSSAI prior approval (2022 reg 5(3); 2016 reg 7(2)(iv)).")
        for h in hits:
            print("\n  [%s] #%s" % (h["file"], h["no"]))
            for r in h["rows"]:
                print("    | " + " | ".join(r) + " |")
    print("\nConfirm each row against the official PDF named at the top of the schedule file.")


if __name__ == "__main__":
    main()
