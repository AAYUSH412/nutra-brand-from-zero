# Changelog

## 0.1.1: 2026-12-19

Fixed: skills installed on their own were missing rule files their references link to (36 broken
links). Most visibly, `fssai-product-category` could not read the 15 Oct 2026 botanical advisory, so
it could not report Annexure I cautions. Now every regulatory skill carries the complete rule set,
the schedules and the data files, and `fssai-product-category` checks botanical cautions as a step.

Added: `tests/test_skill_files.py` fails the build if any skill's SKILL.md, reference links or
scripts point to a file that skill doesn't ship.

## 0.1.0: 2026-12-19

First release. Nine skills:
nutra-market-research, fssai-product-category, nutra-formulation-limits, nutra-claims-check,
fssai-label-content, nutra-label-artwork, nutra-design-concepts, nutra-print-handoff,
fssai-regulatory-watch.

Rules last checked 2026-12-19 against: FSS (Nutra) Regulations 2022 (Direction 29 Mar 2022);
Nutraceutical Regulations 2016 (compendium 29 Sep 2021); FSSAI advisory 15 Oct 2026 (botanicals);
Labelling and Display Regulations 2020 (compendium Version IX, 04 Dec 2026); Advertising and
Claims Regulations 2018 (compendium 14 Dec 2022); Drugs and Magic Remedies Act 1954.
