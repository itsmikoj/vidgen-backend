import json

from vidgen.modules.clips.schemas import TranscriptCue


def cues_to_json(cues: list[TranscriptCue]) -> str:
    return json.dumps([cue.model_dump() for cue in cues])


def cues_from_json(raw: str) -> list[TranscriptCue]:
    return [TranscriptCue(**item) for item in json.loads(raw)]
