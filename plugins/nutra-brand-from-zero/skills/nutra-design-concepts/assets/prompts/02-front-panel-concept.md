# Prompt: front-panel concept (artwork only, placeholder text)

```
Packaging label front-panel design concept, flat, print-ready look, {W} x {H} proportion
(width:height = {trim_width_mm}:{trim_height_mm}, front panel only). Direction: {chosen direction}.
Palette: {hex codes from the moodboard}. Leave clear, uncluttered space for: a brand wordmark at
top ("BRAND"), a product name block ("Product name"), a small boxed category word ("CATEGORY"),
a 7 mm square at lower centre (leave empty), and a net quantity line ("00 Capsules").
Use only these placeholder words. No other text, no numbers, no claims, no logos, no badges,
no seals. Background art on its own layer; keep text areas on a calm, high-contrast area.
```

Then:
- export or ask for the **background art alone on a transparent background** if it sits on colour;
- `python3 scripts/inspect_asset.py art.png --print-width-mm {front panel width} --on-colour`.

Do **not** use the model's lettering on the real label. The real text is rendered from data.
