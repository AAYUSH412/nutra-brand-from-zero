# Nutra Brand from Zero (India)

Nine agent skills that take a founder from a supplement idea to a measured, print-ready label
checked against India's FSSAI rules: market research, FSSAI category and ingredient schedules,
formulation limits and %RDA, claims and trademark checks, mandatory label content, label artwork
rendered with your own Chrome, image-model design concepts, print hand-off, and a watch that flags
new FSSAI publications.

**These are drafts for review by your manufacturer's regulatory team or an FSSAI consultant, not
legal advice.** Every verdict states the date its rules were last checked (2026-12-19). Nothing is
invented: missing licence numbers, doses or RDA values block the build.

## Install

```
/plugin install nutra-brand-from-zero --marketplace AAYUSH412/nutra-brand-from-zero
```

Or, for any agent that reads Agent Skills: `npx skills add AAYUSH412/nutra-brand-from-zero`

## Skills

`nutra-market-research` · `fssai-product-category` · `nutra-formulation-limits` ·
`nutra-claims-check` · `fssai-label-content` · `nutra-label-artwork` · `nutra-design-concepts` ·
`nutra-print-handoff` · `fssai-regulatory-watch`

## Requirements

Python 3.9+ (standard library only). For `nutra-label-artwork`: Node.js 22+ and Google Chrome or
Chromium. `fssai-regulatory-watch` reads public pages of www.fssai.gov.in and sends no user data.

## Data handling

The skills read files you point them at and write outputs next to them. They store nothing
elsewhere and send nothing anywhere, except plain HTTPS requests for public FSSAI pages made by
`fssai-regulatory-watch`.

Source, issues and full documentation: https://github.com/AAYUSH412/nutra-brand-from-zero

License: MIT (code), CC BY 4.0 (rule summaries). Author: Aayush Vaghela.
