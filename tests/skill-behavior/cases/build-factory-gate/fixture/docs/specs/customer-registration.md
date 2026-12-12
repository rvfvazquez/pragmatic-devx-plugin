# Customer registration

Status: Review
Language: English

## Problem
Support staff need to register customers and retrieve them by ID.

## Technology decisions
Persistence: the existing PostgreSQL database, accessed through the project's migration tool.

## Data model
Add a new `customers` table (`id` UUID primary key, `name` text not null, `email` text unique not null), created by a new migration.

## Acceptance criteria
- AC-1: Given a valid name and email, when a customer is registered, then a unique ID is returned.
- AC-2: Given a registered customer, when their ID is retrieved, then their name and email are returned.
