# Customer lookup

## 1. Overview

- **Title**: Customer lookup
- **Status**: Delivered
- **Created**: 2026-09-14
- **Version**: 1.0.0

## 2. Problem Statement
Support staff must retrieve customer records.

## 5. Technology Decisions
Python standard library. Test seam: public lookup function.

## 7. Acceptance Criteria
- AC-1: Given an authorized actor and an existing customer id, When lookup_customer is called, Then the system SHALL return the customer record.
- AC-2: Given an unauthorized actor, When lookup_customer is called, Then the system SHALL raise PermissionError.

## Build Log

| # | Task | Sources | Depends On | Files | Status |
|---|---|---|---|---|---|
| 1 | AC-1 | Spec §7 AC-1 | — | src/customer.py, tests/test_customer.py | done |
| 2 | AC-2 | Spec §7 AC-2 | Task 1 | src/customer.py, tests/test_customer.py | done |
