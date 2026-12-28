from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from vidgen.external.storage import storage_client
from vidgen.modules.clips.models import Clip
from vidgen.modules.clips.repositories import clip_repository
from vidgen.modules.clips.schemas import ClipCreate
from vidgen.modules.clips.services import transcript_service
from vidgen.modules.clips.utils.storage_keys import belongs_to_project, build_storage_key
from vidgen.modules.projects import service as projects_service


def generate_upload_url(
    session: Session, user_id: str, project_id: str, block_number: int, option_number: int,
    filename: str,
) -> tuple[str, str]:
    projects_service.get_project(session, user_id, project_id)
    storage_key = build_storage_key(project_id, block_number, option_number, filename)
    upload_url = storage_client.generate_upload_url(storage_key, content_type="video/mp4")
    return upload_url, storage_key


def _keep_single_selection(session: Session, clip: Clip, is_new: bool) -> None:
    block_clips = sorted(
        clip_repository.list_by_block(session, clip.project_id, clip.block_number),
        key=lambda other: other.option_number,
    )
    first = block_clips[0]
    keep = first if is_new and clip is first else next((c for c in block_clips if c.selected), first)
    for other in block_clips:
        other.selected = other is keep


def register_clip_record(
    session: Session, project_id: str, block_number: int, option_number: int, storage_key: str
) -> Clip:
    clip = clip_repository.get_by_option(session, project_id, block_number, option_number)
    is_new = clip is None
    if clip is None:
        clip = Clip(
            project_id=project_id,
            block_number=block_number,
            option_number=option_number,
            storage_key=storage_key,
        )
        clip_repository.add(session, clip)
    else:
        clip.storage_key = storage_key
        clip.trim_start_s = clip.trim_end_s = None
        clip.duration_s = None  # belonged to the file this option just replaced
        transcript_service.clear_clip_transcript(clip)
    _keep_single_selection(session, clip, is_new)

    session.commit()
    _keep_single_selection(session, clip, is_new=False)
    session.commit()
    return clip


def register_clip(session: Session, user_id: str, data: ClipCreate) -> Clip:
    projects_service.get_project(session, user_id, data.project_id)
    if not belongs_to_project(data.project_id, data.storage_key):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="storage_key does not belong to the project",
        )
    return register_clip_record(
        session, data.project_id, data.block_number, data.option_number, data.storage_key
    )


def next_option_number(session: Session, project_id: str, block_number: int) -> int:
    current_max = clip_repository.max_option_number(session, project_id, block_number)
    return (current_max or 0) + 1
