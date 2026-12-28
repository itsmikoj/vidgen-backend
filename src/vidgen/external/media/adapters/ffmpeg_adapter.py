import json
import subprocess
from fractions import Fraction
from pathlib import Path

from vidgen.external.media.media_port import (
    AudioStream,
    MediaError,
    MediaInfo,
    MediaPort,
    VideoStream,
)

PROBE_TIMEOUT_S = 120
COMMAND_TIMEOUT_S = 900
AUDIO_SAMPLE_RATE = 48000
CONTAINER_TIMESCALE = 90000


def _run(cmd: list[str], label: str, timeout: int = COMMAND_TIMEOUT_S, cwd: str | None = None) -> str:
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, encoding="utf-8", timeout=timeout, cwd=cwd
        )
    except subprocess.TimeoutExpired as error:
        raise MediaError(f"{label} timed out after {timeout}s") from error
    except OSError as error:
        raise MediaError(f"{label} could not start: {error}") from error
    if result.returncode != 0:
        raise MediaError(f"{label} failed: {result.stderr.strip()[-2000:]}")
    return result.stdout


def _concat_line(path: str) -> str:
    escaped = path.replace("'", "'\\''")
    return f"file '{escaped}'\n"


def _fraction(raw: str) -> Fraction:
    try:
        return Fraction(raw)
    except (ValueError, ZeroDivisionError):
        return Fraction(0)


class FfmpegAdapter(MediaPort):
    def probe(self, path_or_url: str) -> MediaInfo:
        output = _run(
            ["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path_or_url],
            "probe media", timeout=PROBE_TIMEOUT_S,
        )
        try:
            data = json.loads(output)
        except json.JSONDecodeError as error:
            raise MediaError("probe media returned invalid output") from error

        streams = data.get("streams", [])
        video = next((s for s in streams if s.get("codec_type") == "video"), None)
        audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
        return MediaInfo(
            duration=float(data.get("format", {}).get("duration", 0) or 0),
            video=video and VideoStream(
                width=video.get("width", 0), height=video.get("height", 0),
                fps=_fraction(video.get("avg_frame_rate", "0/0")),
                codec=video.get("codec_name", ""), pix_fmt=video.get("pix_fmt", ""),
            ),
            audio=audio and AudioStream(
                codec=audio.get("codec_name", ""),
                sample_rate=int(audio.get("sample_rate", 0)), channels=int(audio.get("channels", 0)),
            ),
        )

    def extract_audio(self, source: str, start: float, duration: float, output: str) -> None:
        _run([
            "ffmpeg", "-v", "error", "-y", "-ss", f"{start:.4f}", "-i", source,
            "-af", "apad", "-t", f"{duration:.6f}", "-vn", "-ac", "1", "-ar", "16000", output,
        ], "extract audio")

    def fit_to_frame(self, source: str, output: str, width: int, height: int, fps: Fraction) -> None:
        _run([
            "ffmpeg", "-v", "error", "-y", "-i", source,
            "-vf",
            f"scale={width}:{height}:force_original_aspect_ratio=decrease:flags=fast_bilinear,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1,fps={float(fps):g},format=yuv420p",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ar", str(AUDIO_SAMPLE_RATE), "-ac", "2", "-b:a", "192k", output,
        ], "fit clip to frame")

    def transcode_segment(
        self, source: str, output: str, start: float, duration: float, width: int, height: int,
        fps: int, video_kbps: int, audio_kbps: int, audio_rate: int, audio_channels: int,
        threads: int,
    ) -> None:
        _run([
            "ffmpeg", "-v", "error", "-y", "-ss", f"{start:.4f}", "-i", source, "-t", f"{duration:.6f}",
            "-vf", f"scale={width}:{height}:flags=fast_bilinear,setsar=1,fps={fps},format=yuv420p",
            "-c:v", "libx264", "-preset", "veryfast", "-threads", str(threads),
            "-pix_fmt", "yuv420p", "-b:v", f"{video_kbps}k",
            "-c:a", "aac", "-ar", str(audio_rate), "-ac", str(audio_channels), "-b:a", f"{audio_kbps}k",
            "-video_track_timescale", str(CONTAINER_TIMESCALE), output,
        ], "transcode clip")

    def remux(self, source: str, output: str, faststart: bool = False) -> None:
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", source, "-c", "copy"]
        if faststart:
            cmd += ["-movflags", "+faststart"]
        _run(cmd + [output], "remux")

    def concat_copy(self, paths: list[str], output: str, work_dir: str) -> None:
        list_path = Path(work_dir) / "concat_list.txt"
        list_path.write_text("".join(_concat_line(path) for path in paths), encoding="utf-8")
        _run([
            "ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0",
            "-protocol_whitelist", "file,http,https,tcp,tls,crypto",
            "-i", str(list_path), "-c", "copy", output,
        ], "concat clips", cwd=work_dir)

    def burn_subtitles(self, source: str, output: str, subtitles_path: str, video_kbps: int) -> None:
        subs = Path(subtitles_path)
        _run([
            "ffmpeg", "-v", "error", "-y", "-i", source, "-vf", f"subtitles={subs.name}",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-b:v", f"{video_kbps}k",
            "-c:a", "copy", "-movflags", "+faststart", str(Path(output).resolve()),
        ], "burn subtitles", cwd=str(subs.parent))
