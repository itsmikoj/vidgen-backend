from sqlalchemy.orm import Session

from vidgen.core.jobs import JobStatus, fail_if_stale
from vidgen.external.queue import queue_client
from vidgen.modules.clips.constants import AI_EDIT_TIMEOUT_S
from vidgen.modules.clips.models import ClipEditRequest
from vidgen.modules.clips.repositories import clip_edit_request_repository
from vidgen.modules.clips.services.ai_edit_job_service import run_ai_edit_job
from vidgen.modules.clips.services.clips_service import get_owned_clip
from vidgen.modules.projects import service as projects_service


def request_edit(session: Session, user_id: str, clip_id: str, prompt: str) -> ClipEditRequest:
    get_owned_clip(session, user_id, clip_id)

    edit_request = ClipEditRequest(clip_id=clip_id, prompt=prompt)
    clip_edit_request_repository.add(session, edit_request)
    session.commit()

    try:
        edit_request.external_ref = queue_client.enqueue(
            run_ai_edit_job, edit_request.id, job_timeout=AI_EDIT_TIMEOUT_S
        )
    except Exception:  # queue boundary: the request must record that it never started
        edit_request.status, edit_request.error = JobStatus.FAILED, "Queue unavailable"
    session.commit()
    return edit_request


def list_requests(session: Session, user_id: str, project_id: str) -> list[ClipEditRequest]:
    projects_service.get_project(session, user_id, project_id)
    requests = clip_edit_request_repository.list_by_project(session, project_id)
    if any([fail_if_stale(request, AI_EDIT_TIMEOUT_S) for request in requests]):
        session.commit()
    return requests
