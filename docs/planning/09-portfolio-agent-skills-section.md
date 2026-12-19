# 09 — Portfolio: "Agent Skills" section

Portfolio: `/Users/aayushvaghela/Documents/project/Portfolio/Portfolio-aayush` (Next.js 16.2,
React 19, Tailwind 4, Motion, Magic UI + Aceternity components, Phosphor icons). Live at
https://aayush-vaghela.vercel.app, repo `AAYUSH412/Portfolio`, deploys from `main` on Vercel.

## Naming: don't collide with the existing "Skills"

The home page already has `<Skills />` (`components/sections/Skills.tsx`, anchor `#skills`,
heading "Tools I work with", data in `data/skills.ts`). The new section is therefore
**"Agent Skills"**: route `/agent-skills`, data folder `content/agent-skills/`, so `#skills`
and `/skills` never mean two things.

## What it shows

### 1. Home page teaser: `components/sections/AgentSkills.tsx`
Placed after `<LearningInPublic />` and before `<Skills />`. Heading in the site's voice (no
"Agent Skills" label that states the obvious): e.g. *"Skills I publish for AI agents"*. One card
per published skill pack (name, one-line purpose, install count badge, "View →"), and a link to
`/agent-skills`.

### 2. Index page: `app/agent-skills/page.tsx`
All packs, newest first, with tags (India, FSSAI, labels, nutraceutical…).

### 3. Detail page: `app/agent-skills/[slug]/page.tsx`
For each pack:
- What it does (3–5 lines) + a 30–45 s screen recording or a still of a label-check result
- **Install**: copy-to-clipboard command blocks for each client (skills CLI, Claude Code
  plugin, Codex plugin), the same commands as the repo README
- **Where it's published**: the "How to publish" list from the plan, shown as status rows:

  | Channel | Status shown |
  |---|---|
  | GitHub repo (Agent Skills spec; works in Claude Code, Codex, Cursor) | Live · link |
  | skills.sh (`npx skills add AAYUSH412/nutra-brand-from-zero`) + install badge | Live · badge |
  | Claude Code marketplace (`claude plugin marketplace add …`) / Anthropic directory | Live / In review / Listed |
  | OpenAI (Codex + ChatGPT) directory | Planned / In review / Listed |
  | License: MIT (code) + CC BY 4.0 (docs), and the disclaimer: *a draft for review by your manufacturer or an FSSAI consultant, not legal advice* | Always shown |

- The skills inside the pack (from the repo's skill list), with version they arrived in
- "Rules last checked: <date>" + changelog (latest 5 releases)
- Links: GitHub, issues, skills.sh page, Anthropic/OpenAI listing when live

## Data model (mirrors the existing notes system)

`content/agent-skills/nutra-brand-from-zero.md`
```yaml
---
title: "Nutra brand from zero"
slug: nutra-brand-from-zero
summary: "Build an Indian nutraceutical brand with an AI agent: FSSAI category, formulation limits, claims and a print-ready label."
repo: AAYUSH412/nutra-brand-from-zero
version: 0.1.0
rulesLastChecked: 2026-12-19
tags: [fssai, nutraceutical, labels, india]
channels:
  - { name: GitHub, status: live, url: "https://github.com/AAYUSH412/nutra-brand-from-zero" }
  - { name: skills.sh, status: live, url: "https://skills.sh/AAYUSH412/nutra-brand-from-zero" }
  - { name: Anthropic directory, status: in-review }
  - { name: OpenAI directory, status: planned }
install:
  - { client: "Any agent", cmd: "npx skills add AAYUSH412/nutra-brand-from-zero" }
  - { client: "Claude Code", cmd: "claude plugin marketplace add AAYUSH412/nutra-brand-from-zero" }
skills: [fssai-product-category, nutra-formulation-limits, nutra-claims-check, fssai-label-content, fssai-regulatory-watch]
---
Longer write-up in markdown…
```
`lib/agent-skills.ts`: same pattern as `lib/notes.ts` (gray-matter + marked, filesystem read
at build). No CMS and no database. Adding a pack later = adding one markdown file.

## Small pieces

- `components/CopyCommand.tsx`: client component, copy button with "Copied" state, accessible
  label "Copy install command for <client>"
- DockNav: add an "Agent Skills" item (Phosphor `PuzzlePiece` icon) → `/agent-skills`
- `app/sitemap.ts`: add `/agent-skills` and each `/agent-skills/<slug>`
- Metadata + JSON-LD `SoftwareSourceCode` (codeRepository, programmingLanguage "Markdown",
  license, author) per detail page
- Install count: the skills.sh badge image (`https://skills.sh/b/AAYUSH412/nutra-brand-from-zero`)
  rather than a live API call; GitHub stars optional via the GitHub API at build time with
  hourly revalidation
- Respect the site's existing look: light theme, `BlurFade` entrances, rounded-full chips,
  `font-mono` labels; check at 390 px

## Order

Build the portfolio page on the day v0.1 is public, so every listing and launch post can link
to it. Before then, nothing about it is published (no "coming soon" page).
