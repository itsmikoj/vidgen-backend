from sqlalchemy import select
from sqlalchemy.orm import Session

from vidgen.modules.video.models import VideoJob


def get_job(session: Session, job_id: str) -> VideoJob | None:
    return session.get(VideoJob, job_id)


def add_job(session: Session, job: VideoJob) -> None:
    session.add(job)


def delete_job(session: Session, job: VideoJob) -> None:
    session.delete(job)


def list_jobs_by_project(session: Session, project_id: str) -> list[VideoJob]:
    return list(session.scalars(select(VideoJob).where(VideoJob.project_id == project_id)))


def list_recent_jobs(session: Session, project_id: str, limit: int) -> list[VideoJob]:
    stmt = (
        select(VideoJob)
        .where(VideoJob.project_id == project_id)
        .order_by(VideoJob.created_at.desc())
        .limit(limit)
    )
    return list(session.scalars(stmt))
