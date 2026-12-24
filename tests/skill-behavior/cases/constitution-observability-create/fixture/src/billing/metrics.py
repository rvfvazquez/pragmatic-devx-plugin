"""Prometheus metrics. Names follow billing_<noun>_<unit>_total / _seconds."""
from prometheus_client import Counter, Histogram

http_requests_total = Counter("billing_http_requests_total", "HTTP requests", ["route", "status"])
http_request_duration_seconds = Histogram("billing_http_request_duration_seconds", "HTTP latency", ["route"])
jobs_failed_total = Counter("billing_jobs_failed_total", "Jobs that exhausted their retries", ["job"])
