from abc import ABC, abstractmethod
from dataclasses import dataclass
from fractions import Fraction


class MediaError(Exception):
    pass


@dataclass(frozen=True)
class VideoStream:
    width: int
    height: int
    fps: Fraction
    codec: str
    pix_fmt: str


@dataclass(frozen=True)
class AudioStream:
    codec: str
    sample_rate: int
    channels: int


@dataclass(frozen=True)
class MediaInfo:
    duration: float
    video: VideoStream | None
    audio: AudioStream | None


class MediaPort(ABC):
    @abstractmethod
    def probe(self, path_or_url: str) -> MediaInfo:
        ...

    @abstractmethod
    def extract_audio(self, source: str, start: float, duration: float, output: str) -> None:
        ...

    @abstractmethod
    def fit_to_frame(self, source: str, output: str, width: int, height: int, fps: Fraction) -> None:
        ...

    @abstractmethod
    def transcode_segment(
        self, source: str, output: str, start: float, duration: float, width: int, height: int,
        fps: int, video_kbps: int, audio_kbps: int, audio_rate: int, audio_channels: int,
        threads: int,
    ) -> None:
        ...

    @abstractmethod
    def remux(self, source: str, output: str, faststart: bool = False) -> None:
        ...

    @abstractmethod
    def concat_copy(self, paths: list[str], output: str, work_dir: str) -> None:
        ...

    @abstractmethod
    def burn_subtitles(self, source: str, output: str, subtitles_path: str, video_kbps: int) -> None:
        ...
