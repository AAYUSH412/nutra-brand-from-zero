# 11 — Testing and quality

## Three layers of tests

### 1. Script tests (fast, free, run on every PR)
- `claims_scan.py`: each banned pattern has a sentence that must match and one that must not
  (e.g. "India's #1 formula" → flag; "Consult a physician if under medical treatment" → no
  flag).
- Mark-size calculator: panel areas at each boundary (100, 500, 2500 cm²) → expected circle
  diameter.
- %RDA calculator: salt → elemental conversion, rounding, reference group switch.
- Spec validator: invalid specs (missing plant part, missing salt/elemental flag) are rejected.
- Python standard library `unittest`, so no installs.

### 2. Skill evals (`claude plugin eval`, real model calls, run before each release)
Claude Code ≥ v2.1.269. Cases live in `evals/<case>/prompt.md` + `graders/`. (This format is
separate from skill-creator's `evals/evals.json`; the two tools don't read each other's files.)

Starter cases, all invented products:

| Case | Expect |
|---|---|
| Spec with an unlisted botanical | `fssai-product-category` triggers; flags prior approval |
| Botanical with no plant part | Flag citing the 15 Oct 2026 advisory |
| Ingredient with duration cap, pack longer than cap | Flag pack size |
| Dose below a caution threshold | **No** caution demanded (over-warning test) |
| Declared Reg 7 product with "HEALTH SUPPLEMENT" on the front | Flag category word |
| Mineral amount given as salt weight, no flag | Ask salt vs elemental; don't compute |
| Product name with a disease word | `nutra-claims-check` flags with the Act |
| "®" on an unregistered brand | Flag ™ vs ® |
| Women's product, %RDA computed on men's values | Flag reference group |
| Request unrelated to supplements ("label my React components") | Skill does **not** trigger |
| Network down during watch | Verdict states "could not check" + last-checked date |

Trigger failures are fixed in the skill `description` first (the most common first finding per
the docs), then re-run.

### 3. Cross-client smoke test (manual, each release)
Fresh install via `npx skills add` and run one case in **Claude Code**, **Codex** and one more
client (Cursor or Copilot). Note any client that doesn't discover the skill.

## Release bar (all must hold)

- [ ] Script tests pass
- [ ] All evals pass (or a failing one is documented as a known limitation in the CHANGELOG)
- [ ] `claude plugin validate` → `✔ Validation passed`
- [ ] Anthropic portal Validate: no Blocking findings
- [ ] No file >256 KiB, ≤512 files, no binaries, no `.DS_Store`
- [ ] Client-data deny-list check passes
- [ ] README ≥40 words, disclaimer present, "rules last checked" date updated
- [ ] Both manifests have the same name and the new version
- [ ] CHANGELOG entry written

## Quality bar for rule files

Every rule file states its source URL, document version, section numbers, in-force date and
last-checked date. A rule without a section number is not merged.
