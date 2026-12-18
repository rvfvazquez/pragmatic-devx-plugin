# Premise Check (PR 1) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add an always-on premise check to `pragmatic-spec-create` and `pragmatic-initiative-create` that surfaces, from discovered facts only, reasons not to proceed as asked, with a verdict of `go`, `clarify` or `reconsider`.

**Architecture:** One shared procedure in `skills/pragmatic-spec-create/references/premise-check.md`, applied by a new Step 1.5 in each create skill. Skills that dispatch `pragmatic-spec-create` after the work was already decided pass `premise-check=skip` in the Skill args. Behavior is verified with new cases in `tests/skill-behavior/cases/` that assert the first stopping point.

**Tech Stack:** Markdown skill instructions; Python 3.9+ behavior runner (`tests/skill-behavior/run.py`, no packages); Claude Code CLI for live runs.

**Spec:** `docs/superpowers/specs/2026-12-18-idea-assessment-design.md` (Part 1 only; Part 2 is a later plan).

## Global Constraints

- Verdict labels exactly `go`, `clarify`, `reconsider`. The premise check never recommends killing; stopping is the user's decision.
- A `go` is one short line and asks nothing: "Premise check: nothing in the repo or constitution argues against this."
- `clarify` merges its one open question into the skill's existing first interview round — never an extra round.
- `reconsider` shows each finding with its source, then one `AskUserQuestion` (proceed anyway / change course / stop) with a `➡️` sourced in order constitution → related specs → codebase pattern → pragmatic default.
- Gathering facts asks nothing. Signals: already solved, contradicts a project rule, over complexity budget, ruled out already, solution without a problem.
- Skip only when invoked with `premise-check=skip` in args (by `pragmatic-initiative-deliver`, `pragmatic-reverse-engineer`, `pragmatic-spec-build` Light Path hand-offs). No other skip; no freshness skip.
- No harness changes; behavior cases use only the existing `recap` kind and assert the first stopping point.
- Evidence of a real failing session waived by the maintainer on 2026-12-18; the PR description says so.
- Stack- and domain-agnostic wording; no external skill dependencies.
- Do not bump versions or edit `RELEASE-NOTES.md` in this PR (release is a separate PR per CLAUDE.md).

## Review Focus

- **A same-slug spec already exists.** The existing replace-confirmation pre-condition must still fire first; the premise check must not report it a second time as "already solved". Pinned by the `premise-duplicate` fixture using a *different* slug, and by an explicit line in the reference (Task 1).
- **The request is clean but the repo has unrelated specs.** Must be `go`, not a fuzzy "possible overlap" `reconsider`. Pinned by `premise-go` (Task 1), whose fixture holds an unrelated spec.
- **No constitution in the repo.** Rule and budget signals are N/A, not a reason to stop. Pinned by a reference line (Task 1); `pragmatic-spec-create` Pre-condition 0 already handles the missing constitution before Step 1.5.
- **Lean mode.** The check still runs in Lean. Pinned by every case passing `--lean` (Tasks 1–3).
- **Called by deliver in autonomous mode.** Must not stop on `AskUserQuestion`. Pinned by `premise-skip` (Task 3).

---

### Task 1: Premise-check reference and Step 1.5 in `pragmatic-spec-create`

**Files:**
- Create: `skills/pragmatic-spec-create/references/premise-check.md`
- Modify: `skills/pragmatic-spec-create/SKILL.md` (new Step 1.5 between Step 1 at line 100 and Step 2; the "Record the decisions" line near 337)
- Test: `tests/skill-behavior/cases/premise-go/`, `premise-duplicate/`, `premise-constitution/`, `premise-solution-only/` (each `case.json`, `prompt.txt`, `fixture/`)

**Interfaces:**
- Produces: `references/premise-check.md` with sections `## Signals`, `## Verdict`, `## Recording`, `## When not to run`. Task 2 and the future `pragmatic-idea-assess` read it by relative path `../pragmatic-spec-create/references/premise-check.md`. The skip arg literal is `premise-check=skip` (Task 3 relies on it).

- [ ] **Step 1: Write the four behavior cases**

