# 06 — Regulatory watch: staying on the latest rules

A skill is static text, and FSSAI is not. In 2026 alone, a botanical advisory (15 Oct), a new
labelling compendium (Version IX, 04 Dec) and a dated amendment (in force 1 Jul 2027) changed
what a supplement label must carry. "Latest rules" therefore needs a mechanism, not a promise.

## Two layers

### Layer 1: the repo watches for everyone (GitHub Action, monthly + manual)

`.github/workflows/regulatory-watch.yml`
1. Fetches FSSAI's latest updates, advisories and regulation index pages (plain HTTPS fetch of
   fssai.gov.in; Firecrawl's FSSAI tools if the repo secret `FIRECRAWL_API_KEY` is set).
2. Compares them with `references/in/_seen.json` (titles + dates + URLs already reviewed).
3. Anything new → opens a GitHub issue labelled `regulatory-change` with the title, date, link
   and the rule files it might touch (keyword match: nutraceutical, health supplement, label,
   botanical, claims, RDA, schedule).
4. Aayush reviews, updates the rule file(s) and the `last_checked` dates, and cuts a patch
   release. Users get the change through normal plugin/skill updates.

This needs no key from users. The repo secret is Aayush's own.

### Layer 2: the user's agent checks at run time (`fssai-regulatory-watch` skill)

Every check skill starts by asking the watch skill: "has anything been published since the
pack's `last_checked` date?"

- `scripts/fetch_fssai.py` (Python standard library only) fetches the same public pages and
  lists items newer than the pack's date.
- If the user configured a Firecrawl key (plugin `userConfig`, `sensitive: true`) it uses the
  structured FSSAI tools instead.
- If the network fails, the skill says so plainly and prints the pack's `last_checked` date in
  the verdict. It never claims to be current when it could not check.
- New items are shown to the user with links. The agent reads the new document (PDF →
  markdown) and says whether it affects this product, but the rule files are only changed by a
  release, never silently at run time.

## What the verdict always says

```
Checked against rules last reviewed <date> (pack v<x.y.z>).
FSSAI publications since then: <none found | N items, listed below | could not check: reason>.
This is a draft check, not regulatory approval. Have your manufacturer's regulatory team
or an FSSAI consultant review it before printing.
```

## Things to verify when building

- Whether fssai.gov.in blocks GitHub Actions IPs or has TLS quirks (fall back to Firecrawl).
- The Anthropic directory asks "does the plugin send data to services other than declared
  connectors?" Declare: it fetches public pages from fssai.gov.in (and firecrawl.dev only if
  the user adds a key). It sends no user data.
- Rate-limit politeness: at most a handful of requests per run, with an identifying generic
  User-Agent (no personal email).
