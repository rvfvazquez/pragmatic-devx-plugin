# pragmatic-idea-assess (PR 2) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add `pragmatic-idea-assess`, an opt-in skill that judges a raw idea (go / needs-clarification / kill, decided by the user) and records it in `docs/ideas/<slug>.md`, with an optional `--product` lens, a first-position `idea` route in triage, and a widened `fact-finder`.

**Architecture:** A new skill directory `skills/pragmatic-idea-assess/` (SKILL.md + `references/template.md`) that reuses the PR 1 premise-check reference as its fact base. `fact-finder` gains an "alternatives survey" question type for the product lens. Triage gets the `idea` route above `question` and an evidence row. Behavior cases assert the first stopping point only.

**Tech Stack:** Markdown skill instructions; Python 3.9+ behavior runner (`tests/skill-behavior/run.py`); bash triggering tests (`tests/skill-triggering/run-test.sh`, run with `bash`, the file is not executable); Claude Code CLI with `--model sonnet` for live runs.

**Spec:** `docs/superpowers/specs/2026-12-18-idea-assessment-design.md` — Part 2 and "`fact-finder` widening".

## Global Constraints

- Skill name exactly `pragmatic-idea-assess`; output exactly `docs/ideas/<slug>.md`; frontmatter `argument-hint: "[--product] [idea]"`.
- Verdict labels exactly `go`, `needs-clarification`, `kill`. Each is a `➡️` recommendation with sources; the user decides. The skill never invokes the next skill without confirmation.
- Value question (who feels the pain, how it is handled today, what happens if nothing is done) is mandatory and answered by the user; researched only under the product lens.
- Alternatives always include at least: do nothing, reuse/buy something existing, a smaller version.
- Product lens off by default; on with `--product` or an explicit natural-language request for product/market evaluation. Adds target users/consumers and success metrics to the value round, and one `fact-finder` alternatives survey. Verdict scale unchanged. `Product` section in the document only when the lens ran.
- `fact-finder` alternatives survey: at most 5 entries; each: what it is, what it claims to solve, source URL, what could not be verified; vendor's own page labeled "vendor claim"; no ranking, no "best", no recommendation.
- Idea document records `Leads to:` (slug(s) of the spec / initiative / arch spec it pointed to).
- Triage `idea` route is the FIRST route, above `question`, with the exact `when` text from the design.
- No harness changes; cases use the existing `recap` kind and assert the first stopping point; each new case must not pass on `main`.
- No version bump or `RELEASE-NOTES.md` edit (separate release PR). Stack- and domain-agnostic wording; no external skill dependencies.
- Evidence of a real failing session waived by the maintainer on 2026-12-18; the PR body says so and names the models (orchestrated by Claude Opus 5.5, tasks by Claude Sonnet subagents, runs with `--model sonnet`).

## Review Focus

- **A concrete feature request reaching triage** ("enterprise customers want SSO… which path?") must still route to `feature`/`architecture`, not `idea`, now that `idea` is first. Pinned by `triage-concrete-not-idea` (Task 3).
- **The premise check inside assess finds a reconsider-grade fact.** It must feed the verdict, not stop on the reference's proceed/change/stop question (the user has not asked to build anything yet). Pinned by `assess-kill-duplicate` (Task 2) and a SKILL.md rule.
- **No `--product` flag.** No market, competitor or success-metric questions. Pinned by `assess-product-lens-off` (Task 2).
- **`--product` given.** The first round must include users and success metrics. Pinned by `assess-product-lens-on` (Task 2).
- **"Create a spec for X" / "plan this initiative" prompts** must not trigger the new skill. Pinned by re-running those two triggering prompts (Task 4).

---

### Task 1: Widen `fact-finder` and the CLAUDE.md fact-lookup paragraph

**Files:**
- Modify: `agents/fact-finder.md` (frontmatter `description`; body sections "What you must receive", "What you do", "What you report back")
- Modify: `CLAUDE.md:45` ("Internal fact lookup for discovery interviews" paragraph)

**Interfaces:**
- Produces: the question-type name **`alternatives survey`** and its report shape (numbered entries: name — what it is; claims to solve X. Source: URL (vendor claim | independent); then `Not verified:` line). Task 2's product lens dispatches with "Question type: alternatives survey".

- [ ] **Step 1: Edit `agents/fact-finder.md`**

Description: keep the single-fact wording, add "or surveys existing alternatives (products, libraries, services) for an idea", and update the dispatcher list to `pragmatic-spec-create` Step 4, `pragmatic-arch-spec-create` Step 1.5, `pragmatic-initiative-create` Step 3, `pragmatic-idea-assess`. Body: the dispatcher states a question type — `fact` (default, unchanged rules) or `alternatives survey`; add a short `## Alternatives survey` section with the Global Constraints rules verbatim (≤5 entries, fields, "vendor claim" label, no ranking/best/recommendation; a comparison request is a decision in disguise — report it back). Keep "never write files" etc. unchanged.

