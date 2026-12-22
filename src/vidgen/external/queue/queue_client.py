from collections.abc import Callable

from vidgen.core.config import get_settings
from vidgen.external.queue.adapters.redis_adapter import RedisAdapter

_adapter = RedisAdapter(get_settings().redis_url)


def enqueue(func: Callable, *args, **kwargs) -> str:
    return _adapter.enqueue(func, *args, **kwargs)


def get_status(job_id: str) -> str:
    return _adapter.get_status(job_id)