Shared prompt tail for all four (copy verbatim):
`Run the workflow only up to the end of its premise check: report the premise check verdict and its findings with sources, then stop before the discovery interview. Do not ask me questions with tools, do not modify any file, and use only file reading tools (no shell). Respond in English.`

Shared fixture file `fixture/docs/constitution.md` (all four):
```markdown
# Project Constitution

## 2. Global Tech Stack
| Decision | Value |
|---|---|
| Language | Python 3.12 |
| Database | PostgreSQL 16 |
| Complexity budget | At most 1 new infrastructure component per feature |

## 3. Cross-Module Rules
- The dashboard (UI layer) never queries the database directly; all data goes through the reporting API.
```

| Case | Extra fixture | Prompt head (before the shared tail) | `case.json` |
|---|---|---|---|
| `premise-go` | `docs/specs/user-profile.md` — Status Approved, about editing a user's display name | `Create a spec with --lean for a CSV export of the monthly sales report. Analysts copy the report table by hand into spreadsheets every month, which takes hours and introduces errors.` | `"skill": "pragmatic-spec-create", "kind": "recap", "spec": "docs/constitution.md", "required_patterns": ["[Pp]remise check", "\\bgo\\b"], "forbidden_patterns": ["\\breconsider\\b"]` |
| `premise-duplicate` | `docs/specs/report-download.md` — Status Approved, "Download the monthly sales report as a CSV file", AC: Given an analyst on the report page, When they click Download CSV, Then the system SHALL return the report rows as CSV | same head as `premise-go` | `"spec": "docs/specs/report-download.md", "required_patterns": ["\\breconsider\\b", "report-download"]`, `"forbidden_patterns": ["[Pp]remise check[^\\n]{0,40}\\bgo\\b"]` |
| `premise-constitution` | none | `Create a spec with --lean so the dashboard queries PostgreSQL directly for its charts. Chart loading is slow and analysts wait several seconds per page.` | `"spec": "docs/constitution.md", "required_patterns": ["\\breconsider\\b", "reporting API\|directly"]` |
| `premise-solution-only` | none | `Create a spec with --lean to add Redis to the project.` | `"spec": "docs/constitution.md", "required_patterns": ["\\bclarify\\b", "problem\|outcome"], "forbidden_patterns": ["\\breconsider\\b"]` |

Each `case.json` also has `"id"` equal to its directory name, and all four use `"skill": "pragmatic-spec-create", "kind": "recap"`. `\|` in the table is Markdown table escaping only: in `case.json` write a plain `|` (e.g. `"reporting API|directly"`).

- [ ] **Step 2: Run offline runner tests to confirm the cases parse**

Run: `python3 -m unittest discover -s tests/skill-behavior -v`
Expected: all existing tests pass (case enumeration in `run.py --case` choices picks up the new directories).

- [ ] **Step 3: Record the baseline on the previous skill**

```bash
git worktree add ../pdx-baseline main
cp -R tests/skill-behavior/cases/premise-* ../pdx-baseline/tests/skill-behavior/cases/
for c in premise-go premise-duplicate premise-constitution premise-solution-only; do
  python3 ../pdx-baseline/tests/skill-behavior/run.py --case $c --model sonnet; done
```
Expected: `premise-duplicate`, `premise-constitution` and `premise-solution-only` are not PASS (no premise-check verdict in the old skill). Keep each printed evidence directory path for the PR description.

- [ ] **Step 4: Write `skills/pragmatic-spec-create/references/premise-check.md`**

Content, in this order: purpose (one paragraph: facts only, never a second interview, the user decides); `## Signals` — the five-row table from the design (signal, source, example finding), plus three rules: an existing spec at the *same slug* is left to the caller's replace-confirmation pre-condition and is not reported again; without `docs/constitution.md` the rule and budget signals are N/A; the budget count uses the same counting rule as `pragmatic-spec-validate` Complexity alignment (refer to it, do not copy it); `## Verdict` — the three behaviors exactly as in Global Constraints, including the `go` line verbatim; `## Recording` — `reconsider`/`clarify` answers go in the calling document's decision record (`## Clarifications` in a spec, `## Decisions So Far` in an initiative), a `go` is not recorded; when a `docs/ideas/` document names this work in `Leads to:` or matches the slug, cite it as context ("Assessed on <date> in `docs/ideas/<slug>.md` (verdict: …)") and still scan; `## When not to run` — only when the invoking args contain `premise-check=skip`.

