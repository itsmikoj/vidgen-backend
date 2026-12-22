from fastapi import APIRouter, status

from vidgen.core.security import CurrentUserId
from vidgen.external.database.database_client import DbSession
from vidgen.modules.projects import service
from vidgen.modules.projects.schemas import ProjectCreate, ProjectOut, ProjectUpdate

router = APIRouter(prefix="/projects", tags=["projects"])


@router.get("", response_model=list[ProjectOut])
def list_projects(user_id: CurrentUserId, session: DbSession) -> list[ProjectOut]:
    return [ProjectOut.model_validate(p) for p in service.list_projects(session, user_id)]


@router.post("", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
def create_project(data: ProjectCreate, user_id: CurrentUserId, session: DbSession) -> ProjectOut:
    return ProjectOut.model_validate(service.create_project(session, user_id, data))


@router.get("/{project_id}", response_model=ProjectOut)
def get_project(project_id: str, user_id: CurrentUserId, session: DbSession) -> ProjectOut:
    return ProjectOut.model_validate(service.get_project(session, user_id, project_id))


@router.patch("/{project_id}", response_model=ProjectOut)
def update_project(
    project_id: str, data: ProjectUpdate, user_id: CurrentUserId, session: DbSession
) -> ProjectOut:
    return ProjectOut.model_validate(service.update_project(session, user_id, project_id, data))


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(project_id: str, user_id: CurrentUserId, session: DbSession) -> None:
    service.delete_project(session, user_id, project_id)
