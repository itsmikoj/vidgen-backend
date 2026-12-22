from vidgen.core.config import get_settings
from vidgen.external.transcription.adapters.whisper_adapter import WhisperAdapter
from vidgen.external.transcription.transcription_port import TranscribedWord

_adapter = WhisperAdapter(get_settings().whisper_model, get_settings().whisper_model_dir)


def transcribe_words(
    path_or_url: str, language: str | None = None, initial_prompt: str | None = None
) -> list[TranscribedWord]:
    language = language or get_settings().transcription_language
    return _adapter.transcribe_words(
        path_or_url, None if language == "auto" else language, initial_prompt
    )
