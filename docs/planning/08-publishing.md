# 08 — Publishing: every portal, its rules, and the order

Researched 19 Dec 2026 from each portal's own docs. Re-check a portal's page right before
submitting, because these processes change often (Anthropic moved to a new portal on 25 Sep
2026; Cursor's docs now redirect to "Grok Build").

## Summary table

| # | Portal | How you get listed | Review | Cost / requirement | When |
|---|---|---|---|---|---|
| 1 | **GitHub** `AAYUSH412/nutra-brand-from-zero` | Public repo + tagged release | — | Free | v0.1 |
| 2 | **skills.sh** (Vercel) | Automatic: appears once people install via `npx skills add AAYUSH412/nutra-brand-from-zero`; ranked by anonymous install telemetry | Routine security audits (Gen Agent Trust Hub, Socket) | Free | v0.1 |
| 3 | **Own Claude Code marketplace** | `.claude-plugin/marketplace.json` in the repo; users run `claude plugin marketplace add AAYUSH412/nutra-brand-from-zero` then `claude plugin install nutra-brand-from-zero@nutra-brand-from-zero` | None | Free | v0.1 |
| 4 | **Anthropic plugin directory** (claude.com/plugins; community marketplace `anthropics/claude-plugins-community`) | Developer portal **claude.ai/directory/manage** → Submit new → *Plugin bundle* → GitHub repo + plugin path | Automated validation + security scan; some findings held for a human reviewer | Paid Claude plan; GitHub connected on claude.ai; ≤10 submissions/day/org | v0.1 |
| 5 | **Own Codex marketplace** | `.agents/plugins/marketplace.json`; users run `codex plugin marketplace add https://github.com/AAYUSH412/nutra-brand-from-zero.git --sparse .agents/plugins` | None | Free | v0.1 |
| 6 | **OpenAI plugin directory** (ChatGPT + Codex, one shared directory) | platform.openai.com → Plugins → upload plugin **ZIP** → fix automated findings → submit for review → publish when approved | Automated + human review | Individual **identity verification** in org settings to publish under your name | v0.2 |
| 7 | **Awesome lists** | `hesreallyhim/awesome-claude-code`: **issue form only** ("Recommend a new resource"); PRs are not accepted from people. `VoltAgent/awesome-agent-skills`: pull request per its CONTRIBUTING.md. `github/awesome-copilot`: PR, skill folder with `name` = folder name | Maintainer review | Free | v0.1 |
| 8 | **Auto-crawling directories** (SkillsMP, skillsdirectory.com, mcpmarket.com, qai.io, claudeskills.info, tessl) | Mostly crawl public GitHub; no form. Search for the skill ~1–2 weeks after release | Their own grading | Free | v0.1 (passive) |
| 9 | **Directories with a submit form** | mcp.directory/submit-skill (link to public SKILL.md); Every Skill (skills.every.to, API submission, AI + human review); Agensi (agensi.io) | Yes | Free | v0.1 |
| 10 | **Gemini CLI extension gallery** (geminicli.com/extensions) | `gemini-extension.json` at repo root + git tag; crawler indexes tagged public repos **daily**, no submission | Automated validation | Free | v0.3 |
| 11 | **Cursor / Grok Build marketplace** (cursor.com/marketplace) | Curated: plugins "submitted through the team", every plugin and every update manually reviewed, "works directly with trusted plugin authors"; "will open more broadly" | Manual | Must be open source | Apply after v0.3 traction |
| 12 | **GitHub Copilot** | No marketplace step: Copilot loads `.github/skills`, `.claude/skills`, `.agents/skills`; the skills CLI installs for it | — | — | Works from v0.1 |
| 13 | **Portfolio** aayush-vaghela.vercel.app/agent-skills | See [09](09-portfolio-agent-skills-section.md) | — | — | v0.1 |

## Requirements that shape the build (must be true before submitting)

From the Anthropic pre-submission checklist (claude.com/docs/plugins/pre-submission-checklist):

- Submit the folder that contains `.claude-plugin/plugin.json`; one plugin per submission
- `name` lowercase-hyphen ≤64, not reserved (`claude`, `anthropic`, `official`, `plugin`, `mcp`,
  `test`), not taken, not look-alike of a known brand
- `description`, `author`, `version` set; **raise `version` every release**
- README in the plugin folder, **≥40 words outside code blocks**
- `LICENSE` file or `license` in plugin.json
- Every non-image/font file **<256 KiB**; **≤512 files**; no `.pdf`/`.zip`/`.ico`/binaries
  (held); repo <50 MiB packed
- No symlinks, submodules, LFS; no `.DS_Store`; Windows-safe file names
- No package launchers unless pinned to an exact version with a lockfile; no `.npmrc` beside them
- No secrets anywhere (examples included); credentials only through `userConfig` with
  `sensitive: true`; don't read env credentials and send them
- Data-handling answers: reads/stores personal data? (no) · sends data elsewhere? (fetches
  public fssai.gov.in pages; firecrawl.dev only with the user's own key) · retention (none) ·
  under 18? (no)
- Contact email for Anthropic: use a dedicated project address, not a personal one

From OpenAI (developers.openai.com/plugins/deploy/submission):
- ZIP of the plugin with root `plugin.json` (Agent Plugins schema; OpenAI-specific fields under
  `extensions.com.openai`) and `skills/`; `.codex-plugin/plugin.json` still accepted as fallback
- Skills-only plugin: omit review/MCP sections. (Adding an MCP server to an existing skills-only
  plugin later is **not supported**. Decide before the first submission whether an MCP server
  will ever be part of it; if it might, make it a separate plugin.)
- Skills/metadata changes need a new ZIP upload; publish timing is yours after approval

## Order of operations for v0.1 launch day

1. Push repo public, tag `v0.1.0`, create a GitHub Release with notes.
2. On a clean machine: `npx skills add AAYUSH412/nutra-brand-from-zero` (first install also
   seeds skills.sh) → test in Claude Code and in Codex.
3. `claude plugin marketplace add AAYUSH412/nutra-brand-from-zero` → install → run one eval by hand.
4. claude.ai/directory/manage → Validate → fix → Submit for review → set up the push webhook.
5. Codex repo marketplace check: `codex plugin marketplace add …`.
6. Awesome-claude-code issue form; VoltAgent PR; awesome-copilot PR; mcp.directory form.
7. Portfolio page live (same day, so every listing can link to it).
8. Launch posts: LinkedIn + X (with a 30–45 s screen recording of a label check), r/ClaudeAI,
   r/codex, Indian D2C founder communities. Post only after the repo is public and installs work.
9. After 2 weeks: search SkillsMP / skillsdirectory / mcpmarket for the listing; fix any
   mis-parsed metadata.

## Badges for the README

```
[![skills.sh](https://skills.sh/b/AAYUSH412/nutra-brand-from-zero)](https://skills.sh/AAYUSH412/nutra-brand-from-zero)
```
plus license, latest release, and "rules last checked: <date>" (static badge updated each release).

## Install block for the README (every client)

```bash
# Any agent (Claude Code, Codex, Cursor, Copilot, 70+ more) via the open skills CLI
npx skills add AAYUSH412/nutra-brand-from-zero

# Claude Code as a plugin
claude plugin marketplace add AAYUSH412/nutra-brand-from-zero
claude plugin install nutra-brand-from-zero@nutra-brand-from-zero

# Codex as a plugin
codex plugin marketplace add https://github.com/AAYUSH412/nutra-brand-from-zero.git --sparse .agents/plugins
```
Exact install ids are confirmed when the manifests exist; the marketplace name and plugin name
are kept identical on purpose to avoid the "entry name ≠ manifest name" install failure the
Claude docs warn about.

## Sources

- Anthropic: https://claude.com/docs/plugins/submit · https://claude.com/docs/plugins/pre-submission-checklist · https://code.claude.com/docs/en/plugin-marketplaces · https://code.claude.com/docs/en/plugins/publish · https://code.claude.com/docs/en/plugins/anthropic-marketplaces
- OpenAI: https://developers.openai.com/plugins/deploy/submission · https://developers.openai.com/codex/plugins/build · https://developers.openai.com/codex/skills
- Agent Plugins standard: https://agent-plugins.org (TSC: Amazon, Cursor, Microsoft, OpenAI, Vercel)
- Agent Skills spec: https://agentskills.io/specification
- skills.sh: https://www.skills.sh/docs · CLI https://github.com/vercel-labs/skills
- Cursor / Grok Build: https://cursor.com/docs/plugins · marketplace security page on docs.grok.com
- Gemini CLI: https://geminicli.com/docs/extensions/releasing/
- GitHub Copilot skills: https://docs.github.com/en/copilot/concepts/agents/about-agent-skills
- awesome-claude-code contributing: github.com/hesreallyhim/awesome-claude-code
