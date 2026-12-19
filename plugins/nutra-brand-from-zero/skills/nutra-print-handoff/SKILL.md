---
name: nutra-print-handoff
description: Prepare a rendered supplement label PDF for the printer - verify one page, embedded fonts, no Type3 fonts, set TrimBox and BleedBox by incremental update (content stream untouched, font/image counts compared), write a printer READ-ME (trim, bleed, colour policy, what must not change, FSSAI logo and variable-data reminders) and run the approval chain (brand owner, manufacturer's regulatory team, branded-ingredient owners, printer hard proof). Use after nutra-label-artwork when sending a label to print. Do not use to design or edit the label.
license: MIT (scripts) and CC-BY-4.0 (references)
compatibility: Python 3.9+ (standard library only). Works on Chrome-style PDFs (classic xref); others are reported, not modified.
---

# Print hand-off

Stage 8 of 9. Input: `label.pdf` and `render-report.json` from **nutra-label-artwork** (not a
`--draft` render), and `label-content.json`. Run scripts from this skill's folder. Read
`references/print-handoff.md`.

## Steps

1. **Inspect:**
   ```bash
   python3 scripts/pdf_check.py out/render/label.pdf
   ```
   Must be 1 page, fonts embedded, **Type3: 0**. Exit 1 lists problems.
2. **Set the trim and bleed boxes, and write the READ-ME:**
   ```bash
   python3 scripts/pdf_check.py out/render/label.pdf --set-boxes \
     --render-report out/render/render-report.json --out out/print/label-press.pdf \
     --readme out/label-content.json --out-readme out/print/PRINTER-README.md
   ```
   Boxes are appended as an incremental update; the script refuses to write if pages, fonts or
   images change. (A crop tool that re-renders the page once dropped a brand wordmark silently.)
3. **Approval chain.** Walk the user through it and record names and dates:
   brand owner → manufacturer's regulatory team → each branded-ingredient owner → printer's hard
   proof on the real stock. Any change after an approval restarts it.
4. **Before sending, confirm:** official FSSAI logo placed; batch/Mfg/Exp pre-printed or overprinted
   (agree with the packer); label size checked on the real container; the printer converts sRGB to
   their press profile and sends a physical proof.

## Send

`label-press.pdf` + `PRINTER-README.md` + supplier logo files (if any). Never send
`preview.png` for print.

_Final responsibility for the printed label sits with the brand owner and manufacturer. This pack
produces drafts for their review._
