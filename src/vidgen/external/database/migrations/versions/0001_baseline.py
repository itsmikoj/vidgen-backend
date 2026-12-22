"""Baseline schema

Revision ID: 0001
Revises:
"""
import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def _created_at() -> sa.Column:
    return sa.Column("created_at", sa.DateTime(timezone=True), nullable=False)


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column("email", sa.String, nullable=False, unique=True),
        sa.Column("name", sa.String),
        sa.Column("password_hash", sa.String, nullable=False),
    )
    op.create_table(
        "projects",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column("user_id", sa.String, nullable=False),
        sa.Column("name", sa.String, nullable=False),
        sa.Column("subtitles_enabled", sa.Boolean, nullable=False),
        sa.Column("subtitle_style", sa.String),
        sa.Column("output_format", sa.String, nullable=False),
        _created_at(),
    )
    op.create_index("ix_projects_user_id", "projects", ["user_id"])
    op.create_table(
        "clips",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column("project_id", sa.String, nullable=False),
        sa.Column("block_number", sa.Integer, nullable=False),
        sa.Column("option_number", sa.Integer, nullable=False),
        sa.Column("storage_key", sa.String, nullable=False),
        sa.Column("duration_s", sa.Float),
        sa.Column("trim_start_s", sa.Float),
        sa.Column("trim_end_s", sa.Float),
        sa.Column("selected", sa.Boolean, nullable=False),
        sa.Column("included", sa.Boolean, nullable=False),
        sa.Column("status", sa.String, nullable=False),
        sa.Column("invalid_reasons", sa.String),
        sa.Column("transcript_cues", sa.String),
        sa.Column("transcript_trim_start_s", sa.Float),
        sa.Column("transcript_trim_end_s", sa.Float),
        _created_at(),
    )
    op.create_index("ix_clips_project_id", "clips", ["project_id"])
    op.create_table(
        "clip_edit_requests",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column("clip_id", sa.String, nullable=False),
        sa.Column("prompt", sa.String, nullable=False),
        sa.Column("external_ref", sa.String),
        sa.Column("status", sa.String, nullable=False),
        sa.Column("result_clip_id", sa.String),
        sa.Column("error", sa.String),
        _created_at(),
    )
    op.create_index("ix_clip_edit_requests_clip_id", "clip_edit_requests", ["clip_id"])
    op.create_table(
        "video_jobs",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column("project_id", sa.String, nullable=False),
        sa.Column("status", sa.String, nullable=False),
        sa.Column("stage", sa.String),
        sa.Column("error", sa.String),
        sa.Column("result_storage_key", sa.String),
        _created_at(),
    )
    op.create_index("ix_video_jobs_project_id", "video_jobs", ["project_id"])


def downgrade() -> None:
    for table in ("video_jobs", "clip_edit_requests", "clips", "projects", "users"):
        op.drop_table(table)
