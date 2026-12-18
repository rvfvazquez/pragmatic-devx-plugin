# Initiative: Billing

**Status:** Charted
**Created:** 2026-11-02
**Version:** 1.0

## Destination

Monthly invoicing for Brazilian customers

## Notes

autonomous execution: no

## Architecture

None needed — a single invoicing module.

## Domain Language

**Contexts touched:** no glossary yet
**New contexts:** none
**New relationships:** none
**Shared terms seeded:** not seeded — no glossary yet

## Features

Ordered by dependency — a feature never appears above one it depends on.

| # | Feature | Context | Depends on | Spec | Status | Build | Claimed by |
|---|---|---|---|---|---|---|---|
| 1 | Monthly invoice generation | billing | — | not created yet | Not started | Not started | — |

### 1. Monthly invoice generation

Generate one invoice per customer each month, in BRL.

## Out of Scope

- Multi-currency invoicing — no customer outside Brazil; revisit when the first foreign contract is signed.

## Decisions So Far

- Invoices are issued in BRL only.
