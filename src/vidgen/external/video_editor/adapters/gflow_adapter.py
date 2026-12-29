import os
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

from vidgen.external.video_editor.video_editor_port import ClipSource, VideoEditorPort

TIMEOUT_S = 1700


class GflowAdapter(VideoEditorPort):
    def __init__(self, gflow_bin: str = "gflow", debug_output_dir: str = "") -> None:
        self._gflow_bin = gflow_bin
        self._debug_output_dir = debug_output_dir

    def edit_video(self, source: ClipSource, prompt: str, output_dir: str) -> str:
        source_path = source.local_path()
        output_path = str(Path(output_dir) / "result.mp4")
        env = {**os.environ, "GFLOW_CLI_BROWSER_VISIBILITY": "headed"}
        result = subprocess.run(
            [
                self._gflow_bin,
                "video",
                "edit",
                source_path,
                prompt,
                "--aspect",
                "9:16",
                "--out-file",
                output_path,
            ],
            timeout=TIMEOUT_S,
            env=env,
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            output = (result.stdout + result.stderr).strip()
            raise RuntimeError(f"gflow exited with {result.returncode}: {output}")

        if self._debug_output_dir:
            Path(self._debug_output_dir).mkdir(parents=True, exist_ok=True)
            debug_name = f"{datetime.now():%Y%m%d-%H%M%S}-{Path(source_path).stem}.mp4"
            shutil.copy(output_path, Path(self._debug_output_dir) / debug_name)

        return output_path
