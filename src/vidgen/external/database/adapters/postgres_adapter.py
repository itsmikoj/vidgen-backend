from collections.abc import Iterator
from pathlib import Path

from alembic import command
from alembic.config import Config

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from vidgen.external.database.database_port import DatabasePort


MIGRATIONS_DIR = Path(__file__).resolve().parents[1] / "migrations"


class PostgresAdapter(DatabasePort):
    def __init__(self, database_url: str) -> None:
        self._database_url = database_url
        self._engine = create_engine(
            database_url, pool_pre_ping=True, pool_size=20, max_overflow=30
        )
        self._session_factory = sessionmaker(bind=self._engine, expire_on_commit=False)

    def get_session(self) -> Iterator[Session]:
        session = self._session_factory()
        try:
            yield session
        finally:
            session.close()

    def create_session(self) -> Session:
        return self._session_factory()

    def migrate(self) -> None:
        config = Config()
        config.set_main_option("script_location", str(MIGRATIONS_DIR))
        config.set_main_option("sqlalchemy.url", self._database_url.replace("%", "%%"))
        command.upgrade(config, "head")
