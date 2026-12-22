from dataclasses import dataclass

from vidgen.external.transcription.transcription_port import TranscribedWord
from vidgen.modules.video.constants import (
    SUBTITLE_DURATION_MIN_S,
    SUBTITLE_END_PUNCT,
    SUBTITLE_GAP_MAX_S,
    SUBTITLE_WORDS_MAX,
)


@dataclass
class SubtitleCue:
    start: float
    end: float
    text: str


def group_words_into_cues(words: list[TranscribedWord], clip_duration: float) -> list[SubtitleCue]:
    groups = _split_into_groups(words)
    _merge_short_groups(groups, clip_duration)
    return [_group_to_cue(group, clip_duration) for group in groups]


def _split_into_groups(words: list[TranscribedWord]) -> list[list[TranscribedWord]]:
    groups: list[list[TranscribedWord]] = []
    current: list[TranscribedWord] = []
    for word in words:
        if current:
            pause = word.start - current[-1].end
            ends_sentence = current[-1].text.strip().endswith(SUBTITLE_END_PUNCT)
            if pause > SUBTITLE_GAP_MAX_S or len(current) >= SUBTITLE_WORDS_MAX or ends_sentence:
                groups.append(current)
                current = []
        current.append(word)
    if current:
        groups.append(current)
    return groups


def _merge_short_groups(groups: list[list[TranscribedWord]], clip_duration: float) -> None:
    i = 0
    while i < len(groups):
        duration = min(groups[i][-1].end, clip_duration) - max(groups[i][0].start, 0.0)
        if duration >= SUBTITLE_DURATION_MIN_S or len(groups) <= 1:
            i += 1
            continue
        if i + 1 < len(groups) and len(groups[i]) + len(groups[i + 1]) <= SUBTITLE_WORDS_MAX:
            groups[i] = groups[i] + groups.pop(i + 1)
            continue
        if i > 0 and len(groups[i - 1]) + len(groups[i]) <= SUBTITLE_WORDS_MAX:
            groups[i - 1] = groups[i - 1] + groups.pop(i)
            i -= 1
            continue
        i += 1


def _group_to_cue(group: list[TranscribedWord], clip_duration: float) -> SubtitleCue:
    start = max(group[0].start, 0.0)
    end = min(group[-1].end, clip_duration)
    end = max(end, min(start + SUBTITLE_DURATION_MIN_S, clip_duration))
    text = " ".join(word.text for word in group)
    return SubtitleCue(start=start, end=end, text=text)
