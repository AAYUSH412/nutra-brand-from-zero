# Publish checklist: v0.1.0

Built and verified 19 Dec 2026. Nothing is published yet. Do these in order; each step is
independent of the paid ones.

## 0. Before anything goes public (once)

- [ ] Read the whole repo once more for client data. Optional: put client terms (names, licence
      numbers, addresses) one per line in `~/.config/nutra-brand-from-zero/deny.txt`, then run
      `tools/dev.sh limits`. It searches the repo for them; the list never enters the repo.
- [ ] `tools/dev.sh check` → all green.
- [ ] `gh auth status` shows **AAYUSH412** active (`gh auth switch --user AAYUSH412` if not).

## 1. GitHub (free)

```bash
cd ~/Documents/project/nutra-brand-from-zero
git init -b main
git add -A
git commit -m "nutra-brand-from-zero v0.1.0"
gh repo create AAYUSH412/nutra-brand-from-zero --public --source . --push \
  --description "Agent skills to build an Indian nutraceutical brand and FSSAI-checked labels"
gh repo edit AAYUSH412/nutra-brand-from-zero --add-topic agent-skills,claude-code,codex,fssai,nutraceutical,food-label,india
git tag v0.1.0 && git push origin v0.1.0
gh release create v0.1.0 --title "v0.1.0" --notes-file CHANGELOG.md
```
- [ ] Actions tab: `validate` passes; run `regulatory-watch` once by hand (workflow_dispatch).

## 2. skills.sh (free, automatic)

```bash
npx skills add AAYUSH412/nutra-brand-from-zero      # on a clean machine/folder
```
The first installs make it appear on skills.sh. The README badge then shows the count.

## 3. Claude Code marketplace (free, live as soon as the repo is public)

```bash
claude plugin marketplace add AAYUSH412/nutra-brand-from-zero
claude plugin install nutra-brand-from-zero@nutra-brand-from-zero
```
Test one prompt from `plugins/nutra-brand-from-zero/evals/` in a new session.

## 4. Codex marketplace (free)

```bash
codex plugin marketplace add AAYUSH412/nutra-brand-from-zero
```
Then install it from the Plugins Directory in the ChatGPT desktop app or Codex and test a prompt.

## 5. Awesome lists and directories (free)

- [ ] **awesome-claude-code** (hesreallyhim): use the **"Recommend a new resource" issue form**.
      PRs from people are not accepted.
- [ ] **VoltAgent/awesome-agent-skills**: pull request per its CONTRIBUTING.md.
- [ ] **github/awesome-copilot**: pull request (skill folder, `name` = folder name).
- [ ] **mcp.directory/submit-skill**: link to a public SKILL.md.
- [ ] After ~2 weeks, search SkillsMP, skillsdirectory.com and mcpmarket.com for the listing
      (they crawl GitHub; no form).

## 6. Portfolio (free)

Build the "Agent Skills" section: `docs/planning/09-portfolio-agent-skills-section.md`.

## 7. OpenAI plugin directory (free, needs identity verification)

1. platform.openai.com → Settings → Organization → **verify as an individual** (Aayush Vaghela).
2. `tools/dev.sh zip` → `out/nutra-brand-from-zero.zip`.
3. platform.openai.com → Plugins → Upload plugin → choose the ZIP and your verified identity → fix
   findings → Submit for review → publish when approved.
4. Skills-only plugin. The future MCP server ships as a **separate** plugin (OpenAI can't add an
   MCP server to a skills-only plugin later).

## 8. Anthropic plugin directory (later: needs a paid Claude plan)

The repo already passes `claude plugin validate --profile directory`. When a paid plan exists:
claude.ai/directory/manage → Submit new → Plugin bundle → repo `AAYUSH412/nutra-brand-from-zero`,
plugin path `plugins/nutra-brand-from-zero` → Validate → data handling: no personal data; fetches
public pages from www.fssai.gov.in only; no retention; not for under-18s → contact
aayushvaghela12@gmail.com → Submit → set up the push webhook.

## 9. Later

- Gemini CLI gallery (`gemini-extension.json` at repo root + tag): v0.3.
- Cursor marketplace: curated; apply once there is traction.
- Launch posts (LinkedIn, X, r/ClaudeAI, r/codex, Indian D2C groups) with a 30–45 s screen
  recording of a label check: only after steps 1–4 work.

## Every release after this

Bump `version` in `plugins/nutra-brand-from-zero/plugin.json`, `.claude-plugin/plugin.json` and
`.claude-plugin/marketplace.json` → `tools/dev.sh check` → CHANGELOG → tag → GitHub Release →
re-upload the ZIP to OpenAI.
