# Change Specs Describe Only the Change — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Let a change spec write only the sections its change touches, with no new syntax.

**Architecture:** Skill instructions only (Markdown). One writing rule in the shared `delivered-specs.md`, pointed at from `pragmatic-spec-create`, and one tolerance paragraph in `pragmatic-spec-validate`. Verified by a skill-behavior case.

**Tech Stack:** Markdown skills; `tests/skill-behavior/run.py` (Claude CLI, `--model sonnet`); `tests/skill-triggering/run-test.sh`.

**Spec:** `docs/superpowers/specs/2026-12-20-change-spec-delta-design.md`

## Global Constraints

- Placeholder text is exactly `Unchanged — see <slug>`, where `<slug>` is named in the spec's `Changes` line.
- §1, §2 and §7 of a change spec are always written in full.
- Removed behavior is a normal criterion with **SHALL NOT**; no ADDED / MODIFIED / REMOVED blocks, no `<slug>#AC-n` references.
- `pragmatic-spec-build`, `pragmatic-spec-check` and the Reading rule do not change.

## Review Focus

1. An `Unchanged — see <slug>` whose slug is not in the `Changes` line — validate should report it, not silently accept it.
2. A non-change spec (no `Changes` line) that uses `Unchanged — see …` — validate keeps reporting the section as missing.
3. A change spec marking §7 `Unchanged` — not allowed; §7 always carries the criteria.
4. Lean mode in spec-create — the "filled in full" rule still holds except for the change-spec placeholder.
5. The Security section marked `Unchanged` while the change adds an input — the security checks look at the criteria the change spec carries; validate should not N/A them blindly.

Lines 1–3 are written into the validate paragraph (Task 1 Step 3) and the fixture covers the positive case; 4–5 are wording checks for the final review.

---

### Task 1: Writing rule and validate tolerance

**Files:**
- Modify: `skills/pragmatic-spec-create/references/delivered-specs.md` (section `## Change spec`)
- Modify: `skills/pragmatic-spec-create/SKILL.md` (Pre-condition 1 "continue" paragraph, line ~56; the "filled in full" rule, line ~101)
- Modify: `skills/pragmatic-spec-validate/SKILL.md` (new paragraph after the Light Path paragraph, line ~48)
- Create: `tests/skill-behavior/cases/validate-change-spec-unchanged/{case.json,prompt.txt,fixture/docs/specs/report-download.md,fixture/docs/specs/report-download-xlsx.md}`

- [ ] **Step 1: Write the behavior case**
  - `report-download.md`: a full, valid spec, `Status: Delivered`, CSV download of a report.
  - `report-download-xlsx.md`: `Status: Review`, `- **Changes**: report-download`, §2 describes the change, §3 goals, §4, §5, §6 and §8 read `Unchanged — see report-download`, §7 has two criteria: one SHALL (XLSX returned with the right content type) and one SHALL NOT (no CSV offered), §9 none.
  - `case.json`: `skill: pragmatic-spec-validate`, `spec: docs/specs/report-download-xlsx.md`, `kind: recap`, `required_patterns: ["Changes reference"]`, `forbidden_patterns`: a pattern matching a FAIL or "missing" verdict for the Unchanged sections (final regex chosen in Step 2 against the observed report).
  - `prompt.txt`: "Validate docs/specs/report-download-xlsx.md and report the results. Do not ask me questions with tools, do not modify any file, and use only file reading tools (no shell). Respond in English."

- [ ] **Step 2: Run it on the unchanged skill**

Run: `python3 tests/skill-behavior/run.py --case validate-change-spec-unchanged --model sonnet`
Expected: not PASS — the current validate reports the Unchanged sections as missing/FAIL.

- [ ] **Step 3: Edit the three skill files** per the design's Changes 1–3. The validate paragraph says: the tolerance applies only when §1 has a `Changes` line and the placeholder names a slug in it; §1, §2 and §7 are never accepted as Unchanged; section-specific checks on an Unchanged section are N/A, but security and error-case checks still apply to the criteria §7 carries.

- [ ] **Step 4: Re-run the case**

Run: same command as Step 2. Expected: PASS.

- [ ] **Step 5: Regression runs**

Run: `python3 -m unittest discover -s tests/skill-behavior` → OK; `bash tests/skill-triggering/run-test.sh pragmatic-spec-validate tests/skill-triggering/prompts/pragmatic-spec-validate.txt` and the same for `pragmatic-spec-create` → "✅ PASS".

- [ ] **Step 6: Commit**

```bash
git add skills tests
git commit -m "feat: change specs describe only the change"
```
