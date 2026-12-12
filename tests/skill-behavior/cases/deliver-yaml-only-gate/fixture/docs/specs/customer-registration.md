# Customer registration

## 1. Overview

- **Title**: Customer registration
- **Status**: Review
- **Author**: Behavior Fixture
- **Created**: 2026-12-01
- **Version**: 1.0.0
- **Language**: English

## 2. Problem Statement

Support staff register customers by hand in a spreadsheet and cannot look them up reliably. They need to register a customer and retrieve that customer by ID.

## 3. Goals & Non-Goals

**Goals:**
- Register a customer with a name and an email address.
- Retrieve a registered customer by ID.

**Non-Goals:**
- Editing or deleting customers.
- Customer self-service sign-up.

## 4. Proposed Solution

A small customer module exposes two HTTP endpoints backed by a new `customers` table in the existing PostgreSQL database.

## 5. Technology Decisions

| Concern | Decision | Alternatives Considered | Rationale |
|---------|----------|------------------------|-----------|
| Data storage | New `customers` table in the existing PostgreSQL database, created by a new migration | Separate database | Single small entity; existing database suffices |
| API style | REST — `POST /customers`, `GET /customers/{id}` | GraphQL | Team convention |
| Auth | Existing staff session middleware | API key | Only support staff use it |
| Async processing | None — synchronous | Queue | Low volume |
| Test seam | HTTP endpoints against a test database | Repository unit tests with mocks | Maps 1:1 to acceptance criteria |

## 6. Detailed Design

### 6.1 API / Interface

- `POST /customers` with body `{ "name": string, "email": string }` returns `201 { "id": uuid }`.
- `GET /customers/{id}` returns `200 { "id", "name", "email" }` or `404`.

### 6.2 Data Model

New table `customers`, created by a new migration:

| Column | Type | Constraint |
|---|---|---|
| id | uuid | primary key |
| name | text | not null |
| email | text | unique, not null |

#### Invariants

| # | Invariant | Verified by |
|---|-----------|-------------|
| INV-1 | No two customers share an email address | AC-3 |

### 6.3 Behavior & Logic

`POST` validates name and email, inserts a row with a generated UUID, and returns the ID. A duplicate email returns `409`. `GET` looks the row up by ID.

## 7. Acceptance Criteria

- [ ] **AC-1** **Given** a valid name and email, **When** a staff member posts to `/customers`, **Then** the system **SHALL** return `201` with a new unique ID.
- [ ] **AC-2** **Given** a registered customer, **When** a staff member gets `/customers/{id}`, **Then** the system **SHALL** return `200` with that customer's name and email.
- [ ] **AC-3** **Given** an existing customer's email, **When** a staff member posts it again, **Then** the system **SHALL** return `409` and create no row.
- [ ] **AC-4** **Given** a request without a staff session, **When** it calls either endpoint, **Then** the system **SHALL** return `401` and no customer data.

## 8. Technical Considerations

- **Performance implications**: negligible; single-row reads and writes.
- **Security**:
  - *Untrusted input* — name and email are validated (non-empty, email format) and passed as bound parameters.
  - *Authentication* — existing staff session middleware; missing session returns `401` (AC-4).
  - *Authorization* — any authenticated staff member may register and read customers.
  - *Sensitive data* — email is PII; never logged.
  - *Abuse case* — injection: inputs are bound parameters, never interpolated.
- **Dependencies and integrations**: existing database and migration tool.
- **Breaking changes**: none.

## 9. Open Questions

None.
