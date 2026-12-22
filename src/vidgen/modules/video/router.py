from fastapi import APIRouter, status

from vidgen.core import events
from vidgen.core.security import CurrentUserId
from vidgen.external.database.database_client import DbSession
from vidgen.external.storage import storage_client
from vidgen.modules.video.models import VideoJob
from vidgen.modules.video.schemas import GenerateRequest, VideoJobOut
from vidgen.modules.video.services import video_job_service as service

router = APIRouter(prefix="/video", tags=["video"])

events.subscribe(events.PROJECT_DELETED, service.delete_project_data)


def _to_job_out(job: VideoJob) -> VideoJobOut:
    job_out = VideoJobOut.model_validate(job)
    if job.result_storage_key:
        job_out.result_url = storage_client.generate_download_url(job.result_storage_key)
    return job_out


@router.post("/generate", response_model=VideoJobOut, status_code=status.HTTP_201_CREATED)
def generate(data: GenerateRequest, user_id: CurrentUserId, session: DbSession) -> VideoJobOut:
    return _to_job_out(service.create_job(session, user_id, data))


@router.get("", response_model=list[VideoJobOut])
def list_jobs(project_id: str, user_id: CurrentUserId, session: DbSession) -> list[VideoJobOut]:
    return [_to_job_out(job) for job in service.list_jobs(session, user_id, project_id)]


@router.get("/{job_id}", response_model=VideoJobOut)
def get_job(job_id: str, user_id: CurrentUserId, session: DbSession) -> VideoJobOut:
    return _to_job_out(service.get_job(session, user_id, job_id))
