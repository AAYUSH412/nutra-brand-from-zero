# Nutra Brand from Zero

**Agent skills that help a founder build an Indian nutraceutical or health-supplement brand with an
AI agent: from market research to a measured, print-ready, FSSAI-checked label.**

Works in Claude Code, Codex, Cursor, GitHub Copilot and 70+ other agents that read the open
[Agent Skills](https://agentskills.io) format.

[![skills.sh](https://skills.sh/b/AAYUSH412/nutra-brand-from-zero)](https://skills.sh/AAYUSH412/nutra-brand-from-zero)
![rules last checked](https://img.shields.io/badge/FSSAI%20rules%20last%20checked-2026--12--19-0b5cad)
![license](https://img.shields.io/badge/license-MIT%20%2B%20CC%20BY%204.0-555)

> **Not legal advice.** The skills produce *drafts* for review by your manufacturer's regulatory team
> or an FSSAI consultant. They never call a label "compliant". Rules change; every verdict states the
> date its rules were last checked. Rule files have **not yet been reviewed by a regulatory
> professional**. See [DISCLAIMER.md](DISCLAIMER.md).

![Example label rendered and measured by the pack](.github/example-label.png)
*An invented example product rendered by `nutra-label-artwork`: every check passed (letter height,
leading, safe area, overflow, veg mark 6.1 mm square / 3.1 mm circle, no Type3 fonts). The brand,
addresses and licence numbers are fake.*

## Install

```bash
# Any agent, with the open skills CLI (Claude Code, Codex, Cursor, Copilot, …)
npx skills add AAYUSH412/nutra-brand-from-zero

# Claude Code, as a plugin
claude plugin marketplace add AAYUSH412/nutra-brand-from-zero
claude plugin install nutra-brand-from-zero@nutra-brand-from-zero

# Codex, as a plugin
codex plugin marketplace add AAYUSH412/nutra-brand-from-zero
```

Requirements: Python 3.9+ (standard library only). For label artwork, also Node.js 22+ and Google
Chrome or Chromium. No npm or pip packages.

## The roadmap: nine skills, in order

| # | Skill | What it does |
|---|---|---|
| 1 | `nutra-market-research` | Competitor set, ₹ per serving/day, demand, a claims audit of competitor listings, ingredient pre-screen, market brief |
| 2 | `fssai-product-category` | Health supplement vs nutraceutical (or out of scope); every ingredient searched in the FSSAI schedules (2016 and 2022 texts), plant part, daily range |
| 3 | `nutra-formulation-limits` | Daily maximums and duration limits vs dose and pack size, Annexure I botanical cautions, salt vs elemental weight, %RDA against the right ICMR-NIN group |
| 4 | `nutra-claims-check` | Names, taglines, label and web copy vs the Drugs & Magic Remedies Act, FSSAI claims rules, Schedule V words, ™ vs ® |
| 5 | `fssai-label-content` | Every mandatory declaration from one product spec → `label-content.json` + checklist |
| 6 | `nutra-label-artwork` | Vector HTML → PDF with your Chrome; measures the painted result and refuses to write a failing print file |
| 7 | `nutra-design-concepts` | Moodboards, concepts and mockups with image models (gpt-image-2 / Nano Banana), placeholder text only; art checks; tokens from an SVG proof |
| 8 | `nutra-print-handoff` | TrimBox/BleedBox, font checks, printer READ-ME, approval chain |
| 9 | `fssai-regulatory-watch` | Lists FSSAI publications newer than the pack's rules; run it first |

Ask your agent things like *"Is ashwagandha root extract with piperine a nutraceutical or a health
supplement?"*, *"Check this label text against FSSAI"*, or *"Build the label for spec.json"*.

## What is inside

- **Rule files** (`references/`): Nutra Regulations 2016 and 2022, the 15 Oct 2026 botanical
  advisory (Annexure I verbatim), Labelling and Display Regulations (compendium Version IX, 04 Dec
  2026, including the 1 July 2027 amendments), Advertising and Claims Regulations, the Drugs &
  Magic Remedies Act schedule, trademarks, Legal Metrology, %RDA bases. Each cites sections and links
  the official PDF.
- **Schedule tables** cut from the official PDFs (searchable; confirm the final row in the PDF).
- **Scripts** (Python standard library; one Node script): `find_ingredient.py`,
  `check_formulation.py`, `claims_scan.py`, `build_label_content.py`, `render_label.mjs`,
  `pdf_check.py`, `fetch_fssai.py`, `inspect_asset.py`, `price_per_serving.py`.
- **A product spec format** (`spec.schema.json`) that every skill reads, with two invented examples.

## How it stays current

FSSAI changed supplement labelling rules twice in late 2026. The pack handles that in two ways:
- `fssai-regulatory-watch` reads fssai.gov.in's public listings at run time (no key needed) and
  flags publications newer than the rules' `last_checked` date.
- A monthly GitHub Action runs the same check and opens an issue, so rule files are updated in releases.

## Principles

1. **Nothing is invented.** A missing licence number, dose or RDA value stays visibly missing and
   blocks the build.
2. **Image models never write regulated text.** They make the look; the text comes from data.
3. **Measure the painted result, not the container.** Every check in the renderer measures what
   prints.
4. **Stricter wins.** Where the 2016 and 2022 nutraceutical texts differ, the stricter rule applies
   and the overlap is flagged.

Why each rule exists: the rule files in [shared/references/](shared/references/) cite their sources, and
[artwork-rules.md](shared/references/artwork-rules.md) records the print defects behind each artwork check.

## Contributing

Issues welcome, especially **"this rule looks wrong"** with a link to the official text, and
**regulatory changes** the watch missed. Regulatory professionals willing to review the rule files
will be credited here. Development: `tools/dev.sh` (sync, test, validate). See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Code: [MIT](LICENSE). Rule summaries and docs: [CC BY 4.0](LICENSE-docs). Government documents are
linked, not redistributed.

Made by [Aayush Vaghela](https://aayush-vaghela.vercel.app).
