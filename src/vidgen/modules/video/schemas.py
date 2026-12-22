from datetime import datetime

from pydantic import BaseModel, ConfigDict

from vidgen.modules.video.constants import OutputQuality


class GenerateRequest(BaseModel):
    project_id: str
    subtitles_enabled: bool | None = None
    output_format: OutputQuality | None = None
    regenerate_transcription: bool = False
    language: str | None = None


class VideoJobOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    project_id: str
    status: str
    stage: str | None
    error: str | None
    result_storage_key: str | None
    result_url: str | None = None
    created_at: datetime
