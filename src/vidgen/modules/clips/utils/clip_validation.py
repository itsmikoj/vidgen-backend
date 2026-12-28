from vidgen.external.media import media_client
from vidgen.modules.clips.constants import FPS, HEIGHT, WIDTH


def normalize_clip_to_spec(input_path: str, output_path: str) -> None:
    media_client.fit_to_frame(input_path, output_path, WIDTH, HEIGHT, FPS)
