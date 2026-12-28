from enum import StrEnum

from vidgen.modules.clips.constants import FPS

OUTPUT_FPS = int(FPS)


class OutputQuality(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


VIDEO_KBPS = {
    OutputQuality.LOW: 800,
    OutputQuality.MEDIUM: 1500,
    OutputQuality.HIGH: 2500,
}
AUDIO_KBPS = 192
DEFAULT_AUDIO_RATE = 48000
DEFAULT_AUDIO_CHANNELS = 2


class JobStage(StrEnum):
    PREPARING = "preparing"
    TRANSCRIBING = "transcribing"
    JOINING = "joining"
    UPLOADING = "uploading"
    DONE = "done"


VIDEO_JOB_TIMEOUT_S = 900
RECENT_JOBS_LIMIT = 10
MAX_PARALLEL_CLIPS = 4
DOWNLOAD_PARALLELISM = 8

SUBTITLE_GAP_MAX_S = 0.6
SUBTITLE_WORDS_MAX = 10
SUBTITLE_END_PUNCT = (".", "?", "!")
SUBTITLE_DURATION_MIN_S = 0.5
