---
name: fssai-label-content
description: Build the complete mandatory text for an Indian health-supplement or nutraceutical label from a product spec - category word (HEALTH SUPPLEMENT / NUTRACEUTICAL), composition with plant part and %RDA basis, nutrition panel (and the 1 July 2027 capsule exemption), ingredients list, NOT FOR MEDICINAL USE and the other Nutra Regulations statements, Annexure I cautions, allergens, veg mark size from the principal display panel area, minimum letter height, addresses, FSSAI licence numbers, net quantity, MRP, unit sale price, consumer care, batch and dates. Outputs label-content.json and a checklist. Use when writing or reviewing an FSSAI supplement label. Do not use for artwork layout (nutra-label-artwork).
license: MIT (scripts) and CC-BY-4.0 (references)
compatibility: Python 3.9+ (standard library only). No network needed.
---

# FSSAI label content

Stage 5 of 9. Input: a product spec JSON (schema `spec/spec.schema.json`, example
`spec/example-spec.json`, with nutrients `spec/example-spec-nutrients.json`). Run scripts from
this skill's folder.

## Steps

1. **Fill the spec** from the manufacturer's documents. Never invent: licence numbers (14 digits),
   addresses exactly as on the FSSAI licence, RDA values, doses. Unknown → leave `null`.
   Include `package` dimensions (height and diameter for bottles) and `commercial.print_date`.
   The print date selects the rule set, since some amendments start **1 July 2027**.
2. **Build:**
   ```bash
   python3 scripts/build_label_content.py spec.json --out out/
   ```
   Writes `out/label-content.json` (the single source the artwork renders) and
   `out/label-checklist.md`. Exit 1 = blockers.
3. **Resolve every BLOCK and ASK** with the user or manufacturer, update the spec, rebuild. Don't
   hand-edit label-content.json; it is generated.
4. Run **nutra-claims-check** on the spec and **nutra-formulation-limits** if not done.

## What it assembles (`references/labelling-display.md`, `references/nutra-regulations.md`)

- **Front:** name showing true nature; category word in **capital bold letters next to the name**;
  target consumer statement; veg/non-veg mark sized from the PDP (≤100 cm² → 3 mm circle in a
  6 mm square); net quantity.
- **Composition:** each ingredient per serving. Botanicals as *Common (Latin) Part Ext. (ratio,
  std. to …)*; minerals as elemental amounts "(as <salt>)"; %RDA with the ICMR-NIN group named
  **in the table heading**.
- **Nutrition panel** per 100 g and per serve with %RDA on the 2000 kcal / 67 g fat / 50 g added
  sugar / 2000 mg sodium basis. From 1 Jul 2027 capsule/tablet/pill supplements may omit
  macronutrients when energy is insignificant. "Insignificant" isn't defined, so keep the panel if unsure.
- **Statements** (Nutra 2022 reg 5(12), stricter of 2016/2022): NOT FOR MEDICINAL USE · recommended
  usage · duration of use (if any) · not to exceed the recommended daily usage · excess-consumption
  warning where a danger exists · precautions/side effects/contraindications/interactions ·
  not a substitute for a varied diet (HS **and** Nutra) · store out of reach of children.
- **Annexure I cautions** added automatically for matching botanicals.
- **Allergens** "Contains …" (gluten cereals, crustacean, milk, egg, fish, nut, soy, sulphite).
- **Parties:** brand owner + manufacturer with role words and **Lic. No.** for each if different;
  FSSAI logo with the brand owner's licence (official artwork only).
- **Legal Metrology:** net quantity, MRP (inclusive of all taxes), unit sale price, consumer care.
- **Batch, Mfg, Exp** as "DEC 2026".

## Checks the script can't do: say them out loud

- Does each address match its licence (FoSCoS)? Is the ingredients list order right once
  excipient weights are known? Is a storage condition needed? Does a danger exist with excess
  consumption? Do branded-ingredient owners approve the label?

Next stage: **nutra-label-artwork** (or nutra-design-concepts first, for the look).

_Draft label content, not regulatory approval. Rules last checked 2026-12-19; run
fssai-regulatory-watch for newer publications. Have the manufacturer's regulatory team or an FSSAI
consultant review it before printing._
