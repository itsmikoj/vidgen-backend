from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from vidgen.core.config import get_settings
from vidgen.external.database.adapters.postgres_adapter import PostgresAdapter

_adapter = PostgresAdapter(get_settings().database_url)


def get_session() -> Iterator[Session]:
    yield from _adapter.get_session()


DbSession = Annotated[Session, Depends(get_session)]


def create_session() -> Session:
    return _adapter.create_session()


def migrate() -> None:
    _adapter.migrate()
