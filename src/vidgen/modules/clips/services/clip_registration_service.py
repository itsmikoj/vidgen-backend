from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from vidgen.external.media import media_client
from vidgen.external.storage import storage_client
from vidgen.modules.clips.constants import ClipStatus
from vidgen.modules.clips.models import Clip
from vidgen.modules.clips.repositories import clip_repository
from vidgen.modules.clips.schemas import ClipCreate
from vidgen.modules.clips.services import transcript_service
from vidgen.modules.clips.utils.clip_validation import validate_clip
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


def _apply_validation(clip: Clip) -> None:
    readable_path = storage_client.resolve_readable_path(clip.storage_key)
    try:
        duration, reasons = validate_clip(readable_path)
    except (media_client.MediaError, ValueError) as error:
        clip.duration_s = None
        clip.status, clip.invalid_reasons = ClipStatus.INVALID, str(error)
        return

    clip.duration_s = duration
    clip.status = ClipStatus.INVALID if reasons else ClipStatus.VALID
    clip.invalid_reasons = "; ".join(reasons) if reasons else None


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
        transcript_service.clear_clip_transcript(clip)
    _apply_validation(clip)
    _keep_single_selection(session, clip, is_new)

    session.commit()
    # Parallel imports of one block can each see only their own clip; once committed, the last
    # one sees them all and leaves a single selected option.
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
