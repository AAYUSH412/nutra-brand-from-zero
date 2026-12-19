# %RDA: two different bases, and salt vs elemental weight

- sources: FSS (Labelling and Display) Regulations 2020 reg 2(q) and 5(3)(b); FSS (Nutra) Regulations 2022 reg 5(12)(a)(ii)(I), 6(1)(c); ICMR-NIN *Nutrient Requirements for Indians* (2020): brief note https://www.nin.res.in/rdabook/brief_note.pdf, full report https://nin.res.in/RDA_Full_Report_2024.html
- last_checked: 2026-12-19

## Two tables, two bases. Never mix them.

| Table on the label | Basis | Rule |
|---|---|---|
| **Nutrition information panel** (energy, protein, carbohydrate, sugars, fat, sodium) | **Average adult: 2000 kcal energy, 67 g total fat, 22 g saturated fat, 2 g trans fat, 50 g added sugar, 2000 mg sodium (5 g salt)** per day | Labelling reg 5(3)(b) |
| **Vitamins/minerals and other nutrients % RDA** (the supplement facts / composition table) | **ICMR-NIN RDA for the life stage and gender group the product targets** (adult man sedentary, adult woman, pregnant, lactating, elderly…) | Labelling reg 2(q) defines RDA by "life stage and gender group" and points to ICMR-NIN; Nutra regs require % of the ICMR RDA |

Print each basis **in its own table heading** (e.g. "% RDA*: *ICMR-NIN 2020, adult woman"), not
in one shared footnote.

**When the target user changes** (e.g. a men's product becomes unisex, or women's becomes men's),
**every** vitamin and mineral %RDA must be recalculated. Unisex products must state which reference
group they used.

Protein has no reference in reg 5(3)(b). If %RDA is shown for protein, state the basis used.

## Limits that use the RDA (Nutra Regs 2022 reg 6(1)(c)(i), 6(2)(c)(ii))

- Where FSSAI has not set a level: **at least 15 % RDA** if a nutrient-content claim is made,
  **at least 30 %** for a "high in" claim, **never above 100 % RDA** (1 RDA).

## Salt (premix) weight vs elemental weight

Formulas often list the **compound** ("Zinc Gluconate 50 mg") while %RDA must use the **element**
("Zinc 7.2 mg"). The single most common cause of wrong or missing %RDA figures.

The spec records for each mineral/vitamin:
- `amount` and `unit` as declared
- `basis`: `"elemental"` or `"compound"`
- `compound`: the salt/form if `basis` is `"compound"`
- `elemental_fraction` if known (from the supplier's certificate of analysis, which beats any
  textbook value), else the script uses `data/salts.json` (anhydrous, calculated from atomic
  masses; hydrates differ: **always confirm with the CoA**)

If `basis` is missing, the script **refuses to compute** %RDA and asks the question once for all
lines, instead of guessing.

## Where RDA values come from

This pack does **not** ship ICMR-NIN RDA values. The full report is a paid ICMR-NIN publication.
The user (or manufacturer) enters each RDA with its reference group in the spec
(`rda_value`, `rda_unit`, `rda_group`, `rda_source`). The scripts do the arithmetic and refuse
to print a %RDA whose basis is not recorded.
