---
name: nutra-claims-check
description: Check supplement product names, taglines, label text, website copy, marketplace listings, ads and alt text for claims Indian law restricts - disease and condition words (Drugs and Magic Remedies Act schedule), sexual-performance wording, treat/cure/prevent, "doctor recommended", "FSSAI approved", unproven superlatives such as "#1" or "best", "natural/pure/authentic" (Schedule V), "healthy", "home-made", plus TM vs (R) and branded-ingredient marks. Use whenever naming a product, writing copy, or reviewing a label or listing for an Indian health supplement or nutraceutical. Do not use for formulation limits or for non-Indian markets.
license: MIT (scripts) and CC-BY-4.0 (references)
compatibility: Python 3.9+ (standard library only). No network needed.
---

# Claims, names and trademarks

Stage 4 of 9. Run scripts from this skill's folder.

## Run the scan

```bash
python3 scripts/claims_scan.py --spec spec.json            # brand, name, fancy name, claims
python3 scripts/claims_scan.py --text "Your tagline here"
python3 scripts/claims_scan.py listing.txt page.html        # web copy, one segment per line/sentence
python3 scripts/claims_scan.py --strict-body-parts ...      # treat organ/body-part words as blockers
```

Exit 1 = at least one blocker. Mandatory statements ("NOT FOR MEDICINAL USE", "consult a physician
if under medical treatment", "not recommended for children below 5 years", "best before") are
masked so a correct label doesn't flag itself.

## Read every hit in context

The scan is a prompt to look, not a verdict. For each hit, explain why it matters and **propose a
compliant rewrite**:

| Blocked pattern | Rule | Rewrite pattern |
|---|---|---|
| Disease or condition in a name ("Thyroid Care", "PCOS Support") | DMR Act s.3(d); Nutra 2022 reg 5(13) | Lead with the ingredients ("Myo-Inositol & Folate Capsules") |
| Sexual performance ("libido", "stamina in bed") | DMR Act s.3(b) | Remove. There is no compliant version |
| Treat / cure / prevent / heal / remedy | Nutra 2022 reg 5(13)(a); A&C reg 10(1) | Neutral structure/function or ingredient description |
| "Doctor recommended", "expert approved" | A&C reg 10(2) | Remove |
| "FSSAI approved/certified" | A&C reg 4(9) | Remove; the licence number is a declaration, not an endorsement |
| "Home-made" | A&C reg 9(2) | Remove |

Warnings (superlatives, "clinically proven", "natural/pure/real", "healthy", body-part words,
"immunity booster") need **evidence, Schedule V conditions or FSSAI approval**, or rewording. A
brand or fancy name containing natural/fresh/pure/original/traditional/authentic/genuine/real may
need the front-of-pack disclaimer *"This is only a brand name or trademark, or fancy name and does
not represent its true nature"* at the minimum size for the panel (A&C reg 4(7)).

## Trademarks (`references/trademarks-branded-ingredients.md`)

- Every **®** needs a Trade Marks Registry registration number and class. None → print **™**.
  A GST certificate, company name or FSSAI licence is not a trademark registration.
- Branded ingredients: ® every time, the supplier's own logo artwork, an attribution line, and
  usually the supplier's **approval of the label** before print.

## Structure/function claims

Allowed only if supported by generally accepted scientific data, and may need FSSAI acceptance
(Nutra 2022 reg 5(13)(b)). Ingredient-led wording ("with Ashwagandha Root Extract") is the safest
form. For website and social copy, also note ASCI's draft F&B guidelines (8 Dec 2026), which would
require evidence for whole-product health claims, sometimes human studies.

Next stage: **fssai-label-content**.

_A pattern scan, not a legal opinion. Rules last checked 2026-12-19._
