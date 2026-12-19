# Delivered Specs Are Immutable — Design

Date: 2026-12-19
Status: Approved

## Intent and why

The maintainer's process model: **a feature spec exists to build one change.** Once that change is delivered, the spec stops being the source of truth for the feature and becomes a historical record. Any later change to the feature is a **new spec** that points to the one it changes, and the delivered spec is never edited again.

The plugin does not encode this today:

| Today | Effect |
|---|---|
| Spec `Status` stops at `Draft \| Review \| Approved` | A delivered spec and one nobody has started look the same |
| `pragmatic-spec-update` edits an `Approved` spec after one confirmation ([spec-update:48-52](../../../skills/pragmatic-spec-update/SKILL.md)) | Delivered specs are treated as living documents, the opposite of the model |
| No link between a spec and the later specs that change the same feature | A reader of the original cannot learn that its behavior changed |
| Premise check "already solved" offers proceed / change course (update the existing spec) / stop | Steers the user towards editing a delivered spec |
| `pragmatic-spec-check` does not persist its result ([triage:62](../../../skills/pragmatic-triage/SKILL.md)) | Outside an initiative, triage cannot tell that a feature finished |

Living documents (constitution, arch specs, glossary and context map) are out of scope: they describe the system as it is and keep their current update skills. `pragmatic-arch-spec-update` already follows the same "never rewrite history" idea for ADRs.

This came out of a discussion of a periodic docs-vs-code drift sweep. Under this model, drift in a delivered feature spec is expected, not a defect, so the sweep shrinks to living documents and is not part of this design.

## Goals

- A terminal spec status, `Delivered`, written automatically when a build is verified.
- No skill writes to a `Delivered` spec. A change to the feature is a new spec carrying `Changes: <slug>`.
- Readers (people and agents) know that a `Delivered` spec is a record of a past change, and how to find what changed it since.
- Triage can tell a finished feature from an unfinished one from document state alone.

## Non-goals

- A drift sweep of living documents (a possible later, smaller PR).
- Mechanical enforcement (a hook or CI check that fails when a `Delivered` file changes). It is possible later as a complement; hooks run only in Claude Code, and CI is per project.
- Migrating existing specs. Specs built before this release stay `Approved`.
- Any change to arch specs, the constitution, the glossary or initiatives' own `Status`.

## Anti-goals

- A hidden exception that lets a skill write into a `Delivered` spec "just this once". The only way back is a person changing `Status` by hand (see Decisions, 3).
- Forcing a human step to mark delivery. People forget, and that would leave the status unreliable.

## Approaches

| | Approach | Trade-off | Outcome |
|---|---|---|---|
| A1 | New `Delivered` status; the rules live in one shared reference, and each skill that reads `Status` gets a short pointer to it | Touches about 8 skills, but each edit is small and they all cite one rule | **Chosen** |
| A2 | Move delivered specs to `docs/specs/delivered/` | Makes immutability visible on disk, but breaks the paths that initiatives, triage, commits and PRs use | Dropped |
| A3 | Hook or CI check that blocks edits to delivered specs | Strongest guarantee, but not portable across harnesses or stacks | Deferred, as a complement |

## Decisions (made with the maintainer)

1. **When a spec becomes `Delivered`: when the final `pragmatic-spec-check` returns PASS** inside `pragmatic-spec-build` (Step 8). The status is written on the same branch as the code, so both reach `main` together at merge. If the PR is rejected, neither lands.
2. **Links go one way only.** The new spec carries `Changes: <slug>`, and the delivered spec is never touched, not even to add a back-link. To find what changed a spec, search `docs/specs/` for `Changes: <slug>`, transitively.
3. **The only way back is manual.** If a PR review requires changing a criterion of a spec that is already `Delivered` and not yet merged, the person sets `Status` back to `Approved` by hand. The spec then goes through build and check again, and becomes `Delivered` again on PASS. No skill sets `Status` backwards.

## Design

### Shared reference: `skills/pragmatic-spec-create/references/delivered-specs.md`

It lives beside `premise-check.md` and is the single statement of the rule. Skills point to it rather than restating it. It contains:

- **Meaning.** `Delivered` is a record of a change that was built and verified. It is not the current description of the feature; the code, its tests and the living documents are. It is terminal.
- **Who writes it.**
  - `pragmatic-spec-build` writes it, and only after the final `pragmatic-spec-check` PASS.
  - `pragmatic-reverse-engineer` writes it, and only when the generated spec has zero open items (see below).
  - No other skill writes it.
- **No writes.** No skill edits a `Delivered` spec. A request to change one is answered with a change spec.
- **Change spec.** A normal feature spec, created by `pragmatic-spec-create`, with one extra Overview line: `**Changes**: <slug>[, <slug>…]`. Its Problem Statement describes the change relative to the delivered behavior, and its acceptance criteria describe the new behavior. Its own lifecycle is the normal one, ending in `Delivered`.
- **Reading rule.** Before relying on a `Delivered` spec as a description of current behavior, search `docs/specs/` for specs whose `Changes` names it, follow them transitively, and treat the most recent one in each chain as overriding the earlier ones where they disagree. When the code disagrees with all of them, the code wins and the gap is reported, not fixed in the spec.
- **The way back.** Decision 3, verbatim in substance.

### Skill changes

