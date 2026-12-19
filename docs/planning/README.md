# nutra-brand-from-zero — planning folder

**Status (19 Dec 2026):** built. All nine skills, tests, evals and manifests exist; see the root README and docs/PUBLISH-CHECKLIST.md. Nothing is published yet. These are the planning documents for an
open-source skill pack that takes someone from "I want to start a nutraceutical brand in India"
to a print-ready, FSSAI-checked label, plus the plan to publish it everywhere and show it on
the portfolio.

**Owner:** Aayush Vaghela · GitHub [AAYUSH412](https://github.com/AAYUSH412) ·
planned repo `github.com/AAYUSH412/nutra-brand-from-zero`

**Ground rule:** no client data. No business names, licence numbers, addresses, formulas,
product names or decisions from any client project go into this repo. Only general lessons and
public regulations. See [10-risks-legal-and-decisions.md](10-risks-legal-and-decisions.md).

## Read in this order

| # | Document | What it answers |
|---|---|---|
| 01 | [Vision and scope](01-vision-and-scope.md) | What we are building, for whom, and what it will never claim |
| 02 | [Roadmap](02-roadmap.md) | Versions v0.1 → v1.0, what ships in each, definition of done |
| 03 | [Skill design and repo layout](03-skill-design-and-repo-layout.md) | The nine skills, their inputs/outputs, one repo that works on every portal |
| 04 | [Lessons turned into rules](04-lessons-to-rules.md) | Every problem met while building a real label range, as a rule or a check |
| 05 | [Official sources](05-official-sources.md) | Every regulation and authority link, with the date it was checked |
| 06 | [Regulatory watch](06-regulatory-watch.md) | How the skill stays on the latest FSSAI rules after it is published |
| 07 | [Design workflow](07-design-workflow.md) | Image models for the look, code for the regulated text |
| 08 | [Publishing](08-publishing.md) | Every portal, its rules, and the order to publish in |
| 09 | [Portfolio section](09-portfolio-agent-skills-section.md) | The "Agent Skills" section on aayush-vaghela.vercel.app |
| 10 | [Risks, legal and decisions](10-risks-legal-and-decisions.md) | Disclaimer, licences, privacy, open decisions |
| 11 | [Testing and quality](11-testing-and-quality.md) | Evals, fixtures, and the bar before each release |

## Market gap in one paragraph

Checked 19 Dec 2026. On skills.sh, a search for "fssai" returns one skill with 1 install.
General brand skills exist (brand identity ~4k installs, brand packaging ~2.6k), and so does an
image-model packaging generator (528). Food-label review skills exist only for China's GB
standards. Indian label checkers do exist (LabelBlind FoLSol, LabelSure), but they are closed,
paid upload-and-check services, not agent skills, not nutraceutical-specific, and they don't
build anything. Nobody offers an open path from market research through FSSAI category,
formulation limits, claims, label and print file.
