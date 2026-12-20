# Report download

## 1. Overview

- **Title**: Report download
- **Status**: Delivered
- **Created**: 2026-10-10
- **Version**: 1.0.0

## 2. Problem Statement
Analysts cannot download a finished report as a file.

## 5. Technology Decisions

| Concern | Decision | Alternatives Considered | Rationale |
|---|---|---|---|
| Export format | CSV, UTF-8 with BOM | XLSX, UTF-8 without BOM | Excel reads UTF-8 only with a BOM |

## 7. Acceptance Criteria
- [x] **Given** a finished report, **When** the analyst downloads it, **Then** the system **SHALL** return a CSV file encoded as UTF-8 starting with a byte order mark (`EF BB BF`), with `Content-Type: text/csv; charset=utf-8`.
