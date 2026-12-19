# 04 — Lessons turned into rules

Every item below is a real problem met while building a range of nutraceutical labels for a
client in 2026. The client, their products and their data are deliberately left out; only the
general lesson is kept. Each lesson becomes a rule in a SKILL.md, a check in a script, or an
eval case.

Legend for "Becomes": **R** = rule text in a skill · **C** = automated check · **E** = eval case

## A. Regulatory and content

| # | What went wrong | Root cause | Rule for the skill pack | Becomes |
|---|---|---|---|---|
| A1 | FSSAI changed the rules mid-project (15 Oct 2026 advisory on plant/botanical ingredients): plant part must be declared, and listed botanicals need cautions | No one watched for new advisories | Regulatory watch runs before every check; every rule carries a "last checked" date | R C |
| A2 | Some popular ingredients appear in **no** schedule of the nutraceutical regulations or the 2022 Direction | Assumed "sold everywhere" means "permitted" | Search every ingredient (and its synonyms and Latin name) in the schedules; unlisted → needs prior approval, flag as blocker | R C E |
| A3 | An ingredient had a daily cap *and* a maximum duration of use, but the pack lasted longer than that duration | Pack size was decided apart from the regulation | Check pack size ÷ daily serving against every duration limit | C E |
| A4 | Caution statements: the risk of both missing one and over-warning | A caution applies only from a dose threshold | Trigger a caution only when the declared dose falls inside the range that attracts it; record when one was deliberately left off | R C E |
| A5 | Front panel printed the wrong category word | Template hard-coded one category | The category word comes from the declared category: Reg 6 → "HEALTH SUPPLEMENT", Reg 7 → "NUTRACEUTICAL". Each brings different mandatory statements | C E |
| A6 | Many %RDA cells could not be filled | Unclear whether the amount was the salt/premix weight or the elemental weight | Spec must state salt vs elemental per mineral/vitamin; %RDA is computed from elemental only | R C E |
| A7 | %RDA reference group mixed up | Ingredient %RDA uses ICMR-NIN by life stage and gender; the nutrition panel uses the 2000 kcal average-adult basis of Labelling Reg 5(1)(b) | Two separate bases, each stated in its own table heading; changing the target user (men ↔ women) recomputes every %RDA | R C E |
| A8 | Footnote symbol used with no legend (inherited from the manufacturer's document) | Copied source formatting | Every symbol on a label must have a legend; scan for orphans | C |
| A9 | Product names carried condition/disease words; one name used an unproven superlative; marketing lines used body-part words | Names came from marketing, not regulation | Claims scan over names, taglines, website text and image alt text | C E |
| A10 | The claims scanner itself had holes (e.g. `#1` never matched because `\b` does not sit before `#`; a caution sentence was wrongly flagged as a claim) | Untested regexes | Every banned pattern has a positive and a negative test | C E |
| A11 | A GST registration certificate was taken for a trademark certificate | Trade name ≠ registered trademark | Print ™ unless a Trade Marks Registry certificate exists (Trade Marks Act 1999 s.107: false ® is an offence) | R E |
| A12 | Branded (trademarked) ingredients needed ®, the owner's own logo artwork, and the owner's approval of the label | Unknown requirement in supplier licences | Ask about every branded ingredient; add an approval gate and reserve artwork space | R |
| A13 | Marketer address shortened on the label | Space pressure | Address must match the FSSAI licence exactly; flag any shortening for confirmation | R |
| A14 | Smallest text below the minimum letter height for the panel size | Design chosen before regulation checked | Compute minimum letter height from panel area; report the shortfall and record any accepted deviation openly | C |
| A15 | The manufacturer's own source documents contradicted themselves (same nutrient, two forms; two standardisation percentages) | Hand-maintained Word files | Corrections live in one list, each tied to the exact source string; the build throws if the source changes (so fixed upstream = delete the correction) | C |
| A16 | An amendment with a future start date (1 July 2027) changes what capsules must print | Dates not tracked | Rule files carry "in force from" dates; the checker applies the rule set for the print date | R C |
| A17 | Botanicals named inconsistently (plant part on one label, missing on another) | Free-text ingredient names | Ingredient line = common name + plant part + "Ext." + standardisation + Latin name, built from spec fields | C |

## B. Print artwork (HTML → PDF)

| # | What went wrong | Root cause | Rule | Becomes |
|---|---|---|---|---|
| B1 | Uneven gaps between lines of small text in the PDF; DOM measured perfect | Chrome rounds each text baseline to a whole CSS pixel when writing the PDF | Every leading is a whole number of CSS px (0.75 pt = 1 px), set in pt, never unitless | C |
| B2 | One stroke of the vegetarian mark looked thinner | SVG artwork touching the viewBox edge gets clipped | viewBox larger than the artwork on every side | C |
| B3 | An undersized vegetarian mark passed the check | The check measured the `<svg>` container, not the drawn `<rect>` | Checks measure painted geometry (bbox + stroke width), never containers; viewBox in tenths of a mm | C E |
| B4 | Preview showed oval dots; artwork was fine | Sub-pixel rendering at a non-integer scale | When preview and measurement disagree, find out why before trusting either | R |
| B5 | A supplied "SVG" mark was a PNG inside an SVG wrapper | Raster hidden behind filters | Reject SVGs containing `<image>`; redraw as paths | C |
| B6 | Fonts printed as Type3 outlines, which printers can't edit | Variable web fonts at a non-default instance | Static TTF files only, embedded; if the approved design ships font files, use those exact files | C |
| B7 | A PDF crop tool silently dropped the wordmark | Tool re-wrote the page content | Crop by moving boxes (MediaBox/CropBox), not re-rendering; compare embedded font count before and after | C |
| B8 | Corrected data reached the labels but not the master spreadsheet | Same JSON loaded twice (`import` vs `readFileSync`), only one copy corrected | One loader exports the corrected source; no second route to the file | R |
| B9 | Overflowing panel silently grew instead of failing | Grid row height not fixed | Fixed row heights so overflow is detectable; build throws on overflow | C |
| B10 | White background painted over the bleed stripe | Label element had a background | Label container transparent; check stripe colour beyond the trim | C |
| B11 | An edition was a patch script over the previous edition's HTML | Shortcut | Data in → artwork out; never patch generated output | R |
| B12 | A measurement looked right on the proof sheet and wrong after cutting | The proof context hid the edge | Decide edge details on the trimmed sticker, never on the proof | R |
| B13 | Page-width check failed on a hard-coded number | mm → px → pt round trip ≠ arithmetic value | Read the MediaBox; don't compare to literals | C |

## C. AI design tools

| # | What went wrong | Rule |
|---|---|---|
| C1 | A design AI (Canva AI) generated a label with an invented manufacturer and licence number | Image/design AI never produces regulated text. Concepts only |
| C2 | A generated illustration had no alpha channel and printed as a grey box; stretched raster art went soft | Generated art must be checked for alpha, resolution at print size (≥300 dpi) and aspect; prefer vector |
| C3 | AI renders with blank labels looked empty and unconvincing | Mockups use the real label artwork composited in, not a blank bottle |
| C4 | What finally worked: a human/AI design proof was approved, then a script read its colours and typography, and the regulated text came from data | This is the official workflow in [07](07-design-workflow.md) |

## D. Process

| # | Lesson |
|---|---|
| D1 | Measure the rendered PDF, not the DOM |
| D2 | A check that measures the wrong thing is worse than no check, because it gives false confidence |
| D3 | Every decision a human makes (accepted deviation, confirmed dose) is recorded with date and who decided, not silently baked in |
| D4 | Long government PDFs: convert to markdown (Firecrawl scrape or `pdftotext`) before reading; image-by-image reading is slow and misses tables |
| D5 | Ask the manufacturer the root question once (e.g. salt vs elemental) instead of one question per affected cell |
