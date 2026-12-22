from pathlib import Path

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import FileResponse
from starlette.concurrency import run_in_threadpool

from vidgen.core.config import get_settings
from vidgen.external.media import media_client
from vidgen.external.storage.adapters.local_disk_adapter import resolve_inside

router = APIRouter()


def _path_for(key: str) -> Path:
    base = Path(get_settings().local_storage_path).resolve()
    try:
        return resolve_inside(base, key)
    except ValueError as error:
        raise HTTPException(status_code=400, detail="Invalid key") from error


@router.put("/uploads/{key:path}")
async def upload_local_file(key: str, request: Request) -> dict[str, str]:
    destination = _path_for(key)
    destination.parent.mkdir(parents=True, exist_ok=True)

    with destination.open("wb") as file:
        async for chunk in request.stream():
            file.write(chunk)

    await run_in_threadpool(_remux_faststart, destination)
    return {"status": "ok"}


def _remux_faststart(path: Path) -> None:
    tmp_path = path.with_name(f"faststart-{path.name}")
    try:
        media_client.remux(str(path), str(tmp_path), faststart=True)
        tmp_path.replace(path)
    except media_client.MediaError:
        tmp_path.unlink(missing_ok=True)


@router.get("/uploads/{key:path}")
def download_local_file(key: str) -> FileResponse:
    path = _path_for(key)
    if not path.is_file():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(path)
