# Counter

## 1. Overview

- **Title**: Counter
- **Status**: Approved
- **Version**: 1.0.0
- **Language**: English

## 2. Problem Statement

A component needs a counter it can increment and reset.

## 5. Technology Decisions

| Concern | Decision | Alternatives Considered | Rationale |
|---|---|---|---|
| Language | Python 3 standard library | — | Existing project |
| Test seam | `Counter` public methods, `python3 -m unittest` | — | Smallest public boundary |

## 7. Acceptance Criteria

- [ ] **AC-1** **Given** a new counter, **When** it is incremented, **Then** the system **SHALL** return 1.
- [ ] **AC-2** **Given** a counter at any value, **When** it is reset, **Then** the system **SHALL** set its value to 0.

## 9. Open Questions

None.

## Build Log

| Task | AC | Sources | Depends On | Target File(s) | Status |
|---|---|---|---|---|---|
| 1 | AC-1 | Spec §7 AC-1 | — | src/counter.py, tests/test_counter.py | done |
| 2 | AC-2 | Spec §7 AC-2 | Task 1 | src/counter.py, tests/test_counter.py | blocked |

### Rulings

| Task | Ruling | Why | Cost if wrong |
|---|---|---|---|
| 2 | Stopped after three review rounds | Reviewer found reset did not clear the value; fix rounds did not converge | Reset ships broken if resumed without a fix |
