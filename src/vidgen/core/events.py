from collections import defaultdict
from collections.abc import Callable

PROJECT_DELETED = "project_deleted"

_handlers: dict[str, list[Callable]] = defaultdict(list)


def subscribe(event: str, handler: Callable) -> None:
    _handlers[event].append(handler)


def publish(event: str, **payload) -> None:
    for handler in _handlers[event]:
        handler(**payload)
