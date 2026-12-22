from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from vidgen.core.config import get_settings
from vidgen.external.database.database_client import migrate
from vidgen.modules.auth.router import router as auth_router
from vidgen.modules.clips.router import router as clips_router
from vidgen.modules.projects.router import router as projects_router
from vidgen.modules.video.router import router as video_router

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    migrate()
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(projects_router)
app.include_router(clips_router)
app.include_router(video_router)

if settings.storage_provider == "local_disk":
    from vidgen.external.storage.local_dev_router import router as local_storage_router

    app.include_router(local_storage_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
