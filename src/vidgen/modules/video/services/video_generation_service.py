import hashlib
from concurrent.futures import ThreadPoolExecutor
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
from vidgen.modules.projects import repository as projects_repository
from vidgen.modules.projects import service as projects_service
from vidgen.modules.video.constants import (
    AUDIO_KBPS,
    DOWNLOAD_PARALLELISM,
    MAX_PARALLEL_CLIPS,
    OUTPUT_FPS,
    VIDEO_KBPS,
    JobStage,
    OutputQuality,
)
from vidgen.modules.video.utils.clip_joiner import build_joined, finalize_output
from vidgen.modules.video.utils.subtitle_ass_writer import build_ass
from vidgen.modules.video.utils.subtitle_cues import SubtitleCue, group_words_into_cues
from vidgen.modules.video.utils.timeline import ClipInput, clip_offsets, duration_on_grid

JOINED_CACHE_PATH = "videos/joined-cache.mp4"


def _download_clips(clips: list[Clip], tmp_dir: str) -> list[str]:
    paths = [str(Path(tmp_dir) / f"source-{idx:03d}.mp4") for idx in range(len(clips))]
    workers = max(1, min(len(clips), DOWNLOAD_PARALLELISM))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(lambda pair: storage_client.download(pair[0].storage_key, pair[1]), zip(clips, paths)))
    return paths


def _build_clip_input(clip: Clip, local_path: str) -> ClipInput:
    if clip.duration_s is None:
        clip.duration_s = media_client.probe(local_path).duration
    start, end = trim_bounds(clip)
    if end is None:
        raise ValueError(f"Clip {clip.id} has no duration (status: {clip.status})")
    return ClipInput(path=local_path, start=start, end=end, native_duration=clip.duration_s)


def _clip_input_from_cache(clip: Clip) -> ClipInput:
    start, end = trim_bounds(clip)
    if end is None:
        raise ValueError(f"Clip {clip.id} has no duration (status: {clip.status})")
    return ClipInput(path="", start=start, end=end, native_duration=clip.duration_s)


def _clips_fingerprint(clips: list[Clip], output_format: str) -> str:
    raw = output_format + "|" + "|".join(
        f"{clip.id}:{clip.storage_key}:{clip.trim_start_s}:{clip.trim_end_s}" for clip in clips
    )
    return hashlib.sha256(raw.encode()).hexdigest()


def _try_reuse_joined_cache(
    session: Session, project_id: str, fingerprint: str, clips: list[Clip], joined_path: str
) -> list[ClipInput] | None:
    project = projects_repository.get_by_id(session, project_id)
    if project is None or project.joined_cache_fingerprint != fingerprint:
        return None
    if any(clip.duration_s is None for clip in clips):
        return None
    try:
        storage_client.download(f"{project_id}/{JOINED_CACHE_PATH}", joined_path)
    except Exception:
        return None
    return [_clip_input_from_cache(clip) for clip in clips]


def _shift(cues: list[SubtitleCue] | list[TranscriptCue], offset: float) -> list[SubtitleCue]:
    return [SubtitleCue(cue.start + offset, cue.end + offset, cue.text) for cue in cues]


def _transcribe_clip(
    clip_input: ClipInput, idx: int, tmp_dir: str, language: str | None
) -> list[SubtitleCue]:
    clip_duration = duration_on_grid(clip_input.end - clip_input.start, OUTPUT_FPS)
    audio_path = str(Path(tmp_dir) / f"audio-{idx:03d}.wav")
    media_client.extract_audio(clip_input.path, clip_input.start, clip_duration, audio_path)
    words = transcription_client.transcribe_words(audio_path, language)
    return group_words_into_cues(words, clip_duration)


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
        fingerprint = _clips_fingerprint(clips, output_format)
        needs_transcription = subtitles_enabled and (
            regenerate_transcription or any(transcript_service.cached_cues(clip) is None for clip in clips)
        )

        with TemporaryDirectory(prefix="video-job-") as tmp_dir:
            joined_path = str(Path(tmp_dir) / "joined.mp4")
            clip_inputs = None
            if not needs_transcription:
                clip_inputs = _try_reuse_joined_cache(
                    session, job.project_id, fingerprint, clips, joined_path
                )
            used_cached_join = clip_inputs is not None

            if not used_cached_join:
                local_paths = _download_clips(clips, tmp_dir)
                clip_inputs = [
                    _build_clip_input(clip, path) for clip, path in zip(clips, local_paths)
                ]

            all_cues: list[SubtitleCue] = []
            if subtitles_enabled:
                job.stage = JobStage.TRANSCRIBING
                session.commit()
                offsets = clip_offsets(clip_inputs, OUTPUT_FPS)
                cues_by_index: dict[int, list[SubtitleCue]] = {}
                pending = []
                for idx, (clip, clip_input, offset) in enumerate(zip(clips, clip_inputs, offsets)):
                    cached = None if regenerate_transcription else transcript_service.cached_cues(clip)
                    if cached is not None:
                        cues_by_index[idx] = _shift(cached, offset)
                    else:
                        pending.append((idx, clip, clip_input, offset))

                if pending:
                    workers = max(1, min(len(pending), MAX_PARALLEL_CLIPS))
                    with ThreadPoolExecutor(max_workers=workers) as pool:
                        futures = {
                            pool.submit(_transcribe_clip, clip_input, idx, tmp_dir, language): (
                                idx, clip, offset,
                            )
                            for idx, clip, clip_input, offset in pending
                        }
                        for future, (idx, clip, offset) in futures.items():
                            cues = future.result()
                            transcript_service.save_clip_transcript(
                                clip,
                                [TranscriptCue(start=c.start, end=c.end, text=c.text) for c in cues],
                            )
                            cues_by_index[idx] = _shift(cues, offset)
                    session.commit()

                for idx in range(len(clips)):
                    all_cues += cues_by_index[idx]

            ass_content = None
            if all_cues:
                style = projects_service.get_subtitle_style(session, job.project_id)
                ass_content = build_ass(all_cues, style.model_dump(), WIDTH, HEIGHT)

            job.stage = JobStage.JOINING
            session.commit()

            if not used_cached_join:
                build_joined(clip_inputs, joined_path, WIDTH, HEIGHT, OUTPUT_FPS, video_kbps, AUDIO_KBPS, tmp_dir)
                try:
                    storage_client.put_object(
                        f"{job.project_id}/{JOINED_CACHE_PATH}", joined_path, content_type="video/mp4"
                    )
                    project = projects_repository.get_by_id(session, job.project_id)
                    if project is not None:
                        project.joined_cache_fingerprint = fingerprint
                except Exception:
                    pass
                session.commit()

            output_path = str(Path(tmp_dir) / "output.mp4")
            finalize_output(joined_path, output_path, video_kbps, tmp_dir, ass_content)

            job.stage = JobStage.UPLOADING
            session.commit()

            result_key = f"{job.project_id}/videos/{job.id}.mp4"
            storage_client.put_object(result_key, output_path, content_type="video/mp4")

        job.status, job.stage, job.result_storage_key = JobStatus.DONE, JobStage.DONE, result_key
        session.commit()
    except Exception as error:
        job = repository.get_job(session, job_id)
        if job is not None:
            job.status, job.error = JobStatus.FAILED, str(error)
            session.commit()
    finally:
        session.close()
