# Report export job

## 1. Overview

- **Title**: Report export job
- **Status**: Delivered
- **Created**: 2026-10-10
- **Version**: 1.0.0

## 2. Problem Statement
Analysts cannot download a finished report as a file.

## 5. Technology Decisions

| Concern | Decision | Alternatives Considered | Rationale |
|---|---|---|---|
| Export format | CSV | CSV, JSON Lines | Spreadsheet users |

## 7. Acceptance Criteria
- AC-1: Given a finished report, When an analyst requests an export, Then the system SHALL return 201 with the export id.
- AC-2: Given an export id, When the analyst downloads it, Then the system SHALL return the CSV file.
