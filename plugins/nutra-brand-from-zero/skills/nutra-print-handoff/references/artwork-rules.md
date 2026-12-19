# Label artwork rules (HTML → PDF)

Learned building a real supplement label range; every rule below fixed a defect that had passed
its own checks. `render_label.mjs` enforces the ones marked **checked**.

## The one rule

**Measure the painted result, not the container.** A DOM can be flawless while the PDF is wrong,
and a check that measures the wrong box is worse than no check.

## Typography

| Rule | Why | |
|---|---|---|
| Every line-height is a whole number of CSS px: set it in pt, in multiples of **0.75 pt (= 1 px)**, never unitless | Chrome rounds each text baseline to a whole CSS pixel when writing the PDF. A 6.365 px leading prints as alternating 6 and 7 px gaps | **checked** |
| Smallest cap height ≥ the minimum letter height for the PDP (1 mm up to 200 cm²) | Labelling reg 6(3) | **checked** |
| Static font files only (TTF/OTF), embedded. No variable fonts, no synthesised italic or bold | Chrome writes variable instances and fake italics as Type3 outlines, which printers can't edit | **checked** (Type3 scan) |
| If the approved design ships its font files, use **those files** | Re-deriving "the same" font from another source gives a different face | rule |
| ®/™ inside running text is superscripted (0.66 em) | At full size it reads as a stray glyph | template |
| Letter width ≥ one-third of height | Labelling reg 6(3) proviso. Don't condense below this | rule |

## Geometry

| Rule | | |
|---|---|---|
| Veg/non-veg mark: measure the **rect outer edge (bbox + stroke width)** and the circle diameter against reg 5(4)(c) | A 5.5 mm square once passed a "6 mm" check that measured the `<svg>` box | **checked** |
| SVG viewBox larger than the artwork on every side; use tenths of a mm as units | Renderers clip at the viewBox, shaving half of a centred stroke | template |
| Veg mark on the front panel, near the name, on a contrasting background | reg 5(4)(b) | **checked** (panel) |
| All text inside a safe area (default 2 mm) inside the trim | Cutting tolerance | **checked** |
| Fixed panel heights so overflow fails instead of growing | An overflowing grid row silently grew past the trim | **checked** |
| The label container has **no background**: the bleed carries colour past the trim | A white label background painted over the bleed stripe | template |
| Bleed 3 mm, crop marks outside the bleed | Standard | template |
| Decide edge details (hems, stripes) on the **trimmed** sticker, never on the proof sheet | The proof context hid a too-thin hem | rule |

## Supplied artwork

- `grep -c '<image' file.svg` > 0 → a raster inside an SVG wrapper. Redraw marks as paths
  (`inspect_asset.py` checks this).
- Filters and masks are rasterised by Chrome into the PDF. Avoid them for marks and logos.
- Generated illustrations: alpha channel present, ≥300 dpi at print size, aspect not stretched.
- The **official FSSAI logo** must come from FSSAI artwork; the template draws a placeholder box.

## Process

- Data in → artwork out. Never patch generated HTML; never string-replace a previous edition.
- One loader for the corrected data. Two copies of the same JSON (an import and a file read)
  drift as soon as one of them is corrected.
- When the preview and a measurement disagree, find out **why** before trusting either. A 4×
  PNG preview can render 0.6 mm dots as ovals from sub-pixel phase while the PDF is perfect.
