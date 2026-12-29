from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass


@dataclass
class ClipSource:
    local_path: Callable[[], str]
    download_url: Callable[[], str]


class VideoEditorPort(ABC):
    @abstractmethod
    def edit_video(self, source: ClipSource, prompt: str, output_dir: str) -> str:
        ...
