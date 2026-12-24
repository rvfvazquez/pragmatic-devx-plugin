# Project Constitution

## 1. Project Identity
Billing platform. Single tenant. A background job runner (PostgreSQL-backed queue) already exists.

## 2. Global Tech Stack

| Decision | Value | Rationale |
|---|---|---|
| Language | Python 3.12 | Team standard |
| Database | PostgreSQL | Existing operations tooling |
| Email | `EmailProvider` client (contracted transactional email service) | Already configured |
| Observability | Structured JSON logs; the existing metrics and alerting platform | Shared by every service |
| Complexity budget | Existing stack by default. At most 1 new infrastructure component per feature, each justified in the spec's Rationale. | Keeps operational surface small |

## 3. Security Baseline

| Decision | Value | Rationale |
|---|---|---|
| Authentication | OIDC, tokens validated at the API gateway only | Single identity provider |
| Authorization | Per-resource ownership check in the service layer | Least privilege |

## 4. Cross-Module Rules
— none defined yet —

## 5. AI Behavior Guardrails
- Never add a dependency without a recorded decision.

## Changelog
| Date | Change | Reason |
|---|---|---|
| 2026-01-10 | Initial constitution created | — |
