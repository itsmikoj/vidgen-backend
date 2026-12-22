import shutil
from pathlib import Path

from vidgen.external.storage.storage_port import StoragePort


def resolve_inside(base: Path, key: str) -> Path:
    path = (base / key).resolve()
    if not path.is_relative_to(base):
        raise ValueError(f"Invalid storage key: {key}")
    return path


class LocalDiskAdapter(StoragePort):
    def __init__(self, base_path: str) -> None:
        self._base_path = Path(base_path).resolve()
        self._base_path.mkdir(parents=True, exist_ok=True)

    def generate_upload_url(self, key: str, content_type: str) -> str:
        return f"/uploads/{key}"

    def generate_download_url(self, key: str) -> str:
        return f"/uploads/{key}"

    def resolve_readable_path(self, key: str) -> str:
        return str(resolve_inside(self._base_path, key))

    def delete(self, key: str) -> None:
        resolve_inside(self._base_path, key).unlink(missing_ok=True)

    def put_object(self, key: str, file_path: str, content_type: str) -> None:
        destination = resolve_inside(self._base_path, key)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(file_path, destination)
