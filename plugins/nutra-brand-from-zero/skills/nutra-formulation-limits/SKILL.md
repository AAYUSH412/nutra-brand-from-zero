---
name: nutra-formulation-limits
description: Check an Indian supplement formula against FSSAI limits - schedule daily maximums and duration-of-use limits (e.g. piperine 15 mg/day, max 30 days) against dose and pack size, plant part declared, caution statements from the FSSAI botanical advisory of 15 Oct 2026 (Annexure I), salt vs elemental weight for minerals, %RDA arithmetic against ICMR-NIN with the right life-stage/gender group, max 1 RDA and the 15% claim floor. Use when reviewing a product spec or manufacturer formula, when %RDA figures are missing or look wrong, or before building label content. Do not use to design new formulas or give medical advice.
license: MIT (scripts) and CC-BY-4.0 (references)
compatibility: Python 3.9+ (standard library only). No network needed.
---

# Formulation limits, cautions and %RDA

Stage 3 of 9. Input: a product spec JSON (`spec/spec.schema.json`), ideally after
fssai-product-category filled in `schedule_ref` and the `limit_*` fields. Run scripts from this
skill's folder.

## Steps

1. For each ingredient with a limit in its schedule row, record it in the spec:
   `limit_max_daily`, `limit_unit`, `limit_of` (`ingredient`, `raw herb` or a marker such as
   `piperine`), `active_amount` (marker mg per serving), `limit_max_duration_days`.
   Use `scripts/find_ingredient.py` to look rows up.
2. For every mineral or vitamin, make sure the spec says **`basis`**: `elemental` or `compound`
   (with `compound`, plus `elemental_fraction` from the supplier's certificate of analysis if
   available). If unknown, ask the manufacturer **once, for all lines**: "Are these amounts the
   salt/premix weight or the elemental weight?"
3. Record ICMR-NIN RDA values per nutrient: `rda_value`, `rda_unit`, `rda_group` (must match
   `product.target_user.rda_group`), `rda_source`. This pack does **not** ship RDA values. The
   user enters them from ICMR-NIN 2020 (`references/rda-and-nutrition-panel.md`).
4. Run:
   ```bash
   python3 scripts/check_formulation.py spec.json
   ```
   Exit 1 = blockers. Every finding cites its rule.

## What the checks mean

- **Duration limit vs pack:** days per pack = units ÷ (units per serving × servings per day). A
  60-day pack of an ingredient limited to 30 days is a blocker. Shorten the pack or change the dose.
- **Raw-herb ranges:** botanical ranges are "in terms of raw herb/material". Convert extracts with
  the extract ratio before comparing; the script asks rather than guessing.
- **Annexure I cautions** (`references/botanical-advisory-2026-10-15.md`): matched on Latin name
  **and** part. Missing caution text in `cautions` → blocker. A different part → question.
- **Cautions and dose:** print a caution when the dose falls in the range that attracts it. Never
  silently leave a caution off. If you leave one off because the dose is far below the range,
  record why and get the manufacturer to confirm. Default: print it.
- **%RDA:** elemental amount × servings per day ÷ RDA. Over 100 % is a blocker (nutrients may not
  exceed 1 RDA). Under 15 % means no nutrient-content claim. Mixed RDA groups in one product is
  a blocker. Changing the target user recomputes everything.
- **Category sanity:** declared nutraceutical with no Schedule III/VI ingredient, or the reverse →
  warning.

Report the findings table and the nutrients table as the script prints them. Next stage:
**nutra-claims-check**.

_Draft check, not regulatory approval. Rules last checked 2026-12-19. Have the manufacturer's
regulatory team or an FSSAI consultant review it._
