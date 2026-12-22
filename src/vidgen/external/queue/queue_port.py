from abc import ABC, abstractmethod
from collections.abc import Callable


class QueuePort(ABC):
    @abstractmethod
    def enqueue(self, func: Callable, *args, **kwargs) -> str:
        ...

    @abstractmethod
    def get_status(self, job_id: str) -> str:
        ...
