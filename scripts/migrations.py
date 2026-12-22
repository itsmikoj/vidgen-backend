from common import BACKEND_DIR, VENV_ALEMBIC, run

STAMP_HINT = "If the tables already existed before Alembic, run once: .venv\\Scripts\\alembic.exe stamp 0001"


def migrate_db() -> bool:
    if run([str(VENV_ALEMBIC), "upgrade", "head"], cwd=BACKEND_DIR):
        return True
    print(STAMP_HINT)
    return False
