from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class TranscribedWord:
    text: str
    start: float
    end: float


class TranscriptionPort(ABC):
    @abstractmethod
    def transcribe_words(
        self, path_or_url: str, language: str | None = None, initial_prompt: str | None = None
    ) -> list[TranscribedWord]:
        ...
