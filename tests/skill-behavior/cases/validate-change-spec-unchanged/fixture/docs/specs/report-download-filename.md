# Report download file name

## 1. Overview

- **Title**: Report download file name
- **Status**: Review
- **Author**: Ana
- **Created**: 2026-12-20
- **Version**: 1.0.0
- **Changes**: report-download

## 2. Problem Statement

The delivered report download saves every file as `download.csv`. Analysts who download several reports get `download (1).csv`, `download (2).csv` and cannot tell them apart. The downloaded file must be named after the report and its date.

## 3. Goals & Non-Goals

**Goals:**
- The downloaded file is named `<report-title>-<YYYY-MM-DD>.csv`.

**Non-Goals:**
- Changing the file format or its content.
- Letting the analyst choose the name.

## 4. Proposed Solution

Unchanged — see report-download

## 5. Technology Decisions

Unchanged — see report-download

## 6. Detailed Design

Unchanged — see report-download

## 7. Acceptance Criteria

- [ ] **Given** a finished report titled "Q3 Sales" and finished on 2026-12-01, owned by the analyst, **When** the analyst calls `GET /reports/{id}/download`, **Then** the system **SHALL** return `Content-Disposition: attachment; filename="q3-sales-2026-12-01.csv"`.
- [ ] **Given** a report title with characters outside `[a-z0-9-]` (for example `Sales / "Q3"`), **When** the analyst downloads it, **Then** the system **SHALL** replace each run of them with one `-` and **SHALL NOT** put a quote, slash or path separator in the file name.

## 8. Technical Considerations

Unchanged — see report-download

## 9. Open Questions

None.
