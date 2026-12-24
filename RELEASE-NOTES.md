# Pragmatic DevX — Release Notes

## v0.26.0 (2026-12-24)

### Acceptance Criteria in the Spec's Own Language, with an Explicit SHALL Check

Since v0.9.2 the spec template has asked for EARS-style **SHALL** in each acceptance criterion's Then clause. Two gaps showed up when that was tested across languages and models.

- **Criteria in the spec's language** ([#106](https://github.com/rvfvazquez/pragmatic-devx-plugin/pull/106)):
  - The [spec template](skills/pragmatic-spec-create/references/template.md) and [`pragmatic-spec-create`](skills/pragmatic-spec-create/SKILL.md) now say how a spec in another language writes its criteria: whole in that language. In pt-BR that is `Dado … Quando … Então o sistema DEVE / NÃO DEVE …`, in es-ES `Dado … Cuando … Entonces el sistema DEBE / NO DEBE …`.
  - The negation goes before the obligation word, never "DEVE não".
  - **SHALL NOT** is named for a behavior that must not happen, and [`delivered-specs.md`](skills/pragmatic-spec-create/references/delivered-specs.md) allows the language's form in change specs.
- **Explicit SHALL check** ([#106](https://github.com/rvfvazquez/pragmatic-devx-plugin/pull/106)):
  - "Criteria are testable" in [`pragmatic-spec-validate`](skills/pragmatic-spec-validate/SKILL.md) warns when a Then clause lacks SHALL / SHALL NOT or the language's form. This applies even when every criterion uses the same soft word, such as "should", "will", "deveria" or "DEVE não".
  - Given and When are context and are not checked. One line lists the affected criteria.
- **Regression cases** ([#104](https://github.com/rvfvazquez/pragmatic-devx-plugin/pull/104), [#105](https://github.com/rvfvazquez/pragmatic-devx-plugin/pull/105)): `validate-ears-should`, `validate-ears-should-all`, `validate-ears-shall` and `validate-ears-ptbr` for the validator, and `create-ears-ptbr` for spec-create.
- **Behavior change:**
  - A new non-English spec writes its criteria with the language's keywords and obligation word.
  - A spec whose criteria all say "should" now gets a WARN on every model tested, not only on the largest.
  - Existing specs stay valid. English specs are unchanged.
- **Evidence and limits:**
  - All evidence comes from behavior cases built for these changes. No real session is cited, and the repo owner asked for this approach and chose the spec-language form.
  - `create-ears-ptbr` went from 0/3 to 3/3. Before, two runs used English keywords with SHALL inside Portuguese sentences, and one wrote "DEVE não".
  - `validate-ears-should-all` went from 0/2 to 2/2 on Sonnet and from 1/2 to 2/2 on Haiku. Opus passed it before and after.
  - The single-"should" case and both controls passed on all three models before and after.

## v0.25.0 (2026-12-24)

### Observability: from the Constitution to the Failure Signal of Each Spec

A comparison with AWS AI-DLC found that its Operation phase has an Observability Setup stage, tied to AWS tools. Only the document part is brought over. The constitution decides how the project observes, each spec names the signal for the failures no caller sees, and validation keeps the two in line. The plugin names signals, never tools, and adds no deploy or operations skill.

- **Failure signal in every spec** ([#100](https://github.com/rvfvazquez/pragmatic-devx-plugin/pull/100)):
  - Section 8 of the [spec template](skills/pragmatic-spec-create/references/template.md) gains an **Observability** item. It is required when the feature has a failure no caller sees, such as background work, a queue consumer, a retry that can run out, or an external call. It names the log event, metric or alert, or says `N/A — <reason>`.
  - [`pragmatic-spec-validate`](skills/pragmatic-spec-validate/SKILL.md) warns when such a failure has no signal.
- **Observability rows in the constitution** ([#101](https://github.com/rvfvazquez/pragmatic-devx-plugin/pull/101)):
  - [`pragmatic-project-constitution`](skills/pragmatic-project-constitution/SKILL.md) asks three questions in Area 2. **Logging**: the format and the correlation field. **Failure signals**: what a module emits for a failure no caller sees. **Alerting**: who is told, and on what.
  - Each recommendation comes from the setup Step 1 finds in the code, or else from a stated default that names no vendor.
  - A follow-up asks whether a job carries the correlation id of the request that created it.
  - The rows go into the constitution's section 2, so the generated rules file carries them. The spec's Observability item inherits them.
- **Alignment check** ([#102](https://github.com/rvfvazquez/pragmatic-devx-plugin/pull/102)): Constitution alignment in `pragmatic-spec-validate` now also compares the Observability item. A different correlation field or failure signal is a contradiction unless it is documented as a deviation.
- **Behavior change:**
  - A spec for background work with no failure signal now gets a WARN.
  - A spec whose Observability item contradicts the constitution's rows now gets a FAIL.
  - A constitution created from now on records the three observability rows. Existing constitutions stay valid; one without these rows gives the Observability item nothing to contradict.
- **Evidence and limits:**
  - All evidence comes from behavior cases built for these changes. No real session is cited, and the repo owner asked for this approach.
  - `validate-observability-missing` went from 0/3 to 3/3, on a constitution that does not mention observability.
  - `constitution-observability-greenfield` went from 0/3 to 3/3.
  - `constitution-observability-create` went from 0/3 recording any alerting policy to 3/3. The tooling found in the code was already recorded 3/3 before.
  - `validate-observability-conflict` went from 1/3 to 3/3.
  - The control cases (`-declared`, `-aligned`) passed 3/3 with no false alarm.
  - The arch spec and `pragmatic-spec-check` were measured and left unchanged. The arch spec already inherited the rows 3/3, and spec-check already reported a missing declared counter 3/3.

## v0.24.0 (2026-12-20)

### Lean Change Specs, and a Path from a Production Failure to a Change Spec

Two follow-ups to v0.23.0's `Delivered` specs, both prompted by a 2026 market comparison. OpenSpec's delta specs led the independent spec-driven benchmarks on writing cost. AWS AI-DLC 2 and Microsoft's SRE Agent close the loop from production back to the process.

- **A change spec describes only the change** ([#97](https://github.com/rvfvazquez/pragmatic-devx-plugin/pull/97)):
  - [`pragmatic-spec-create`](skills/pragmatic-spec-create/SKILL.md) writes a section the change does not touch as one line, `Unchanged — see <slug>`. It does this only when the delivered section still holds word for word. §1, §2 and §7 are always written.
  - §7 lists only new or changed criteria. A behavior that stops is a criterion with **SHALL NOT**. There is no new syntax. The rule is in [`delivered-specs.md`](skills/pragmatic-spec-create/references/delivered-specs.md).
  - [`pragmatic-spec-validate`](skills/pragmatic-spec-validate/SKILL.md) reads an `Unchanged` section from the spec it names. Its minimum-criteria, error-case and security-criterion checks also count the delivered criteria that still hold.
- **Debug routes a production failure** ([#98](https://github.com/rvfvazquez/pragmatic-devx-plugin/pull/98)): [`pragmatic-debug`](skills/pragmatic-debug/SKILL.md) now ends by naming the spec that holds the expected behavior, the latest one in its change chain. It then routes to one of three paths:
  - a Light Path fix, which writes its own short spec and never touches the `Delivered` one, when the code diverges from the criterion;
  - a change spec with `- **Changes**: <slug>`, when the criterion itself is wrong or the behavior must change (never `pragmatic-spec-update`);
  - an open product decision, when no spec covers the behavior.
- **Route wording:** the default `bugfix` route in the factory template now names production incidents, alerts and support reports as bug reports. There is no new route.
- **Behavior change:** a change spec created from now on is shorter. Existing change specs stay valid.
- **Evidence and limits:**
  - On v0.23.0 both `create-change-spec-unchanged` and `debug-delivered-change-spec` are INCONCLUSIVE: the first because every section was written in full, the second because debug recommended `pragmatic-spec-update` on a Delivered spec. Both pass here.
  - `validate-change-spec-unchanged` and `debug-delivered-light-fix` pass both before and after, and stay as regression cases.
  - The validate clause on criteria minimums and the Light Path wording come from the final review. Neither failure reproduced in isolation.
  - Minor follow-ups are listed in both PRs.

## v0.23.0 (2026-12-19)

### Delivered Specs Are Records: Changes Go in Change Specs

A feature spec now records one change. Once that change is built and verified, the spec becomes `Delivered` and is never edited again. A later change to the feature is a new **change spec** that names the one it changes. Living documents (the constitution, arch specs, the glossary and the context map) are unaffected. The rules are in [`delivered-specs.md`](skills/pragmatic-spec-create/references/delivered-specs.md).

- **`Delivered` status:**
  - [`pragmatic-spec-build`](skills/pragmatic-spec-build/SKILL.md) sets `Status: Delivered` when its own `pragmatic-spec-check` returns PASS, on the first run or in a convergence round. The status merges together with the code. Light Path specs follow the same rule.
  - `pragmatic-reverse-engineer` writes it on a generated feature spec with zero items still open.
  - A standalone `pragmatic-spec-check` stays read-only.
- **No writes:**
  - [`pragmatic-spec-update`](skills/pragmatic-spec-update/SKILL.md) and `pragmatic-spec-build` refuse a `Delivered` spec and offer a change spec.
  - The only way back is a person setting `Status` to `Approved` by hand, for a delivery whose branch is not merged yet.
  - The one named exception: `pragmatic-score` may append rows to `### Scores`.
- **Change specs:**
  - [`pragmatic-spec-create`](skills/pragmatic-spec-create/SKILL.md) offers a change spec when the existing spec is `Delivered`. This happens both in Pre-condition 1 and in the premise check, and also when the skill is dispatched with `premise-check=skip`.
  - The spec carries `- **Changes**: <slug>` in §1 Overview.
  - `pragmatic-spec-validate` checks that each named spec exists (FAIL if missing) and is `Delivered` (WARN otherwise).
- **Reading rule:**
  - To learn current behavior, follow the chain of change specs transitively. The most recent one wins, and the code wins over all of them.
  - `pragmatic-spec-check` on a `Delivered` spec that has change specs calls it historical and lists the chain before running.
- **Done is visible:**
  - [`pragmatic-triage`](skills/pragmatic-triage/SKILL.md) treats `Delivered` as proof that the check passed. It no longer sends a delivered feature back to `pragmatic-spec-check`.
  - `pragmatic-initiative-deliver` and `pragmatic-initiative-status` count a `Delivered` spec as done.
- **Routes updated:** these places now point a `Delivered` spec to a change spec instead of `pragmatic-spec-update`: glossary-rename reports (`pragmatic-domain-language`, `pragmatic-arch-spec-update`), spec-check and spec-validate recommendations, score proposals, `pragmatic-idea-assess`, `pragmatic-reverse-engineer`, howto, the skill map and the README.
- **Behavior change:**
  - A spec can no longer be edited once it is `Delivered`.
  - Specs built before this release stay `Approved`, and there is no automatic migration.
- **Evidence and limits:**
  - New behavior cases: `premise-delivered-change-spec`, `premise-delivered-other-slug`, `update-delivered-refused`, `build-delivered-refused`, `check-delivered-superseded` and `triage-delivered-done`. Each one passes here and fails on the previous release (INCONCLUSIVE) on the criterion it tests.
  - The cases stop at the first confirmation point. Writing `Delivered` after PASS, the reverse-engineer write and validate's Changes check were verified by review only.
  - `build-draft-blocked` and `check-failing-test` were already INCONCLUSIVE before this release.
  - No real failing session is behind these changes; the maintainer waived that evidence.

## v0.22.0 (2026-12-19)

### Idea Assessment: a Premise Check Before Every Spec, and Deciding Whether to Build at All

The plugin now asks whether an idea deserves a spec before writing one. This gap showed up in a comparison with AWS AI-DLC, GitHub Spec Kit and Google Conductor. It works in two layers: a short check that is always on in the create skills, and an opt-in skill for a fuller assessment.

- **Premise check ([`pragmatic-spec-create`](skills/pragmatic-spec-create/SKILL.md) and [`pragmatic-initiative-create`](skills/pragmatic-initiative-create/SKILL.md), Step 1.5):** before the interview, the request is checked against the repo and the constitution for five signals:
  - already solved;
  - contradicts a rule;
  - over the complexity budget;
  - ruled out;
  - a solution with no stated problem.

  The verdict is `go`, `clarify` or `reconsider`. On `go` the skill says one fixed line and moves on. Proceeding anyway past a rule or budget finding is recorded as a documented deviation in the Rationale.
- **`premise-check=skip`:** `pragmatic-initiative-deliver`, `pragmatic-reverse-engineer` and the Light Path hand-offs of `pragmatic-spec-build` pass this argument, because those callers have already decided the work. No other skip exists.
- **[`pragmatic-idea-assess`](skills/pragmatic-idea-assess/SKILL.md)** (new): an engineering assessment of whether to build something, written to `docs/ideas/<slug>.md`.
  - **What it does:** it reuses the premise-check signals and asks one round of questions on the problem, who feels it, today's workaround and the cost of doing nothing. It weighs alternatives (do nothing, reuse or buy, a smaller version), looks up feasibility facts and writes a short premortem.
  - **Outcome:** it ends with `go`, `needs-clarification` or `kill`, and the user makes the decision. On `go`, `Leads to:` names the next skill (spec-create, initiative-create or arch-spec-create) and passes it the slug.
  - **`--product`:** adds a question on target users and success metrics, and dispatches an alternatives survey before the alternatives step.
- **`fact-finder`:** gains an `alternatives survey` question type. A survey returns at most 5 entries, each with its source; claims taken from a vendor's own page are labeled "vendor claim", and entries are never ranked. The policy paragraph in `CLAUDE.md` and `AGENTS.md` now allows this use from discovery interviews and `pragmatic-idea-assess`.
- **[`pragmatic-triage`](skills/pragmatic-triage/SKILL.md):** a new `idea` route, placed first, sends "should we build this?" requests to `pragmatic-idea-assess`. Triage now scans `docs/ideas/` for evidence. Its report starts with a literal `Route: ` line. **Behavior change:** projects with their own `docs/ai-sdlc-factory.yaml` do not get the route automatically. Add it by hand, as described in the README.
- **Evidence and limits:**
  - New behavior cases: `premise-go`, `premise-duplicate`, `premise-constitution`, `premise-solution-only`, `premise-skip`, `initiative-premise-out-of-scope`, `assess-kill-duplicate`, `assess-solution-only`, `assess-product-lens-off`, `assess-product-lens-on`, `triage-idea-route` and `triage-concrete-not-idea` (a control).
  - The premise cases were also run on the previous skills. The assess and idea-route cases are INCONCLUSIVE on the previous release because the skill did not exist there.
  - The cases stop at the first confirmation point. They do not exercise writing `docs/ideas/`, the verdict hand-off or live `fact-finder` calls.
  - The `pragmatic-initiative-deliver` cases were already flaky before this release.
  - No real failing session is behind these changes; the maintainer waived that evidence.

## v0.21.0 (2026-12-12)

### Document-Driven AI-SDLC Factory: Triage, Declared Gates, Build Scores, and a Light Build

The repository becomes the factory: a project can declare how work moves through it in `docs/ai-sdlc-factory.yaml`, and the skills read that file. Inspired by the routes, gates and scorers of the Open Factory Spec, without a runtime or a dependency on it.

- **[`pragmatic-triage`](skills/pragmatic-triage/SKILL.md)** (new, read-only): routes a work request. It picks the first matching route from `docs/ai-sdlc-factory.yaml` (or the built-in defaults), finds the current step from document state (spec `Status`, Build Log, initiative `Build:` column), lists the gates ahead and asks before invoking the next skill. It never sets `Status`, never bypasses a gate and writes no files.
- **[`pragmatic-factory-create`](skills/pragmatic-factory-create/SKILL.md)** (new): the only writer of `docs/ai-sdlc-factory.yaml`. It proposes gates from the constitution's AI Behavior Guardrails, lets the project declare gates of its own, requires a `source` on every gate, keeps the built-in `draft-block` gate, and ends each revision in a diff.
- **Declared gates hold without new checks.** Behavior cases show `pragmatic-spec-build` and an autonomous `pragmatic-initiative-deliver` stopping on a gate declared only in the factory file, so neither skill gained gate logic.
- **[`pragmatic-score`](skills/pragmatic-score/SKILL.md)** (new) and the internal **`scorer`** agent: grade a finished build against a rubric (built-in: approve 1.0 / insufficient_evidence 0.5 / block 0.0, passing 0.8, or a project rubric under `scorers` in the factory file) from the spec, Build Log, commits and a `pragmatic-spec-check` report. The grade is appended to `### Scores` under `## Build Log`; fixes are proposed, never applied.
- **Light Path in [`pragmatic-spec-build`](skills/pragmatic-spec-build/SKILL.md)**: a small change with no spec, such as a bug fix, can be built from a short spec (`Mode: Light`) when it stays in one module, needs at most three acceptance criteria, changes no public interface, data schema, integration or dependency, and meets no declared gate. The light spec is approved only by a person confirming its criteria; the checkpoint, review and `pragmatic-spec-check` gate are unchanged. `pragmatic-spec-validate` and `pragmatic-spec-check` read light specs against their own sections. Called directly, `--lean` asks for the Light Path and `--full` skips it; `pragmatic-spec-create` takes the same pair for its interview depth. **Behavior change:** the default `bugfix` route now runs `pragmatic-debug → pragmatic-spec-build → pragmatic-spec-check → pragmatic-pr-review`.
- **SessionStart hook**: reports when `docs/ai-sdlc-factory.yaml` is present.
- **Evidence and limits**: new behavior cases `build-factory-gate`, `build-yaml-only-gate`, `deliver-autonomous-gate`, `deliver-yaml-only-gate`, `score-blocked-task`, `build-light-eligible` and `build-light-ineligible`, run twice each; the light-path case was also run on the previous skill, which refused it. The cases stop at confirmation points, so they do not exercise writing the `### Scores` row, writing a light spec or the build after it, or `pragmatic-factory-create` end to end. No real failing session is behind these changes; the maintainer waived that evidence.

## v0.20.0 (2026-11-22)

### AI-SDLC Workflows for Pull Request Review and Debugging

- The plugin now covers AI-SDLC workflows beyond spec-driven delivery. The README, `pragmatic-howto`, and skill map include the new entry points and how they connect to spec and architecture conformance.
- [`pragmatic-pr-review`](skills/pragmatic-pr-review/SKILL.md) reviews the current GitHub PR revision, engineering design, security evidence, and required checks. [`pragmatic-debug`](skills/pragmatic-debug/SKILL.md) starts from a free-text symptom or existing evidence and reports how to verify a correction. Both ship in the standard installation and carry their own instructions.

## v0.19.0 (2026-10-31)

### Convergence Loop, Cross-Artifact Validation, Decision Trail, and Complexity Budget

Four additions to the spec lifecycle, found by comparing this plugin with another spec tool, plus a build review-loop extension and the OpenCode adapter first described under v0.18.0 (prepared but never tagged, so it ships here). No new top-level skills.

- **Convergence loop (`pragmatic-spec-check`, `pragmatic-spec-build`)**: each Recommended Action carries a finding ID `C-<n>` and a gap type (`missing`, `partial`, `contradicts`, `unrequested`, `unverified`); `pragmatic-spec-check` stays read-only. After a FAIL or WARN, `pragmatic-spec-build` turns `[code]` findings into new Build Log rows sourced to the check round (`spec-check round N C-n (<gap type>)`), never rewrites existing rows, sends `[pragmatic-spec-update]` and ambiguous `unrequested` findings to the user as decisions, and stops after three rounds without PASS.
- **Cross-artifact validation (`pragmatic-spec-validate`)**: **Constitution alignment** and **Architecture alignment** run by default. An undocumented contradiction with the constitution or the covering arch spec is FAIL; a documented deviation (the spec names the entry it departs from and gives a reason) is PASS; a missing artifact is N/A. **Behavior change:** specs with an undocumented conflict now fail validation.
- **Decision trail (`pragmatic-spec-create`, `pragmatic-spec-update`)**: a dated `## Clarifications` section after section 9 records each decision the user was asked as `Q → A`, tagged `accepted recommendation: <source>` or `user decision`. `pragmatic-spec-update` shows the entries in its pre-write recap.
- **Complexity budget (`pragmatic-project-constitution`, `-update`, `pragmatic-spec-validate`)**: the constitution interview asks how many new infrastructure components a feature may add and records a section 2 row labeled `Complexity budget`. `pragmatic-spec-validate` then checks **Complexity alignment**: over budget without a documented deviation is FAIL, a justification with neither a measurable figure nor a reference is WARN, a justified deviation is PASS, no budget row is N/A. When there is no budget row and the spec adds two or more new components, a one-line adoption note suggests defining one; it never invents a limit.
- **Build review loop (`pragmatic-spec-build`, `task-reviewer`)**: `### Rulings` and `### Deferred Minors` in the Build Log, a Step 6 pre-flight table of task pairs that share a file or interface, a scoped re-review mode, and one whole-build review before the first `spec-check`.
- **OpenCode adapter**: one plugin for OpenCode 1.x and 2.x registers the skills and injects `pragmatic-howto`; the subagents are not installed there. Verified on OpenCode 2.0.26 with a local path only.
- **Release tooling**: `scripts/release.sh <version> [--dry-run]` tags `origin/main` and publishes the release from the matching section of this file; `scripts/bump-version.sh` is executable.
- **Evidence and limits**: eight new scenarios under `tests/skill-behavior/cases/`, each run on the previous skills and on the new ones, except the control, which only checks that a conforming input stays PASS. They run at confirmation points, so they do not exercise file writes, the three-round cap, or the `pragmatic-spec-create` path, and the WARN rung of the complexity check has no scenario of its own. The evidence is reproduced scenarios and informal user feedback, not incident logs.

## v0.18.0 (2026-10-31)

> Never tagged; shipped as part of v0.19.0.

### OpenCode Adapter

The plugin now installs on OpenCode, alongside Claude Code, Codex, Gemini CLI, Cursor and Antigravity; no new top-level skills.

- **OpenCode plugin (`.opencode/plugins/pragmatic-devx.js`, `index.js`)**: one plugin for OpenCode 1.x and 2.x registers the `skills/` directory with OpenCode's native `skill` tool and injects `pragmatic-howto`, with an OpenCode tool mapping, at session start. `index.js` re-exports it because OpenCode 2.0.4+ loads plugins from a directory, not a file path.
- **Subagents are not installed**: `tdd-implementer`, `task-reviewer` and `fact-finder` are Claude Code definitions, so `pragmatic-spec-build` and the discovery interviews take their no-subagent fallbacks and work in the main session.
- **Verified on OpenCode 2.0.26 with a local path only**: skills appear with the plugin and not without it, and the bootstrap is quoted back by the model. The git install form and OpenCode 1.x are untested.

## v0.17.0 (2026-10-31)

### Vertical Slices, Initiative Fog, Parallel Delivery by Claims, and a Smell Baseline

Four additions to the initiative layer and the build review, found by comparing this plugin with another skills collection; no new top-level skills:

- **Vertical slices, prefactoring and expand–contract (`pragmatic-initiative-create`, `pragmatic-spec-build`)**: each feature in a breakdown must be a vertical slice demonstrable on its own. A behavior-preserving prefactoring feature (or build task, citing the criteria it eases) can come first, and wide mechanical refactors are sequenced expand → migrate in batches → contract.
- **Fog and Out of Scope (`pragmatic-initiative-create`, `pragmatic-initiative-deliver`)**: `Not Yet Specified` now holds in-scope concerns that cannot yet be stated as a feature, and a new `Out of Scope` section records work ruled outside the destination. After each `Checked` feature, delivery proposes graduating fog into new last rows or descoping, applied only with user confirmation.
- **Parallel delivery by feature claims (`pragmatic-initiative-deliver`)**: several sessions can deliver one initiative. Each picks a takeable feature (dependencies all `Checked`, not held by another session) and claims it with an exclusive claim file under the git directory shared by all worktrees of a clone, mirrored in a new `Claimed by` column. One session behaves as before; every gate in the dispatched skills is unchanged. Separate clones are not protected, and abandoned claims are cleared only on the user's instruction.
- **Smell baseline (`task-reviewer`)**: ten code smells assessable from one task's diff are reported as `possible <Smell>`, always Minor, at most three, never blocking approval; repo conventions and spec, domain-name and test-seam findings take precedence.

## v0.16.0 (2026-10-29)

### Observable Spec Verification, Task Provenance, and Behavioral Runner

This release strengthens verification and evidence across the spec lifecycle, making guarantees observable without requiring new top-level skills or lifecycles:

- **Behavioral Test Runner & Multimodel Harness Support (`tests/skill-behavior/`)**: Added a dependency-free test runner and Codex/Claude adapter with 32 unit tests verifying model adherence to skill gates (such as refusing implementation of Draft specs or specs with critical technology TODOs).
- **Separation of Coverage and Runtime Execution (`pragmatic-spec-check`)**: Dimension 1 now separately assesses static coverage (`Coverage`) and runtime test execution (`Execution`). Conformance checks require documented test execution evidence; static inspection alone produces `WARN (NOT_RUN)` and cannot mark a story as done without running tests.
- **Task Provenance and Obligation Coverage (`pragmatic-spec-build`)**: Step 6 now requires a `Sources` column in the Build Log, audits bidirectional obligation coverage, and flags orphan tasks (`[ORPHAN]`) without silent deletion or premature scheduling.
- **Contextual Operational Validation (`pragmatic-spec-validate`)**: Added `Operational characteristics addressed` check to evaluate resilience based on feature context (retry/idempotency for async jobs, concurrency controls for shared state, empty/error states and a11y for UI).
- **Divergence Categorization (`pragmatic-spec-check`)**: Explicitly flags `[contradicts]` (behavior violating requirements or Non-goals, failing the check) and `[unrequested]` (scope added inside the feature without spec origin, generating a warning), protected by a strict feature-scope guard to prevent false positives on legacy code.

## v0.15.1 (2026-10-13)

### Create the Glossary and Context Map from the Code

Reported against v0.15.0: the new `pragmatic-domain-language` skill did not
create `docs/glossary/context-map.md` and the glossary. Reproduced headlessly
on a small project with no `docs/glossary/`:

- `--sync` stopped with "nothing to sync" and pointed at `pragmatic-spec-create`,
  `pragmatic-arch-spec-create` and `pragmatic-reverse-engineer` — skills that
  produce specs. No path created the glossary from code alone.
- A plain "create the glossary and context map from the code" worked only by
  the model improvising: the written Direct Edit flow edits terms one by one
  and never scans code. It drafted contexts and terms and, correctly, wrote
  nothing before confirmation.

Changes to `pragmatic-domain-language`:

- **New flow: Bootstrap from Code.** Proposes one context per source
  directory (generic ones left out; a single-module repo gets one context named
  after the product), scans each with §6, drafts contexts and terms
  (definitions marked inferred, what-it-is rather than field lists, a boundary
  case per term), shows relationships only when the code shows them and never
  deduces a mechanism, says what the code cannot tell, and after confirmation
  creates `context-map.md` and one file per context together, with `Code` and
  `Synced` filled in. It never edits code or specs.
- **`--sync` with no context map bootstraps** instead of stopping. Direct Edit
  hands a "create it from the code" request to the same flow.
- The description gains trigger phrases ("create the glossary from the code",
  "bootstrap the context map"); a `pragmatic-domain-language.bootstrap.txt`
  prompt covers it.

Verified, before/after, with headless `claude -p` runs on a fixture project
(each run once — the model is not deterministic): after the change `--sync`
with no map announces the bootstrap and drafts without writing; a request
with the confirmation given up front creates the map and two glossaries with
`Code` and `Synced` set, and `scripts/glossary-drift.sh` reads them back with
0 findings. Not verified: the interactive confirmation round with a real
reply, repositories with many modules, and single-module repositories.

## v0.15.0 (2026-10-12)

### Domain Language Layer, Test Seam, Invariants, and a PR Draft from the Spec

A comparative review of superpowers v7.0.0 and `mattpocock/skills` 1.3.1
(`domain-modeling`, `codebase-design`, `tdd`, `to-spec`, `to-tickets`,
`wayfinder`, `pr`) found that the plugin had a strong *structure* for
documentation (constitution, arch spec, feature spec, initiative) but no
*language*: nothing defined what "Order", "Customer" or "Cancellation" mean,
which context owns a concept, or what the code should call it. Two specs
could name the same concept differently and no gate would notice, and the
name a build chose for a type was nobody's decision.

#### New skill: `pragmatic-domain-language`

- **`docs/glossary/`** is the home of the project's domain language:
  `context-map.md` (always present — contexts, who **Owns** each concept,
  Relationships, Translations including external systems) plus one
  `<context>.md` per bounded context (term, definition, `_Avoid_` words,
  `_In code_` identifier, resolved ambiguities). Formats and rules live in
  the skill's `references/`; a complete worked example (map plus four
  glossaries) is in its `examples/`.
- **One owner for the procedures.** §1 Locate the Context, §2 Interview
  Checks, §3 Write the Glossary, §4 Validation Checks, §5 Names in Code,
  §6 Scan Code. Thirteen skills keep their own step and completion criterion inline and
  call the Skill tool for the section they need, so a rule changes in one
  place. The skill is model-invoked on purpose: `disable-model-invocation`
  would make it unreachable from other skills.
- **Direct edits** ("rename Account to Customer", "record that Billing owns
  Invoice") run a confirm-then-write flow. It never rewrites specs: it lists
  the specs and arch specs still using an old name and the update skill each
  one needs.
- **Sync from Code** (`--sync [--context <name>]`, the bare word `sync`, or
  "sync the glossary with the code"; the skill declares an `argument-hint`):
  reconciles an existing glossary with the code. The context map gains two
  optional columns: `Code` (paths per context) and `Synced` (the commit at
  which that context was last reconciled — one per context, so syncing one
  context never hides another's changes). `scripts/glossary-drift.sh` —
  read-only, grep-based, usable alone in CI — reports `_In code_` identifiers
  that no longer exist and avoided words used as identifiers, and prints each
  context's sync age. The flow adds new-term candidates from the files changed
  since each context's `Synced` commit (a scan pass moved here from
  `reverse-engineer`, now §6 Scan Code), groups everything for confirmation,
  and accepts both directions per item (the code is right → the glossary
  changes; the glossary is right → a pending rename is recorded). Without
  `--context` it covers every context in the map, asking once for the paths of
  those with no `Code` value. It never edits code or specs. Ownership and
  relationships are not checked yet. The script matches text, so a comment can
  hide a stale name or raise a false avoided word.

#### Where the glossary is used

- **Interviews** (`spec-create` Step 3.5, `arch-spec-create` Step 1.4,
  `spec-update`, `arch-spec-update`, `initiative-create`): avoided words,
  overloaded and vague words, contradictions with the code, a boundary
  scenario per new or disputed term, and an ambiguous context is asked, not
  guessed. Terms are drafted, shown in the recap, and written only after
  confirmation.
- **Validation** (`spec-validate`, `arch-spec-validate`): WARN-only Domain
  Language checks — avoided terms, undefined terms, context-map consistency,
  glossary hygiene; for arch specs also context registered, ownership vs the
  constitution, and communication vs the map's Relationships.
- **Conformance** (`spec-check` Dimension 4, `arch-spec-check` check I): types
  and events use the glossary identifier; a second source of truth for an
  owned concept; a mechanism that disagrees with the map. WARN at most, and a
  term's own `_In code_` is never a finding even if it contains an avoided
  word.
- **Build** (`spec-build` constraint brief item 9, `tdd-implementer`,
  `task-reviewer`, the PR draft): domain names flow into code and tests. A
  concept the glossary lacks is checked against existing terms first and, if
  truly new, reported as a **glossary gap** in the Step 8 summary — the build
  never edits the glossary.
- **Other entry points:** `pragmatic-reverse-engineer` proposes terms from
  code (CONFIRMED / NEW / DIVERGENCE), defaults `_In code_` to the dominant
  identifier and records a pending rename instead of changing code, and its
  report gains a Domain Vocabulary section. `initiative-create` assigns each
  feature one context, names new contexts and relationships, and seeds up to
  eight terms shared by several features (new Step 4.5) so Lean-mode specs do
  not coin competing names; `initiative-deliver` passes the context along.
  `pragmatic-project-constitution` offers to seed the glossary and checks
  ownership rules against the map; `-update` gains an ownership cascade. The
  SessionStart hook lists the glossary contexts.

#### Spec lifecycle changes

- **Test seam.** A `Test seam` row in spec section 5 records the boundary
  tests observe and which dependencies a fake may replace. It becomes
  constraint brief item 8 in `spec-build` and is passed to `tdd-implementer`;
  `task-reviewer` flags tests that reach past it. Source: `tdd` / `to-spec`.
- **Invariants.** Spec section 6.2 gains an Invariants table; each row names
  the acceptance criterion that verifies it. `spec-validate` warns on an
  unverified invariant and `spec-update` keeps the references in step.
- **Three-part ADR filter.** An arch spec records a decision as an ADR only
  when it is hard to reverse, surprising without context, and a real
  trade-off; anything else is stated in the section it governs. The user can
  still force an ADR.
- **PR description draft.** After `spec-check` passes, `spec-build` Step 8
  assembles a pull request body from the spec, the Build Log and the check
  report (format and example in `references/pr-description.md`), following
  the target repo's PR template when one exists. It never opens the PR.

#### Not changed, found on the way

`pragmatic-initiative-status` is `disable-model-invocation: true` while
`pragmatic-initiative-deliver` invokes it — the same reachability problem
described above. Left as is here; it deserves its own change with a
reproduction.

None of this has the incident-based evidence CLAUDE.md's "Skill Changes
Require Evidence" section normally requires — it is proposed from the
comparative review above, not from a reported failed session. Proceeding
without that evidence was at the repo owner's direction, same category as
v0.11.0–v0.14.0. Verified with `tests/skill-triggering/run-all.sh`: every
skill prompt triggers its skill (prompts for `pragmatic-domain-language` were
added, including one for the sync; `run-all.sh` now accepts several prompts
per skill, named `<skill>.<variant>.txt`), the SessionStart hook was run
against four fixture projects, and `glossary-drift.sh` by
`tests/glossary-drift/run.sh` (23 assertions on a throwaway git repo: stale
and avoided identifiers, a term's own identifier winning over an avoided
word, camelCase components, missing path / glossary file / map, per-context
sync ages, an unknown or empty `Synced` commit). That test caught a real bug
in the script's field parsing before it shipped.

Not verified: skills loading `pragmatic-domain-language` mid-step, or running
the sync, in a live session — the trigger tests only confirm each skill fires
on its own prompt, and the script test does not cover the flow around the
script (including how it reads and writes `Synced`).

## v0.14.0 (2026-10-04)

### Independent Per-Task Review, Escalation Ladder, and Parallel Waves in spec-build

A comparative review of superpowers' subagent prompts
(`task-reviewer-prompt.md`, `re-review-prompt.md`,
`dispatching-parallel-agents`) against this plugin's two agents surfaced
three gaps in `pragmatic-spec-build`:

- **Nobody audited the implementer.** `tdd-implementer`'s report (verbatim
  red/green output) was accepted as the evidence a task was done. The only
  independent check was `pragmatic-spec-check` after *every* task — so a
  wrong task 1 was found only after tasks 2–N had been built on it.
- **No protocol for a failing task.** The final gate said "fix and re-run"
  with no bound, no change of approach, and no way to tell a blocking
  finding from one that could be recorded and moved past.
- **Independent tasks ran one at a time.** v0.13.0 added the Depends On
  column, which made independence detectable, but Step 7 still ran
  everything sequentially.

Changes:

- **New agent `task-reviewer`** (`agents/task-reviewer.md`, read-only —
  Read/Grep/Glob/Bash, no Write/Edit). Dispatched by `pragmatic-spec-build`
  after each task. Treats the implementer's report as claims to verify:
  reads the diff, re-runs the test itself, checks spec compliance
  (missing / extra / misunderstood), constraint-brief and security-control
  conformance, and test quality. Returns `APPROVED` or `CHANGES_REQUIRED`
  with findings classified Critical/Important/Minor and
  load-bearing/non-load-bearing, each with `file:line`.
- **Step 7e — independent review gate.** A task is `done` only after
  `task-reviewer` approves (or, without subagent dispatch, after a
  diff-based self-review checklist, flagged as weaker). The former 7e
  (mark complete and commit) is now 7f.
- **Escalation ladder (3 fix rounds).** Rounds 1–2 re-dispatch
  `tdd-implementer` with the reviewer's findings verbatim; round 3 uses a
  fresh implementer on the most capable selectable model. Afterwards each
  remaining finding is adjudicated: any load-bearing one → STOP, task set
  to `blocked` in the Build Log, dependents stay pending, user decides;
  all non-load-bearing → recorded in a `### Parked Findings` table under
  `## Build Log` and surfaced in the Step 8 summary. Nothing is dropped
  silently.
- **Parallel waves.** Step 6 groups tasks into waves — tasks whose
  Depends On are all in earlier waves and whose Target File(s) don't
  overlap (capped at 3) — and the existing confirm gate now shows them.
  Step 7 dispatches a wave's `tdd-implementer`s in one message, then runs
  review and commit per task in Build Log order, then the full test suite
  once per wave. Only active for Interleaved + `Agent` tool; otherwise
  every wave is one task.
- `tdd-implementer` documents how to handle reviewer findings on a fix
  round. `plugin.json` registers the new agent; README tree updated.

`task-reviewer` is a new subagent under CLAUDE.md's `pragmatic-spec-build`
internal-subagent exception: not a standalone skill, not invoked by any
documentation skill. None of this has the incident-based evidence
CLAUDE.md's "Skill Changes Require Evidence" section normally requires —
proposed from a comparative review, not a reported failed session.
Proceeding without it was an explicit call by the repo owner, same
category as v0.11.0–v0.13.0 and PR #61. Verified with
`tests/skill-triggering/run-test.sh` for `pragmatic-spec-build`.

## v0.13.0 (2026-10-01)

### Dependency Edges Between Build Tasks

A comparative review of `mattpocock/skills`' `to-tickets` (breaks a spec into
tracer-bullet tickets, each declaring the tickets that **block** it, then
quizzes the user on whether the granularity and blocking edges are right)
surfaced a gap in the v0.12.0 Build Log: tasks were listed and executed in
spec section 7's order, with no representation of which task actually
depends on which. Section 7 is written for readability (happy path first),
not for build order — a later acceptance criterion can silently depend on
an earlier one's output with nothing checking that the two line up.

Changes to `pragmatic-spec-build`:

- **Step 6 — dependency inference.** For each task, checks whether its
  Given/When/Then text or its interfaces (spec sections 6.1/6.2) rely on
  something another task produces that doesn't exist yet, and records the
  earliest such task(s) as its **Depends On** — grounded in the spec text,
  left blank when nothing is evident, never forced.
- **Step 6 — topological task order.** The task list (and the `## Build Log`
  rows) are now ordered so every task follows everything in its Depends On;
  section 7's order is only the tie-breaker between tasks with no
  dependency relation to each other.
- **Step 6 gate — now also asks about dependencies.** The existing
  stop-and-confirm before Step 7 (added in v0.12.0) now also surfaces the
  inferred dependencies and asks whether any look wrong or any task looks
  independent — mirroring `to-tickets`' own "are the blocking edges
  correct?" quiz.
- **Step 7 — executes in dependency order**, not in the order Step 0.5's
  preferences implied. Step 0.5 still governs how each individual task is
  executed (scaffold-first vs. end-to-end, manual vs. subagent dispatch),
  not the order between tasks.

None of this has the incident-based evidence CLAUDE.md's "Skill Changes
Require Evidence" section normally requires — proposed from a comparative
review of `to-tickets`, not a reported failed session. Proceeding without
that evidence was an explicit call by the repo owner, same category as
v0.11.0, v0.12.0, and PR #61. Verified with
`tests/skill-triggering/run-test.sh` for `pragmatic-spec-build` — PASS
after the edit (no change to the skill's frontmatter description, and the
pre-edit content was already verified PASS as part of the v0.12.0 commit
this builds on).

## v0.12.0 (2026-09-27)

### Self-Review Gate in spec-create, Build Log + Commit Discipline in spec-build

A comparative review of superpowers' `brainstorming` and `writing-plans` skills
surfaced two gaps in the feature-spec lifecycle:

- `pragmatic-spec-create` wrote the spec file and moved straight to a
  one-way "next step" message — no inline self-check of the document it had
  just written, and no explicit invitation for the human to review it before
  treating it as ready for `pragmatic-spec-validate`. `brainstorming` does
  both (a placeholder/consistency self-review, then an explicit "please
  review the spec file" pause) before handing off to `writing-plans`.
- `pragmatic-spec-build` decomposed acceptance criteria into `TodoWrite`
  tasks only — an in-conversation list with no persisted, reviewable record
  and no checkpoint before implementation started. `writing-plans` commits
  a plan file up front and its tasks each end with their own git commit.

Changes:

- **`pragmatic-spec-create` Step 5.5 (new) — Self-Review the Written
  Document.** After Step 5 writes the file, re-reads it for placeholder
  leakage from the template, cross-section consistency, correct
  `[TODO: ...]`/Open-Questions placement, and diagram correctness — fixing
  anything found inline. Step 6's closing message now explicitly invites the
  user to review the file before recommending `pragmatic-spec-validate`,
  instead of only stating the next step.
- **`pragmatic-spec-build` Step 6 — Build Log.** The same task breakdown
  `TodoWrite` tracks is now also persisted as a `## Build Log` table
  appended to the spec file (task → AC → target files → status) — generated
  by this skill, not part of `references/template.md`, so
  `pragmatic-spec-validate` does not check it. The skill now **stops and
  asks the user to confirm the task breakdown and file targets** before
  Step 7 starts implementing — the one checkpoint this lifecycle previously
  had nowhere between an approved spec and code being written.
- **`pragmatic-spec-build` Step 7e — commit per task.** Each task now ends
  with its own commit (files touched by that task only, never a broad
  `git add -A`) and its Build Log row is updated to `done`, mirroring
  `writing-plans`' per-task commit discipline. Step 8's summary now points
  to the Build Log as the persisted record, since `TodoWrite` itself clears
  when the session ends.

None of this has the incident-based evidence CLAUDE.md's "Skill Changes
Require Evidence" section normally requires — proposed from a comparative
review of superpowers, not a reported failed session. Proceeding without
that evidence was an explicit call by the repo owner, following the same
precedent set for the v0.11.0 initiative layer and the v0.9.2
`lean-improvements` PR (#61). Verified with
`tests/skill-triggering/run-test.sh` for both `pragmatic-spec-create` and
`pragmatic-spec-build` — both still trigger correctly before and after each
change.

## v0.11.0 (2026-09-20)

### Initiative Layer — Multi-Feature Breakdown and Delivery

A comparative review of `wayfinder` (a planning skill that charts a map of
decision tickets, then walks it) surfaced a real gap: nothing in this plugin
handled a problem too large for a single feature spec. The only guidance was
`pragmatic-spec-create` Step 2.5 telling the user to run the skill separately
per subsystem — a manual, unmanaged fan-out with no tracked breakdown and no
end-to-end delivery.

This release adds an optional layer above the feature-spec lifecycle,
following the same chart-then-walk split `wayfinder` uses, expressed as
pragmatic document artifacts rather than issue-tracker tickets:

- **`pragmatic-initiative-create`** — charts the path. Decomposes a large
  problem into a dependency-ordered list of features, reusing
  `pragmatic-spec-create` Step 2.5's own over-broad-scope test to decide
  whether architecture work is needed first. Records a one-time
  `autonomous execution: yes/no` setting. Creates no feature spec, arch spec,
  or code — produces only `docs/initiatives/<slug>.md`.
- **`pragmatic-initiative-deliver`** — walks the chart. Dispatches, per
  feature in dependency order, `pragmatic-spec-create` (Lean mode) →
  `pragmatic-spec-validate` → `pragmatic-spec-build` → `pragmatic-spec-check`
  (and `pragmatic-arch-spec-create` first, if named), updating the initiative
  document as the running log. Never bypasses any dispatched skill's own
  gate — the autonomy setting only changes who is allowed to treat a gate's
  conditions as met.
- **`pragmatic-initiative-status`** (internal, `disable-model-invocation: true`)
  — read-only aggregation of Status/`[TODO:]`/Open-Questions across one or
  more documents, used by `-deliver` to decide readiness at each step.
  Never invoked directly.

The initiative layer is deliberately narrower than the feature-spec and
arch-spec lifecycles: no `-validate`/`-update`/`-check` of its own, since
`-deliver` dispatches the existing skills that already have those. CLAUDE.md
documents this restraint explicitly, following the same precedent
`pragmatic-project-constitution` set before its own `-update` was added.

Also: `README.md`'s project-structure tree never listed `agents/` at all
(a pre-existing gap from the `tdd-implementer`/`fact-finder` additions) —
fixed while touching the tree for the three new skill directories. `GEMINI.md`
and `AGENTS.md` updated/re-synced to match.

None of this has the incident-based evidence CLAUDE.md's "Skill Changes
Require Evidence" section normally requires — proposed from a comparative
review of `wayfinder`, not a reported failed session. Proceeding without
that evidence was an explicit call by the repo owner. Verified with
`tests/skill-triggering/run-test.sh` for `pragmatic-initiative-create`,
`pragmatic-initiative-deliver`, and `pragmatic-howto` (regression check,
since its content changed) — all three still trigger correctly.

## v0.10.0 (2026-09-20)

### Fact-Finder Subagent and Sharpened Open Questions

A review of `wayfinder` (a planning skill that separates AFK fact-lookup from
HITL decisions) surfaced a gap already visible once the "Facts vs. decisions"
principle existed (v0.9.1): the interview only knew how to look up facts
*locally* (codebase, constitution, related specs). A fact needing outside
knowledge — a compliance requirement, a third-party API's behavior, a current
best practice — had no resolution path except guessing or punting to the
human as a `[TODO: describe]`.

- **New `fact-finder` subagent** (`agents/fact-finder.md`) — dispatched by
  `pragmatic-spec-create` Step 4 and `pragmatic-arch-spec-create` Step 1.5
  when a question needs external knowledge. Tools are `WebSearch`/`WebFetch`
  only — no filesystem or code access — and it is instructed to report facts
  with sources, never decisions or recommendations; a question that turns out
  to be a decision in disguise gets bounced back to the dispatching skill
  rather than answered.
- **New CLAUDE.md exception** — "internal fact-lookup subagent for discovery
  interviews," separate from and narrower than the existing
  `pragmatic-spec-build` subagent exception. It explicitly forbids process or
  judgment subagents and requires the same before/after evidence discipline
  for any future change to `fact-finder`.
- **Sharpened Section 9/10 (Open Questions).** Both `*-create` templates had
  an "Open Questions" section that no `SKILL.md` ever explained or referenced
  — confirmed by direct inspection, not assumed. It now holds concerns too
  vague to phrase as `[TODO: decide — <options>]` yet, using an explicit test
  ("can you state the question precisely right now?") to keep it from
  absorbing decisions that are already sharp enough to ticket inline. The
  Output Summary steps now list section 9/10 entries separately from
  `[TODO: ...]` items.
- `AGENTS.md` re-synced from `CLAUDE.md` via `scripts/sync-agents.sh` — it had
  drifted since v0.9.1's edit skipped that step.

None of these changes has the incident-based evidence CLAUDE.md's "Skill
Changes Require Evidence" section normally requires — they were proposed from
a comparative review of another skill (`wayfinder`), not a reported failed
session. Proceeding without that evidence, and adding the new governance
exception itself, was an explicit call by the repo owner. Verified with
`tests/skill-triggering/run-test.sh` for both `pragmatic-spec-create` and
`pragmatic-arch-spec-create` after the edits — both still trigger correctly.

## v0.9.2 (2026-09-19)

### Lean Interview Mode and EARS-Style Acceptance Criteria

A comparative review against other open-source spec-driven-development skills
(`tlc-spec-driven`/`tlc-spec-lean` from the `tech-leads-club/agent-skills`
registry) surfaced two adoptable, stack-agnostic patterns for `pragmatic-spec-create`:

- **EARS-style acceptance criteria.** The Given/When/Then criteria in section 7
  now require the Then clause to state the system's obligation with **SHALL**
  ("the system SHALL ...") instead of a soft "should"/"will" — removing
  ambiguity about whether a behavior is mandatory. Updated in both
  `pragmatic-spec-create/SKILL.md` (Step 5) and `references/template.md`.
- **Lean interview mode.** A new Step 0.5 decides, using the same three-tier
  precedence already used for language selection in Step 0 (explicit signal in
  the user's message → inferred from scope evidence → ask only if
  inconclusive), whether to run the full discovery interview or a lean pass.
  Lean mode skips Step 2.5 (Scope Validation) and Step 4.5 (Follow-up Round for
  Dependent Decisions), resolving those via Step 4's existing
  recommendation-priority order instead of asking. Lean mode changes how many
  questions get asked — it never changes what the generated document must
  contain: every template section and every `pragmatic-spec-validate` gate
  still apply in full.

Neither change has the incident-based evidence CLAUDE.md's "Skill Changes
Require Evidence" section normally requires — both were proposed from a
comparative framework review, not a reported failed session. Proceeding
without that evidence was an explicit call by the repo owner for both changes.
Verified with `tests/skill-triggering/run-test.sh pragmatic-spec-create` after
each edit — still triggers correctly.

## v0.9.1 (2026-09-13)

### Naming the Facts-vs-Decisions Principle

The discovery interviews in `pragmatic-arch-spec-create` and `pragmatic-spec-create`
have always scanned the codebase and inherited constitution/spec decisions
*before* asking `AskUserQuestion`, but the plugin never named that ordering as
a standing principle — a comparative review against other interview-style
skills for Claude Code surfaced the gap. CLAUDE.md gains a "Discovered Facts
vs. User Decisions" section documenting the rule (and the required recommendation
priority: constitution → related specs → codebase → stated default); both
skills gain an explicit one-line reminder ahead of their discovery-interview
step. No triggering, guard, or template behavior changes — verified by
re-running `tests/skill-triggering/run-test.sh` for both skills after the edit.

## v0.9.0 (2026-09-04)

### A Security Lens Across the Documentation Lifecycle

Nothing in the constitution, feature-spec, or arch-spec flows forced a security
decision. A feature spec for `GET /resource/{id}` documented authentication but
never per-resource ownership — the textbook IDOR (Insecure Direct Object
Reference) gap — and passed `pragmatic-spec-validate` as long as security was
"at least mentioned"; a faithful build produced `WHERE id = ?` with no ownership
check and every acceptance criterion still passed. The constitution had no home
for the project-wide auth, secrets, and data-handling rules that every spec
should inherit. Arch specs never named where untrusted input crosses into the
trusted core. Reported by plugin users; verified with before/after
reproductions on a `GET /invoices/{id}/pdf` spec and a sample LGPD SaaS
constitution.

This release weaves security through every skill that already exists, rather
than adding a security skill. It landed as eleven one-problem-per-PR changes
(#48–#58); they are grouped by lifecycle stage below.

**Project constitution — `pragmatic-project-constitution` / `-update`** (#49)

- New **Security Baseline** section (document section 3; Cross-Module Rules and
  AI Behavior Guardrails renumber to 4 and 5). The discovery interview asks for
  the authentication model, authorization model, secrets management, data
  classification, and a security baseline reference — each with a recommended
  answer. Follow-up round and consistency check gain security
  dependent-decisions and contradiction shapes; the derived
  `.claude/rules/00-project-constitution.md` gains a **Security Baseline
  Constraints** group.
- `-update` handles constitutions created before the section existed: a
  security-related change means *creating* section 3 and renumbering.

**Feature spec authoring — `pragmatic-spec-create` / `-validate`** (#48, #54)

- The single "Security considerations" bullet in the spec template becomes a
  required **Security** item with five sub-items — untrusted input,
  authentication, authorization, sensitive data, and an abuse case (with a short
  glossary: IDOR, enumeration, replay, injection). Each is handled concretely or
  marked `N/A — <reason>`; for any feature with an endpoint, user data, or
  external input, at least one sub-item must be non-`N/A`.
- When any sub-item is applicable, section 7 must contain a security acceptance
  criterion asserting a *negative* outcome (non-owner → `404`, unauthorized
  role → `403`, malformed input rejected) with an explicit status.
- The Step 2 discovery interview gains a **Security & Abuse** question group
  (who must not do this; the worst a malicious authenticated user could try;
  data sensitivity). When a constitution is loaded, its Security Baseline is
  *inherited* into the section 8 item — stated as "Authentication: platform OIDC
  (from constitution)", not re-decided.
- `pragmatic-spec-validate` "Security considerations addressed" gets real
  FAIL/WARN/PASS conditions instead of "at least mentioned", plus a new
  "Security criteria testable" check and a tighter N/A condition.

**Feature spec build — `pragmatic-spec-build`** (#55)

- The section 8 Security item and the constitution's Security Baseline
  Constraints become **constraint-brief item 7** — the security controls every
  code path must honor (auth check, per-resource ownership check, boundary
  validation, secrets from env, no PII in logs), mandatory even where no
  acceptance criterion names them.
- The `tdd-implementer` subagent is told whether a criterion is a security
  criterion; its red test asserts the *blocked* outcome first, and the brief's
  security controls are part of "minimal", not extra scope.

**Feature spec conformance — `pragmatic-spec-check`** (#53)

- Dimension 2 becomes **Structural & Security-Control Adherence**: it verifies
  each non-`N/A` section 8 Security control against the code (ownership check,
  input validation, log redaction + env-read for secrets).
- A FAIL on a security criterion is always a `[code]` action, blocks "done", is
  never downgraded to WARN, and is named explicitly in Recommended Actions.
  Secret values found during the scan are never reproduced — file and line only.

**Architecture specs — `pragmatic-arch-spec-create` / `-validate` / `-update`** (#50, #51, #57)

- New **section 4.3 — Trust Boundaries & Attack Surface**, *conditional*: the
  model assesses whether the architecture spans more than one trust level. If
  not — an internal library, a single-trust batch job — it says so in one
  sentence and moves on. Section 4.2 gains an optional **Trust level** column;
  section 9 gains a **Security** row; ADR guidance asks for the STRIDE category
  a decision opens or closes.
- `pragmatic-arch-spec-create` now has a **Pre-condition 0 — Check for Project
  Constitution** (it previously never read the constitution at all, unlike
  `pragmatic-spec-create`); the Security Baseline answers the 4.3 applicability
  test.
- `pragmatic-arch-spec-validate` gains "Trust boundaries addressed"
  (single-trust-domain is a valid PASS) and "No unguarded path to the trusted
  core".
- `pragmatic-arch-spec-update` (and `pragmatic-spec-update`) treat **security as
  a cascade category**: a change to an endpoint, an auth check, an inbound entry
  point, or where classified data is stored puts the section 8 Security item /
  section 4.3 + section 9 Security row in scope even when unnamed.

**Architecture conformance — `pragmatic-arch-spec-check`** (#52)

- New **check H — Trust Boundary Conformance**, skipped when section 4.3 states
  a single trust domain. Otherwise: each declared boundary control is applied on
  the untrusted side before the trusted core; no code path reaches the core
  while skipping validation/authorization; a **secrets-hygiene** grep for
  hardcoded credentials; network entry points in code that are absent from the
  4.3 attack surface. Static-only, and hardcoded-secret findings cite file and
  line, never the value.

**Reverse engineering — `pragmatic-reverse-engineer`** (#56)

- A **Security Observations** scan pass tags **SECURITY-GAP** findings in legacy
  code — missing ownership/tenant check, hardcoded secret, unauthenticated entry
  point, unparameterized untrusted input, sensitive data in logs. Never silently
  corrected: surfaced for the user to confirm as intentional or record as a
  `[TODO]` in the spec's Security item / the arch spec's attack surface.

**Guide — `pragmatic-howto`** (#58)

- New **"Security Across the Lifecycle"** section mapping each stage to where
  security shows up, plus per-skill security bullets in the skill map.

No skill `description`/trigger changed in this release, so
`tests/skill-triggering/prompts/` behavior is unaffected; the triggering tests
for every affected skill were run before and after and still PASS. All platform
adapters (`.codex-plugin`, `.cursor-plugin`, `GEMINI.md`) point at the same
skill sources, so the change applies uniformly.

## v0.8.0 (2026-08-25)

### Structured Interviews Across All Six Create/Update Skills

Every create/update skill in the constitution, spec, and arch-spec lifecycles
(`pragmatic-project-constitution[-update]`, `pragmatic-spec-create[-update]`,
`pragmatic-arch-spec-create[-update]`) asked technology and ADR questions as
flat, single-round menus with no recommended default, so any dependent
sub-decision unlocked by an answer (e.g. picking a queue, then needing FIFO
vs. standard) had nowhere to go but a `[TODO: decide]` item — one that
`pragmatic-spec-validate` / `pragmatic-arch-spec-validate` would then report
as a FAIL/WARN. Found via structural comparison against the `grilling`
skill's design-tree/frontier interview model (a recommended answer per
question, and rounds that reopen based on prior answers).

- **Recommended answers (`➡️`)** — every question with a concrete option
  list now carries a recommendation, derived in priority order from the
  project constitution or existing specs, the codebase scan, then a stated
  pragmatic default.
- **Follow-up rounds for dependent decisions** — a new round after each main
  interview step asks dependent sub-decisions on the spot (queue type, token
  lifetime, retry policy, compliance controls, dependency-table updates,
  etc.) instead of deferring them to a TODO.
- **Final Consistency Check** — a new step right before each document is
  written recaps every decision confirmed so far, scans a short table of
  known contradiction shapes specific to that document type, and requires
  explicit user confirmation before proceeding. `-update` skills also check
  the proposed change against the existing, untouched document content, not
  just the current session's answers. Scoped to contradiction, not
  completeness, so it does not duplicate `pragmatic-spec-validate` /
  `pragmatic-arch-spec-validate`.
- **`pragmatic-spec-build`** — the Step 0.5 execution-preference menu (test
  strategy, scaffold order) also gained a recommendation, keyed on whether
  the harness supports subagent dispatch.

No skill `description`/trigger changed in this release, so
`tests/skill-triggering/prompts/` behavior is unaffected. All platform
adapters (`.codex-plugin`, `.cursor-plugin`, `GEMINI.md`) point at the same
`./skills/` directory, so the change applies uniformly without any
per-platform sync step.

## v0.7.0 (2026-08-15)

### New Skill — `pragmatic-reverse-engineer`

Adds a 13th skill that generates a feature spec or architecture spec by
scanning existing, undocumented code, instead of interviewing a human about
something not yet built. It never creates or owns documents in
`docs/specs/` or `docs/arch/` itself — it discovers, tags findings
CONFIRMED (observable in code) or INFERRED (a guess about intent), and
hands off to the existing `pragmatic-spec-create` / `pragmatic-arch-spec-create`
skills, which run their normal constitution check and existing-file guard
unmodified. Its only edit to the resulting document is a `## Provenance`
append; it owns one file of its own, a session report at
`docs/reverse-engineering/<session-slug>-<date>.report.md`.

Always asks Architecture / Feature / Both before scanning — never inferred
from wording, since it decides both the template and the downstream skill.
When more than one target is found (e.g. repo-wide candidate discovery with
no target named), each is scanned and handed off sequentially, one at a
time, so the downstream interview never gets diluted by findings from other
targets.

Wired into `pragmatic-howto` (bootstrap skill map and quick-decision
table), `GEMINI.md`, and `tests/skill-triggering/prompts/`.

## v0.6.1 (2026-07-17)

### Fixes

- **Plugin failed to install** — `.claude-plugin/plugin.json` declared `"agents"`
  as a directory string; the schema requires an array of explicit `.md` file
  paths. Fixed to `["./agents/tdd-implementer.md"]`.
- **Plugin failed to load** — `plugin.json` also declared `"hooks":
  "./hooks/hooks.json"`, duplicating the file the loader already auto-loads by
  convention, which made every install fail with "Duplicate hooks file
  detected". Removed the redundant declaration.
- **10 of 12 `SKILL.md` files reported as missing frontmatter** — each file
  actually had correct frontmatter, but started with a UTF-8 BOM before the
  opening `---`, so the parser's literal-prefix check never matched. Stripped
  the BOM; no frontmatter content changed.

### Cross-Tool Rule Sync — Canonical File Redesign

`cross-tool-rules-sync.md` now writes a canonical `.agents/rules/<slug>.md`
file first, with `.claude/rules/<slug>.md` and `.windsurf/rules/<slug>.md` as
symlinks to it, instead of duplicating full content into every destination.
`GEMINI.md`, `AGENTS.md`, and `.github/copilot-instructions.md` still get a
full-body copy (no reliable import mechanism confirmed for any of them —
`@path` resolution was tested and disconfirmed for Antigravity's `GEMINI.md`
handling). `.cursor/rules/<slug>.mdc` now uses an `@import` line instead of a
full copy.

`pragmatic-project-constitution` and `pragmatic-project-constitution-update`
are now wired to this shared procedure — previously only
`pragmatic-arch-spec-validate` used it, and the constitution skills wrote
`.claude/rules/00-project-constitution.md` directly. A new
`claude_rules_filename` input lets a caller override the symlink's filename
independently of `<slug>.md`, so the constitution's `00-` load-order prefix is
preserved. `pragmatic-arch-spec-validate` also had a stale direct-write
instruction for `.claude/rules/<spec-name>-arch.md` left over from before this
procedure existed, conflicting with the procedure's own symlink step; removed.

## v0.6.0 (2026-07-09)

### Cross-Tool Rule Generation

`pragmatic-project-constitution`, `pragmatic-project-constitution-update`, and
`pragmatic-arch-spec-validate` now sync generated rules beyond
`.claude/rules/` so they are respected in other agentic IDEs, not just Claude
Code:

- **`AGENTS.md`** — read natively by Codex CLI and Antigravity (v1.20.3+), and
  used as fallback context by most other agentic tools
- **`.cursor/rules/<slug>.mdc`** — Cursor, with `alwaysApply`/`globs` frontmatter
- **`.windsurf/rules/<slug>.md`** — Windsurf
- **`.github/copilot-instructions.md`** — GitHub Copilot
- **`GEMINI.md`** — synced only when the project already has one, since it
  overrides `AGENTS.md` for Gemini-family tools when present

`.claude/rules/<slug>.md` generation is unchanged. See
`skills/pragmatic-project-constitution/references/cross-tool-rules-sync.md`
for the shared procedure.

## v0.4.0 (2026-06-13)

### Multi-Platform Support

Plugin now works across four AI development environments:

- **Codex CLI** — `.codex-plugin/plugin.json` with full `interface` block (displayName, shortDescription, longDescription, capabilities, defaultPrompt)
- **Cursor** — `.cursor-plugin/plugin.json` with cursor-specific hooks registration
- **Gemini CLI** — `GEMINI.md` (auto-loaded at session start via `@` references) + `gemini-extension.json`
- **Claude Code** — `.claude-plugin/plugin.json` updated with full metadata fields (`version`, `homepage`, `repository`, `license`, `keywords`, `skills`, `hooks`)

All platform adapters point to the same `./skills/` directory — no content duplication.

### Bootstrap Skill: pragmatic-howto

New skill that establishes the document hierarchy and maps every skill to its purpose and trigger.

Serves as the entry point for new sessions: Claude loads the full lifecycle map (constitution → arch spec → feature spec) and quick-decision table before responding to any spec-related request.

Includes `references/skill-map.md` with full per-skill reference (purpose, output paths, pre-conditions, guards) loaded on demand.

### SessionStart Hook

Automatic project state injection at session start. The hook:

- Detects whether pragmatic documentation exists in the current project (`docs/constitution.md`, `docs/specs/`, `docs/arch/`)
- If found, injects a `<pragmatic-project-context>` summary listing the constitution status and all known spec files
- If not found, outputs nothing — fully silent in projects that don't use pragmatic docs

Designed to coexist with superpowers and other plugins without conflict:
- Uses its own `<pragmatic-project-context>` tag (not `<EXTREMELY_IMPORTANT>`)
- Injects project state only, never workflow instructions
- Supports Claude Code, Cursor, Copilot CLI, and Gemini platform formats via environment variable detection

### Skill-Triggering Test Suite

New `tests/skill-triggering/` directory with:

- `run-test.sh` — runs a single skill test: invokes `claude -p` with a natural language prompt and verifies the expected skill was triggered via the Skill tool
- `run-all.sh` — runs all prompts and reports pass/fail summary
- `prompts/` — 11 `.txt` files, one per skill, each containing a realistic user message that should trigger that skill without explicitly naming it

Tests require the Claude Code CLI and are run with `--plugin-dir` pointing to the repo root.

### .claude-plugin/plugin.json

Enriched with `version`, `homepage`, `repository`, `license`, `keywords`, `skills`, and `hooks` fields to match the completeness of the new platform adapters.

---

## v0.3.0 (2026-05-01)

### Skills

Initial release of the pragmatic-devx skill set:

**Feature Spec Lifecycle**
- `pragmatic-spec-create` — create a spec from scratch
- `pragmatic-spec-validate` — quality review of an existing spec
- `pragmatic-spec-update` — apply changes with version tracking
- `pragmatic-spec-build` — implement from an approved spec
- `pragmatic-spec-check` — verify implementation matches spec

**Architecture Spec Lifecycle**
- `pragmatic-arch-spec-create` — create an architecture spec (system / module / layer / integration)
- `pragmatic-arch-spec-validate` — quality review of an existing arch spec
- `pragmatic-arch-spec-update` — apply ADRs and boundary changes
- `pragmatic-arch-spec-check` — verify codebase conforms to architecture decisions

**Governance**
- `pragmatic-project-constitution` — create a project-wide governance document

All skills follow a consistent pre-condition check pattern: verify constitution exists before any spec work; guard against replacing existing documents without explicit confirmation; enforce status transitions (Draft → Review → Approved).
