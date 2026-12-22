import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from vidgen.core.jobs import JobStatus
from vidgen.external.database.base import Base
from vidgen.modules.clips.constants import ClipStatus


class Clip(Base):
    __tablename__ = "clips"
    __table_args__ = (UniqueConstraint("project_id", "block_number", "option_number", name="clips_project_block_option_key"),)

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id: Mapped[str] = mapped_column(String, index=True)

    block_number: Mapped[int] = mapped_column(Integer)
    option_number: Mapped[int] = mapped_column(Integer)
    storage_key: Mapped[str] = mapped_column(String)

    duration_s: Mapped[float | None] = mapped_column(Float, nullable=True)
    trim_start_s: Mapped[float | None] = mapped_column(Float, nullable=True)
    trim_end_s: Mapped[float | None] = mapped_column(Float, nullable=True)

    selected: Mapped[bool] = mapped_column(default=False)
    included: Mapped[bool] = mapped_column(default=True)
    status: Mapped[str] = mapped_column(String, default=ClipStatus.PENDING)
    invalid_reasons: Mapped[str | None] = mapped_column(String, nullable=True)

    transcript_cues: Mapped[str | None] = mapped_column(String, nullable=True)
    transcript_trim_start_s: Mapped[float | None] = mapped_column(Float, nullable=True)
    transcript_trim_end_s: Mapped[float | None] = mapped_column(Float, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )


class ClipEditRequest(Base):
    __tablename__ = "clip_edit_requests"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    clip_id: Mapped[str] = mapped_column(String, index=True)
    prompt: Mapped[str] = mapped_column(String)
    external_ref: Mapped[str | None] = mapped_column(String, nullable=True)

    status: Mapped[str] = mapped_column(String, default=JobStatus.PENDING)
    result_clip_id: Mapped[str | None] = mapped_column(String, nullable=True)
    error: Mapped[str | None] = mapped_column(String, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
