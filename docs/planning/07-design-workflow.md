# 07 — Design workflow: image models for the look, code for the text

## The split

| Job | Tool | Why |
|---|---|---|
| Moodboards, colour stories, front-panel concepts, bottle and box mockups, social images | **Image model**: gpt-image-2 via Codex's built-in `$imagegen` (uses normal Codex limits), Nano Banana Pro / Nano Banana 2.1 (Google), Ideogram for logo-type work | These models are far better at visual taste than hand-written CSS |
| Every regulated word and number: ingredients, %RDA, licence, address, cautions, marks | **Code**: HTML → PDF from `label-content.json` | Image models draw letters as shapes. Even models that spell well add unrequested text, and a single wrong digit on a printed label is a legal problem |

December 2026 test results (GoEnhance, Yir): GPT Image 2.6, Nano Banana Pro and Nano Banana 2.1
spelled every requested line correctly in poster tests; Midjourney V7 garbled them. Good
spelling in a poster is still not a guarantee on a dense 1 mm ingredient table, so the rule
stands.

## The pipeline (skill `nutra-design-concepts`, v0.3)

1. **Brief:** from the brand context (audience, price band, competitors from market research),
   write 3 distinct visual directions (e.g. clinical clean, botanical editorial, bold sport).
2. **Concepts:** generate front-panel concepts with **placeholder text only** ("PRODUCT NAME",
   "Category"), plus moodboards. Prompts live in `assets/prompts/` as templates.
3. **Pick:** the founder chooses one direction (and can hand it to a human designer to refine
   into a vector proof; SVG preferred).
4. **Extract:** a script reads the chosen proof: sampled colours (→ design tokens), title
   type sizes and weights (from SVG if available), the background art layer (checked for alpha
   and resolution).
5. **Build:** `nutra-label-artwork` combines tokens + art layer + `label-content.json` into the
   real label. Every regulated element is live text from data.
6. **Mockup:** composite the *real* label PDF/PNG onto a bottle render (an image model can make
   the bottle; the label is pasted in, never redrawn by the model).

## Checks on any generated asset

- Alpha channel present where the art sits on a coloured panel (lesson C2)
- Resolution ≥ 300 dpi at the printed size
- No stretched aspect ratio
- SVGs: no `<image>` inside (raster in disguise), real paths only
- No text in the art layer except purely decorative words agreed by the founder

## Why not let Claude/Codex hand-design the label in CSS?

It can produce a correct, clean, measured layout, and the v0.2 template will be exactly that.
What it cannot reliably produce is distinctive visual taste. So: the template is neutral and
correct; taste comes from the image model or designer proof, and correctness from the template.

## Cost notes for users

- Codex `$imagegen`: counts against the user's Codex plan limits.
- Nano Banana via the Gemini API / Google AI Studio: per-image pricing, cheapest accurate option
  in December tests.
- The skill never needs an image model: a founder can bring a designer's proof instead.
