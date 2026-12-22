from abc import ABC, abstractmethod
from collections.abc import Iterator

from sqlalchemy.orm import Session


class DatabasePort(ABC):
    @abstractmethod
    def get_session(self) -> Iterator[Session]:
        ...

    @abstractmethod
    def create_session(self) -> Session:
        ...

    @abstractmethod
    def migrate(self) -> None:
        ...
