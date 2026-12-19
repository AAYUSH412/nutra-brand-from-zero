# 10 — Risks, legal and decisions

## Ground rule: no client data

The lessons in [04](04-lessons-to-rules.md) came from paid client work. The public repo contains
**none** of the following, ever, including in examples, test fixtures, screenshots, commit
messages or git history:

- business or person names of the client, its manufacturer or suppliers
- FSSAI licence numbers, GSTIN, addresses, phone numbers, emails
- product names, formulas, doses, %RDA values, prices, batch numbers
- label dimensions, proofs, artwork, colours or fonts from the client's range
- any decision the client made

**How it is enforced:**
1. Test fixtures are invented products ("Example Magnesium Complex", "Demo Botanical Blend")
   with obviously fake licence numbers (`00000000000000`) and addresses ("Example Address,
   City 000000").
2. A pre-commit check (`scripts/no-client-data.sh`) greps for a private deny-list kept
   **outside** the repo (so the list itself never gets published).
3. The repo is created fresh, and no file is copied from the client project. Rules are rewritten
   from the public regulations.

## Disclaimer (README, DISCLAIMER.md, every verdict)

> This skill pack produces a draft review and draft artwork. It is not legal or regulatory
> advice and does not certify compliance. Regulations change; the rules here were last checked
> on <date>. Before printing or selling, have your label reviewed by your manufacturer's
> regulatory team or a qualified FSSAI consultant. The authors accept no liability for labels
> printed or products sold using this pack.

## Licences

| Part | Licence | Why |
|---|---|---|
| Scripts, schemas, templates | **MIT** | Max reuse |
| `references/` summaries, docs | **CC BY 4.0** | Reuse with credit |
| Government documents | Linked, not copied | Indian Copyright Act s.52(1)(q) permits reproducing Acts/rules, but bundling PDFs breaks directory rules and goes stale |
| Generated example images | Own output, CC BY 4.0 | Check the image model's terms at generation time |

## Risk register

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| A user prints a non-compliant label relying on the pack | Medium | High (for them) | Disclaimer in every verdict; "last checked" date; never say "compliant" |
| Rules go stale | High | High | Regulatory watch ([06](06-regulatory-watch.md)); dated rule files; monthly Action |
| A rule summary is wrong | Medium | High | Every rule cites section + link; issue template "rule looks wrong"; consultant review before v1.0 |
| Client data leaks into the repo | Low | Severe | Ground rule + fresh repo + deny-list pre-commit check |
| Anthropic directory holds the plugin (name, files, network) | Medium | Delay | Designed to the checklist ([08](08-publishing.md)); validate before submit |
| Name "nutra-brand-from-zero" already taken in a directory | Low | Rename | Portal shows "Name is taken" at Validate; check before tagging v0.1 |
| fssai.gov.in unreachable from Actions | Medium | Watch blind | Firecrawl fallback; the verdict states when it could not check |
| Image models invent regulated text | High (if misused) | High | Pipeline forbids it; regulated text only from data ([07](07-design-workflow.md)) |
| Maintenance load after launch | Medium | Reputation | Issue templates, a monthly 1-hour slot, versioned releases; Cursor requires authors to respond to issues |

## Decisions taken (19 Dec 2026)

| Decision | By |
|---|---|
| Build it as a public, open-source skill pack | Aayush |
| No client business data in it | Aayush |
| GitHub account: **AAYUSH412** (default SSH alias `git@github.com:`; check `gh auth status` shows AAYUSH412 active before `gh repo create`) | Aayush |
| Working name / repo / plugin name: `nutra-brand-from-zero` | Aayush (approved the proposal) |
| India only until v1.0 | plan |
| Start with v0.1 "label check"; artwork in v0.2; research and design in v0.3 | plan |
| Image models for concepts only; regulated text from data | plan |
| Publish to every portal in [08](08-publishing.md); portfolio "Agent Skills" section | Aayush |

## Decisions taken (19 Dec 2026, second round)

| # | Question | Answer | Consequence |
|---|---|---|---|
| 1 | Contact email for directory submissions | **aayushvaghela12@gmail.com** (already public on the portfolio) | Used as `author.email` in both manifests and as the portal contact |
| 2 | Paid Claude plan for the Anthropic directory | **None for now** | Skip the Anthropic directory submission. Publish through the own Claude Code marketplace (needs no plan) and skills.sh. Submit later if a paid plan is taken; the repo already meets the checklist |
| 3 | OpenAI identity verification | **Individual** | Verify as Aayush Vaghela in platform.openai.com organisation settings before uploading the ZIP |
| 4 | MCP server ever? | **Yes, future plan** | OpenAI cannot add an MCP server to a skills-only plugin later, so the future MCP server ships as a **separate plugin** (e.g. `nutra-brand-from-zero-feed`). This skills plugin stays skills-only |
| 5 | FSSAI consultant | **Claude's recommendation** (see below) | |
| — | Build scope | **Build everything now** (all nine skills, not only v0.1) | Single first release `v0.1.0` contains all nine skills; later versions refine |

### Consultant recommendation

Don't pay for a review before there are users. In order of preference:
1. **The manufacturer's regulatory head.** Every contract manufacturer has someone who files
   FSSAI product approvals. They already review labels as part of the job, so ask them to check
   the `references/in/` files against their own checklist in exchange for credit in the README.
2. **A food technologist on LinkedIn** with "FSSAI regulatory affairs" or "nutraceutical
   regulatory" in their title (consultancies such as Artixio, LabelBlind's team, or independent
   consultants). Offer co-maintainer credit and a link. Open-source credit is valuable to
   consultants who sell services.
3. **An institute:** NIFTEM (Kundli/Thanjavur) food-regulation faculty or students. A
   rule-file review makes a good student project with academic credit.

Until a review happens, the README says plainly: "rule files not yet reviewed by a regulatory
professional".

## Decisions still open

| # | Question | Needed by |
|---|---|---|
| 1 | Hindi README: who writes or reviews it | v1.0 |
| 2 | Paid Claude plan → Anthropic directory submission | whenever taken |
