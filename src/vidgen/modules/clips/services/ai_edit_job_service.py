from pathlib import Path
from tempfile import TemporaryDirectory

from vidgen.core.jobs import JobStatus
from vidgen.external.database.database_client import create_session
from vidgen.external.storage import storage_client
from vidgen.external.video_editor import video_editor_client
from vidgen.external.video_editor.video_editor_port import ClipSource
from vidgen.modules.clips.repositories import clip_edit_request_repository, clip_repository
from vidgen.modules.clips.services.clip_registration_service import (
    next_option_number,
    register_clip_record,
)
from vidgen.modules.clips.services.clips_service import select_option
from vidgen.modules.clips.utils.clip_validation import normalize_clip_to_spec
from vidgen.modules.clips.utils.storage_keys import build_storage_key


def run_ai_edit_job(request_id: str) -> None:
    session = create_session()
    try:
        edit_request = clip_edit_request_repository.get_by_id(session, request_id)
        if edit_request is None:
            return

        source_clip = clip_repository.get_by_id(session, edit_request.clip_id)
        if source_clip is None:
            edit_request.status, edit_request.error = JobStatus.FAILED, "Source clip not found"
            session.commit()
            return

        edit_request.status = JobStatus.PROCESSING
        session.commit()

        with TemporaryDirectory(prefix="ai-edit-") as tmp_dir:
            downloaded_path: str | None = None

            def _local_path() -> str:
                nonlocal downloaded_path
                if downloaded_path is None:
                    downloaded_path = str(Path(tmp_dir) / "source.mp4")
                    storage_client.download(source_clip.storage_key, downloaded_path)
                return downloaded_path

            source = ClipSource(
                local_path=_local_path,
                download_url=lambda: storage_client.generate_download_url(source_clip.storage_key),
            )
            result_path = video_editor_client.edit_video(source, edit_request.prompt, tmp_dir)

            normalized_path = str(Path(tmp_dir) / "normalized.mp4")
            normalize_clip_to_spec(result_path, normalized_path)

            option_number = next_option_number(session, source_clip.project_id, source_clip.block_number)
            result_key = build_storage_key(
                source_clip.project_id, source_clip.block_number, option_number, "edit.mp4"
            )
            storage_client.put_object(result_key, normalized_path, content_type="video/mp4")

        result_clip = register_clip_record(
            session, source_clip.project_id, source_clip.block_number, option_number, result_key
        )
        select_option(session, source_clip.project_id, source_clip.block_number, result_clip.id)

        edit_request.status, edit_request.result_clip_id = JobStatus.DONE, result_clip.id
        session.commit()
    except Exception as error:
        edit_request = clip_edit_request_repository.get_by_id(session, request_id)
        if edit_request is not None:
            edit_request.status, edit_request.error = JobStatus.FAILED, str(error)
            session.commit()
    finally:
        session.close()
