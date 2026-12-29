from vidgen.core.config import get_settings
from vidgen.external.video_editor.adapters.gflow_adapter import GflowAdapter
from vidgen.external.video_editor.video_editor_port import ClipSource, VideoEditorPort


def _build_adapter() -> VideoEditorPort:
    settings = get_settings()

    if settings.video_editor_provider == "gflow":
        return GflowAdapter(settings.gflow_bin, settings.gflow_debug_output_dir)

    raise ValueError(f"Unknown video_editor_provider: {settings.video_editor_provider}")


_adapter = _build_adapter()


def edit_video(source: ClipSource, prompt: str, output_dir: str) -> str:
    return _adapter.edit_video(source, prompt, output_dir)