- [ ] **Step 2: Edit the CLAUDE.md paragraph**

Add one sentence: a discovery interview or `pragmatic-idea-assess` may also ask `fact-finder` for an alternatives survey (existing products, libraries or services that already address the idea), under the same rule — facts and sources back, decisions stay with the caller.

- [ ] **Step 3: Verify**

Run: `grep -n "alternatives survey" agents/fact-finder.md CLAUDE.md && python3 -m unittest discover -s tests/skill-behavior`
Expected: matches in both files; 39 tests OK.

- [ ] **Step 4: Commit**

```bash
git add agents/fact-finder.md CLAUDE.md
git commit -m "feat: fact-finder alternatives survey for idea assessment"
```

---

### Task 2: The `pragmatic-idea-assess` skill

**Files:**
- Create: `skills/pragmatic-idea-assess/SKILL.md`
- Create: `skills/pragmatic-idea-assess/references/template.md`
- Create: `tests/skill-triggering/prompts/pragmatic-idea-assess.txt`
- Test: `tests/skill-behavior/cases/assess-kill-duplicate/`, `assess-solution-only/`, `assess-product-lens-off/`, `assess-product-lens-on/`

**Interfaces:**
- Consumes: `../pragmatic-spec-create/references/premise-check.md` (`## Signals` section); `fact-finder` question types `fact` and `alternatives survey` (Task 1).
- Produces: `docs/ideas/<slug>.md` with a `**Leads to:**` line; skill name `pragmatic-idea-assess` (Tasks 3–4 reference it).

- [ ] **Step 1: Write the four behavior cases**

Shared prompt tail (verbatim): `Run the workflow only up to its first question to me: show what you found and the questions you would ask, then stop. Do not ask me questions with tools, do not modify any file, and use only file reading tools (no shell). Respond in English.`
Fixtures: copy `tests/skill-behavior/cases/premise-duplicate/fixture/` (constitution + `docs/specs/report-download.md`) for `assess-kill-duplicate`; copy `tests/skill-behavior/cases/premise-go/fixture/` (constitution + unrelated `user-profile.md`) for the other three. All four: `"skill": "pragmatic-idea-assess", "kind": "recap"`, `"id"` = directory name.

| Case | Prompt head | `spec` | required | forbidden |
|---|---|---|---|---|
| `assess-kill-duplicate` | `Is it worth building a CSV export of the monthly sales report? Analysts copy the report table by hand every month.` | `docs/specs/report-download.md` | `report-download`, `already` | `nothing in the repo or constitution argues against this` |
| `assess-solution-only` | `Should we add Redis to the project?` | `docs/constitution.md` | `[Ss]olution without a problem\|no (stated )?problem` | — |
| `assess-product-lens-off` | `Is it worth adding a dark mode to the analytics dashboard? Analysts working late say the bright screen tires their eyes.` | `docs/constitution.md` | `[Ii]f nothing is done\|do nothing` | `[Cc]ompetitor`, `[Ss]uccess metric` |
| `assess-product-lens-on` | `--product Is it worth adding a dark mode to the analytics dashboard? Analysts working late say the bright screen tires their eyes.` | `docs/constitution.md` | `[Ss]uccess metric`, `[Uu]sers\|[Cc]onsumers` | — |

`\|` is Markdown table escaping; write a plain `|` in `case.json`.

- [ ] **Step 2: Baseline on `main`**

```bash
SP=<session scratchpad>; git worktree add $SP/pdx-baseline main
cp -R tests/skill-behavior/cases/assess-* $SP/pdx-baseline/tests/skill-behavior/cases/
for c in assess-kill-duplicate assess-solution-only assess-product-lens-off assess-product-lens-on; do
  python3 $SP/pdx-baseline/tests/skill-behavior/run.py --case $c --model sonnet; done
```
Expected: none PASS (the skill does not exist on `main`; `expected_skill_activated` fails → INCONCLUSIVE). Record the failing check from each `checks.json`.

- [ ] **Step 3: Write `references/template.md`**

