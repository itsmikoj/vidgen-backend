import shutil
import time

from common import BACKEND_DIR, run

DOCKER_DOWNLOAD = "https://www.docker.com/products/docker-desktop"
POSTGRES_TRIES = 30


def _docker_running() -> bool:
    return shutil.which("docker") is not None and run(["docker", "info"], quiet=True)


def ensure_containers() -> bool:
    if not shutil.which("docker"):
        print(f"Docker is not installed. Install Docker Desktop: {DOCKER_DOWNLOAD}")
        return False
    if not _docker_running():
        print("Docker is installed but not running. Start Docker Desktop and run this command again.")
        return False
    if not run(["docker", "compose", "up", "-d"], cwd=BACKEND_DIR):
        return False
    return _wait_for_postgres()


def _wait_for_postgres() -> bool:
    for _ in range(POSTGRES_TRIES):
        if run(["docker", "compose", "exec", "-T", "postgres", "pg_isready", "-U", "postgres"],
               cwd=BACKEND_DIR, quiet=True):
            return True
        time.sleep(2)
    print("Postgres did not become ready in time.")
    return False


def stop_containers() -> None:
    if _docker_running():
        run(["docker", "compose", "stop"], cwd=BACKEND_DIR)
