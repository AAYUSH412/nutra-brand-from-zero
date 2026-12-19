---
name: nutra-design-concepts
description: Create the visual direction for a supplement brand and label with an image model (gpt-image-2 via Codex $imagegen, Google Nano Banana Pro, Ideogram) or a designer - moodboards, front-panel concepts with placeholder text only, bottle mockups with the real label composited in - then check generated art for print (alpha channel, 300 dpi at size, raster-in-SVG, filters) and extract colour and font tokens from an approved SVG proof for the label renderer. Use when the user wants brand look, packaging concepts or mockups for a supplement. Never use an image model to produce regulated label text; that comes from fssai-label-content.
license: MIT (scripts) and CC-BY-4.0 (references)
compatibility: Python 3.9+ (standard library). Image generation needs the user's own image model access (Codex, Gemini/AI Studio, or similar), or a designer.
---

# Design concepts (image models for the look, code for the text)

Stage 7 of 9 (it can run before stage 6). Run scripts from this skill's folder. Read
`references/design-workflow.md`.

## The rule that matters

Image models draw letters as shapes. They add text nobody asked for, and design AIs have invented
manufacturer names and licence numbers on labels. **No regulated word, number or mark ever comes
from an image model.** Concepts use placeholder text only; the real label is rendered from data.

## Steps

1. **Brief.** From `market-brief.md`: audience, price position, competitor looks to avoid.
2. **Three directions.** Use `assets/prompts/01-moodboard.md` (fill in the braces). Generate with
   whatever the user has: Codex `$imagegen` (gpt-image-2), Nano Banana Pro / 2.1 in Gemini or AI
   Studio, or Ideogram. If none is available, write the prompts and a written direction for a designer.
3. **Front-panel concept** for the chosen direction: `assets/prompts/02-front-panel-concept.md`,
   at the label's real proportions, placeholder words only.
4. **Check generated art** before it goes near the label:
   ```bash
   python3 scripts/inspect_asset.py art.png --print-width-mm 52 --on-colour
   python3 scripts/inspect_asset.py proof.svg
   ```
   Needs an alpha channel on colour, ≥300 dpi at print width, no rasters hidden in SVGs, no filters/masks.
5. **Extract tokens** from the approved vector proof:
   ```bash
   python3 scripts/inspect_asset.py proof.svg --tokens tokens.json
   ```
   Review them (sampled colours are a start; Pantone values from the printer win), then pass
   `tokens.json` to **nutra-label-artwork**. If the proof ships font files, use those exact
   static files in `fontFaces`.
6. **Mockups** (`assets/prompts/03-bottle-mockup.md`): render a blank bottle, then composite the
   real `preview.png`. Check every word against the PDF afterwards.

_Concept work only. The label's text and marks come from fssai-label-content and are rendered by
nutra-label-artwork._
