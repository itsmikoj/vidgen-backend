from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from vidgen.external.storage import storage_client
from vidgen.modules.clips.models import Clip
from vidgen.modules.clips.repositories import clip_edit_request_repository, clip_repository
from vidgen.modules.clips.schemas import ClipUpdate
from vidgen.modules.clips.utils.clip_trim import trim_error
from vidgen.modules.projects import service as projects_service


def _apply_selection(session: Session, clip: Clip) -> None:
    for other in clip_repository.list_by_block(session, clip.project_id, clip.block_number):
        other.selected = other.id == clip.id


def select_option(session: Session, project_id: str, block_number: int, clip_id: str) -> None:
    clip = clip_repository.get_by_id(session, clip_id)
    if clip is not None and clip.project_id == project_id and clip.block_number == block_number:
        _apply_selection(session, clip)
        session.commit()


def list_clips(session: Session, user_id: str, project_id: str) -> list[Clip]:
    projects_service.get_project(session, user_id, project_id)
    return clip_repository.list_by_project(session, project_id)


def list_selected_clips(session: Session, project_id: str) -> list[Clip]:
    first_per_block: dict[int, Clip] = {}
    for clip in clip_repository.list_selected_for_render(session, project_id):
        first_per_block.setdefault(clip.block_number, clip)
    return list(first_per_block.values())


def get_owned_clip(session: Session, user_id: str, clip_id: str) -> Clip:
    clip = clip_repository.get_by_id(session, clip_id)
    if clip is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Clip not found")
    projects_service.get_project(session, user_id, clip.project_id)
    return clip


def update_clip(session: Session, user_id: str, clip_id: str, data: ClipUpdate) -> Clip:
    clip = get_owned_clip(session, user_id, clip_id)
    fields = data.model_dump(exclude_unset=True)
    selected = fields.pop("selected", None)
    for field, value in fields.items():
        setattr(clip, field, value)

    error = trim_error(clip)
    if error:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=error)

    if selected is True:
        _apply_selection(session, clip)
    elif selected is False:
        clip.selected = False
    session.commit()
    return clip


def delete_clip(session: Session, user_id: str, clip_id: str) -> None:
    clip = get_owned_clip(session, user_id, clip_id)
    clip_edit_request_repository.delete_by_clip_ids(session, [clip.id])
    clip_repository.delete(session, clip)
    session.commit()
    storage_client.delete(clip.storage_key)


def delete_project_data(session: Session, project_id: str) -> None:
    clips = clip_repository.list_by_project(session, project_id)
    if not clips:
        return
    clip_edit_request_repository.delete_by_clip_ids(session, [clip.id for clip in clips])
    for clip in clips:
        clip_repository.delete(session, clip)
        storage_client.delete(clip.storage_key)
