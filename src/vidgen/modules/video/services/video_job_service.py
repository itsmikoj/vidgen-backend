from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from vidgen.core.jobs import JobStatus, fail_if_stale
from vidgen.external.queue import queue_client
from vidgen.external.storage import storage_client
from vidgen.modules.projects import service as projects_service
from vidgen.modules.video import repository
from vidgen.modules.video.constants import RECENT_JOBS_LIMIT, VIDEO_JOB_TIMEOUT_S, OutputQuality
from vidgen.modules.video.models import VideoJob
from vidgen.modules.video.schemas import GenerateRequest
from vidgen.modules.video.services.video_generation_service import run_video_generation


def _quality_or_default(value: str) -> OutputQuality:
    try:
        return OutputQuality(value)
    except ValueError:
        return OutputQuality.HIGH


def create_job(session: Session, user_id: str, data: GenerateRequest) -> VideoJob:
    project = projects_service.get_project(session, user_id, data.project_id)
    subtitles_enabled = (
        project.subtitles_enabled if data.subtitles_enabled is None else data.subtitles_enabled
    )
    output_format = data.output_format or _quality_or_default(project.output_format)

    job = VideoJob(project_id=data.project_id)
    repository.add_job(session, job)
    session.commit()

    try:
        queue_client.enqueue(
            run_video_generation,
            job.id,
            subtitles_enabled,
            output_format.value,
            data.regenerate_transcription,
            data.language,
            job_timeout=VIDEO_JOB_TIMEOUT_S,
        )
    except Exception:  # queue boundary: the job must record that it never started
        job.status, job.error = JobStatus.FAILED, "Queue unavailable"
        session.commit()
    return job


def _expire_stale(session: Session, jobs: list[VideoJob]) -> None:
    if any([fail_if_stale(job, VIDEO_JOB_TIMEOUT_S) for job in jobs]):
        session.commit()


def get_job(session: Session, user_id: str, job_id: str) -> VideoJob:
    job = repository.get_job(session, job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    projects_service.get_project(session, user_id, job.project_id)
    _expire_stale(session, [job])
    return job


def list_jobs(session: Session, user_id: str, project_id: str) -> list[VideoJob]:
    projects_service.get_project(session, user_id, project_id)
    jobs = repository.list_recent_jobs(session, project_id, RECENT_JOBS_LIMIT)
    _expire_stale(session, jobs)
    return jobs


def delete_project_data(session: Session, project_id: str) -> None:
    for job in repository.list_jobs_by_project(session, project_id):
        repository.delete_job(session, job)
        if job.result_storage_key:
            storage_client.delete(job.result_storage_key)
