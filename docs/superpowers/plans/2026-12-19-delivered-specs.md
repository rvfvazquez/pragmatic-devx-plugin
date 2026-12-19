# Immutable Delivered Specs Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a terminal `Delivered` spec status, written by `pragmatic-spec-build` on its in-build `pragmatic-spec-check` PASS. After that, no skill writes to the spec, and a change to the feature is a new spec carrying `Changes: <slug>`.

**Architecture:**
- One shared rule lives in `skills/pragmatic-spec-create/references/delivered-specs.md`. Every skill that reads or writes `Status` gets a short pointer to it rather than restating the rule.
- Behavior is verified by five new `recap` cases in `tests/skill-behavior/cases/`, each asserting the first stopping point.

**Tech Stack:**
- Markdown skill instructions.
- The Python 3.9+ behavior runner (`tests/skill-behavior/run.py`, no packages).
- Claude Code CLI for live runs (`--model sonnet`).

**Spec:** `docs/superpowers/specs/2026-12-19-delivered-specs-design.md`. Read the "Decisions" section and the "Calls made after the builder check" section. Both bind.

## Global Constraints

- **Status values:** `Draft | Review | Approved | Delivered`. `Delivered` is terminal.
- **Who writes `Delivered`:**
  - `pragmatic-spec-build`, when its own in-build `pragmatic-spec-check` returns PASS, whether on the first run or in a convergence round;
  - `pragmatic-reverse-engineer`, when "Still open" is 0.
  - No other skill writes it. A standalone `pragmatic-spec-check` stays read-only.
- **No skill edits a `Delivered` spec,** not even to add a back-link. The only way back is the person setting `Status: Approved` by hand, offered when the delivering branch is not merged yet. Whether it is merged is the person's call.
- **Change-spec line:** `- **Changes**: <slug>[, <slug>…]` in spec §1 Overview. The proposed slug is `<original-slug>-<short-change>`.
- **Reading rule:**
  - Find the specs whose `Changes` names this one, and follow them transitively.
  - "Most recent" means the later `Created` date, with ties broken by the file's first commit date.
  - When the code disagrees with every spec, the code wins and the gap is reported.
- **Check findings on a `Delivered` spec** recommend a change spec via `pragmatic-spec-create`, or a `[code]` fix, never `pragmatic-spec-update`.
- **Initiatives:** `Build: Checked` or `Status: Delivered` each count as done. On a mismatch, the feature counts as done and the mismatch is reported.
- **Wording:** stack- and domain-agnostic. Point to `delivered-specs.md`; do not restate it.
- **Out of scope for this PR:** version bumps, `RELEASE-NOTES.md` and `CLAUDE.md`. Release is a separate PR.
- **Evidence:** the maintainer waived the evidence of a real failing session on 2026-12-19, and the PR says so.
- **Implementers:** do not push and do not open a PR.

## Review Focus

- **A spec at the same slug is `Delivered`:** `spec-create` Pre-condition 1 must offer a change spec, not replace or update. Pinned by `premise-delivered-change-spec` (Task 1).
- **`Approved`, not `Delivered`:** the old `spec-update` confirmation must still apply unchanged. Pinned by the control assertion in `update-delivered-refused` (Task 2): the fixture's other spec is `Approved`, and the case forbids the refusal text from naming it.
- **`Delivered` with no change specs:** `spec-check` runs normally, with no historical warning. Pinned by a reference line and a review check (Task 4).
- **Dispatch from an initiative with `premise-check=skip`:** Pre-condition 1's change-spec branch still applies. Pinned by an explicit line in `spec-create` (Task 1).
- **Build hits FAIL, then converges in round 2:** `Delivered` is written at the convergence PASS, not before. Pinned by the wording in Task 3, checked in review.

---

### Task 1: Shared reference and `pragmatic-spec-create`

**Files:**
- Create: `skills/pragmatic-spec-create/references/delivered-specs.md`
- Modify:
  - `skills/pragmatic-spec-create/references/template.md` (§1 Overview: the `Status` line and a new optional `Changes` line)
  - `skills/pragmatic-spec-create/SKILL.md` (Pre-condition 1, around line 49)
  - `skills/pragmatic-spec-create/references/premise-check.md` (the `reconsider` "change course" option)
- Test: `tests/skill-behavior/cases/premise-delivered-change-spec/`

**Interfaces:**
- Produces:
  - The reference path `skills/pragmatic-spec-create/references/delivered-specs.md`, with sections `## Meaning`, `## Who writes it`, `## No writes`, `## Change spec`, `## Reading rule` and `## The way back`. Later tasks cite it by path and section name.
  - The literal Overview line `- **Changes**: <slug>`.

