from fractions import Fraction

from vidgen.external.media.adapters.ffmpeg_adapter import FfmpegAdapter
from vidgen.external.media.media_port import MediaError, MediaInfo

_adapter = FfmpegAdapter()

__all__ = [
    "MediaError", "MediaInfo", "probe", "extract_audio", "fit_to_frame",
    "transcode_segment", "remux", "concat_copy", "burn_subtitles",
]


def probe(path_or_url: str) -> MediaInfo:
    return _adapter.probe(path_or_url)


def extract_audio(source: str, start: float, duration: float, output: str) -> None:
    _adapter.extract_audio(source, start, duration, output)


def fit_to_frame(source: str, output: str, width: int, height: int, fps: Fraction) -> None:
    _adapter.fit_to_frame(source, output, width, height, fps)


def transcode_segment(
    source: str, output: str, start: float, duration: float, width: int, height: int,
    fps: int, video_kbps: int, audio_kbps: int, audio_rate: int, audio_channels: int,
    threads: int,
) -> None:
    _adapter.transcode_segment(
        source, output, start, duration, width, height, fps, video_kbps, audio_kbps,
        audio_rate, audio_channels, threads,
    )


def remux(source: str, output: str, faststart: bool = False) -> None:
    _adapter.remux(source, output, faststart)


def concat_copy(paths: list[str], output: str, work_dir: str) -> None:
    _adapter.concat_copy(paths, output, work_dir)


def burn_subtitles(source: str, output: str, subtitles_path: str, video_kbps: int) -> None:
    _adapter.burn_subtitles(source, output, subtitles_path, video_kbps)
