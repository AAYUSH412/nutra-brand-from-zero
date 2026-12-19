---
name: nutra-label-artwork
description: Render a print-ready supplement label (wrap or sticker) from label-content.json as vector HTML to PDF with the user's own Chrome, with bleed and crop marks, and measure the painted result before writing the PDF - minimum letter height for the panel, whole-pixel leading (Chrome baseline rounding), text inside the safe area, panel overflow, vegetarian mark square and circle sizes, category word bold capitals on the front panel, no Type3 fonts. Refuses to write a print PDF while any check or label-content blocker fails (--draft gives a watermarked proof). Use after fssai-label-content to produce the label artwork. Do not use to write label text or to generate images.
license: MIT (scripts) and CC-BY-4.0 (references)
compatibility: Node.js 22+ (built-in WebSocket) and Google Chrome or Chromium installed locally. No npm packages.
---

# Label artwork (HTML → PDF, measured)

Stage 6 of 9. Input: `label-content.json` from **fssai-label-content** (the spec must include
`package.label` with `trim_width_mm`, `trim_height_mm`, `bleed_mm`). Optional design tokens from
**nutra-design-concepts**. Run scripts from this skill's folder. Read
`references/artwork-rules.md` first.

## Render

```bash
node scripts/render_label.mjs out/label-content.json --tokens assets/tokens.example.json --out out/render
# a watermarked proof while blockers remain:
node scripts/render_label.mjs out/label-content.json --out out/render --draft
# Chrome somewhere unusual:
CHROME_PATH="/path/to/chrome" node scripts/render_label.mjs ...
```

Writes `label.html`, `preview.png` (4×), `render-report.json` and, only if every check passes,
`label.pdf`. Each check prints PASS or FAIL with the measured value.

## Fixing failures

| FAIL | Usual fix |
|---|---|
| overflow | Too much text for the label: widen the panel ratios in tokens (`panels`), shorten wording the user controls (claims, directions), or use a bigger label. Never shrink type below the minimum |
| letter-height | Raise `small_pt` (cap height must be ≥ the PDP minimum, 1 mm up to 200 cm²) |
| leading | Set every line-height in pt as a multiple of 0.75 pt |
| safe-area | Increase padding or reduce content near the edges |
| veg-square / veg-circle | Don't scale the mark down; it is sized from the PDP automatically |
| type3 | Use static TTF/OTF fonts via `fontFaces` in tokens (no variable fonts, no fake italics) |

## Tokens (`assets/tokens.example.json`)

`font`, `fontFaces` (static font files: `{family, file, weight}`), `ink`, `accent`, `band`,
`paper`, `panels` (left/front/right ratios), `safe_mm`, `small_pt`/`small_lh_pt`,
`body_pt`/`body_lh_pt`. Keep line-heights at multiples of 0.75 pt.

## Always tell the user

- The FSSAI logo is a **placeholder box**. Insert FSSAI's official artwork.
- Look at `preview.png` with them. The checks catch geometry, not taste or wording.
- Colour is sRGB; the printer converts for press (see **nutra-print-handoff**).

Next stage: **nutra-print-handoff**.

_Draft artwork. Have the manufacturer's regulatory team approve the text and the printer proof the
colours before printing._
