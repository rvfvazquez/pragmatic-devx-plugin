# Change Specs Describe Only the Change — Design

- **Status**: Approved
- **Date**: 2026-12-20
- **Size**: small change (short design, no builder check)

## Intent

Since v0.23.0 a change to a `Delivered` feature is a new change spec with `- **Changes**: <slug>`. Today that change spec is a full spec: every template section is filled in full, so the author restates the parts of the feature that do not change. The 2026 market comparison (OpenSpec's delta specs led the independent SDD benchmarks) points at the cost of writing as the place to win. This change lets a change spec describe only what changes, without new syntax.

## Goals

- A change spec writes only the sections the change touches. A section it does not touch holds one line: `Unchanged — see <slug>`.
- §7 lists only the criteria that are new or changed, in the normal Given/When/Then … SHALL form. A behavior that stops is a normal criterion with **SHALL NOT** (for example, "Then the system SHALL NOT offer CSV export").
- `pragmatic-spec-validate` does not report an `Unchanged — see <slug>` section of a change spec as missing or empty.

## Non-goals

- No ADDED / MODIFIED / REMOVED blocks and no cross-spec `<slug>#AC-n` references (option (b) and the first proposal; rejected by the maintainer as too much complexity).
- No change to `pragmatic-spec-build` or `pragmatic-spec-check`: they already work on the criteria the spec carries.
- No change to the Reading rule in `delivered-specs.md`.
- The original `Delivered` spec is never edited.

## Approaches

- **(a) Delta in §7 only, with ADDED/MODIFIED/REMOVED referencing `<slug>#AC-n`** — mechanical reading rule, but new syntax that validate, build and check must learn.
- **(b) Delta in every section (OpenSpec style)** — shortest specs, but every consumer must assemble an "effective" spec.
- **(c) Chosen: describe only the change, no new syntax** — sections not touched say `Unchanged — see <slug>`; §7 holds only new or changed criteria, with SHALL NOT for removed behavior. Three files and one behavior case. The maintainer picked (a) first, then asked for less complexity; (c) keeps the writing-cost gain and drops the syntax.

## Changes

1. `skills/pragmatic-spec-create/references/delivered-specs.md`, section **Change spec**: add the writing rule (sections not touched → `Unchanged — see <slug>`; §7 only new or changed criteria; removed behavior as SHALL NOT). §1, §2 and §7 are always written in full: §1 carries the `Changes` line, §2 describes the change relative to the delivered behavior, §7 is what gets built and checked.
2. `skills/pragmatic-spec-create/SKILL.md`: where the "Every section of `references/template.md` is still filled in full" rule appears, state that for a change spec an `Unchanged — see <slug>` line fills a section the change does not touch; and in the Pre-condition 1 "continue" path, point at the writing rule.
3. ~~`skills/pragmatic-spec-validate/SKILL.md`~~ — **dropped during execution** (see "Finding during execution"). Original intent: next to the Light Path paragraph, a change-spec paragraph: a section reading `Unchanged — see <slug>` (with `<slug>` named in the `Changes` line) is not reported as missing; section-specific checks on it are `N/A`. §1, §2 and §7 are checked as usual (§7 still needs at least one testable criterion; the "≥2" and error-case checks apply to the criteria the change spec carries).

## Finding during execution

Run on the unchanged skills, `pragmatic-spec-validate` already reads `Unchanged — see <slug>` through to the delivered spec: on a change spec whose untouched sections are marked so, it reported 0 FAIL and a PASS on Changes reference. Its WARNs went to sections that the change did alter (a design step, the breaking-change note, a new abuse case), which is the behavior we want. With no failure to fix, the validate edit was dropped; `validate-change-spec-unchanged` stays as a regression case. The writing rule now says to use the placeholder only where the delivered section still holds word for word. After the final review, a narrower validate paragraph was added back: it reads an `Unchanged — see <slug>` section from the spec it names, and the "at least 2 criteria", error-case and security-criterion checks also count the named spec's criteria that still hold (the reviewer found Step 5 of spec-create and validate demanding a full criteria set from a change spec). A one-criterion FAIL on "at least 2" was seen once, alongside legitimate FAILs; it did not reproduce in isolation. The failure that did reproduce was in `pragmatic-spec-create`, which wrote every section in full; `create-change-spec-unchanged` covers it.

## Verification

- New behavior case `tests/skill-behavior/cases/validate-change-spec-unchanged/`: a fixture with a `Delivered` spec and a change spec that marks §4–§6 and §8 `Unchanged — see <slug>` and has one SHALL and one SHALL NOT criterion; validate must not report those sections as missing.
- Existing triggering test for `pragmatic-spec-create` and `pragmatic-spec-validate` still passes.
- Offline suite `python3 -m unittest discover -s tests/skill-behavior` green.

## Left to the builder

- Exact wording, as long as it matches the surrounding style of each file.
