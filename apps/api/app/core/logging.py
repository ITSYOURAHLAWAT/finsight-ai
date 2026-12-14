"""Structured logging.

One JSON object per line. Log IDs, hashes, durations, and counts — never
document text, metric values, or secrets (ARCHITECTURE.md security baselines).
"""

import json
import logging
import sys
from datetime import datetime, timezone


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, object] = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
        }
        # Only whitelisted context keys are emitted; anything else in `extra`
        # is dropped rather than risk leaking document content into logs.
        for key in (
            "event",
            "document_id",
            "job_id",
            "run_id",
            "provider",
            "model",
            "status",
            "db_ok",
            "queue_state",
            "pending_jobs",
        ):
            value = getattr(record, key, None)
            if value is not None:
                payload[key] = value
        return json.dumps(payload)


def configure_logging(level: str = "INFO") -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(level)
