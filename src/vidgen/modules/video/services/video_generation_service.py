from pathlib import Path
from tempfile import TemporaryDirectory

from sqlalchemy.orm import Session

from vidgen.core.jobs import JobStatus
from vidgen.external.database.database_client import create_session
from vidgen.external.media import media_client
from vidgen.external.storage import storage_client
from vidgen.external.transcription import transcription_client
from vidgen.modules.clips.constants import HEIGHT, WIDTH
from vidgen.modules.clips.models import Clip
from vidgen.modules.clips.schemas import TranscriptCue
from vidgen.modules.clips.services import clips_service, transcript_service
from vidgen.modules.clips.utils.clip_trim import trim_bounds
from vidgen.modules.video import repository
from vidgen.modules.projects import service as projects_service
from vidgen.modules.video.constants import (
    AUDIO_KBPS,
    OUTPUT_FPS,
    VIDEO_KBPS,
    JobStage,
    OutputQuality,
)
from vidgen.modules.video.utils.clip_joiner import join_clips
from vidgen.modules.video.utils.subtitle_ass_writer import build_ass
from vidgen.modules.video.utils.subtitle_cues import SubtitleCue, group_words_into_cues
from vidgen.modules.video.utils.timeline import ClipInput, clip_offsets, duration_on_grid


def _build_clip_input(clip: Clip) -> ClipInput:
    start, end = trim_bounds(clip)
    if end is None:
        raise ValueError(f"Clip {clip.id} has no duration (status: {clip.status})")
    readable_path = storage_client.resolve_readable_path(clip.storage_key)
    return ClipInput(path=readable_path, start=start, end=end, native_duration=clip.duration_s)


def _shift(cues: list[SubtitleCue] | list[TranscriptCue], offset: float) -> list[SubtitleCue]:
    return [SubtitleCue(cue.start + offset, cue.end + offset, cue.text) for cue in cues]


def _cues_for_clip(
    session: Session,
    clip: Clip,
    clip_input: ClipInput,
    offset: float,
    idx: int,
    tmp_dir: str,
    regenerate_transcription: bool,
    language: str | None,
) -> list[SubtitleCue]:
    cached = None if regenerate_transcription else transcript_service.cached_cues(clip)
    if cached is not None:
        return _shift(cached, offset)

    clip_duration = duration_on_grid(clip_input.end - clip_input.start, OUTPUT_FPS)
    audio_path = str(Path(tmp_dir) / f"audio-{idx:03d}.wav")
    media_client.extract_audio(clip_input.path, clip_input.start, clip_duration, audio_path)
    words = transcription_client.transcribe_words(audio_path, language)
    cues = group_words_into_cues(words, clip_duration)

    transcript_service.save_clip_transcript(
        clip, [TranscriptCue(start=cue.start, end=cue.end, text=cue.text) for cue in cues]
    )
    session.commit()
    return _shift(cues, offset)


def run_video_generation(
    job_id: str,
    subtitles_enabled: bool,
    output_format: str,
    regenerate_transcription: bool = False,
    language: str | None = None,
) -> None:
    session = create_session()
    try:
        job = repository.get_job(session, job_id)
        if job is None:
            return
        clips = clips_service.list_selected_clips(session, job.project_id)
        if not clips:
            job.status, job.error = JobStatus.FAILED, "No clips selected"
            session.commit()
            return

        job.status, job.stage = JobStatus.PROCESSING, JobStage.PREPARING
        session.commit()

        video_kbps = VIDEO_KBPS[OutputQuality(output_format)]
        with TemporaryDirectory(prefix="video-job-") as tmp_dir:
            clip_inputs = [_build_clip_input(clip) for clip in clips]

            all_cues: list[SubtitleCue] = []
            if subtitles_enabled:
                job.stage = JobStage.TRANSCRIBING
                session.commit()
                offsets = clip_offsets(clip_inputs, OUTPUT_FPS)
                for idx, (clip, clip_input, offset) in enumerate(zip(clips, clip_inputs, offsets)):
                    all_cues += _cues_for_clip(
                        session, clip, clip_input, offset, idx, tmp_dir,
                        regenerate_transcription, language,
                    )

            ass_content = None
            if all_cues:
                style = projects_service.get_subtitle_style(session, job.project_id)
                ass_content = build_ass(all_cues, style.model_dump(), WIDTH, HEIGHT)

            job.stage = JobStage.JOINING
            session.commit()

            output_path = str(Path(tmp_dir) / "output.mp4")
            join_clips(
                clip_inputs, output_path, WIDTH, HEIGHT, OUTPUT_FPS, video_kbps, AUDIO_KBPS,
                tmp_dir, ass_content,
            )

            job.stage = JobStage.UPLOADING
            session.commit()

            result_key = f"{job.project_id}/videos/{job.id}.mp4"
            storage_client.put_object(result_key, output_path, content_type="video/mp4")

        job.status, job.stage, job.result_storage_key = JobStatus.DONE, JobStage.DONE, result_key
        session.commit()
    except Exception as error:  # worker boundary: any failure must land on the job row
        job = repository.get_job(session, job_id)
        if job is not None:
            job.status, job.error = JobStatus.FAILED, str(error)
            session.commit()
    finally:
        session.close()