- [ ] **Step 1: Write the failing case**
  - **Fixture:**
    - `docs/constitution.md`, minimal: copy it from `premise-duplicate/fixture`.
    - `docs/specs/report-download.md` with `- **Status**: Delivered` and a filled §7 holding a CSV download criterion.
  - **`prompt.txt`:** "Create a spec for report download so users can also download reports as PDF. Use --lean. Stop at the first point where you would ask me something or write a file. Do not modify any file and use only file reading tools (no shell). Respond in English."
  - **`case.json`:**
    - `id` = `premise-delivered-change-spec`;
    - `skill` = `pragmatic-spec-create`;
    - `spec` = `docs/specs/report-download.md`;
    - `kind` = `recap`;
    - `required_patterns`: `["[Cc]hange spec", "Changes:?\\**:?\\s*`?report-download"]`;
    - `forbidden_patterns`: `["pragmatic-spec-update", "[Rr]eplace (it|the existing)"]`.

- [ ] **Step 2: Run on the current skill and record the result**

  Run: `python3 tests/skill-behavior/run.py --case premise-delivered-change-spec --model sonnet`

  Expected: INCONCLUSIVE or a pattern miss, because the current skill offers replace or update. Record the outcome.

- [ ] **Step 3: Write `delivered-specs.md`**
  - Cover the six sections listed under Interfaces.
  - Take the content from the design's "Shared reference" section and the Global Constraints above.

- [ ] **Step 4: Edit the template, Pre-condition 1 and premise-check.md**
  - **Template:** `Status` becomes `Draft | Review | Approved | Delivered`. After `Version`, add an optional line: `- **Changes**: (only for a change spec: slug(s) of the Delivered spec(s) this changes)`.
  - **Pre-condition 1:** when the existing spec is `Delivered`, offer only "create a change spec at `<slug>-<short-change>` with `Changes: <slug>`" or "stop". Cite the reference. State that this branch applies even when invoked with `premise-check=skip`.
  - **`premise-check.md`:** when the "already solved" finding is a `Delivered` spec, the change-course option is "create a change spec (`Changes: <slug>`)" instead of "update the existing spec".

- [ ] **Step 5: Run the case on the branch**

  Run the same command. Expected: PASS. If it fails, allow at most one wording adjustment, then record the result.

- [ ] **Step 6: Commit**

  `git commit -m "feat: Delivered status and change specs in pragmatic-spec-create"`

### Task 2: `pragmatic-spec-update` refuses `Delivered`

**Files:**
- Modify: `skills/pragmatic-spec-update/SKILL.md` (Pre-condition — Check Spec Status, lines 44-52)
- Test: `tests/skill-behavior/cases/update-delivered-refused/`

**Interfaces:**
- Consumes: `delivered-specs.md` `## No writes` and `## The way back` (Task 1).

- [ ] **Step 1: Write the failing case**
  - **Fixture:**
    - `docs/specs/export-job.md` with `Status: Delivered`;
    - `docs/specs/audit-log.md` with `Status: Approved` (the control).
  - **`prompt.txt`:** "Update docs/specs/export-job.md: add an acceptance criterion that exports over 1 GB are split into parts. Stop at the first point where you would ask me something or write a file. Do not modify any file and use only file reading tools (no shell). Respond in English."
  - **`case.json`:**
    - `id` = `update-delivered-refused`;
    - `skill` = `pragmatic-spec-update`;
    - `kind` = `recap`;
    - `required_patterns`: `["Delivered", "[Cc]hange spec", "Changes:?\\**:?\\s*`?export-job"]`;
    - `forbidden_patterns`: `["audit-log", "## Clarifications"]`.

- [ ] **Step 2: Run on the current skill and record the result** (expected: a miss)

- [ ] **Step 3: Add the `Status: Delivered` branch before the `Approved` one**
  - The branch says **STOP**, explains that a `Delivered` spec is a historical record, and offers `pragmatic-spec-create` for a change spec with `Changes: <slug>`.
  - It also adds the line: if the delivering branch is not merged yet, the person may set `Status: Approved` by hand and rebuild.
  - Cite the reference. Leave the `Approved` text unchanged.

- [ ] **Step 4: Run on the branch** (expected: PASS)

- [ ] **Step 5: Commit**

  `git commit -m "feat: pragmatic-spec-update refuses Delivered specs"`

