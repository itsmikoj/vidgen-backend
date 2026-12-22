import re
import secrets
import shutil
import venv

from common import BACKEND_DIR, VENV_DIR, VENV_PYTHON, run

PREFETCH_CODE = (
    "from vidgen.core.config import get_settings; from faster_whisper import WhisperModel; "
    "s=get_settings(); WhisperModel(s.whisper_model, device='cpu', compute_type='int8', "
    "download_root=s.whisper_model_dir)"
)


def ensure_venv() -> bool:
    if not VENV_DIR.exists():
        venv.create(VENV_DIR, with_pip=True)
    return run([str(VENV_PYTHON), "-m", "pip", "install", "-r", "requirements.txt"], cwd=BACKEND_DIR)


def ensure_ffmpeg() -> bool:
    if shutil.which("ffmpeg") and shutil.which("ffprobe"):
        return True
    print("ffmpeg/ffprobe were not found in PATH.")
    if _install_with_winget("Gyan.FFmpeg", "ffmpeg"):
        print("ffmpeg was installed. Close this terminal, open a new one and run: vidgen.bat init")
    return False


def ensure_env_file() -> bool:
    env_path = BACKEND_DIR / ".env"
    if env_path.exists():
        return True
    shutil.copy(BACKEND_DIR / ".env.example", env_path)
    text = env_path.read_text()
    text = re.sub(r"^JWT_SECRET=.*$", f"JWT_SECRET={secrets.token_urlsafe(48)}", text, flags=re.M)
    env_path.write_text(text)
    print(".env created with a generated JWT_SECRET.")
    return True


def prefetch_whisper_model() -> bool:
    return run([str(VENV_PYTHON), "-c", PREFETCH_CODE], cwd=BACKEND_DIR)


def _install_with_winget(package_id: str, name: str) -> bool:
    answer = input(f"Install {name} now with winget? (y/n): ").strip().lower()
    if answer != "y":
        print(f"Cancelled. Install {name} manually and run vidgen.bat init again.")
        return False
    if not shutil.which("winget"):
        print(f"winget is not available on this machine. Install {name} manually.")
        return False
    return run([
        "winget", "install", "-e", "--id", package_id,
        "--accept-package-agreements", "--accept-source-agreements",
    ])
