from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from vidgen.core.validators import reject_null


class UploadUrlRequest(BaseModel):
    project_id: str
    block_number: int
    option_number: int
    filename: str


class UploadUrlOut(BaseModel):
    upload_url: str
    storage_key: str


class ClipCreate(BaseModel):
    project_id: str
    block_number: int
    option_number: int
    storage_key: str


class ClipUpdate(BaseModel):
    selected: bool | None = None
    included: bool | None = None
    trim_start_s: float | None = Field(default=None, ge=0)
    trim_end_s: float | None = Field(default=None, gt=0)

    _no_null = field_validator("selected", "included")(reject_null)


class ClipOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    project_id: str
    block_number: int
    option_number: int
    storage_key: str
    duration_s: float | None
    trim_start_s: float | None
    trim_end_s: float | None
    selected: bool
    included: bool
    status: str
    invalid_reasons: str | None
    created_at: datetime
    playback_url: str = ""


class TranscriptCue(BaseModel):
    start: float
    end: float
    text: str


class ClipTranscriptOut(BaseModel):
    clip_id: str
    block_number: int
    cues: list[TranscriptCue]


class TranscriptSaveItem(BaseModel):
    clip_id: str
    cues: list[TranscriptCue]


class TranscriptSaveRequest(BaseModel):
    project_id: str
    items: list[TranscriptSaveItem]


class ClipEditRequestCreate(BaseModel):
    prompt: str


class ClipEditRequestOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    clip_id: str
    prompt: str
    external_ref: str | None
    status: str
    result_clip_id: str | None
    error: str | None
    created_at: datetime
