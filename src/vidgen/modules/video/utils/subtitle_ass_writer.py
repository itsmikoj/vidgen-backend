from vidgen.modules.video.utils.subtitle_cues import SubtitleCue

REFERENCE_HEIGHT = 1920


def format_ass_time(seconds: float) -> str:
    centiseconds = int(round(seconds * 100))
    hours, centiseconds = divmod(centiseconds, 360_000)
    minutes, centiseconds = divmod(centiseconds, 6_000)
    secs, centiseconds = divmod(centiseconds, 100)
    return f"{hours}:{minutes:02d}:{secs:02d}.{centiseconds:02d}"


def _scale(value_at_reference: float, height: int) -> int:
    return round(value_at_reference * height / REFERENCE_HEIGHT)


def _ass_color(hex_color: str) -> str:
    red, green, blue = hex_color[1:3], hex_color[3:5], hex_color[5:7]
    return f"&H00{blue}{green}{red}".upper()


def build_ass(cues: list[SubtitleCue], style: dict, width: int, height: int) -> str:
    font_size = _scale(style["font_size"], height)
    outline = _scale(style["outline"], height)
    margin_v = _scale(style["margin_v"], height)
    bold = -1 if style["bold"] else 0

    header = (
        "[Script Info]\nScriptType: v4.00+\nWrapStyle: 0\n"
        f"PlayResX: {width}\nPlayResY: {height}\nScaledBorderAndShadow: yes\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, "
        "BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, "
        "BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Default,{style['font_family']},{font_size},{_ass_color(style['color'])},&H000000FF,"
        f"{_ass_color(style['outline_color'])},&H00000000,"
        f"{bold},0,0,0,100,100,0,0,1,{outline},0,2,40,40,{margin_v},1\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )

    events = "".join(
        f"Dialogue: 0,{format_ass_time(cue.start)},{format_ass_time(cue.end)},Default,,0,0,0,,"
        f"{cue.text.replace('{', '(').replace('}', ')')}\n"
        for cue in cues
    )
    return header + events
