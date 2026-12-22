from pathlib import Path

from vidgen.external.media import media_client
from vidgen.modules.video.utils.clip_normalizer import normalize_clips_for_concat
from vidgen.modules.video.utils.timeline import ClipInput


def join_clips(
    clips: list[ClipInput],
    output_path: str,
    width: int,
    height: int,
    fps: int,
    video_kbps: int,
    audio_kbps: int,
    tmp_dir: str,
    ass_content: str | None = None,
) -> None:
    pre_paths = normalize_clips_for_concat(
        clips, width, height, fps, video_kbps, audio_kbps, tmp_dir
    )
    joined_path = str(Path(tmp_dir) / "joined.mp4")
    media_client.concat_copy(pre_paths, joined_path, tmp_dir)

    if ass_content is None:
        media_client.remux(joined_path, output_path, faststart=True)
        return

    subs_path = Path(tmp_dir) / "subs.ass"
    subs_path.write_text(ass_content, encoding="utf-8")
    media_client.burn_subtitles(joined_path, output_path, str(subs_path), video_kbps)
