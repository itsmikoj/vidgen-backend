from pathlib import Path, PurePosixPath


def build_storage_key(project_id: str, block_number: int, option_number: int, filename: str) -> str:
    extension = Path(filename).suffix or ".mp4"
    return f"{project_id}/block-{block_number:02d}-option-{option_number}{extension}"


def belongs_to_project(project_id: str, storage_key: str) -> bool:
    parts = PurePosixPath(storage_key).parts
    return len(parts) >= 2 and parts[0] == project_id and ".." not in parts
