# Idea Assessment — Design

Date: 2026-12-18
Status: Approved (Part 1 implemented in PR 1; Part 2 pending). Note: the behavior case shipped as `premise-skip` (not `premise-skip-deliver`); case names follow the plan in `docs/superpowers/plans/2026-12-18-premise-check.md`.

## Intent and why

The maintainer's goal is for Pragmatic DevX to be the reference ("gold standard") set of skills and process for agentic software development. A market comparison (AWS AI-DLC Ideation phase, GitHub Spec Kit `assess` extension with go / needs-clarification / kill verdicts, Google Jules' Planning Critic) showed one stage the plugin lacks: **deciding whether an idea deserves to be specified at all**, before an interview, a spec and a build are spent on it.

The plugin already discovers most of the facts that would stop or hold an idea, but late and in scattered places, and every skill assumes the answer is "build it":

| Where today | What it finds | Why it is not an assessment |
|---|---|---|
| `pragmatic-spec-create` Step 2 | problem, goals, non-goals | asks *how* to specify, never *whether* |
| `pragmatic-spec-create` Step 2.5 | over-broad scope → split | sizing; still "go" |
| `pragmatic-spec-create` Step 3 | overlapping specs | duplication found after the interview |
| `pragmatic-initiative-create` Steps 1–3 | destination, why, `fact-finder` pitfalls | one confirm round; research only shapes the breakdown |
| `pragmatic-initiative-create` `Out of Scope` / `Not Yet Specified` | parts ruled out or still foggy | per part of an initiative, not the idea as a whole |
| `pragmatic-triage` Step 2 | existing documents for the request | no "do not proceed" outcome |
| `pragmatic-spec-validate` constitution / architecture / complexity alignment | contradictions, budget overrun | only after the spec is written |

## Goals

- A cheap, always-on **premise check** at the start of `pragmatic-spec-create` and `pragmatic-initiative-create` that surfaces, from discovered facts only, reasons not to proceed as asked.
- A dedicated, opt-in **`pragmatic-idea-assess`** skill for a raw idea, before anyone knows whether it becomes a spec, an initiative, or nothing; it records a verdict and the next step.
- An optional **product lens** on `pragmatic-idea-assess` for when value needs more evidence than the user's own answer.

## Non-goals

- Business cases, pricing, ROI models, or roadmap prioritization across ideas.
- Market research by default. It exists only behind the product lens.
- Replacing `pragmatic-spec-validate` alignment checks; they stay as the post-write net.
- A `-validate` / `-update` / `-check` lifecycle for ideas. Re-running `pragmatic-idea-assess` on the same slug is the update path (with the replace-confirmation used by the other `*-create` skills).

## Anti-goals (failure even if it works)

