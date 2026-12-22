from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from vidgen.modules.clips.models import Clip, ClipEditRequest


def get_by_id(session: Session, request_id: str) -> ClipEditRequest | None:
    return session.get(ClipEditRequest, request_id)


def add(session: Session, edit_request: ClipEditRequest) -> None:
    session.add(edit_request)


def delete_by_clip_ids(session: Session, clip_ids: list[str]) -> None:
    session.execute(delete(ClipEditRequest).where(ClipEditRequest.clip_id.in_(clip_ids)))


def list_by_project(session: Session, project_id: str) -> list[ClipEditRequest]:
    stmt = (
        select(ClipEditRequest)
        .join(Clip, Clip.id == ClipEditRequest.clip_id)
        .where(Clip.project_id == project_id)
        .order_by(ClipEditRequest.created_at.desc())
    )
    return list(session.scalars(stmt))
