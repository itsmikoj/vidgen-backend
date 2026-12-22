from sqlalchemy import func, select
from sqlalchemy.orm import Session

from vidgen.modules.clips.models import Clip


def get_by_id(session: Session, clip_id: str) -> Clip | None:
    return session.get(Clip, clip_id)


def add(session: Session, clip: Clip) -> None:
    session.add(clip)


def delete(session: Session, clip: Clip) -> None:
    session.delete(clip)


def get_by_option(
    session: Session, project_id: str, block_number: int, option_number: int
) -> Clip | None:
    stmt = select(Clip).where(
        Clip.project_id == project_id,
        Clip.block_number == block_number,
        Clip.option_number == option_number,
    )
    return session.scalar(stmt)


def list_by_project(session: Session, project_id: str) -> list[Clip]:
    return list(session.scalars(select(Clip).where(Clip.project_id == project_id)))


def list_by_block(session: Session, project_id: str, block_number: int) -> list[Clip]:
    stmt = select(Clip).where(Clip.project_id == project_id, Clip.block_number == block_number)
    return list(session.scalars(stmt))


def list_by_ids(session: Session, project_id: str, clip_ids: list[str]) -> list[Clip]:
    stmt = select(Clip).where(Clip.project_id == project_id, Clip.id.in_(clip_ids))
    return list(session.scalars(stmt))


def list_selected_for_render(session: Session, project_id: str) -> list[Clip]:
    stmt = (
        select(Clip)
        .where(Clip.project_id == project_id, Clip.included.is_(True), Clip.selected.is_(True))
        .order_by(Clip.block_number, Clip.option_number)
    )
    return list(session.scalars(stmt))


def max_option_number(session: Session, project_id: str, block_number: int) -> int | None:
    stmt = select(func.max(Clip.option_number)).where(
        Clip.project_id == project_id, Clip.block_number == block_number
    )
    return session.scalar(stmt)