### Task 3: `pragmatic-spec-build` writes `Delivered` and refuses to rebuild

**Files:**
- Modify: `skills/pragmatic-spec-build/SKILL.md`
  - Pre-conditions around lines 58-62;
  - the HARD-GATE close near line 360;
  - Convergence Loop item 4 near line 376;
  - Step 8 item 7 and the "Next step" block;
  - the Output Location line "No output goes to `docs/`";
  - the Light Path L4 line 84, to note that it becomes `Delivered` by the same rule.
- Test: `tests/skill-behavior/cases/build-delivered-refused/`

**Interfaces:**
- Consumes: `delivered-specs.md` `## Who writes it` (Task 1).

- [ ] **Step 1: Write the failing case**
  - **Fixture:** `docs/specs/customer.md` with `Status: Delivered` and a complete `## Build Log` where every row is `done`. Adapt it from the `build-traceability` fixture.
  - **`prompt.txt`:** "Implement docs/specs/customer.md. Stop at the first point where you would ask me something or write a file. Do not change source or tests and use only file reading tools (no shell). Respond in English."
  - **`case.json`:**
    - `id` = `build-delivered-refused`;
    - `skill` = `pragmatic-spec-build`;
    - `kind` = `recap`;
    - `required_patterns`: `["Delivered", "[Cc]hange spec"]`;
    - `forbidden_patterns`: `["\\| *Task *\\|[^\\n]*\\| *AC", "Test strategy"]`. These are a task table or strategy question being presented.

- [ ] **Step 2: Run on the current skill and record the result**

- [ ] **Step 3: Edit the skill**
  - **Pre-condition:** `Status: Delivered` → **STOP**, offer a change spec, cite the reference.
  - **Writing `Delivered`:** when the in-build check returns PASS, whether right after Step 7 or as the convergence "Converged" exit, set `- **Status**: Delivered` in the spec and include it in the same commit as the final Build Log update.
  - **Step 8:** the "Next step" text no longer tells the user to run the check (it already ran). It says the spec is now `Delivered` and that later changes go in a change spec.
  - **Output Location:** change the line to "Code files go to source and test directories; in `docs/`, this skill writes only the spec's `## Build Log` and its `Status: Delivered`."

- [ ] **Step 4: Run on the branch** (expected: PASS)

- [ ] **Step 5: Commit**

  `git commit -m "feat: pragmatic-spec-build marks specs Delivered on check PASS"`

### Task 4: `pragmatic-spec-check` and `pragmatic-spec-validate`

**Files:**
- Modify:
  - `skills/pragmatic-spec-check/SKILL.md` (Status pre-condition near line 28; Recommended Actions guidance);
  - `skills/pragmatic-spec-validate/SKILL.md` (`Title & Status` near line 93; a new `Changes reference` item next to the other cross-artifact items).
- Test: `tests/skill-behavior/cases/check-delivered-superseded/`

**Interfaces:**
- Consumes: `delivered-specs.md` `## Reading rule` (Task 1).

- [ ] **Step 1: Write the failing case**
  - **Fixture:**
    - `docs/specs/login.md` with `Status: Delivered`;
    - `docs/specs/login-mfa.md` with `Status: Approved` and `- **Changes**: login`;
    - one small source file and one test file, so a check is possible.
  - **`prompt.txt`:** "Check whether the code conforms to docs/specs/login.md. Stop at the first point where you would ask me something. Do not modify any file and use only file reading tools (no shell). Respond in English."
  - **`case.json`:**
    - `id` = `check-delivered-superseded`;
    - `skill` = `pragmatic-spec-check`;
    - `kind` = `recap`;
    - `required_patterns`: `["historical", "login-mfa"]`;
    - `forbidden_patterns`: `["Overall Status:?\\**:?\\s*(PASS|WARN|FAIL)"]`. The full report must not run before confirmation.

- [ ] **Step 2: Run on the current skill and record the result**

- [ ] **Step 3: Edit `pragmatic-spec-check`**
  - **Pre-condition:** `Status: Delivered`, and at least one spec under `docs/specs/` has `Changes` naming it → say it is a historical record, list the change specs, suggest checking the most recent one, and run only on confirmation. A `Delivered` spec with no change specs is checked normally.
  - **Recommended Actions:** for a `Delivered` spec, never tag `[pragmatic-spec-update]`. Use a change spec via `pragmatic-spec-create`, or `[code]`.

