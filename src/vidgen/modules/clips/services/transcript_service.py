from sqlalchemy.orm import Session

from vidgen.modules.clips.models import Clip
from vidgen.modules.clips.repositories import clip_repository
from vidgen.modules.clips.schemas import ClipTranscriptOut, TranscriptCue, TranscriptSaveItem
from vidgen.modules.clips.utils.clip_trim import trim_bounds
from vidgen.modules.clips.utils.transcript_json import cues_from_json, cues_to_json
from vidgen.modules.projects import service as projects_service


def cached_cues(clip: Clip) -> list[TranscriptCue] | None:
    if not clip.transcript_cues:
        return None
    start, end = trim_bounds(clip)
    if clip.transcript_trim_start_s != start or clip.transcript_trim_end_s != end:
        return None
    return cues_from_json(clip.transcript_cues)


def save_clip_transcript(clip: Clip, cues: list[TranscriptCue]) -> None:
    start, end = trim_bounds(clip)
    clip.transcript_cues = cues_to_json(cues)
    clip.transcript_trim_start_s = start
    clip.transcript_trim_end_s = end


def clear_clip_transcript(clip: Clip) -> None:
    clip.transcript_cues = None
    clip.transcript_trim_start_s = None
    clip.transcript_trim_end_s = None


def get_transcripts(session: Session, user_id: str, project_id: str) -> list[ClipTranscriptOut]:
    projects_service.get_project(session, user_id, project_id)
    clips = clip_repository.list_selected_for_render(session, project_id)
    return [
        ClipTranscriptOut(
            clip_id=clip.id,
            block_number=clip.block_number,
            cues=cached_cues(clip) or [],
        )
        for clip in clips
    ]


def save_transcripts(
    session: Session, user_id: str, project_id: str, items: list[TranscriptSaveItem]
) -> None:
    projects_service.get_project(session, user_id, project_id)
    clip_ids = [item.clip_id for item in items]
    clips_by_id = {clip.id: clip for clip in clip_repository.list_by_ids(session, project_id, clip_ids)}
    for item in items:
        clip = clips_by_id.get(item.clip_id)
        if clip is not None:
            save_clip_transcript(clip, item.cues)
    session.commit()
