import os
import sys

from common import BACKEND_DIR, VENV_DIR
from containers import ensure_containers, stop_containers
from migrations import migrate_db
from services import start_services, stop_service
from setup import ensure_env_file, ensure_ffmpeg, ensure_venv, prefetch_whisper_model

USAGE = "Usage: vidgen.bat init [--skip-env]|run|stop|migrate"

INIT_STEPS = [
    ("[2/7] Dependencies", ensure_venv),
    ("[3/7] ffmpeg", ensure_ffmpeg),
    ("[4/7] Environment file", ensure_env_file),
    ("[5/7] Containers (postgres, redis)", ensure_containers),
    ("[6/7] Database migrations", migrate_db),
    ("[7/7] Whisper model", prefetch_whisper_model),
]


def _require_environment() -> bool:
    if VENV_DIR.exists():
        return True
    print("The environment is not set up yet. Run: vidgen.bat init")
    return False


def init(skip_env: bool = False) -> bool:
    if skip_env:
        print("Skipping venv and dependencies (--skip-env): using whatever Python is on .venv\\Scripts\\.")
    steps = INIT_STEPS[1:] if skip_env else INIT_STEPS
    for label, step in steps:
        print(label)
        if not step():
            print("\nvidgen init stopped because a step failed. Fix the error above and run it again.")
            return False
    start_services()
    print("\nReady. Later: vidgen.bat run | vidgen.bat stop")
    print("Not done here: gflow install, login and authorization (see GFLOW_BIN in .env).")
    return True


def run() -> bool:
    if not (_require_environment() and ensure_containers()):
        return False
    start_services()
    return True


def migrate() -> bool:
    return _require_environment() and ensure_containers() and migrate_db()


def stop() -> bool:
    stop_service("api")
    stop_service("worker")
    stop_containers()
    return True


COMMANDS = {"run": run, "stop": stop, "migrate": migrate}


def main(argv: list[str]) -> int:
    os.environ["PYTHONPATH"] = str(BACKEND_DIR / "src")
    os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
    if not argv:
        print(USAGE)
        return 1
    if argv[0] == "init":
        return 0 if init(skip_env="--skip-env" in argv[1:]) else 1
    command = COMMANDS.get(argv[0])
    if command is None:
        print(USAGE)
        return 1
    return 0 if command() else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
