---
name: fssai-regulatory-watch
description: Check for FSSAI publications newer than the rules this skill pack relies on - advisories, orders, notifications, amendments to the Nutraceutical, Labelling and Display, and Advertising and Claims regulations - by reading fssai.gov.in's public listings (no key), flag the ones that touch supplements, labels, botanicals, claims or RDA, and read them to judge impact. Use before any FSSAI label or formulation check, when the user asks "have the FSSAI rules changed", or monthly. Do not use for regulations outside India.
license: MIT (scripts) and CC-BY-4.0 (references)
compatibility: Python 3.9+ (standard library). Needs internet access to www.fssai.gov.in. Firecrawl CLI optional as a fallback.
---

# FSSAI regulatory watch

Stage 9 of 9, and run it **first** whenever you check a label. The pack's rules were last checked
on **2026-12-19**. Run scripts from this skill's folder. Read `references/watch-method.md`.

## Steps

1. ```bash
   python3 scripts/fetch_fssai.py --relevant-only
   python3 scripts/fetch_fssai.py --since 2026-10-01 --relevant-only   # a wider window
   ```
   Lists publications after the date. `*` = mentions a topic the pack covers.
2. For each relevant item, **read it** (PDF → markdown: `firecrawl scrape "<url>" --formats markdown`
   if the user has Firecrawl, or `curl -sL "<url>" -o doc.pdf && pdftotext -layout doc.pdf -`).
   Decide whether it changes anything for *this* product: a new caution, a new mandatory
   statement, a schedule change, a start date.
3. Report:
   ```
   FSSAI publications since 2026-12-19: <none | N relevant, listed with links | could not check: reason>
   Impact on this product: <none | what changes and which rule file it affects>
   ```
4. **Never edit the pack's rule files at run time.** If something changed, tell the user what to do
   now, and suggest opening an issue at github.com/AAYUSH412/nutra-brand-from-zero so the rule
   files get updated in a release.

## If it can't check (exit 3)

Say so plainly. Never report "nothing new" when the check failed. Print the pack's last-checked
date. Fallbacks: the Firecrawl CLI's FSSAI tools (`firecrawl scrape
fssai-gov-in/food-safety/latest_updates`, `.../search_advisories --options '{"query":"nutraceutical"}'`),
or ask the user to open www.fssai.gov.in → Advisories and Notifications.

_Reads public pages only; sends no user data._
