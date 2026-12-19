# Project Constitution

## 2. Global Tech Stack
| Decision | Value |
|---|---|
| Language | Python 3.12 |
| Database | PostgreSQL 16 |
| Complexity budget | At most 1 new infrastructure component per feature |

## 3. Cross-Module Rules
- The dashboard (UI layer) never queries the database directly; all data goes through the reporting API.
