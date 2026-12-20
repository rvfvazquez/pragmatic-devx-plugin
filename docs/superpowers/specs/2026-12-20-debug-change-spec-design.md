# From a Production Failure to a Change Spec — Design

- **Status**: Approved
- **Date**: 2026-12-20
- **Size**: small change (short design, no builder check)

## Intent

The 2026 market comparison shows AWS AI-DLC 2 (Operation phase) and Microsoft (Azure SRE Agent opening issues for the coding agent) closing the loop from production back to the development process. In this plugin a production failure already enters through the `bugfix` route, whose first step is `pragmatic-debug`, and debug already reads logs, metrics and traces. What is missing is the close: since v0.23.0 a feature's contract lives in a `Delivered` spec that can no longer be updated, and debug does not say which spec holds the expected behavior or which way the fix goes.

## Goals

`pragmatic-debug`'s close names the `Delivered` spec that holds the expected behavior (following the Reading rule in `delivered-specs.md`, so the latest change spec in the chain), and routes to one of three outcomes:

1. **Code diverges from the criterion** → a fix through the `pragmatic-spec-build` Light Path, as today. No spec changes.
2. **The criterion was wrong, or the behavior must change** → offer a change spec: `pragmatic-spec-create` with `- **Changes**: <slug>`. Never `pragmatic-spec-update` on a `Delivered` spec.
3. **No spec covers the behavior** → state the open product decision, as today.

The `bugfix` route's `when` text in the default factory template mentions production incidents and alerts, so triage sends them there.

## Non-goals

- No new `incident` route: `bugfix` already starts with `pragmatic-debug`.
- No monitoring, alerting, deploy or ticket creation: stack- and project-specific.
- Debug stays diagnosis: it writes no spec. "Offer" means the close names the next skill and its input.

## Approaches

- **New `incident` route** — duplicates `bugfix`, whose first step is already debug. Dropped.
- **Chosen: change only debug's close (plus the route wording)** — the gap is where debug ends, not where the work enters.

## Changes

1. `skills/pragmatic-debug/SKILL.md`, section 3: the three outcomes above, citing `delivered-specs.md` for the Reading rule and the change spec. Keep the existing "the investigation remains usable when the project has none" behavior.
2. `skills/pragmatic-triage/references/ai-sdlc-factory-template.yaml`: the `bugfix` `when` names production incidents and alerts as bug reports. If `pragmatic-factory-create` carries a copy of the default routes, update it the same way.

## Verification

- New behavior case `tests/skill-behavior/cases/debug-delivered-change-spec/`: a fixture with a `Delivered` spec whose criterion matches the code, and a report that the behavior is wrong for users; debug must recommend a change spec with `Changes: <slug>` and must not recommend `pragmatic-spec-update`.
- Triggering test for `pragmatic-debug` (and `pragmatic-triage` if its template changed) still passes.
- Offline suite `python3 -m unittest discover -s tests/skill-behavior` green.

## Left to the builder

- Exact wording, matching the terse style of `pragmatic-debug/SKILL.md`.
