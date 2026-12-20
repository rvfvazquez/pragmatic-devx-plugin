# Report download header row

## 1. Overview

- **Title**: Report download header row
- **Status**: Review
- **Author**: Ana
- **Created**: 2026-12-20
- **Version**: 1.0.0
- **Changes**: report-download

## 2. Problem Statement

The delivered report download returns only data rows. Analysts who open the file cannot tell which column is which and keep a separate note of the column order. The CSV must start with a header row naming each column.

## 3. Goals & Non-Goals

**Goals:**
- The downloaded CSV starts with one header row holding the report's column names, in column order.

**Non-Goals:**
- Changing the data rows, the file format, the endpoint or who may download.

## 4. Proposed Solution

Unchanged — see report-download

## 5. Technology Decisions

Unchanged — see report-download

## 6. Detailed Design

Unchanged — see report-download

## 7. Acceptance Criteria

- [ ] **Given** a finished report with columns `customer`, `region` and `total`, owned by the analyst, **When** the analyst calls `GET /reports/{id}/download`, **Then** the system **SHALL** return a CSV whose first line is `customer,region,total`, followed by one row per report line.

## 8. Technical Considerations

- **Performance implications**, **Security**, **Dependencies and integrations** — Unchanged — see report-download
- **Breaking changes** — line 1 of the file is now the header row. A consumer that reads line 1 as data must skip it; the team's only known consumer, the finance import script, is updated in the same release.

## 9. Open Questions

None.
