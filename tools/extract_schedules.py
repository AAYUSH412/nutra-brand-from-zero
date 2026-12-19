#!/usr/bin/env python3
"""Cut the FSSAI schedule tables out of markdown conversions of the official PDFs.

Usage:
  python3 tools/extract_schedules.py --nutra2016 <Compendium_Nutra_29_09_2021.md> \
      --direction2022 <Direction_Nutra_30_03_2022.md> --out shared/references/schedules

The markdown inputs are made with `firecrawl scrape <pdf-url> --formats markdown`
or `pdftotext -layout`. They are not committed: only the cut tables are.
Each output file starts with a header naming the source PDF and the date it was cut,
and a warning that the table is a machine conversion to be confirmed against the PDF.
"""
import argparse
import datetime
import os
import re
import sys

NUTRA_2016_PDF = "https://fssai.gov.in/upload/uploadfiles/files/Compendium_Nutra_29_09_2021.pdf"
DIRECTION_2022_PDF = "https://www.fssai.gov.in/upload/advisories/2022/03/6243ef28079ceDirection_Nutra_30_03_2022.pdf"

# (output file, source key, start marker regex, end marker regex, title, framework note)
CUTS = [
    ("2022-schedule-I-nutrients.md", "d2022", r"^\*\*Schedule – I\*\*", r"^\*\*Schedule – II\*\*",
     "Schedule I: Nutrients (vitamins, minerals, amino acids and other nutrients)",
     "FSS (Nutra) Regulations, 2022, operationalised by the FSSAI Direction of 29/30 March 2022 (in force 1 April 2022)"),
    ("2022-schedule-II-botanicals.md", "d2022", r"^\*\*Schedule – II\*\*", r"^\*\*Schedule – III\*\*",
     "Schedule II: Plant or botanicals",
     "FSS (Nutra) Regulations, 2022, operationalised by the FSSAI Direction of 29/30 March 2022 (in force 1 April 2022)"),
    ("2022-schedule-III-nutraceutical-ingredients.md", "d2022", r"^\*\*Schedule – III\*\*", r"^\*\*Schedule IV\*\*",
     "Schedule III: Molecules / isolates / extracts other than Schedule II (the nutraceutical list)",
     "FSS (Nutra) Regulations, 2022, operationalised by the FSSAI Direction of 29/30 March 2022 (in force 1 April 2022)"),
    ("2022-schedule-IV-prebiotics-probiotics.md", "d2022", r"^\*\*Schedule IV\*\*", r"include in this Schedule\.”",
     "Schedule IV: Prebiotics and probiotics",
     "FSS (Nutra) Regulations, 2022, operationalised by the FSSAI Direction of 29/30 March 2022 (in force 1 April 2022)"),
    ("2016-schedule-IV-botanicals.md", "n2016", r"^# Amendment for substitution of Schedule IV", r"^## Schedule – VA",
     "Schedule IV: List of plant or botanical ingredients (as substituted by the 2021 amendment)",
     "FSS (Health Supplements, Nutraceuticals, FSDU, FSMP, Functional Food and Novel Food) Regulations, 2016, compendium as on 29 Sep 2021. This is the schedule the FSSAI advisory of 15 Oct 2026 cites"),
    ("2016-schedule-VI-nutraceuticals.md", "n2016", r"^## Schedule –VI", r"^## Schedule –VII",
     "Schedule VI: List of ingredients as nutraceuticals",
     "FSS (Health Supplements, Nutraceuticals, FSDU, FSMP, Functional Food and Novel Food) Regulations, 2016, compendium as on 29 Sep 2021"),
]

NOISE = [
    re.compile(r"^Page \*\*\d+\*\* of \*\*\d+\*\*"),
    re.compile(r"^\* \* \*\s*$"),
    re.compile(r"^---\s*$"),
]


def cut(lines, start_re, end_re):
    start = end = None
    s, e = re.compile(start_re), re.compile(end_re)
    for i, line in enumerate(lines):
        if start is None and s.search(line):
            start = i
        elif start is not None and e.search(line):
            end = i + 1 if "include in this Schedule" in end_re else i
            break
    if start is None or end is None:
        return None
    body = [l.rstrip() for l in lines[start:end] if not any(n.search(l) for n in NOISE)]
    out, blank = [], False
    for l in body:
        if not l.strip():
            if blank:
                continue
            blank = True
        else:
            blank = False
        out.append(l)
    return "\n".join(out).strip() + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nutra2016", required=True)
    ap.add_argument("--direction2022", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    src = {
        "n2016": (open(a.nutra2016, encoding="utf-8").read().splitlines(), NUTRA_2016_PDF),
        "d2022": (open(a.direction2022, encoding="utf-8").read().splitlines(), DIRECTION_2022_PDF),
    }
    os.makedirs(a.out, exist_ok=True)
    today = datetime.date.today().isoformat()
    failed = False
    for fname, key, s, e, title, framework in CUTS:
        lines, pdf = src[key]
        body = cut(lines, s, e)
        if body is None:
            print("FAILED to find %s in %s" % (fname, key), file=sys.stderr)
            failed = True
            continue
        header = (
            "# %s\n\n"
            "- framework: %s\n"
            "- source_pdf: %s\n"
            "- cut_on: %s\n"
            "- method: machine conversion of the official PDF to markdown, then cut at the schedule headings\n\n"
            "> **Confirm before relying on a row.** Tables converted from PDF can split or merge cells.\n"
            "> Search this file to find candidates fast, then confirm the final row against the official PDF.\n\n"
        ) % (title, framework, pdf, today)
        path = os.path.join(a.out, fname)
        with open(path, "w", encoding="utf-8") as f:
            f.write(header + body)
        print("%-48s %7d bytes" % (fname, os.path.getsize(path)))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
