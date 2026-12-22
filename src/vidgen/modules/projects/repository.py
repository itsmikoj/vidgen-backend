from sqlalchemy import select
from sqlalchemy.orm import Session

from vidgen.modules.projects.models import Project


def get_by_id(session: Session, project_id: str) -> Project | None:
    return session.get(Project, project_id)


def list_by_user(session: Session, user_id: str) -> list[Project]:
    return list(session.scalars(select(Project).where(Project.user_id == user_id)))


def add(session: Session, project: Project) -> None:
    session.add(project)


def delete(session: Session, project: Project) -> None:
    session.delete(project)
