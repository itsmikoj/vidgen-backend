"""Unique clip option per block and quality names

Revision ID: 0002
Revises: 0001
"""
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("clips") as batch:
        batch.create_unique_constraint(
            "clips_project_block_option_key", ["project_id", "block_number", "option_number"]
        )
    op.execute(
        "UPDATE projects SET output_format = CASE output_format "
        "WHEN '480' THEN 'low' WHEN '720' THEN 'medium' ELSE 'high' END "
        "WHERE output_format IN ('480', '720', '1080')"
    )


def downgrade() -> None:
    with op.batch_alter_table("clips") as batch:
        batch.drop_constraint("clips_project_block_option_key", type_="unique")