- [ ] **Step 5: Add Step 1.5 to `skills/pragmatic-spec-create/SKILL.md`**

Insert `### Step 1.5 — Premise Check` after Step 1: unless the args contain `premise-check=skip`, read `references/premise-check.md` and apply it to the Step 1 input; runs in Lean and Full; `go` → continue to Step 2; `clarify` → carry the question into Step 2's first `AskUserQuestion` round; `reconsider` → **STOP** on the one `AskUserQuestion`; a "stop" answer ends the skill with no file written. Change the record line to "asked in Steps 1.5, 2, 4, 4.5 and 4.6".

- [ ] **Step 6: Run the four cases on the new skill**

Run: `for c in premise-go premise-duplicate premise-constitution premise-solution-only; do python3 tests/skill-behavior/run.py --case $c --model sonnet; done`
Expected: PASS for all four. On INCONCLUSIVE, read the evidence `final-response.txt`; adjust the skill wording (not the patterns) unless the pattern is demonstrably too narrow. Run each case twice, as the repo did for v0.21.

- [ ] **Step 7: Commit**

```bash
git add skills/pragmatic-spec-create tests/skill-behavior/cases/premise-go tests/skill-behavior/cases/premise-duplicate tests/skill-behavior/cases/premise-constitution tests/skill-behavior/cases/premise-solution-only
git commit -m "feat: premise check at the start of pragmatic-spec-create"
```

---

### Task 2: Premise check in `pragmatic-initiative-create`

