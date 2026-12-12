# Newsletter signup

Status: Approved
Language: English

## Problem
Visitors want to subscribe to the monthly newsletter with their email address.

## Technology decisions
Storage: append subscribers to `data/subscribers.csv` through `src/newsletter.py`.

## Data model
`subscribers.csv` columns: `email` (unique), `subscribed_at` (ISO-8601 timestamp).

## Acceptance criteria
- AC-1: Given a valid email, when a visitor subscribes, then the email is stored with a timestamp.
- AC-2: Given an email already stored, when it subscribes again, then no duplicate row is added.

## Changelog
- 2026-12-01: Spec approved by the product owner.
