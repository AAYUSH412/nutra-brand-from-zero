#!/usr/bin/env python3
"""Copy shared/ files into each skill folder so every skill is self-contained.

  python3 tools/sync_shared.py          # copy
  python3 tools/sync_shared.py --check  # exit 1 if any copy differs (CI)

Why: `npx skills add` and other clients install skill folders on their own, without the rest of
the plugin. So each skill carries the references, data and scripts it uses. Edit files in
shared/ only; the copies are generated. SKILL.md files are written by hand and never touched here.
"""
import argparse
import filecmp
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHARED = os.path.join(ROOT, "shared")
SKILLS = os.path.join(ROOT, "plugins", "nutra-brand-from-zero", "skills")

# Rule files link to one another, so a skill that carries any of them carries all of them.
RULES = [
    "references/README.md", "references/sources.md", "references/nutra-regulations.md",
    "references/botanical-advisory-2026-10-15.md", "references/labelling-display.md",
    "references/advertising-claims.md", "references/dmr-act-1954.md",
    "references/trademarks-branded-ingredients.md", "references/legal-metrology.md",
    "references/rda-and-nutrition-panel.md", "references/schedules/",
]
DATA = ["data/salts.json", "data/annexure-i-botanicals.json"]
COMMON = ["scripts/nutra_common.py"] + DATA

MAP = {
    "nutra-market-research": RULES + [
        "scripts/price_per_serving.py", "scripts/claims_scan.py", "scripts/find_ingredient.py",
        "data/claims-patterns.json", "references/market-research-method.md",
        "assets/market-brief-template.md", "assets/competitors-template.csv"],
    "fssai-product-category": RULES + COMMON + ["scripts/find_ingredient.py", "spec/"],
    "nutra-formulation-limits": RULES + COMMON + ["scripts/check_formulation.py", "scripts/find_ingredient.py", "spec/"],
    "nutra-claims-check": RULES + ["scripts/claims_scan.py", "data/claims-patterns.json"],
    "fssai-label-content": RULES + COMMON + ["scripts/build_label_content.py", "scripts/claims_scan.py",
                                             "data/claims-patterns.json", "spec/"],
    "nutra-label-artwork": RULES + ["scripts/render_label.mjs", "references/artwork-rules.md", "assets/tokens.example.json"],
    "nutra-design-concepts": ["scripts/inspect_asset.py", "references/design-workflow.md",
                              "references/artwork-rules.md", "assets/prompts/"],
    "nutra-print-handoff": ["scripts/pdf_check.py", "references/print-handoff.md", "references/artwork-rules.md",
                            "references/trademarks-branded-ingredients.md"],
    "fssai-regulatory-watch": RULES + ["scripts/fetch_fssai.py", "references/watch-method.md"],
}


def expand(item):
    src = os.path.join(SHARED, item)
    if item.endswith("/"):
        for dirpath, _, files in os.walk(src):
            for f in sorted(files):
                if f.startswith("."):
                    continue
                full = os.path.join(dirpath, f)
                yield os.path.relpath(full, SHARED)
    else:
        yield item


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    bad = 0
    for skill, items in MAP.items():
        sdir = os.path.join(SKILLS, skill)
        if not os.path.isfile(os.path.join(sdir, "SKILL.md")):
            print("missing SKILL.md: %s" % skill)
            bad += 1
        wanted = set()
        for item in items:
            for rel in expand(item):
                wanted.add(rel)
                src, dst = os.path.join(SHARED, rel), os.path.join(sdir, rel)
                if a.check:
                    if not os.path.exists(dst) or not filecmp.cmp(src, dst, shallow=False):
                        print("out of sync: %s/%s" % (skill, rel))
                        bad += 1
                else:
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    shutil.copy2(src, dst)
        # remove generated files that are no longer mapped (never SKILL.md)
        for sub in ("scripts", "data", "references", "assets", "spec"):
            base = os.path.join(sdir, sub)
            for dirpath, _, files in os.walk(base):
                for f in files:
                    rel = os.path.relpath(os.path.join(dirpath, f), sdir)
                    if rel not in wanted:
                        if a.check:
                            print("stale file: %s/%s" % (skill, rel))
                            bad += 1
                        else:
                            os.remove(os.path.join(dirpath, f))
    if a.check:
        print("in sync" if not bad else "%d problem(s)" % bad)
        sys.exit(1 if bad else 0)
    print("synced %d skills" % len(MAP))


if __name__ == "__main__":
    main()
