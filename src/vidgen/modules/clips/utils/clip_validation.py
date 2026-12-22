from vidgen.external.media import media_client
from vidgen.modules.clips.constants import (
    CODEC_AUDIO,
    CODEC_VIDEO,
    DURATION_MAX,
    DURATION_MIN,
    FPS,
    HEIGHT,
    TOLERANCE,
    WIDTH,
)


def normalize_clip_to_spec(input_path: str, output_path: str) -> None:
    media_client.fit_to_frame(input_path, output_path, WIDTH, HEIGHT, FPS)


def validate_clip(path_or_url: str) -> tuple[float, list[str]]:
    reasons: list[str] = []
    info = media_client.probe(path_or_url)

    if info.video is None:
        reasons.append("no video stream")
    else:
        size = (info.video.width, info.video.height)
        if size != (WIDTH, HEIGHT):
            reasons.append(f"resolution {size[0]}x{size[1]}, must be {WIDTH}x{HEIGHT}")
        if info.video.codec != CODEC_VIDEO:
            reasons.append(f"video codec {info.video.codec}, must be {CODEC_VIDEO}")
        if info.video.fps != FPS:
            reasons.append(f"fps {float(info.video.fps):g}, must be {float(FPS):g}")

    if info.audio is None:
        reasons.append("no audio stream")
    elif info.audio.codec != CODEC_AUDIO:
        reasons.append(f"audio codec {info.audio.codec}, must be {CODEC_AUDIO}")

    if not (DURATION_MIN - TOLERANCE <= info.duration <= DURATION_MAX + TOLERANCE):
        reasons.append(
            f"duration {info.duration:.2f}s, outside {DURATION_MIN:.2f}-{DURATION_MAX:.2f}s"
        )

    return info.duration, reasons
