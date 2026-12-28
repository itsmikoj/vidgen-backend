import os
import threading

from faster_whisper import WhisperModel

from vidgen.external.transcription.transcription_port import TranscribedWord, TranscriptionPort

MAX_CONCURRENT_TRANSCRIPTIONS = 4


class WhisperAdapter(TranscriptionPort):
    def __init__(self, model_size: str, download_root: str) -> None:
        self._model_size = model_size
        self._download_root = download_root
        self._model: WhisperModel | None = None
        self._load_lock = threading.Lock()

    def _get_model(self) -> WhisperModel:
        if self._model is None:
            with self._load_lock:
                if self._model is None:
                    cpu_threads = max(1, (os.cpu_count() or 4) // MAX_CONCURRENT_TRANSCRIPTIONS)
                    self._model = WhisperModel(
                        self._model_size, device="cpu", compute_type="int8",
                        download_root=self._download_root, cpu_threads=cpu_threads,
                    )
        return self._model

    def transcribe_words(
        self, path_or_url: str, language: str | None = None, initial_prompt: str | None = None
    ) -> list[TranscribedWord]:
        model = self._get_model()
        segments, _ = model.transcribe(
            path_or_url,
            language=language,
            initial_prompt=initial_prompt,
            word_timestamps=True,
        )
        return [
            TranscribedWord(text=word.word.strip(), start=word.start, end=word.end)
            for segment in segments
            for word in (segment.words or [])
        ]
