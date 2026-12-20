# Report download

## 1. Overview

- **Title**: Report download
- **Status**: Delivered
- **Author**: Ana
- **Created**: 2026-10-10
- **Version**: 1.0.0

## 2. Problem Statement

Analysts cannot download a finished report as a file to work on it offline.

## 3. Goals & Non-Goals

**Goals:**
- An analyst downloads a finished report as a file.

**Non-Goals:**
- Scheduled or emailed exports.

## 4. Proposed Solution

A `GET /reports/{id}/download` endpoint streams the finished report as a CSV file.

## 5. Technology Decisions

| Concern | Decision | Alternatives Considered | Rationale |
|---------|----------|------------------------|-----------|
| API style | REST — GET /reports/{id}/download | GraphQL | Team convention |
| Auth | JWT via existing middleware | API key | Consistent with rest of API |
| Test seam | HTTP — GET /reports/{id}/download | Service layer directly | Maps 1:1 to the criteria |

## 6. Detailed Design

### 6.1 API / Interface

`GET /reports/{id}/download` → `200` with the file body; `404` when the report does not exist or belongs to another analyst.

### 6.2 Data Model

No new data. Reads the existing `Report` rows.

#### Invariants

None — the feature reads data and changes no data rule.

### 6.3 Behavior & Logic

1. Check the JWT and that the report belongs to the caller.
2. Load the report rows.
3. Stream them as CSV with `Content-Disposition: attachment`.

## 7. Acceptance Criteria

- [x] **Given** a finished report owned by the analyst, **When** the analyst calls `GET /reports/{id}/download`, **Then** the system **SHALL** return `200` with `Content-Type: text/csv` and one row per report line.
- [x] **Given** a report owned by another analyst, **When** the analyst calls `GET /reports/{id}/download`, **Then** the system **SHALL** return `404` and no report data in the body.

## 8. Technical Considerations

- **Performance implications** — reports are under 10 000 rows; streaming keeps memory flat.
- **Security**
  - *Untrusted input* — the path `id` is parsed as a UUID; anything else returns `404`.
  - *Authentication* — existing JWT middleware; missing or invalid token returns `401`.
  - *Authorization* — ownership check on the report before any read.
  - *Sensitive data* — report rows may hold customer names; never logged.
  - *Abuse case* — IDOR: swapping the `id` returns `404`, the same as a missing report.
- **Dependencies and integrations** — none new.
- **Breaking changes** — none.

## 9. Open Questions

None.
