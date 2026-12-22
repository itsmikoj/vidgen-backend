from abc import ABC, abstractmethod


class VideoEditorPort(ABC):
    @abstractmethod
    def edit_video(self, source_path: str, prompt: str, output_dir: str) -> str:
        ...
