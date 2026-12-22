from alembic import context
from sqlalchemy import create_engine

import vidgen.modules.auth.models  # noqa: F401
import vidgen.modules.clips.models  # noqa: F401
import vidgen.modules.projects.models  # noqa: F401
import vidgen.modules.video.models  # noqa: F401
from vidgen.core.config import get_settings
from vidgen.external.database.base import Base

config = context.config
url = config.get_main_option("sqlalchemy.url") or get_settings().database_url

with create_engine(url).connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
