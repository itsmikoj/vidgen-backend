"""One selected clip per block

Revision ID: 0003
Revises: 0002
"""
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        "UPDATE clips SET selected = false WHERE selected AND EXISTS ("
        "SELECT 1 FROM clips other WHERE other.project_id = clips.project_id "
        "AND other.block_number = clips.block_number AND other.selected "
        "AND other.option_number < clips.option_number)"
    )
    op.execute(
        "UPDATE clips SET selected = true WHERE option_number = ("
        "SELECT MIN(first.option_number) FROM clips first WHERE first.project_id = clips.project_id "
        "AND first.block_number = clips.block_number) AND NOT EXISTS ("
        "SELECT 1 FROM clips other WHERE other.project_id = clips.project_id "
        "AND other.block_number = clips.block_number AND other.selected)"
    )


def downgrade() -> None:
    pass
