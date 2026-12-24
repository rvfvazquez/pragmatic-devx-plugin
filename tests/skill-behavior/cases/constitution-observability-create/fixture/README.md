# Billing service

Issues invoices to business customers, emails them, and records payments. A web API for the finance team plus background jobs on a PostgreSQL-backed job runner.

## Run locally

    pip install -r requirements.txt
    python -m billing.api

Logs go to stdout as JSON. Traces and metrics are exported through the OpenTelemetry collector configured in `deploy/otel-collector.yaml`.
