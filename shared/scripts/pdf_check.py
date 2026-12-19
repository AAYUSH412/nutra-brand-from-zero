#!/usr/bin/env python3
"""Inspect a label PDF for print, set TrimBox/BleedBox, and write the printer's READ-ME.

  python3 scripts/pdf_check.py label.pdf                                   # report
  python3 scripts/pdf_check.py label.pdf --set-boxes --render-report out/render-report.json \
          --out label-press.pdf                                            # add TrimBox/BleedBox
  python3 scripts/pdf_check.py label-press.pdf --readme out/label-content.json --out-readme PRINTER-README.md

Python 3.9+, standard library only. Boxes are added by an incremental update: the original bytes
are kept unchanged and a revised page object + xref section are appended, so the page's content
stream is never rewritten (no tool can silently drop artwork). Font and image counts are compared
before and after, and the script refuses to write if they differ.
Works on uncompressed-xref PDFs such as Chrome's (PDF 1.4). Others are reported, not modified.
"""
import argparse
import json
import re
import sys

MM = 72 / 25.4


def info(b):
    # count live objects: an incremental update repeats an object number, the last copy wins
    pages = len(set(re.findall(rb"(\d+) 0 obj\s*<<\s*/Type\s*/Page(?![s\w])", b)))

    def box(name):
        # the last occurrence is the live one after an incremental update
        found = re.findall(rb"/" + name + rb"\s*\[\s*([\d.\-\s]+)\]", b)
        return [round(float(x), 2) for x in found[-1].split()] if found else None

    fonts = sorted(set(x.decode("latin-1") for x in re.findall(rb"/BaseFont\s*/([^\s/>\]]+)", b)))
    return {
        "version": b[:8].decode("latin-1", "replace").strip(),
        "pages": pages,
        "media_box_pt": box(b"MediaBox"),
        "trim_box_pt": box(b"TrimBox"),
        "bleed_box_pt": box(b"BleedBox"),
        "fonts": fonts,
        "embedded_font_files": len(re.findall(rb"/FontFile[23]?\b", b)),
        "type3_fonts": len(re.findall(rb"/Subtype\s*/Type3", b)),
        "images": len(re.findall(rb"/Subtype\s*/Image", b)),
        "classic_xref": bool(re.search(rb"\nxref\s", b)) and b"/ObjStm" not in b,
    }


def set_boxes(b, trim_mm, bleed_mm, marks_mm):
    if not re.search(rb"\nxref\s", b) or b"/ObjStm" in b:
        raise SystemExit("PDF uses object streams / xref streams; not modified. Ask the printer to set the trim from the crop marks.")
    m = re.search(rb"(\d+) 0 obj\s*(<<\s*/Type\s*/Page\b.*?)endobj", b, re.S)
    if not m:
        raise SystemExit("page object not found")
    num, body = int(m.group(1)), m.group(2).rstrip()
    if len(set(re.findall(rb"(\d+) 0 obj\s*<<\s*/Type\s*/Page(?![s\w])", b))) != 1:
        raise SystemExit("expected a one-page label PDF")
    media = re.search(rb"/MediaBox\s*\[\s*([\d.\-\s]+)\]", b)
    mw, mh = [float(x) for x in media.group(1).split()][2:4]
    tw, th = trim_mm
    x0 = (marks_mm + bleed_mm) * MM
    trim = [x0, mh - (marks_mm + bleed_mm + th) * MM, x0 + tw * MM, mh - (marks_mm + bleed_mm) * MM]
    bleed = [trim[0] - bleed_mm * MM, trim[1] - bleed_mm * MM, trim[2] + bleed_mm * MM, trim[3] + bleed_mm * MM]
    fmt = lambda r: ("[%.3f %.3f %.3f %.3f]" % tuple(r)).encode()  # noqa: E731
    body = re.sub(rb"/(TrimBox|BleedBox)\s*\[[^\]]*\]", b"", body)
    assert body.endswith(b">>")
    new_body = body[:-2] + b"\n/TrimBox " + fmt(trim) + b"\n/BleedBox " + fmt(bleed) + b">>"
    trailer = re.findall(rb"trailer\s*<<(.*?)>>\s*startxref\s*(\d+)", b, re.S)[-1]
    tdict, prev = trailer
    size = int(re.search(rb"/Size\s+(\d+)", tdict).group(1))
    root = re.search(rb"/Root\s+(\d+ \d+ R)", tdict).group(1)
    info_ref = re.search(rb"/Info\s+(\d+ \d+ R)", tdict)
    out = bytearray(b if b.endswith(b"\n") else b + b"\n")
    off = len(out)
    out += b"%d 0 obj\n" % num + new_body + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 1\n0000000000 65535 f \n%d 1\n%010d 00000 n \n" % (num, off)
    out += b"trailer\n<</Size %d /Root %s%s /Prev %s>>\nstartxref\n%d\n%%%%EOF\n" % (
        size, root, (b" /Info " + info_ref.group(1)) if info_ref else b"", prev, xref)
    return bytes(out), trim, bleed


