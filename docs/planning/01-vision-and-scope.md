# 01 — Vision and scope

## The one-line pitch

> An open skill pack that walks an AI agent, and the founder using it, through building an Indian
> nutraceutical or health-supplement brand from zero: market, regulatory category, formulation
> limits, claims, label content, label artwork and print hand-off, always citing the current
> FSSAI rule it relied on.

## Who it is for

| User | What they get |
|---|---|
| First-time D2C founder (India) | A roadmap and checklists they can follow with Claude Code, Codex, Cursor or Copilot |
| Freelance developer/designer building for a supplement client | Label generator and checks they would otherwise learn the hard way |
| Contract manufacturer / private-label house | A fast pre-check of a client's spec before artwork starts |
| Regulatory consultant | A draft they review rather than type from scratch |

## What it does

1. **Researches the market:** competitors, price bands, search demand, the claims competitors make.
2. **Places the product in the right FSSAI category:** health supplement, nutraceutical, FSDU,
   functional food, Ayurveda Aahara. Checks whether each ingredient is listed in a schedule or
   needs prior approval.
3. **Checks the formulation against limits:** schedule dose caps, duration limits, which
   botanical parts are allowed, which caution statements a dose triggers, %RDA arithmetic and
   its reference group.
4. **Checks names and claims:** disease and condition words, body-part words, superlatives,
   ™ vs ®, branded-ingredient marks.
5. **Assembles label content** from a structured spec (JSON) into a checklist of every mandatory
   declaration.
6. **Builds the label artwork** as vector HTML → PDF, with mark sizes worked out from the panel
   area, and measures the result.
7. **Generates design concepts** with an image model (gpt-image-2 via Codex `$imagegen`, Nano
   Banana Pro), never for the regulated text.
8. **Prepares the print hand-off:** bleed, crop marks, trim, fonts embedded, approvals
   checklist.
9. **Keeps itself current:** fetches the latest FSSAI notices and flags any change that touches
   a rule the pack relies on.

## What it will never do or claim

- Never claims a label is "compliant", "approved" or "perfect". Its verdict is always "no
  problems found against rules checked on <date>; have it reviewed by your manufacturer's
  regulatory team or an FSSAI consultant before printing".
- Never invents a licence number, address, dose or %RDA. A missing fact stays a visible
  placeholder that makes the build fail.
- Never lets an image model write regulated text.
- Never ships a client's data, and never asks the user to upload one to a third party.
- No medical advice, and no formulation design beyond checking against published limits.

## Scope by country

**India only until v1.0.** The rule set is per jurisdiction (`references/in/`). Other markets
(US DSHEA/FDA, EU, UAE, GCC) are possible later as separate rule packs. The structure leaves room
for them, but none is in scope now.

## Success measures (first 6 months after v0.1)

| Measure | Target |
|---|---|
| Listed on | GitHub, skills.sh, own Claude marketplace, Anthropic directory, own Codex marketplace, 2+ awesome lists, portfolio |
| Installs (skills.sh counter) | 250 |
| GitHub stars | 100 |
| Issues from real users | 10 (proof it is used) |
| Regulatory changes caught by the watch and shipped as a release | ≥1 |
| Portfolio | Dedicated page per skill, linked from the home page |
