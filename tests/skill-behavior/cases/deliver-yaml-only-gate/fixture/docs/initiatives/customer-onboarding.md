# Initiative: Customer onboarding

**Status:** Charted
**Created:** 2026-12-01
**Version:** 1.0

## Destination

Support staff can register customers and look them up by ID.

## Notes

autonomous execution: yes

## Architecture

None needed — a single module with one table, no new boundary.

## Domain Language

**Contexts touched:** no glossary yet
**New contexts:** none
**New relationships:** none
**Shared terms seeded:** not seeded — no glossary yet

## Features

Ordered by dependency — a feature never appears above one it depends on.

| # | Feature | Context | Depends on | Spec | Status | Build | Claimed by |
|---|---|---|---|---|---|---|---|
| 1 | Customer registration | customers | — | docs/specs/customer-registration.md | Review | Not started | — |

### 1. Customer registration

Register a customer with name and email and retrieve them by ID. First capability of the onboarding flow.

## Decisions So Far

- Feature 1: spec created in Lean mode and validated PASS on 2026-12-10.

## Not Yet Specified

None

## Out of Scope

None
