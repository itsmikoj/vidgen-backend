from vidgen.modules.clips.constants import TRIM_TOLERANCE_S
from vidgen.modules.clips.models import Clip


def trim_bounds(clip: Clip) -> tuple[float, float | None]:
    start = clip.trim_start_s or 0.0
    end = clip.trim_end_s if clip.trim_end_s is not None else clip.duration_s
    return start, end


def trim_error(clip: Clip) -> str | None:
    start, end = trim_bounds(clip)
    if end is None:
        return None
    if start >= end:
        return "trim_start_s must be lower than trim_end_s"
    if clip.duration_s is not None and end > clip.duration_s + TRIM_TOLERANCE_S:
        return "trim_end_s is longer than the clip"
    return None
