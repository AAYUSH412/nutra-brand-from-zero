# 03 — Skill design and repo layout

## One repo that every portal can read

Researched 19 Dec 2026. Each portal reads a different manifest, but they can all sit in one repo:

| Reader | What it looks for |
|---|---|
| Agent Skills spec (all clients) | `skills/<name>/SKILL.md` with `name` + `description` |
| skills.sh / `npx skills` CLI | any `SKILL.md` in the repo (scans recursively, understands plugin manifests) |
| Claude Code marketplace | `.claude-plugin/marketplace.json` at repo root; `.claude-plugin/plugin.json` in the plugin folder |
| Anthropic directory | one plugin folder containing `.claude-plugin/plugin.json`, README ≥40 words, LICENSE |
| Codex / OpenAI directory | root `plugin.json` (Agent Plugins schema) + `skills/`; repo marketplace at `.agents/plugins/marketplace.json` |
| Agent Plugins standard (Cursor, Copilot, Amazon, Vercel clients) | `plugin.json` at plugin root + `skills/`, `mcp.json`, `hooks.json` |
| Gemini CLI gallery | `gemini-extension.json` at repo root, tagged release (v0.3) |

```
nutra-brand-from-zero/                      ← GitHub repo root = marketplace root
├── README.md                               ← roadmap + install for every client + disclaimer
├── LICENSE                                 ← MIT (code)
├── LICENSE-docs                            ← CC BY 4.0 (references/ and docs)
├── DISCLAIMER.md
├── CHANGELOG.md
├── .claude-plugin/marketplace.json         ← Claude Code: `claude plugin marketplace add AAYUSH412/nutra-brand-from-zero`
├── .agents/plugins/marketplace.json        ← Codex: `codex plugin marketplace add …`
├── .github/workflows/
│   ├── regulatory-watch.yml                ← monthly FSSAI check → opens an issue/PR
│   └── validate.yml                        ← manifests + evals smoke test on every PR
└── plugins/nutra-brand-from-zero/          ← THE plugin folder (what gets submitted)
    ├── plugin.json                         ← Agent Plugins manifest (Codex, Cursor, others)
    ├── .claude-plugin/plugin.json          ← Claude Code manifest (same name, same version)
    ├── README.md  LICENSE
    ├── spec.schema.json                    ← product spec format all skills read
    ├── skills/
    │   ├── nutra-market-research/          (v0.3)
    │   ├── fssai-product-category/         (v0.1)
    │   ├── nutra-formulation-limits/       (v0.1)
    │   ├── nutra-claims-check/             (v0.1)
    │   ├── fssai-label-content/            (v0.1)
    │   ├── nutra-label-artwork/            (v0.2)
    │   ├── nutra-design-concepts/          (v0.3)
    │   ├── nutra-print-handoff/            (v0.2)
    │   └── fssai-regulatory-watch/         (v0.1)
    │       each: SKILL.md + references/ + scripts/ (+ assets/)
    ├── references/in/                      ← shared rule files, one topic each, dated
    └── evals/                              ← `claude plugin eval` cases
```

Gemini's manifest must sit at repo root and points into the plugin folder. Verify this when v0.3
starts; it is the one layout not yet tested.

## Hard limits we design to (from the Anthropic pre-submission checklist)

- **No PDFs, ZIPs or other binaries in the plugin folder.** They are held for manual review. The
  official PDFs are linked, never bundled. Sample artwork goes in the README as PNG.
- Every non-image file under **256 KiB**; at most **512 files**; repo under 50 MiB.
- **No symlinks**, no submodules, no Git LFS, no `.DS_Store` (add to `.gitignore`).
- **Scripts use no package launchers** (`npx`, `uvx`) and no installs. Python standard library
  or plain Node built-ins only. If a dependency becomes unavoidable, pin the exact version with a
  committed lockfile.
- **No credentials read from the environment and sent anywhere.** Optional Firecrawl/DataForSEO
  keys are asked for through `userConfig` with `sensitive: true`.
- `allowed-tools` in skills limited to Read, Grep, Glob, LS if any dependency is ever installed.
- Plugin `name`: lowercase, hyphens, ≤64 chars, not a well-known brand. That is why the plugin
  is not called "fssai-…": a regulator's name as a plugin name risks a "Name matches a known
  brand" hold. Skill names may use "fssai" descriptively.

