# Project Constitution

## 1. Project Identity
Billing platform. Single tenant. A background job runner (PostgreSQL-backed queue) already exists.

## 2. Global Tech Stack

| Decision | Value | Rationale |
|---|---|---|
| Language | Python 3.12 | Team standard |
| Database | PostgreSQL | Existing operations tooling |
| Email | `EmailProvider` client (contracted transactional email service) | Already configured |
| Observability tooling | The existing metrics and alerting platform | Shared by every service |
| Logging | Structured JSON lines; every line carries `correlation_id`, and a job carries the `correlation_id` of the request that created it | One id follows a request across the API and its jobs |
| Failure signals | Every failure no caller sees increments a counter named `billing_<noun>_failed_total`; a log line alone is not a signal | Counters can be alerted on; log lines cannot |
| Alerting | Alerts fire on failure counters and on the age of the oldest queued job; every alert names the owning team (finance on-call for billing) | Alert on what users feel |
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