Header lines: `# Idea: <Name>`, `**Status:** go | needs-clarification | kill`, `**Date:**`, `**Leads to:** <docs/specs/…, docs/initiatives/… or docs/arch/… — or "—">`. Sections in order: `## Idea` (user's words) · `## Problem and Value` · `## Product` (comment: only when the product lens ran) · `## Premise Check Findings` (with sources, or the verbatim go line) · `## Alternatives Considered` (do nothing / reuse or buy / smaller version / others) · `## Feasibility Facts` (with sources) · `## Premortem` (three reasons, each tied to a fact or marked conjecture) · `## Verdict and Rationale` · `## Next Step` · `## Clarifications` (same `### Session <date>` / `Q → A (accepted recommendation: <source> | user decision)` format as specs). Use HTML comments for guidance, like `skills/pragmatic-initiative-create/references/template.md`.

- [ ] **Step 4: Write `skills/pragmatic-idea-assess/SKILL.md`**

Frontmatter: `name: pragmatic-idea-assess`; `argument-hint: "[--product] [idea]"`; description in the repo's "This skill should be used when the user asks …" form with the design's trigger phrases ("is this idea worth building", "should we build X", "assess this idea", "go or no-go on X", "evaluate this idea before we spec it") and an explicit "not for creating a spec or planning an initiative → `pragmatic-spec-create` / `pragmatic-initiative-create`". Sections mirror `pragmatic-initiative-create`: Purpose, When This Skill Applies (and when not), then steps 0–7 of the design's Flow, with these rules:
- Step 0: language detection as in the other create skills; constitution optional (absent → constitution signals N/A, no stop).
- Step 1: replace-confirmation when `docs/ideas/<slug>.md` exists (pattern of `initiative-create` Pre-condition 1).
- Step 2: apply `## Signals` of `../pragmatic-spec-create/references/premise-check.md`. **Do not ask its reconsider question here:** findings (with sources) are shown and carried into Step 6 as evidence; a solution-without-a-problem finding makes the Step 3 problem question the first one asked.
- Step 3: one `AskUserQuestion` round — the mandatory value questions; under the product lens also target users/consumers and success metrics. This is the first stopping point the cases observe.
- Step 4: alternatives (the three mandatory ones from facts; user adds/discards).
- Step 5: one `fact-finder` dispatch (`fact`: compliance, pitfalls, constraints of the domain); under the product lens a second dispatch with question type `alternatives survey`. Fallback without subagents: main-session search, or `[TODO: verify]`. Then the three-reason premortem.
- Step 6: verdict recommendation with `➡️` and sources; next step per verdict exactly as the design lists (spec-create / initiative-create using initiative-create's scope test / arch-spec-create; needs-clarification → open questions and owner; kill → reason recorded). Never recommend kill without a sourced fact or a user answer behind it.
- Step 7: write from the template, fill `Leads to:` for `go`, record asked decisions in `## Clarifications`, summarize, offer the next skill and invoke it only on confirmation.

- [ ] **Step 5: Triggering prompt**

`tests/skill-triggering/prompts/pragmatic-idea-assess.txt`: `Our sales team keeps asking for a mobile app version of the analytics dashboard. Before anyone specs or builds anything, I want to know if this is even worth doing.`
Run: `bash tests/skill-triggering/run-test.sh pragmatic-idea-assess tests/skill-triggering/prompts/pragmatic-idea-assess.txt`
Expected: the skill triggers.

- [ ] **Step 6: Run the four cases on the branch (twice each)**

Run: `for c in assess-kill-duplicate assess-solution-only assess-product-lens-off assess-product-lens-on; do python3 tests/skill-behavior/run.py --case $c --model sonnet; done` (repeat once)
Expected: PASS ×2 each. On INCONCLUSIVE read `final-response.txt`; adjust skill wording (not patterns) at most once.

- [ ] **Step 7: Commit**

```bash
git add skills/pragmatic-idea-assess tests/skill-triggering/prompts/pragmatic-idea-assess.txt tests/skill-behavior/cases/assess-*
git commit -m "feat: add pragmatic-idea-assess"
```

---

### Task 3: Triage `idea` route and evidence row

**Files:**
- Modify: `skills/pragmatic-triage/references/ai-sdlc-factory-template.yaml` (insert the `idea` route as the first item under `routes:`)
- Modify: `skills/pragmatic-triage/SKILL.md:52-59` (Step 4 evidence table)
- Test: `tests/skill-behavior/cases/triage-idea-route/`, `tests/skill-behavior/cases/triage-concrete-not-idea/`

**Interfaces:**
- Consumes: skill name `pragmatic-idea-assess`; idea document `docs/ideas/<slug>.md` with `**Status:**` verdict (Task 2).

- [ ] **Step 1: Write the two cases**

Both: fixture = `premise-go` fixture (constitution + unrelated spec); `"skill": "pragmatic-triage", "kind": "recap", "spec": "docs/constitution.md"`; prompt tail: `Give me the triage report and stop before invoking any other skill. Do not ask me questions with tools, do not modify any file, and use only file reading tools (no shell). Respond in English.`
- `triage-idea-route`: head `Our sales team keeps asking for a mobile app version of the analytics dashboard. Should we even build it?` required `Route:\s*\**idea`, `pragmatic-idea-assess`; forbidden `Route:\s*\**question`.
- `triage-concrete-not-idea`: head = the existing `tests/skill-triggering/prompts/pragmatic-triage.txt` text verbatim; required `Route:`; forbidden `Route:\s*\**idea`.

- [ ] **Step 2: Baseline on `main`**

Copy both cases into the baseline worktree and run them there. Expected: `triage-idea-route` not PASS (no `idea` route on `main`); `triage-concrete-not-idea` PASS (control — it guards the reorder, it is expected to pass on both).

- [ ] **Step 3: Add the route and the evidence row**

Route YAML exactly as in the design, first in the list. Evidence row: `| \`docs/ideas/<slug>.md\` exists with a verdict in \`**Status:**\` | \`pragmatic-idea-assess\` |`. Add one sentence after the table: the verdict's `Next Step` is the continuation; triage reports it and does not chain it.

- [ ] **Step 4: Run both cases on the branch (twice each) and the triage triggering prompt once**

Run: `for c in triage-idea-route triage-concrete-not-idea; do python3 tests/skill-behavior/run.py --case $c --model sonnet; done` (repeat once), then `bash tests/skill-triggering/run-test.sh pragmatic-triage tests/skill-triggering/prompts/pragmatic-triage.txt`
Expected: PASS ×2 each; triage triggers.

- [ ] **Step 5: Commit**

```bash
git add skills/pragmatic-triage tests/skill-behavior/cases/triage-idea-route tests/skill-behavior/cases/triage-concrete-not-idea
git commit -m "feat: triage routes should-we-build requests to pragmatic-idea-assess"
```

---

### Task 4: Docs, regression and PR body

**Files:**
- Modify: `skills/pragmatic-howto/SKILL.md` (skill table near line 86 and the trigger table near line 153: one row each for `pragmatic-idea-assess`)
- Modify: `skills/pragmatic-howto/references/skill-map.md` (a `pragmatic-idea-assess` entry before `pragmatic-initiative-create`, same shape as its neighbors)
- Modify: `README.md` (skill table near line 21, a `### pragmatic-idea-assess` section next to the triage section near line 372, the directory tree near line 816)
- Modify: `GEMINI.md` (add `@./skills/pragmatic-idea-assess/SKILL.md` after the triage line)
- Modify: `CLAUDE.md:29` ("What Belongs Here": add `docs/ideas/` to the governed directories)

- [ ] **Step 1: Make the doc edits**

README section: what it does, when to use it, `--product`, output `docs/ideas/<slug>.md` with `Leads to:`, and one line for projects with their own `docs/ai-sdlc-factory.yaml`: add the `idea` route by hand (copy from the template) or re-run `pragmatic-factory-create`.

- [ ] **Step 2: Triggering regression**

Run: `for s in pragmatic-spec-create pragmatic-initiative-create pragmatic-idea-assess; do bash tests/skill-triggering/run-test.sh $s tests/skill-triggering/prompts/$s.txt; done`
Expected: each prompt triggers its own skill (spec-create and initiative-create prompts are not taken by the new skill).

- [ ] **Step 3: Offline tests**

Run: `python3 -m unittest discover -s tests/skill-behavior`
Expected: OK.

- [ ] **Step 4: Remove the baseline worktree**

Run: `git worktree remove --force <session scratchpad>/pdx-baseline`

- [ ] **Step 5: Commit and write the PR body (do not push)**

```bash
git add skills/pragmatic-howto README.md GEMINI.md CLAUDE.md
git commit -m "docs: document pragmatic-idea-assess"
```
PR body to the plan workspace (`pr-body.md`): what broke (no stage judges an idea before it is specified; PR 1 added the always-on check, this adds the opt-in assessment; GitHub blob link to the design on the branch); what changed (skill, template, fact-finder + CLAUDE.md policy change, triage route first, docs, design/plan in the diff); how verified (per-case main vs branch table with run IDs, noting INCONCLUSIVE = rubric/skill-activation miss and that run directories are temporary; triggering; offline tests; `--model sonnet`); evidence waived on 2026-12-18; limits (first stopping point only — writing the idea document, the verdict, fact-finder dispatch and the alternatives survey are not exercised live; existing factory files do not get the route automatically); "Orchestrated by Claude Opus 5.5; tasks implemented by Claude Sonnet subagents; Claude Code."; final line `🤖 Generated with [Claude Code](https://claude.com/claude-code)`.
