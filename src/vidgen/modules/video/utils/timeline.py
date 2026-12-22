from dataclasses import dataclass


@dataclass
class ClipInput:
    path: str
    start: float
    end: float
    native_duration: float | None = None


def duration_on_grid(duration: float, fps: int) -> float:
    return round(duration * fps) / fps


def clip_offsets(clips: list[ClipInput], fps: int) -> list[float]:
    offsets = []
    offset = 0.0
    for clip in clips:
        offsets.append(offset)
        offset += duration_on_grid(clip.end - clip.start, fps)
    return offsets
