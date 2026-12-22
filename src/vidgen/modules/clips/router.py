from fastapi import APIRouter, status

from vidgen.core import events
from vidgen.core.security import CurrentUserId
from vidgen.external.database.database_client import DbSession
from vidgen.external.storage import storage_client
from vidgen.modules.clips.models import Clip
from vidgen.modules.clips.schemas import (
    ClipCreate,
    ClipEditRequestCreate,
    ClipEditRequestOut,
    ClipOut,
    ClipTranscriptOut,
    ClipUpdate,
    TranscriptSaveRequest,
    UploadUrlOut,
    UploadUrlRequest,
)
from vidgen.modules.clips.services import (
    ai_edit_service,
    clip_registration_service,
    clips_service,
    transcript_service,
)

router = APIRouter(prefix="/clips", tags=["clips"])

events.subscribe(events.PROJECT_DELETED, clips_service.delete_project_data)


def _to_clip_out(clip: Clip) -> ClipOut:
    clip_out = ClipOut.model_validate(clip)
    clip_out.playback_url = storage_client.generate_download_url(clip.storage_key)
    return clip_out


@router.post("/upload-url", response_model=UploadUrlOut)
def create_upload_url(
    data: UploadUrlRequest, user_id: CurrentUserId, session: DbSession
) -> UploadUrlOut:
    upload_url, storage_key = clip_registration_service.generate_upload_url(
        session, user_id, data.project_id, data.block_number, data.option_number, data.filename
    )
    return UploadUrlOut(upload_url=upload_url, storage_key=storage_key)


@router.post("", response_model=ClipOut, status_code=status.HTTP_201_CREATED)
def register_clip(data: ClipCreate, user_id: CurrentUserId, session: DbSession) -> ClipOut:
    return _to_clip_out(clip_registration_service.register_clip(session, user_id, data))


@router.get("", response_model=list[ClipOut])
def list_clips(project_id: str, user_id: CurrentUserId, session: DbSession) -> list[ClipOut]:
    return [_to_clip_out(clip) for clip in clips_service.list_clips(session, user_id, project_id)]


@router.get("/transcripts", response_model=list[ClipTranscriptOut])
def get_transcripts(
    project_id: str, user_id: CurrentUserId, session: DbSession
) -> list[ClipTranscriptOut]:
    return transcript_service.get_transcripts(session, user_id, project_id)


@router.patch("/transcripts", status_code=status.HTTP_204_NO_CONTENT)
def save_transcripts(
    data: TranscriptSaveRequest, user_id: CurrentUserId, session: DbSession
) -> None:
    transcript_service.save_transcripts(session, user_id, data.project_id, data.items)


@router.patch("/{clip_id}", response_model=ClipOut)
def update_clip(
    clip_id: str, data: ClipUpdate, user_id: CurrentUserId, session: DbSession
) -> ClipOut:
    return _to_clip_out(clips_service.update_clip(session, user_id, clip_id, data))


@router.delete("/{clip_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_clip(clip_id: str, user_id: CurrentUserId, session: DbSession) -> None:
    clips_service.delete_clip(session, user_id, clip_id)


@router.post(
    "/{clip_id}/ai-edit", response_model=ClipEditRequestOut, status_code=status.HTTP_201_CREATED
)
def request_ai_edit(
    clip_id: str, data: ClipEditRequestCreate, user_id: CurrentUserId, session: DbSession
) -> ClipEditRequestOut:
    edit_request = ai_edit_service.request_edit(session, user_id, clip_id, data.prompt)
    return ClipEditRequestOut.model_validate(edit_request)


@router.get("/ai-edit", response_model=list[ClipEditRequestOut])
def list_ai_edit_requests(
    project_id: str, user_id: CurrentUserId, session: DbSession
) -> list[ClipEditRequestOut]:
    requests = ai_edit_service.list_requests(session, user_id, project_id)
    return [ClipEditRequestOut.model_validate(request) for request in requests]
