from datetime import datetime, timezone
from enum import StrEnum
from typing import Any


class JobStatus(StrEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    DONE = "done"
    FAILED = "failed"


ACTIVE_STATUSES = (JobStatus.PENDING, JobStatus.PROCESSING)
STALE_MARGIN_S = 120


def fail_if_stale(job: Any, timeout_s: int) -> bool:
    if job.status not in ACTIVE_STATUSES:
        return False
    created_at = job.created_at
    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)
    if (datetime.now(timezone.utc) - created_at).total_seconds() <= timeout_s + STALE_MARGIN_S:
        return False
    job.status, job.error = JobStatus.FAILED, "Timed out or the worker was interrupted"
    return True
