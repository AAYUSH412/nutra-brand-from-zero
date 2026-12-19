# Design workflow: image models for the look, code for the text

## The split

| Job | Tool |
|---|---|
| Moodboards, visual directions, front-panel **concepts**, bottle/box mockups, social images | An image model: **gpt-image-2** via Codex `$imagegen` (uses the Codex plan), **Nano Banana Pro / 2.1** (Google Gemini / AI Studio), Ideogram for logotype ideas. Or a human designer |
| Every regulated word, number and mark (ingredients, %RDA, licence, address, cautions, veg mark) | **Code**: `label-content.json` → `render_label.mjs` |

Image models draw letters as shapes. Even models that spell posters correctly add unrequested
text, and one wrong digit on a printed label is a legal problem. A design AI has been seen
inventing a manufacturer name and licence number. **Never let a model write regulated text.**

## Pipeline

1. **Brief.** From the market brief: audience, price position, three competitor looks to avoid
   resembling.
2. **Three directions.** Prompts in `assets/prompts/` (moodboard, front panel, bottle mockup).
   Placeholder text only: "BRAND", "Product name". No claims, no numbers.
3. **Choose.** The founder picks one. Ideally a designer redraws it as a **vector proof (SVG)**
   with real fonts.
4. **Extract.** `inspect_asset.py proof.svg --tokens tokens.json` samples colours and fonts into
   starting tokens. For PNG art: `inspect_asset.py art.png --print-width-mm <w> --on-colour`
   (alpha, ≥300 dpi).
5. **Build.** `render_label.mjs label-content.json --tokens tokens.json`. Regulated content is
   live text from data; the art is background only.
6. **Mockup.** Composite the **real** rendered label onto a bottle render. Never ask the model to
   redraw the label: blank or redrawn labels look empty or carry invented text.

## Prompt rules

- Say "no text" or "placeholder text 'BRAND' only" in every prompt.
- Give exact canvas proportions (label trim width : height) so art fits without stretching.
- Ask for flat, separable layers (background art on transparent) if the art sits on a colour.
- Keep the front panel quiet: the category word, name, veg mark and net quantity must stay legible.
