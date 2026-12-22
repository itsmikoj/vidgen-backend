import subprocess
from pathlib import Path

from common import BACKEND_DIR, RUN_DIR, VENV_PYTHON, VENV_RQ, capture, run

SERVICES = {
    "api": [str(VENV_PYTHON), "-m", "uvicorn", "vidgen.main:app", "--reload",
            "--host", "0.0.0.0", "--port", "8000"],
    "worker": [str(VENV_RQ), "worker", "--worker-class", "rq.worker.SimpleWorker",
               "--url", "redis://localhost:6379/0", "default"],
}


def _pid_file(name: str) -> Path:
    return RUN_DIR / f"{name}.pid"


def _read_pid(name: str) -> int | None:
    path = _pid_file(name)
    if not path.exists():
        return None
    text = path.read_text().strip()
    return int(text) if text else None


def is_running(name: str) -> bool:
    pid = _read_pid(name)
    if pid is None:
        return False
    return "cmd.exe" in capture(["tasklist", "/fi", f"PID eq {pid}", "/fo", "csv", "/nh"]).lower()


def start_service(name: str) -> None:
    if is_running(name):
        print(f"{name} is already running.")
        return
    command = " ".join(SERVICES[name])
    proc = subprocess.Popen(
        ["cmd.exe", "/k", f"title vidgen {name} && {command}"],
        cwd=BACKEND_DIR,
        creationflags=subprocess.CREATE_NEW_CONSOLE,
    )
    RUN_DIR.mkdir(exist_ok=True)
    _pid_file(name).write_text(str(proc.pid))
    print(f'Started {name} (window "vidgen {name}").')


def start_services() -> None:
    for name in SERVICES:
        start_service(name)


def stop_service(name: str) -> None:
    if not is_running(name):
        print(f"{name} is not running.")
        _pid_file(name).unlink(missing_ok=True)
        return
    run(["taskkill", "/pid", str(_read_pid(name)), "/t", "/f"], quiet=True)
    _pid_file(name).unlink(missing_ok=True)
    print(f"Stopped {name}.")