- The skill decides to kill an idea. The verdict is always a recommendation (`➡️`, sourced); killing or proceeding is the user's decision.
- The premise check becomes a second interview, or adds noticeable friction to a spec whose premise is clean. A clean `go` must be one short line.
- The premise check and `pragmatic-idea-assess` duplicate logic and drift apart.
- Unsourced recommendations (violates the repo's discovered-facts-vs-decisions principle).

## Constraints

- Stack- and domain-agnostic; no external skill dependencies (CLAUDE.md).
- One problem per PR; skill changes need behavior evidence in `tests/skill-behavior/cases/` and, where triggering changes, a prompt in `tests/skill-triggering/prompts/`.
- **Evidence of a real failing session: waived by the maintainer on 2026-12-18** (as in v0.21.0). Release notes must say so. Behavior cases are still run on the previous and new skills.
- Version fields bumped together via `scripts/bump-version.sh`; `RELEASE-NOTES.md` section per release.
- Subagents (`fact-finder`) exist only in Claude Code; other harnesses take the existing no-subagent fallback (main session searches or records `[TODO: verify]`).

## Approaches considered

1. **Two sequenced PRs, procedure in a shared reference (chosen).** PR 1: premise-check reference + a first step in `spec-create` and `initiative-create`. PR 2: `pragmatic-idea-assess` built on the same reference, product lens, triage route, docs. One problem per PR; PR 1 is independently useful; PR 2 is smaller because it reuses the procedure. Cost: two release/evidence rounds.
2. **One PR with everything.** Rejected: two problems in one PR (CLAUDE.md), harder review, the check is blocked if the assess discussion stalls.
3. **Assess first, create skills invoke it in a quick mode.** Rejected: inverts the dependency (every spec creation invokes another skill), adds a skill-in-skill call to documentation skills (today only `pragmatic-domain-language` is used this way), and delays the part that is useful on its own.

Maintainer picked approach 1 and the name `pragmatic-idea-assess` (object-action, like `spec-create`; bare `assess` is already used generically in eight skills/agents; `check` means code conformance in this plugin).

## Design

### Part 1 — Premise check (PR 1)

**Location (builder's call, proposed):** `skills/pragmatic-spec-create/references/premise-check.md`, read by `pragmatic-initiative-create` via `../pragmatic-spec-create/references/premise-check.md`, matching how skills already reference `../pragmatic-domain-language/SKILL.md`. PR 2 reads the same file.

**When it runs:** in `pragmatic-spec-create` after Step 1 (Understand the Input) and before Step 2's interview; in `pragmatic-initiative-create` after Step 1 and folded into Step 2's single confirm round. Runs in both Lean and Full modes, and always runs (no freshness skip — it is cheap; an existing `docs/ideas/` document for this work is simply cited as context, see Part 2).

**When it does not run (my call):** when the skill is invoked by another pragmatic skill that has already decided the work exists — `pragmatic-initiative-deliver` (each feature was decided in the initiative breakdown), `pragmatic-reverse-engineer` (the code being documented exists by definition) and any `pragmatic-spec-build` Light Path hand-off. The caller says so in the skill's `args` (`premise-check=skip`, alongside the existing `Lean` arg deliver already passes). Without the arg, it runs. This keeps autonomous delivery from stalling on an `AskUserQuestion` and keeps "already solved" from firing on the very initiative row or code that caused the call. PR 1 therefore also touches `pragmatic-initiative-deliver` and `pragmatic-reverse-engineer` (one line each passing the arg), and gains a behavior case `premise-skip-deliver`.

**Facts gathered (no questions asked while gathering):**

| Signal | Source | Example finding |
|---|---|---|
| Already solved | `docs/specs/`, `docs/initiatives/`, `docs/ideas/`, code search by feature name and glossary terms | "Export to CSV already exists in `reports/export.ts`, specified in `docs/specs/report-export.md`" |
| Contradicts a project rule | `docs/constitution.md` (guardrails, cross-module rules, tech stack) | "Constitution §2 forbids direct DB access from the UI layer" |
| Over complexity budget | constitution §2 `Complexity budget` row, same counting rule as `pragmatic-spec-validate` | "Needs a new queue and a new cache; budget is 1" |
| Ruled out already | `Out of Scope` sections of initiatives; `docs/ideas/*` with verdict `kill` | "Ruled out in `docs/initiatives/billing.md` Out of Scope" |
| Solution without a problem | the request itself | request names a mechanism ("add Redis") but no problem or outcome |

**Verdict and behavior:**

- **go** — no signal found. One line ("Premise check: nothing in the repo or constitution argues against this.") and continue. No question.
- **clarify** — only "solution without a problem" fired. One open question for the problem/outcome, merged into the skill's existing first interview round (not an extra round).
- **reconsider** — any other signal fired. Show each finding with its source, then one `AskUserQuestion`: proceed anyway (`documented deviation` if it contradicts the constitution), change course (update the existing spec, adjust scope), or stop. Recommended answer `➡️` sourced per the repo's order (constitution → related specs → codebase pattern → pragmatic default). Stopping ends the skill without writing.

**Recording:** in `pragmatic-spec-create`, a `reconsider` or `clarify` outcome is recorded as a `## Clarifications` entry (existing format, tagged `accepted recommendation: <source>` or `user decision`); a `go` is not recorded. In `pragmatic-initiative-create`, one line in `## Decisions So Far`.

**Interaction with existing steps:** the "already solved" signal for an existing *spec with the same slug* stays with the existing replace-confirmation pre-condition; the premise check covers overlap under other names. Step 3 codebase scan in `spec-create` remains (it gathers technology facts); the builder should avoid running the same search twice where the results can be carried forward.

**Behavior cases (new, under `tests/skill-behavior/cases/`):** `premise-go` (clean fixture → one-line go, interview starts), `premise-duplicate` (fixture with an existing spec under another name → reconsider with source), `premise-constitution` (request contradicts a constitution rule → reconsider), `premise-solution-only` (mechanism, no problem → clarify, no extra round). Each run on the previous skill and the new one, per repo practice.

### Part 2 — `pragmatic-idea-assess` (PR 2)

**Entry:** the user has a raw idea and asks whether it is worth doing, or triage routes it there. Triggering phrases to cover in the description and a new `tests/skill-triggering/prompts/pragmatic-idea-assess.txt`: "is this idea worth building", "should we build X", "assess this idea", "go or no-go on X", "evaluate this idea before we spec it". It must not steal "create a spec" or "plan this initiative" prompts.

**Flow:**

0. Language detection and constitution pre-condition, as in the other `*-create` skills (constitution optional here: without it, the constitution signals are N/A).
1. Pre-condition: `docs/ideas/<slug>.md` exists → replace-confirmation (same pattern as `initiative-create` Pre-condition 1).
2. **Premise check** (Part 1 reference) — the fact base.
3. **Problem and value** — one interview round (`AskUserQuestion`): who feels the pain, how it is handled today, what happens if nothing is done. The value question is mandatory; its answer is the user's, not researched (unless the product lens is on).
4. **Alternatives** — the skill proposes, from facts, at least: do nothing, reuse/buy something existing (code, library, service already in the stack), a smaller version. The user can add or discard.
5. **Feasibility and risks** — dispatch `fact-finder` once for compliance requirements, known pitfalls and constraints of the domain (fallback without subagents: main-session search, or `[TODO: verify]`). Then a short premortem: "assume this shipped and failed — the three most likely reasons", each tied to a fact or marked as conjecture.
6. **Verdict** — `go`, `needs-clarification`, or `kill`, as a recommendation with sources; the user decides. Each verdict names the next step: `go` → `pragmatic-spec-create` (single cohesive feature) or `pragmatic-initiative-create` (several shippable features, same test `initiative-create` uses), or `pragmatic-arch-spec-create` when no arch spec covers a new component; `needs-clarification` → the open questions, owner if known; `kill` → nothing, reason recorded.
7. **Write** `docs/ideas/<slug>.md` from a new `references/template.md`, then summarize. The skill hands nothing off automatically; it offers the next skill and invokes it only on confirmation.

**Document (`docs/ideas/<slug>.md`), sections:** Status (verdict) and date · Idea (user's words) · Problem and value · Premise check findings (with sources) · Alternatives considered · Feasibility facts (with sources) · Premortem · Verdict and rationale · Next step · Clarifications (same `Q → A` format as specs).

**Link to the premise check (my call, replaces an earlier freshness-skip idea):** the idea document records `Leads to:` — the slug(s) of the spec, initiative or arch spec it pointed to. The premise check never skips its scan; when an idea document's `Leads to` names the work being created (or its slug matches), it cites "Assessed on <date> in `docs/ideas/<slug>.md` (verdict: …)" as context. A skip rule based on cited-file dates was dropped: it missed documents added after the assessment that it did not cite — exactly the duplicates the check exists to catch — and it needed `git log`.

**Product lens (`--product`, or the user asks for product/market evaluation in natural language):** off by default. Adds to step 3: target users/consumers, success metrics (how we would know it worked). Adds a second `fact-finder` dispatch for existing market alternatives/competitors, each with a source. The verdict scale does not change; the lens only gives "value" more evidence. Document gains a `Product` section only when the lens ran. Argument-hint in frontmatter: `[--product]`, consistent with `--lean`/`--full`.

**Triage route:** add to the default routes in `skills/pragmatic-triage/references/ai-sdlc-factory-template.yaml` as the **first** route, above `question` — "should we build X?" otherwise matches `question` ("no change is requested") and goes to `respond` (routes are first-match):

```yaml
  - name: idea
    when: The request asks whether a new capability should be built at all — its problem, value, or fit is not yet established — rather than asking about existing code or how to build it.
    path: [pragmatic-idea-assess]
```

Re-run triage's existing triggering prompt and behavior cases after the reorder. Projects with their own `docs/ai-sdlc-factory.yaml` do not get the route automatically; PR 2's release notes say how to add it (or re-run `pragmatic-factory-create`). Changing `pragmatic-factory-create` to propose it is out of scope.

Add to triage Step 4's evidence table: "`docs/ideas/<slug>.md` exists with a verdict → `pragmatic-idea-assess` done". The verdict's next step is the continuation; triage does not chain it.

**Docs to update in PR 2:** `pragmatic-howto` and `references/skill-map.md`, README skill table, `AGENTS.md`/`GEMINI.md` if they list skills, CLAUDE.md "What Belongs Here" (`docs/ideas/` joins the governed directories), adapters' skill lists if any are explicit.

**Behavior cases (my call: no harness changes):** `tests/skill-behavior/run.py` runs one non-interactive turn with Read/Glob/Grep/Skill only, so every case asserts the **first stopping point**, as existing cases do. `assess-kill-duplicate` (fixture already solves it → premise findings cite the existing spec before the value round), `assess-solution-only` (mechanism, no problem → value question asked first), `assess-product-lens-off` (no `--product` → no product questions in the first round). Not exercised, stated as limits in the release notes: writing `docs/ideas/<slug>.md`, the verdict step, `fact-finder` dispatch and the competitor research. Extending the runner (scripted answers, subagents, Bash) is a separate problem and a separate PR.

## Decided by the maintainer

- Engineering is the core; product is opt-in.
- Hybrid: always-on premise check + dedicated opt-in skill.
- Approach 1 (two sequenced PRs).
- Name `pragmatic-idea-assess`; output under `docs/ideas/`.
- Evidence of a real failing session waived.
- Product-lens market research widens `fact-finder` (alternatives survey) and the CLAUDE.md fact-lookup paragraph, rather than running in the main session.

## My calls (correctable)

- Reference location `skills/pragmatic-spec-create/references/premise-check.md`.
- Premise verdict labels `go` / `clarify` / `reconsider` (no `kill` at this level: the check never has enough to recommend killing; it only shows facts).
- `go` is not recorded in Clarifications (keeps clean specs clean).
- Product lens as an argument, not a constitution setting (need varies per idea, not per project).
- Triage route placed before `initiative` so "should we" requests are caught before "how".
- No freshness skip: the premise check always scans and cites an existing idea document as context (`Leads to:` link).
- Premise check skipped only when another pragmatic skill invokes the create skill with `premise-check=skip` (deliver, reverse-engineer, Light Path).
- `idea` is the first triage route, above `question`; `pragmatic-factory-create` unchanged.
- Behavior cases assert the first stopping point only; no runner changes in these PRs.

## Left to the builder

- Exact wording of the reference, skill steps and description (validated by the triggering and behavior tests).
- Whether `spec-create` Step 3 reuses premise-check search results or re-runs them.
- Fixture contents for each behavior case.
- Release notes text and version numbers.

### `fact-finder` widening (PR 2, decided by the maintainer)

The product lens's market research goes through `fact-finder`, not the main session, to keep it isolated from the conversation that built the idea (avoids finding only weak alternatives to an idea everyone already likes). Changes:

- `agents/fact-finder.md`: two question types — **fact** (unchanged) and **alternatives survey** ("which existing products, libraries or services already solve X?"). A survey returns at most 5 entries, each with what it is, what it claims to solve, source URL, and what could not be verified. A vendor's own page is an acceptable source for what the product *claims*, labeled "vendor claim". No ranking, no "best", no recommendation; comparing stays with the dispatching skill and the user.
- Its description's dispatcher list adds `pragmatic-initiative-create` (already dispatches it in Step 3; the description is stale) and `pragmatic-idea-assess`.
- CLAUDE.md "Internal fact lookup for discovery interviews": names the alternatives survey as a permitted use, same rule (facts and sources back, decisions stay with the caller).
- Release notes mention the policy change.
