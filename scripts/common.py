import subprocess
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
BACKEND_DIR = SCRIPTS_DIR.parent
VENV_DIR = BACKEND_DIR / ".venv"
VENV_PYTHON = VENV_DIR / "Scripts" / "python.exe"
VENV_RQ = VENV_DIR / "Scripts" / "rq.exe"
VENV_ALEMBIC = VENV_DIR / "Scripts" / "alembic.exe"
RUN_DIR = BACKEND_DIR / ".runtime"
PYTHON_VERSION = "3.13"


def run(args: list[str], cwd: Path | None = None, quiet: bool = False) -> bool:
    sink = subprocess.DEVNULL if quiet else None
    return subprocess.run(args, cwd=cwd, stdout=sink, stderr=sink).returncode == 0


def capture(args: list[str]) -> str:
    return subprocess.run(args, capture_output=True, text=True).stdout