def readme(content, report, pdf_info):
    c, g = content, content.get("geometry", {})
    L = g.get("label") or {}
    approvals = ["Brand owner (final text and artwork)", "Manufacturer's regulatory team (composition, claims, statements)"]
    if c.get("trademark_lines"):
        approvals.append("Each branded-ingredient owner (their mark, logo artwork and placement)")
    approvals.append("Printer's hard proof on the actual label stock")
    lines = [
        "# Printer READ-ME: %s" % c["front"]["name"], "",
        "| | |", "|---|---|",
        "| Trim (finished size) | %s × %s mm |" % (L.get("trim_width_mm"), L.get("trim_height_mm")),
        "| Bleed | %s mm each side (TrimBox/BleedBox set in the PDF) |" % L.get("bleed_mm", 3),
        "| Crop marks | Yes, offset 1 mm outside the bleed |",
        "| Colour | sRGB as designed. **No CMYK conversion has been made.** Convert with your own press profile and send a proof |",
        "| Fonts | %d embedded font file(s), Type3: %d |" % (pdf_info["embedded_font_files"], pdf_info["type3_fonts"]),
        "| Pages | %d |" % pdf_info["pages"], "",
        "## Do not change", "",
        "Any text, number, symbol or mark on this label is a regulated declaration (FSSAI / Legal Metrology).",
        "Do not re-type, re-flow, substitute fonts or resize the vegetarian mark (minimum %s). "
        "If something must change, send it back to the brand owner." % (
            "circle %(circle_mm)s mm / square %(square_mm)s mm" % g["veg_mark_min"] if g.get("veg_mark_min") else "per reg 5(4)"),
        "", "## Still to place before print", "",
        "- [ ] Official **FSSAI logo** artwork beside licence no. %s (a placeholder box is in the file)" % c.get("fssai_logo", {}).get("licence"),
        "- [ ] Variable data: batch %s, Mfg %s, Exp %s (printed or overprinted)" % (c["batch"].get("batch"), c["batch"].get("mfg"), c["batch"].get("exp")),
        "", "## Approvals before the print run", "",
    ] + ["- [ ] " + a for a in approvals] + [
        "", "## Render checks", "",
    ] + ["- %s %s: %s" % ("PASS" if x["ok"] else "FAIL", x["code"], x["msg"]) for x in (report or {}).get("checks", [])] + [
        "", "_%s_" % c.get("meta", {}).get("disclaimer", ""),
    ]
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf")
    ap.add_argument("--set-boxes", action="store_true")
    ap.add_argument("--render-report", help="render-report.json from render_label.mjs (trim, bleed)")
    ap.add_argument("--marks-mm", type=float, default=8.0)
    ap.add_argument("--out")
    ap.add_argument("--readme", help="label-content.json; writes the printer READ-ME")
    ap.add_argument("--out-readme", default="PRINTER-README.md")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    b = open(a.pdf, "rb").read()
    before = info(b)
    result = {"before": before, "problems": []}
    if before["type3_fonts"]:
        result["problems"].append("Type3 fonts present: printers cannot edit them. Use static TTF fonts")
    if before["pages"] != 1:
        result["problems"].append("expected 1 page, found %d" % before["pages"])
    if a.set_boxes:
        if not a.render_report or not a.out:
            ap.error("--set-boxes needs --render-report and --out")
        rep = json.load(open(a.render_report, encoding="utf-8"))
        nb, trim, bleed = set_boxes(b, rep["trim_mm"], rep["bleed_mm"], a.marks_mm)
        after = info(nb)
        for k in ("pages", "embedded_font_files", "images", "type3_fonts"):
            if after[k] != before[k]:
                raise SystemExit("refusing to write: %s changed %s -> %s" % (k, before[k], after[k]))
        open(a.out, "wb").write(nb)
        result["after"] = after
        result["wrote"] = a.out
    if a.readme:
        content = json.load(open(a.readme, encoding="utf-8"))
        rep = json.load(open(a.render_report, encoding="utf-8")) if a.render_report else None
        open(a.out_readme, "w", encoding="utf-8").write(readme(content, rep, result.get("after", before)))
        result["readme"] = a.out_readme
    if a.json:
        print(json.dumps(result, indent=2))
    else:
        for k, v in before.items():
            print("%-22s %s" % (k, v))
        if "after" in result:
            print("\nwrote %s  TrimBox %s  BleedBox %s" % (a.out, result["after"]["trim_box_pt"], result["after"]["bleed_box_pt"]))
        if result.get("readme"):
            print("wrote %s" % result["readme"])
        for p in result["problems"]:
            print("PROBLEM: " + p)
    sys.exit(1 if result["problems"] else 0)


if __name__ == "__main__":
    main()
