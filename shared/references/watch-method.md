# Regulatory watch method

The rule files carry a `last_checked` date (currently **2026-12-19**). FSSAI publishes advisories,
orders, amendments and directions all the time. In 2026 alone, a botanical advisory (15 Oct), a
new labelling compendium (Version IX, 04 Dec) and dated amendments (in force 1 Jul 2027) changed
what a supplement label must carry.

## At run time (this skill)

1. `python3 scripts/fetch_fssai.py --relevant-only` lists FSSAI publications newer than the
   pack's date that mention a covered topic (nutraceutical, supplement, label, botanical, claims,
   RDA, schedule, probiotic, approval…).
2. For each relevant item, read the document (`firecrawl scrape <pdf> --formats markdown`, or
   download and `pdftotext -layout`), and decide: does it change a rule this product relies on?
3. Report in the verdict: "FSSAI publications since <date>: none / N items (listed) / could not check: <reason>".
4. **Never edit the rule files at run time.** Tell the user what changed and what to do; the
   pack's maintainers update rule files in a release.

## If the fetch fails (exit 3)

FSSAI's site is a JavaScript app; its structure can change. Then:
- say plainly that the check could not run, and print the pack's last-checked date;
- if the user has the Firecrawl CLI: `firecrawl scrape fssai-gov-in/food-safety/latest_updates`
  and `firecrawl scrape fssai-gov-in/food-safety/search_advisories --options '{"query":"nutraceutical"}'`;
- otherwise ask the user to open https://www.fssai.gov.in → Advisories and Notifications.

## In the repository (maintainers)

`.github/workflows/regulatory-watch.yml` runs monthly: `fetch_fssai.py --state
.github/regulatory-watch-state.json --update-state --relevant-only --json`, then opens an issue
for new relevant items. A maintainer reviews, updates the rule files and their `last_checked`
dates, and releases a new version.
