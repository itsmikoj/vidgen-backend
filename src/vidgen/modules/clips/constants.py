from enum import StrEnum
from fractions import Fraction

WIDTH, HEIGHT = 480, 854
FPS = Fraction(24, 1)
TRIM_TOLERANCE_S = 0.05

AI_EDIT_TIMEOUT_S = 1800


class ClipStatus(StrEnum):
    PENDING = "pending"
    VALID = "valid"
    INVALID = "invalid"
