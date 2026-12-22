from enum import StrEnum
from fractions import Fraction

WIDTH, HEIGHT = 480, 854
FPS = Fraction(24, 1)
CODEC_VIDEO = "h264"
CODEC_AUDIO = "aac"
DURATION_MIN = 4.04
DURATION_MAX = 26.04
TOLERANCE = 0.005
TRIM_TOLERANCE_S = 0.05

AI_EDIT_TIMEOUT_S = 1800


class ClipStatus(StrEnum):
    PENDING = "pending"
    VALID = "valid"
    INVALID = "invalid"
