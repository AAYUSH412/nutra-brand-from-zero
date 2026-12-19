# 02 — Roadmap

Start narrow with the part nobody else has (checking against FSSAI rules), publish it, then
grow. Each version is publishable on its own.

## v0.1 — "Label check" (first public release)

**Goal:** a founder pastes or points to a product spec (or a finished label's text), and the
agent returns every problem with the rule, section and source date behind it.

Skills shipped:
- `fssai-product-category`
- `nutra-formulation-limits`
- `nutra-claims-check`
- `fssai-label-content`
- `fssai-regulatory-watch`

Also ships:
- `references/in/`: rule files for the Nutraceutical Regulations 2022, Labelling & Display
  Regulations 2020 (compendium Version IX, 04.12.2026), Advertising & Claims Regulations 2018,
  the 15 Oct 2026 botanical advisory, and the 2027 amendment noted with its start date
- `spec.schema.json`: the product spec format
- 10+ eval cases (see [11](11-testing-and-quality.md))
- README, LICENSE, DISCLAIMER

Publish to: GitHub (tag `v0.1.0`), skills.sh, own Claude Code marketplace, own Codex
marketplace, then submit to the Anthropic directory and the awesome lists.

**Done when:** every eval passes, `claude plugin validate` passes, the portal Validate step has
no Blocking findings, the README carries the disclaimer, and a fresh machine installs it with
one command on Claude Code and on Codex.

## v0.2 — "Label build"

Skills added:
- `nutra-label-artwork`: spec JSON → HTML → PDF through the user's own Chrome
  (`--headless --print-to-pdf`, no npm install), mark sizes calculated from panel area,
  whole-pixel leading, static fonts, measurement report
- `nutra-print-handoff`: bleed/crop/trim, font embedding check, approvals checklist (manufacturer
  → branded-ingredient owners → printer proof)

Plus a template label design (neutral, unbranded) and a measurement script that works on the
rendered PDF, not the DOM.

Publish to: everything above + OpenAI plugin directory submission (needs identity verification).

## v0.3 — "Brand from zero"

Skills added:
- `nutra-market-research`: competitors, price bands, keyword demand, competitor claims. Works
  with plain web search; uses Firecrawl/DataForSEO only if the user supplies keys
- `nutra-design-concepts`: image-model prompt kit, moodboard → front-panel concepts → bottle
  mockups, plus pulling colours and type from the chosen concept into the label build

Plus the full roadmap README: stage 1 → 9 with time and cost notes for a first-time founder.

Publish to: + Gemini CLI extension gallery, + apply to the Cursor marketplace.

## v1.0 — "Stable"

- Rule files reviewed by a practising FSSAI consultant (credited in the README, with their consent)
- Monthly regulatory-watch Action running for 3+ months with at least one change shipped
- Hindi summary of the README
- Case study / note on the portfolio

## Later (not planned in detail)

- Other jurisdictions as separate rule packs (`references/us/`, `references/eu/`)
- Ayurveda Aahara and FSMP depth
- A small MCP server for the regulatory feed, so clients without shell access can query it

## Time plan (part-time, rough)

| Version | Work | Calendar |
|---|---|---|
| v0.1 | rule files + 5 skills + evals + publishing | 2–3 weeks |
| v0.2 | artwork + print skills + template | 2 weeks |
| v0.3 | research + design skills + roadmap README | 2 weeks |
| v1.0 | consultant review, polish, watch running 3 months | ~3 months after v0.3 |

## Release routine (every version)

1. Bump `version` in both manifests (`plugin.json` and `.claude-plugin/plugin.json`).
2. Run evals → `claude plugin validate .` → `npx skills add ./ --list` (discovery check).
3. Update `CHANGELOG.md` and the "rules last checked" date in the README.
4. Tag `vX.Y.Z`, push, and create a GitHub Release.
5. Anthropic directory picks it up via push webhook, then re-review.
6. OpenAI directory: upload the new ZIP (skills and metadata changes need re-upload).
7. Update the portfolio skill page's version and changelog.