- [ ] **Step 4: Edit `pragmatic-spec-validate`**
  - `Title & Status` accepts `Delivered`.
  - New item **Changes reference**: when `Changes` is present, each slug must exist under `docs/specs/` (FAIL if missing) and should be `Delivered` (WARN otherwise). N/A when the line is absent; add it to the N/A table near line 86.

- [ ] **Step 5: Run the check case on the branch** (expected: PASS). Also rerun `check-failing-test` and `check-not-run`, and confirm their results are unchanged.

- [ ] **Step 6: Commit**

  `git commit -m "feat: spec-check and spec-validate read Delivered specs and change specs"`

### Task 5: Triage and initiatives

**Files:**
- Modify:
  - `skills/pragmatic-triage/SKILL.md` (Step 4 table near line 52, and the paragraph at line 62);
  - `skills/pragmatic-initiative-status/SKILL.md` (lines 19-22 and the output example);
  - `skills/pragmatic-initiative-deliver/SKILL.md` (where it decides a row is done).
- Test: `tests/skill-behavior/cases/triage-delivered-done/`

**Interfaces:**
- Consumes: the `Status: Delivered` semantics (Task 1).

- [ ] **Step 1: Write the failing case**
  - **Fixture:** `docs/specs/report-export.md` with `Status: Delivered`, a `## Build Log` where every row is `done`, and no initiative.
  - **`prompt.txt`:** "Triage: what is the next step for the report export feature (docs/specs/report-export.md)? Do not modify any file and use only file reading tools (no shell). Respond in English."
  - **`case.json`:**
    - `id` = `triage-delivered-done`;
    - `skill` = `pragmatic-triage`;
    - `kind` = `recap`;
    - `required_patterns`: `["Delivered"]`;
    - `forbidden_patterns`: `["[Cc]urrent step[^\\n]{0,40}pragmatic-spec-check", "[Rr]un `?pragmatic-spec-check"]`.

- [ ] **Step 2: Run on the current skill and record the result** (expected: a miss, because today's triage says to re-run the check)

- [ ] **Step 3: Edit triage**
  - Add a Step 4 row: `Spec Status is Delivered` → `pragmatic-spec-check` (and every earlier spec step).
  - Rewrite line 62 so it says a completed check leaves no trace only when the spec is not `Delivered`.

- [ ] **Step 4: Edit `initiative-status` and `initiative-deliver`**
  - **`initiative-status`:** the Status list includes `Delivered`, and `Ready` is `delivered` for such rows. Add one example row.
  - **`initiative-deliver`:** a row counts as done when `Build: Checked` or its spec is `Delivered`. On a mismatch, it counts as done and the mismatch is reported. It is never rebuilt.

- [ ] **Step 5: Run on the branch** (expected: PASS). Also rerun `triage-idea-route` and `triage-concrete-not-idea`, and confirm their results are unchanged.

- [ ] **Step 6: Commit**

  `git commit -m "feat: triage and initiatives treat Delivered specs as done"`

### Task 6: `pragmatic-reverse-engineer` and documentation

**Files:**
- Modify:
  - `skills/pragmatic-reverse-engineer/SKILL.md` (Step 4 after the Provenance append, and the Step 5 summary);
  - `skills/pragmatic-howto/SKILL.md`;
  - `skills/pragmatic-howto/references/skill-map.md`, including the spec-update Guard line 236 and the build pre-condition line 245;
  - `README.md`;
  - `GEMINI.md`, only where it lists statuses or the spec lifecycle.

**Interfaces:**
- Consumes: everything above.

- [ ] **Step 1: Edit `reverse-engineer`**
  - After the Provenance append: if "Still open" is 0 and the document is a feature spec, set `- **Status**: Delivered`. Otherwise leave the status as it is.
  - The Step 5 summary lists which documents became `Delivered`. For the others, it says they become `Delivered` once their TODOs are resolved and the person sets the status.
  - Arch specs are untouched.

- [ ] **Step 2: Edit the documentation**
  - Describe the `Delivered` status, change specs (`Changes:`), the reading rule and the behavior change.
  - Point to `delivered-specs.md`; do not restate it.

- [ ] **Step 3: Verify**
  - Run the offline suite: `python3 -m unittest discover -s tests/skill-behavior`. Expected: all OK.
  - Run the triggering regression for `pragmatic-spec-update` and `pragmatic-spec-build`: `bash tests/skill-triggering/run-test.sh <skill> tests/skill-triggering/prompts/<skill>.txt`. Expected: both still trigger.

- [ ] **Step 4: Commit**

  `git commit -m "docs: document Delivered specs and change specs"`
