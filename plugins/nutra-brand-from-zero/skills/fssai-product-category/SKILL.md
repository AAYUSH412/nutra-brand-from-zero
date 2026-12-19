---
name: fssai-product-category
description: Decide the FSSAI category of an Indian supplement product (health supplement vs nutraceutical, or out of scope - ordinary food, drug, FSDU, probiotic food) and check that every ingredient is listed in the FSSAI schedules with the right plant part. Searches bundled schedule tables from the 2016 Nutraceutical Regulations and the 2022 Nutra Regulations. Use when a founder or manufacturer has a draft formula, asks "is this a nutraceutical or health supplement", "is this ingredient allowed in India", or before writing a label. Do not use for dose arithmetic and cautions (nutra-formulation-limits) or label text (fssai-label-content).
license: MIT (scripts) and CC-BY-4.0 (references)
compatibility: Python 3.9+ (standard library only). No network needed.
---

# FSSAI product category and ingredient listing

Stage 2 of 9. Input: a product spec (`spec/spec.schema.json`; example `spec/example-spec.json`)
or a plain ingredient list. Run scripts from this skill's folder.

Read **`references/README.md` first**. Two nutraceutical texts are in play (2016 Regulations as
notified, and the 2022 Nutra Regulations operationalised by FSSAI's Direction of March 2022).
Check both, and apply the stricter where they differ.

## Steps

1. **Scope.** Using `references/nutra-regulations.md` §1, rule out: ordinary food (botanicals in
   normal or minimally processed form), drug, hormones/steroids/narcotics, disease claims,
   products for children under 5 without medical advice. Out of scope → stop and say why.
2. **Find every ingredient** (Latin name first, then common names):
   ```bash
   python3 scripts/find_ingredient.py "withania somnifera" "piper nigrum" magnesium
   ```
   For each hit, record in the spec: `schedule_ref` (e.g. "2022 Sch II #432; 2016 Sch IV #432"),
   the **listed plant part**, the daily range and the unit it is expressed in (raw herb, extract,
   marker), and any caution or duration limit in the row.
3. **Not found** under any name → **BLOCKER**: needs prior approval (≥30 years' use abroad or
   ≥15 in India: 2022 reg 5(3)(a)), otherwise NSF&FI approval. A single purified chemical
   entity (other than botanical extracts, vitamins, minerals, amino acids, nucleotides) needs
   approval too (2022 reg 5(6)).
4. **Wrong part** (formula uses a part the schedule doesn't list) → **BLOCKER**: extracts must come
   from the listed part (2022 reg 5(2)(a) note).
5. **Category** (`references/nutra-regulations.md` §2):
   - characterising Schedule III (2022) / Schedule VI (2016) extract, isolate or purified compound
     → **NUTRACEUTICAL**
   - otherwise nutrients and/or botanicals → **HEALTH SUPPLEMENT**
   - disease-targeted, sportsperson, weight management, pregnancy → possibly **FSDU**: say this
     pack doesn't cover it, recommend a consultant
   The front panel must print the matching word ("NUTRACEUTICAL" or "HEALTH SUPPLEMENT").
6. **Botanical cautions.** For every botanical, check `references/botanical-advisory-2026-10-15.md`
   (FSSAI advisory 15 Oct 2026, Annexure I: 16 botanicals with mandatory caution statements,
   matched on Latin name **and** part). Report the caution the label must carry, or "not on
   Annexure I". The advisory also requires the plant part on the label for every botanical.
7. **Salts and chelates** of vitamins/minerals: remind the user that the FBO must notify FSSAI in
   writing when using them (Office Order 06 May 2026).

## Output

A table per ingredient: listed? (2016 / 2022 refs) · part OK? · daily range and unit · cautions ·
duration limit · action. Then the category verdict with its regulation, and questions for the
manufacturer. Confirm each schedule row you rely on against the official PDF linked at the top of
the schedule file (machine-converted tables can split cells).

Next stage: **nutra-formulation-limits**.

_Draft check, not regulatory approval. Rules last checked 2026-12-19; run fssai-regulatory-watch
for anything newer. Have the manufacturer's regulatory team or an FSSAI consultant review it._