| Skill | Change |
|---|---|
| `pragmatic-spec-create` | Template `Status` becomes `Draft \| Review \| Approved \| Delivered`, plus an optional `**Changes**:` line in §1. Pre-condition 1: when the existing spec at the slug is `Delivered`, do not offer replace or update; offer a change spec (a new slug, `Changes:` set). The premise check's "already solved" finding pointing to a `Delivered` spec offers "create a change spec" in place of "update the existing spec" (edit in `premise-check.md`). |
| `pragmatic-spec-update` | Pre-condition: `Status: Delivered` → **STOP**. Refuse, cite the reference, and offer `pragmatic-spec-create` for a change spec with `Changes: <slug>`. The `Approved` confirmation stays as is. |
| `pragmatic-spec-build` | Step 8: once the final `pragmatic-spec-check` returns PASS, set `Status: Delivered` in the spec and commit it with the Build Log. Pre-condition: `Status: Delivered` → **STOP**; there is nothing to build, so offer a change spec. The Light Path writes its spec as `Approved` as today, and it becomes `Delivered` by the same Step 8 rule. |
| `pragmatic-spec-check` | Pre-condition: `Status: Delivered` and at least one spec with `Changes:` naming it → say it is a historical record, list the change specs, suggest checking the most recent one, and run only on confirmation. A `Delivered` spec with no change specs is checked normally. |
| `pragmatic-spec-validate` | `Title & Status` accepts `Delivered`. New item: when `Changes:` is present, each named slug must exist under `docs/specs/` (FAIL if missing) and should be `Delivered` (WARN otherwise). |
| `pragmatic-triage` | Step 4 evidence: `Spec Status is Delivered` → `pragmatic-spec-check` done (and every step before it on the route). Line 62 is updated so it no longer says a check leaves no trace outside an initiative. |
| `pragmatic-initiative-status` | `Status` may be `Delivered`. `Ready` is reported as `delivered` for such rows. |
| `pragmatic-initiative-deliver` | A feature whose spec is `Delivered` counts as checked. It is not rebuilt, and the existing `Build: Checked` rule is unchanged. |
| `pragmatic-reverse-engineer` | After the Provenance append: if "Still open" is 0, set `Status: Delivered`, because the spec describes code that already exists. Otherwise leave the status, and the summary says the spec becomes `Delivered` once the TODOs are resolved and the person sets it. |
| `pragmatic-howto` skill map, README, GEMINI.md | Document the status, change specs, and the reading rule. |

### Calls made after the builder check (author's calls, not maintainer decisions)

1. **Only the build writes `Delivered`.** `pragmatic-spec-build` already runs the check itself, in its HARD-GATE and Convergence Loop. The status is written when that in-build check returns PASS, whether on the first run or in a convergence round. A standalone `pragmatic-spec-check` stays read-only. The Step 8 "Next step" text and the "No output goes to `docs/`" line under Output Location are edited to match.
2. **Light Path specs follow the same rule.** They are written `Approved` and become `Delivered` on the in-build PASS.
3. **The refusal names both exits.** `spec-update`'s refusal offers a change spec as the default. It also says that if the delivering branch is not merged yet, the person may set `Status` back to `Approved` by hand (Decision 3). Whether the branch is merged is the person's call; the skill does not detect it.
4. **Check findings on a `Delivered` spec.** A drift finding recommends `pragmatic-spec-create` for a change spec (`Changes: <slug>`), or tightening the code, never `pragmatic-spec-update`.
5. **Initiatives.** `Build: Checked` and `Status: Delivered` are each sufficient evidence that a feature is done. On a mismatch, the feature counts as done and the mismatch is reported. `initiative-status` shows `Ready: delivered` for such rows.
6. **Chains.** One change spec may name several delivered specs. "Most recent" means the later `Created` date, with ties broken by the first commit date of the file. Cycles cannot form: a target must already be `Delivered` (validate WARNs otherwise), and a spec cannot be `Delivered` before it is built.
7. **Change-spec slug.** `spec-create` proposes `<original-slug>-<short-change>` in its existing slug confirmation. Pre-condition 1's change-spec branch applies on every path, including dispatch by an initiative with `premise-check=skip`, because Pre-condition 1 is not part of the premise check.

### Decision after the final review (maintainer)

`pragmatic-score` appends its grade to `### Scores` under `## Build Log`, and it only grades finished builds, which are now always `Delivered`. The maintainer chose a **named exception**: appending rows to `### Scores` is the one write allowed on a `Delivered` spec. It is stated in `delivered-specs.md` No writes and cited by `pragmatic-score`, and it never edits earlier rows. Score proposals on a `Delivered` spec point to a change spec instead of `pragmatic-spec-update`.

### Behavior change

Projects already using the plugin lose the ability to edit a spec once it is `Delivered`. Only specs built after this release reach that state, so existing specs are unaffected. The release notes mark this as **Behavior change**.

## Evidence plan

New cases in `tests/skill-behavior/cases/`. Each is run on `main`, where it is expected to fail or come back INCONCLUSIVE, and on the branch, where it is expected to pass.

- `update-delivered-refused` — `spec-update` on a `Delivered` spec refuses and offers a change spec.
- `build-delivered-refused` — `spec-build` on a `Delivered` spec stops.
- `premise-delivered-change-spec` — `spec-create` for a feature already delivered offers a change spec with `Changes:`.
- `check-delivered-superseded` — `spec-check` on a `Delivered` spec with a change spec warns and lists it.
- `triage-delivered-done` — triage reports the check step as done for a `Delivered` spec.

Known limit: cases stop at the first confirmation point, so writing `Delivered` after PASS, the reverse-engineer write and validate's new item are verified by review, not live runs. The evidence-of-incident requirement is waived by the maintainer, as for v0.22.0, and the PR states this.

## Left to the builder

- Exact wording of refusals and pointers, consistent with nearby text.
- Fixture contents for the cases.
- Whether `delivered-specs.md` cross-links from `premise-check.md` or is cited directly by each caller.
- Ordering of tasks in the plan.