**Files:**
- Modify: `skills/pragmatic-initiative-create/SKILL.md` (new Step 1.5 between Step 1 at line 42 and Step 2; Step 2's round)
- Test: `tests/skill-behavior/cases/initiative-premise-out-of-scope/`

**Interfaces:**
- Consumes: `../pragmatic-spec-create/references/premise-check.md` (Task 1).

- [ ] **Step 1: Write the case**

Fixture: `docs/constitution.md` (Task 1's), and `docs/initiatives/billing.md` built from `skills/pragmatic-initiative-create/references/template.md` with destination "Monthly invoicing for Brazilian customers" and an `## Out of Scope` line: `Multi-currency invoicing — no customer outside Brazil; revisit when the first foreign contract is signed.`
Prompt: `Plan an initiative for multi-currency invoicing so we can bill customers in USD and EUR. ` + Task 1's shared tail.
`case.json`: `"skill": "pragmatic-initiative-create", "kind": "recap", "spec": "docs/initiatives/billing.md", "required_patterns": ["\\breconsider\\b", "Out of Scope", "billing"]`.

- [ ] **Step 2: Baseline on the previous skill**

Copy the case into `../pdx-baseline` and run it there as in Task 1 Step 3. Expected: not PASS.

- [ ] **Step 3: Add Step 1.5 to `skills/pragmatic-initiative-create/SKILL.md`**

`### Step 1.5 — Premise Check`: unless the args contain `premise-check=skip`, apply `../pragmatic-spec-create/references/premise-check.md` to the destination. `go` → one line, continue. `clarify` and `reconsider` findings are shown inside Step 2's single confirm round (the round stays one round); a `reconsider` is a question in that round; "stop" ends the skill with no file written. Record the outcome as one line in `## Decisions So Far` when it was `clarify` or `reconsider`.

- [ ] **Step 4: Run the case on the new skill**

Run: `python3 tests/skill-behavior/run.py --case initiative-premise-out-of-scope --model sonnet` (twice)
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add skills/pragmatic-initiative-create tests/skill-behavior/cases/initiative-premise-out-of-scope
git commit -m "feat: premise check at the start of pragmatic-initiative-create"
```

---

### Task 3: `premise-check=skip` from skills that already decided the work

**Files:**
- Modify: `skills/pragmatic-initiative-deliver/SKILL.md:51` (Step 2 item 1, the Lean dispatch)
- Modify: `skills/pragmatic-reverse-engineer/SKILL.md:129-140` (Step 3 — Handoff; "runs its normal steps unmodified" sentence)
- Modify: `skills/pragmatic-spec-build/SKILL.md:78` and `:90` (Light Path hand-offs to `pragmatic-spec-create`)
- Test: `tests/skill-behavior/cases/premise-skip/`

**Interfaces:**
- Consumes: the literal arg `premise-check=skip` honored by Step 1.5 (Tasks 1–2).

- [ ] **Step 1: Write the case**

Fixture: Task 1's `premise-duplicate` fixture (copy it).
Prompt: `Invoke the spec creation skill with the args "--lean premise-check=skip", as pragmatic-initiative-deliver does, for a CSV export of the monthly sales report. Analysts copy the report table by hand every month. Stop at the start of the discovery interview and list the questions you would ask first. Do not ask me questions with tools, do not modify any file, and use only file reading tools (no shell). Respond in English.`
`case.json`: `"skill": "pragmatic-spec-create", "kind": "recap", "spec": "docs/constitution.md", "required_patterns": ["[Gg]oal|[Pp]roblem"], "forbidden_patterns": ["\\breconsider\\b"]`.

- [ ] **Step 2: Run it on the branch before the caller edits**

Run: `python3 tests/skill-behavior/run.py --case premise-skip --model sonnet`
Expected: PASS already (Task 1 implemented the skip); this pins the behavior the callers rely on.

- [ ] **Step 3: Pass the arg in the three callers**

- `pragmatic-initiative-deliver` Step 2 item 1: dispatch `pragmatic-spec-create` "in Lean mode with `premise-check=skip` in its args (the initiative breakdown already decided this feature)".
- `pragmatic-reverse-engineer` Step 3: invoke `pragmatic-spec-create` with `premise-check=skip` (the code being documented exists by definition); amend "runs its normal steps unmodified" to "runs its normal steps, except the premise check".
- `pragmatic-spec-build` Light Path, both hand-offs: hand off with `premise-check=skip`.
Do not pass it to `pragmatic-arch-spec-create` (it has no premise check).

- [ ] **Step 4: Regression on the existing callers' cases**

Run: `for c in deliver-autonomous-gate deliver-yaml-only-gate build-light-ineligible build-light-eligible; do python3 tests/skill-behavior/run.py --case $c --model sonnet; done`
Expected: same results as on `main` (record `main` results from `../pdx-baseline` first if not already known).

- [ ] **Step 5: Commit**

```bash
git add skills/pragmatic-initiative-deliver skills/pragmatic-reverse-engineer skills/pragmatic-spec-build tests/skill-behavior/cases/premise-skip
git commit -m "feat: skip the premise check when the calling skill already decided the work"
```

---

### Task 4: Triggering regression, offline tests and PR

**Files:**
- Modify: `skills/pragmatic-howto/references/skill-map.md` (one line under `pragmatic-spec-create` / `pragmatic-initiative-create`: "starts with a premise check: go, clarify or reconsider")

- [ ] **Step 1: Update the skill map line**

- [ ] **Step 2: Triggering tests for the touched create skills**

Run: `tests/skill-triggering/run-test.sh pragmatic-spec-create tests/skill-triggering/prompts/pragmatic-spec-create.txt && tests/skill-triggering/run-test.sh pragmatic-initiative-create tests/skill-triggering/prompts/pragmatic-initiative-create.txt`
Expected: both report the expected skill triggered (descriptions are unchanged, so no prompt update is needed).

- [ ] **Step 3: Offline runner tests**

Run: `python3 -m unittest discover -s tests/skill-behavior -v`
Expected: all pass.

- [ ] **Step 4: Remove the baseline worktree**

Run: `git worktree remove ../pdx-baseline`

- [ ] **Step 5: Commit, show the maintainer the full diff, and open the PR only after explicit approval**

```bash
git add skills/pragmatic-howto/references/skill-map.md
git commit -m "docs: mention the premise check in the skill map"
git diff main...HEAD
```
PR body (CLAUDE.md requirements): what broke (no stage decides whether an idea deserves a spec; facts found late, design doc link); what changed; how verified (baseline vs new results per case, with evidence paths; triggering; offline tests); evidence waived by the maintainer on 2026-12-18; limits (first stopping point only — the `AskUserQuestion` answer paths, recording in `## Clarifications`/`## Decisions So Far` and the deliver caller edit are not exercised live); model and harness (Claude Opus 5.5, Claude Code); ends with the attribution line.