## Naming rule for skills

Codex CLI (since 0.176.0) hides skill descriptions from the initial prompt and shows only names
and paths. **A skill's name alone must say what it does.** So `fssai-label-content`, not `label`
or `step-5`.

Description pattern (≤1024 chars, Agent Skills spec): *what it does* + *when to use it* + *when
NOT to use it*, naming the trigger words a founder would type ("FSSAI", "label", "nutraceutical",
"health supplement", "%RDA", "claims").

## The skills

Each SKILL.md stays under ~400 lines. Detail lives in `references/`, loaded only when needed
(progressive disclosure).

### `fssai-product-category` (v0.1)
- **In:** product spec (ingredients with amounts, form, target user, intended claims)
- **Does:** decides health supplement vs nutraceutical vs FSDU vs functional food vs Ayurveda
  Aahara. Checks every ingredient against the regulation's schedules. Flags anything unlisted
  (needs prior approval / NSF&FI) and novel-food or single-purified-chemical cases. Lists the
  category word the front panel must print.
- **Out:** category verdict with the regulation number, a table of unlisted ingredients, and
  questions for the manufacturer

### `nutra-formulation-limits` (v0.1)
- **Does:** dose vs schedule caps, duration limits (e.g. piperine 15 mg/day, maximum 30 days),
  pack size vs those duration limits, botanical part allowed, cautions triggered by dose
  thresholds (not every ingredient that has one), %RDA arithmetic, the RDA reference group
  (ICMR-NIN by life stage and gender) vs the nutrition panel's basis, salt vs elemental weight
- **Out:** a pass/fail table per ingredient line, each failure with its source

### `nutra-claims-check` (v0.1)
- **Does:** product names, taglines, website copy and alt text against disease/condition words
  (Drugs & Magic Remedies Act schedule, FSSAI claims regs), body-part words, unproven
  superlatives ("most", "#1", "best", "clinically proven" without evidence), ™ vs ® (registration
  certificate required), branded-ingredient ® marks and owner approval
- **Script:** `scripts/claims_scan.py`, a word-list scan with tested regexes (the `#1`
  word-boundary trap is a test case)

### `fssai-label-content` (v0.1)
- **Does:** spec → the full list of mandatory declarations for the category (name, category
  word, ingredients with plant part and Latin name, nutrition panel, %RDA with basis, advisories
  and cautions, allergen, veg/non-veg mark, FSSAI logo + licence number(s), manufacturer/marketer
  address, net quantity, MRP and unit sale price, batch, dates, storage, customer care). Reports
  what is missing and what contradicts itself.
- **Out:** `label-content.json` (the single source every later step reads), plus a human
  checklist

### `nutra-label-artwork` (v0.2)
- **Does:** `label-content.json` + a design token file → HTML → PDF with the user's own Chrome.
  Vegetarian mark sized from the principal display panel area. Minimum letter height checked.
  Whole-CSS-pixel leading. Static font files only. Measures the rendered PDF.
- **Refuses** to write a PDF that fails a check (a build that throws beats a wrong label)

### `nutra-print-handoff` (v0.2)
- **Does:** bleed, crop marks, trim box, colour-space note, font embedding / no Type3 check, a
  sticker cut to the trim, an approvals checklist, a printer READ-ME

### `nutra-market-research` (v0.3)
- **Does:** competitor list, price per serving bands, claims competitors make (and which would
  fail our check), keyword demand. Web search by default; Firecrawl/DataForSEO through
  `userConfig` keys if present.

### `nutra-design-concepts` (v0.3)
- See [07](07-design-workflow.md).

### `fssai-regulatory-watch` (v0.1)
- See [06](06-regulatory-watch.md).

## The product spec (`spec.schema.json`)

One JSON per product: identity (brand, product name, category declared), form and serving,
pack count, target user (life stage and gender, because it drives %RDA), ingredients[] (name,
Latin name, plant part, standardisation, amount, unit, salt-vs-elemental, source/branded mark),
claims[], business{} (licence numbers, addresses; always the user's own and never defaulted),
commercial{} (MRP, batch, dates). Every later skill reads it; nothing is retyped.
