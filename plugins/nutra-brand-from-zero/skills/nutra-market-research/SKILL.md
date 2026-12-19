---
name: nutra-market-research
description: Market research for a new Indian nutraceutical or health-supplement product - competitor set from Amazon.in, Flipkart, Nykaa, 1mg and D2C sites, price per serving and per day, keyword demand, a claims audit of competitor listings, an FSSAI ingredient pre-screen, and a written market brief. Use at the start of building a supplement brand or product in India, or when the user asks what to launch, how to price it, or what competitors claim. Do not use for checking a finished label (use fssai-label-content and nutra-claims-check) or for markets outside India.
license: MIT (scripts) and CC-BY-4.0 (references)
compatibility: Python 3.9+ (standard library). Web search or browsing needed; Firecrawl CLI or DataForSEO optional if the user already has accounts.
---

# Market research for an Indian supplement product

Stage 1 of 9 in *nutra-brand-from-zero*. Output: `market-brief.md`, which the later stages read.

Run scripts from this skill's folder (the folder that contains this SKILL.md). Read
`references/market-research-method.md` before starting.

## Steps

1. **Clarify the idea** in one or two lines: ingredient(s) or benefit area, audience, format.
   Ask only what you can't infer.
2. **Build the competitor set (10–20 products).** Search Amazon.in, Flipkart, Nykaa, 1mg,
   Netmeds, Blinkit/Zepto and D2C brand sites. Record each product in a CSV using
   `assets/competitors-template.csv` (selling price, units, serving, servings/day, key ingredient
   mg, date seen, URL). Then:
   ```bash
   python3 scripts/price_per_serving.py competitors.csv
   ```
3. **Demand.** Note India search interest for ingredient-led vs benefit-led terms (Google Trends,
   or DataForSEO/Keyword Planner if the user has access). Benefit terms that name a condition
   cannot go on the label. Flag them.
4. **Claims audit.** Put competitor titles and bullets in a text file, one per line:
   ```bash
   python3 scripts/claims_scan.py competitor-copy.txt
   ```
   List the blockers competitors use (don't copy them) and the compliant claims you can make.
5. **Regulatory pre-screen** of every candidate ingredient:
   ```bash
   python3 scripts/find_ingredient.py "withania somnifera" ashwagandha
   ```
   Not in any schedule → needs FSSAI prior approval → recommend dropping it. Note the plant part,
   daily range (raw-herb terms) and any duration limit; they constrain dose and pack size.
6. **Write `market-brief.md`** from `assets/market-brief-template.md`.

## Rules

- Prices are what was seen on a date. Always record the date.
- Write the positioning line in compliant language (run it through `claims_scan.py`).
- Don't recommend a dose outside the schedule range, or a pack that runs past a duration limit.
- Next stage: **fssai-product-category**.

_Draft research, not regulatory advice. Rules last checked 2026-12-19._
