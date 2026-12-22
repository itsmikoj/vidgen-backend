from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from vidgen.core.validators import reject_null
from vidgen.modules.projects.constants import SUBTITLE_FONTS
from vidgen.modules.projects.utils.subtitle_style import style_from_column

HEX_COLOR = r"^#[0-9a-fA-F]{6}$"


class SubtitleStyle(BaseModel):
    font_family: str = SUBTITLE_FONTS[0]
    font_size: int = Field(default=64, ge=24, le=120)
    bold: bool = True
    color: str = Field(default="#FFFFFF", pattern=HEX_COLOR)
    outline: int = Field(default=3, ge=0, le=10)
    outline_color: str = Field(default="#000000", pattern=HEX_COLOR)
    margin_v: int = Field(default=320, ge=0, le=900)

    @field_validator("font_family")
    @classmethod
    def font_is_available(cls, value: str) -> str:
        if value not in SUBTITLE_FONTS:
            raise ValueError(f"font_family must be one of {', '.join(SUBTITLE_FONTS)}")
        return value


class ProjectCreate(BaseModel):
    name: str


class ProjectUpdate(BaseModel):
    name: str | None = None
    subtitles_enabled: bool | None = None
    subtitle_style: SubtitleStyle | None = None
    output_format: str | None = None

    _no_null = field_validator("name", "subtitles_enabled", "output_format")(reject_null)


class ProjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    subtitles_enabled: bool
    subtitle_style: SubtitleStyle
    output_format: str
    created_at: datetime

    @field_validator("subtitle_style", mode="before")
    @classmethod
    def parse_stored_style(cls, value):
        return style_from_column(value) if isinstance(value, str) or value is None else value
