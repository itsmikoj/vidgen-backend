import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from vidgen.external.media import media_client
from vidgen.modules.video.constants import (
    DEFAULT_AUDIO_CHANNELS,
    DEFAULT_AUDIO_RATE,
    MAX_PARALLEL_CLIPS,
)
from vidgen.modules.video.utils.timeline import ClipInput, duration_on_grid

UNTRIMMED_TOLERANCE_S = 0.05


def _is_untrimmed(clip: ClipInput) -> bool:
    return (
        clip.native_duration is not None
        and abs(clip.start) < UNTRIMMED_TOLERANCE_S
        and abs(clip.end - clip.native_duration) < UNTRIMMED_TOLERANCE_S
    )


def normalize_clips_for_concat(
    clips: list[ClipInput],
    width: int,
    height: int,
    fps: int,
    video_kbps: int,
    audio_kbps: int,
    tmp_dir: str,
) -> list[str]:
    workers = max(1, min(len(clips), MAX_PARALLEL_CLIPS))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        infos = list(pool.map(lambda clip: media_client.probe(clip.path), clips))

    # Copying clips only works when all of them share the same stream parameters. In that
    # case a trimmed clip is re-encoded with the audio parameters of the others and the rest
    # is copied; otherwise every clip goes through the same transcode.
    uniform = len({(info.video, info.audio) for info in infos}) == 1
    trimmed = [not _is_untrimmed(clip) for clip in clips]
    if uniform and not any(trimmed):
        return [clip.path for clip in clips]

    audio = infos[0].audio if uniform else None
    audio_rate = audio.sample_rate if audio else DEFAULT_AUDIO_RATE
    audio_channels = audio.channels if audio else DEFAULT_AUDIO_CHANNELS
    threads_per_worker = max(1, (os.cpu_count() or 4) // workers)

    def prepare(item: tuple[int, ClipInput]) -> str:
        idx, clip = item
        if uniform and not trimmed[idx]:
            return clip.path
        out_path = str(Path(tmp_dir) / f"clip-{idx:03d}.mp4")
        media_client.transcode_segment(
            clip.path, out_path, clip.start, duration_on_grid(clip.end - clip.start, fps),
            width, height, fps, video_kbps, audio_kbps, audio_rate, audio_channels,
            threads_per_worker,
        )
        return out_path

    with ThreadPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(prepare, enumerate(clips)))
