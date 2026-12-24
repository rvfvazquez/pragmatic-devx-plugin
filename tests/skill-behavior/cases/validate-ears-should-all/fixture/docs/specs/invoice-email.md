# Invoice email delivery
Status: Review
Language: English
Version: 1.0.0

## 2. Problem Statement
Customers only see a finalized invoice when they log in; many miss the due date because nothing tells them the invoice exists.

## 3. Goals & Non-Goals
**Goals:**
- When an invoice is finalized, the customer's billing contact receives it by email.

**Non-Goals:**
- Payment reminders before the due date.
- Manual resend from the finance UI (a later feature).
- SMS or in-app notifications.

## 4. Proposed Solution
Finalizing an invoice enqueues a delivery job on the existing job runner. The job claims the invoice, renders the email with the invoice PDF and sends it through the existing `EmailProvider` client. A failed send is retried; after the last attempt the invoice is marked `failed`.

## 5. Technology Decisions

| Concern | Decision | Alternatives Considered | Rationale |
|---|---|---|---|
| Async processing | Existing PostgreSQL-backed job runner | Send inside the finalize request | The provider takes up to 10 s; finalize p95 must stay under 300 ms. No new component |
| Email sending | Existing `EmailProvider` client (constitution) | New provider | Already contracted and configured |
| PDF | Existing `InvoicePdfRenderer`, the one behind the invoice download | New renderer | Same document the customer downloads |
| Retry policy | 4 attempts in total: the first, then retries after 1 min, 5 min and 30 min | Unlimited retries | Bounded; provider outages rarely exceed 30 min |
| Duplicate protection | Atomic claim (`pending` → `sending` in one conditional UPDATE) plus the provider's idempotency key `invoice-<id>-<finalization id>` | Row lock held during the send | The provider call stays outside the transaction; the key stops a second send after a crash |
| Test seam | `finalize_invoice()` service call; the job runner executes inline in tests; `EmailProvider` replaced by a fake adapter | Calling the job handler directly | The service call is the public boundary the criteria describe |

## 6. Technical Design
### 6.1 Interfaces
No public interface change. `finalize_invoice(invoice_id)` keeps its signature and now enqueues `deliver_invoice_email(invoice_id)`.
### 6.2 Data Model
`invoices.email_status`: `pending` | `sending` | `sent` | `failed` (new column, default `pending`; existing rows backfilled to `sent`).

#### Invariants
- An invoice is emailed at most once per finalization, however many jobs run: only the job whose conditional UPDATE moved it from `pending` to `sending` may send, and every send carries the same idempotency key (AC-3, AC-4).
### 6.3 Behavior
1. Finalize sets `email_status = pending` and enqueues the job.
2. The job runs `UPDATE invoices SET email_status = 'sending' WHERE id = ? AND email_status = 'pending'`; if no row changes, another job owns the send and this one exits. A retry of the owning job carries its claim in the job payload and skips the UPDATE.
3. It renders the PDF and sends through `EmailProvider` with the idempotency key. On success it sets `sent` and stores the provider message id.
4. On a provider error it raises; the runner retries per the policy. After the fourth failed attempt it sets `failed`.
5. A sweep that runs every 5 minutes returns an invoice left in `sending` for more than 15 minutes (its job died without raising) to the retry path as a failed attempt, so it also ends in `sent` or `failed`.

## 7. Acceptance Criteria
- AC-1: Given a draft invoice with a billing contact, when it is finalized, then the system should send one email to that contact with the invoice PDF attached and set `email_status` to `sent`.
- AC-2: Given the email provider fails on every attempt, when the delivery job runs, then the system should attempt the send 4 times in total and then set `email_status` to `failed`.
- AC-3: Given an invoice that should not be emailed again because its `email_status` is already `sent`, when the delivery job runs again, then the system should not send another email.
- AC-4: Given two delivery jobs for the same invoice running at the same time, when both start, then the system should send exactly one email.
- AC-5: Given any delivery attempt, when it is logged, then the log entry should contain no PDF content and should show the contact email masked.
- AC-6: Given an invoice left in `sending` for more than 15 minutes, when the sweep runs, then the system should count it as a failed attempt and retry it, setting `failed` once the 4 attempts are used.

## 8. Technical Considerations
- **Performance implications:** finalize adds one insert into the job table; its p95 stays under 300 ms.
- **Security:**
  - *Untrusted input:* N/A — the job receives only an internal invoice id.
  - *Authentication:* N/A — no new entry point; the job runs inside the platform.
  - *Authorization:* N/A — no caller; the recipient is the invoice's own billing contact.
  - *Sensitive data:* the email contains invoice amounts; the PDF is never logged and the contact email is logged masked (AC-5).
  - *Abuse case:* a user finalizing repeatedly to flood a customer's inbox; finalize is a one-way status change, so each invoice is emailed at most once (AC-3, AC-4).
- **Observability:** each attempt logs `invoice_email.attempt` (`correlation_id` carried from the finalize request, invoice id, attempt number, result). The counter `billing_invoice_email_failed_total` increments when an invoice reaches `failed` (Failure signals, from constitution); finance on-call is alerted when it rises by 5 or more within 1 hour (Alerting, from constitution).
- **Dependencies and integrations:** existing `EmailProvider` client, `InvoicePdfRenderer` and job runner.
- **Breaking changes:** none.

## 9. Open Questions
None.
