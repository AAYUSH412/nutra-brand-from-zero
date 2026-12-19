# Print hand-off

## What goes to the printer

| File | Made by |
|---|---|
| `label-press.pdf`: the render with TrimBox and BleedBox set | `pdf_check.py --set-boxes` |
| `PRINTER-README.md`: size, bleed, colour, fonts, what not to change, approvals | `pdf_check.py --readme` |
| `preview.png`: for the approval email only, never for print | `render_label.mjs` |
| Supplier logo files (vector, unaltered) for any branded ingredient | the ingredient supplier |
| Official FSSAI logo artwork | FSSAI / your manufacturer |

## Approval chain (do not skip a step)

1. **Brand owner**: text, prices, dates, design.
2. **Manufacturer's regulatory team**: composition, %RDA, cautions, claims, category word, licence numbers.
3. **Branded-ingredient owners**, if any: their mark, logo and attribution line.
4. **Printer's hard proof** on the real stock and finish: colour, legibility at size, cut position.

Record who approved what and when. If anything changes after an approval, that approval restarts.

## Colour

- The renderer produces **sRGB**. Nothing is converted to CMYK, deliberately: a generic conversion
  bakes in a guess and gets converted again at the press. Ask the printer to convert with their own
  press profile, and **approve a physical proof**.
- If the brand has Pantone references (e.g. from a capsule supplier or a designer), give them to the
  printer. Pantone wins over sampled hex values.

## Checks before sending

- [ ] `pdf_check.py`: 1 page, fonts embedded, **Type3: 0**, TrimBox = trim size, BleedBox = trim + bleed
- [ ] `render-report.json`: every check PASS (no `--draft` renders go to print)
- [ ] Variable data (batch, Mfg, Exp) agreed: pre-printed or overprinted by the packer?
- [ ] The FSSAI logo placeholder replaced with official artwork
- [ ] Label size matches the container (measure the real bottle; wrap labels need overlap allowance)

## Tool lesson

A tool that **rewrites** a page can silently drop artwork. A Ghostscript crop once removed a
brand wordmark with no error. `pdf_check.py` only appends box values (incremental update), and it
compares font and image counts before and after.
