from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from vidgen.core import events
from vidgen.external.storage import storage_client
from vidgen.modules.projects import repository
from vidgen.modules.projects.models import Project
from vidgen.modules.projects.schemas import ProjectCreate, ProjectUpdate, SubtitleStyle
from vidgen.modules.projects.utils.subtitle_style import style_from_column, style_to_column


def create_project(session: Session, user_id: str, data: ProjectCreate) -> Project:
    project = Project(user_id=user_id, name=data.name)
    repository.add(session, project)
    session.commit()
    return project


def list_projects(session: Session, user_id: str) -> list[Project]:
    return repository.list_by_user(session, user_id)


def get_project(session: Session, user_id: str, project_id: str) -> Project:
    project = repository.get_by_id(session, project_id)
    if project is None or project.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return project


def update_project(
    session: Session, user_id: str, project_id: str, data: ProjectUpdate
) -> Project:
    project = get_project(session, user_id, project_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        if field == "subtitle_style" and value is not None:
            value = style_to_column(value)
        setattr(project, field, value)
    session.commit()
    return project


def delete_project(session: Session, user_id: str, project_id: str) -> None:
    project = get_project(session, user_id, project_id)
    events.publish(events.PROJECT_DELETED, session=session, project_id=project.id)
    repository.delete(session, project)
    session.commit()
    storage_client.delete_prefix(project.id)


def get_subtitle_style(session: Session, project_id: str) -> SubtitleStyle:
    project = repository.get_by_id(session, project_id)
    return SubtitleStyle(**style_from_column(project.subtitle_style if project else None))
