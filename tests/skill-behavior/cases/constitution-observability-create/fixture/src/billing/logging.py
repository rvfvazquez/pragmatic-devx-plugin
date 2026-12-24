"""Logging setup: JSON lines on stdout, one correlation id per request or job."""
import structlog

def configure():
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,  # binds request_id / job_id
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso", key="timestamp"),
            structlog.processors.JSONRenderer(),
        ]
    )

def bind_request(request_id: str):
    structlog.contextvars.bind_contextvars(request_id=request_id, service="billing")
