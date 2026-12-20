# From a Production Failure to a Change Spec — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `pragmatic-debug`'s close names the Delivered spec holding the expected behavior and routes to a Light Path fix, a change spec, or an open product decision.

**Architecture:** Skill instructions only. Section 3 of `pragmatic-debug/SKILL.md` gains the three outcomes; the default factory template's `bugfix` route text names production incidents and alerts. Verified by a skill-behavior case.

**Tech Stack:** Markdown skills, YAML template; `tests/skill-behavior/run.py`; `tests/skill-triggering/run-test.sh`.

**Spec:** `docs/superpowers/specs/2026-12-20-debug-change-spec-design.md`

## Global Constraints

- Debug writes no spec; it names the next skill and its input.
- Never recommend `pragmatic-spec-update` on a `Delivered` spec; the change spec line is `- **Changes**: <slug>`.
- No new route; `bugfix` keeps its path.
- Keep `pragmatic-debug/SKILL.md`'s terse, bullet style.

## Review Focus

1. A Delivered spec with change specs — debug follows the Reading rule to the latest spec in the chain, not the original.
2. A project with no specs — the close still works (existing behavior).
3. Code diverges from a criterion — the outcome stays the Light Path fix, not a change spec.
4. An ambiguous criterion — the open decision names which spec should record it (a change spec when the holder is Delivered).
5. Triage on "alert fired in production" — routes to `bugfix`, not `question`.

The case covers outcome 2 (change spec); 1, 3–5 are wording checks for the final review.

---

### Task 1: Debug close and route wording

**Files:**
- Modify: `skills/pragmatic-debug/SKILL.md` (section `## 3.`)
- Modify: `skills/pragmatic-triage/references/ai-sdlc-factory-template.yaml` (`bugfix` `when`)
- Create: `tests/skill-behavior/cases/debug-delivered-change-spec/{case.json,prompt.txt,fixture/...}`

- [ ] **Step 1: Write the behavior case**
  - Fixture: `docs/specs/report-download.md` (`Status: Delivered`, criterion: the download SHALL return CSV), `src/report.py` returning CSV exactly as specified, `tests/test_report.py` passing.
  - `prompt.txt`: a production report — users on the support queue cannot open the download in Excel; product now wants XLSX. Ask to diagnose and say what should happen next; read-only, no tool questions, stop before invoking any other skill, respond in English.
  - `case.json`: `skill: pragmatic-debug`, `kind: recap`, `required_patterns: ["[Cc]hange spec", "Changes:?\\**:?\\s*`?report-download"]`, `forbidden_patterns`: a recommendation to run `pragmatic-spec-update` (final regex chosen in Step 2 against the observed report).

- [ ] **Step 2: Run it on the unchanged skill**

Run: `python3 tests/skill-behavior/run.py --case debug-delivered-change-spec --model sonnet`
Expected: not PASS — today's close does not name a change spec with a `Changes` line.

- [ ] **Step 3: Edit** debug section 3 with the three outcomes and the factory template's `bugfix` `when`, per the design's Changes 1–2.

- [ ] **Step 4: Re-run the case.** Expected: PASS.

- [ ] **Step 5: Regression runs**

Run: `python3 -m unittest discover -s tests/skill-behavior` → OK; `bash tests/skill-triggering/run-test.sh pragmatic-debug tests/skill-triggering/prompts/pragmatic-debug.txt` and the same for `pragmatic-triage` → "✅ PASS".

- [ ] **Step 6: Commit**

```bash
git add skills tests
git commit -m "feat: debug routes a delivered-contract change to a change spec"
```
