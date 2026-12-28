from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from anyio import to_thread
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
    to_thread.current_default_thread_limiter().total_tokens = 50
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


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
