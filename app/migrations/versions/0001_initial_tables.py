"""Create foods and users

Databases made before the migrations already have these tables, so they are
only created if they are missing.
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import UUID

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "foods",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("calories_per_unit", sa.Float(), nullable=False),
        sa.Column("proteins_per_unit", sa.Float(), nullable=False),
        sa.Column("serving_unit", sa.String(), nullable=False),
        sa.Column("serving_size", sa.Float(), nullable=True),
        sa.Column("category", sa.String(), nullable=True),
        sa.Column("image_url", sa.String(), nullable=True),
        if_not_exists=True,
    )
    op.create_index("ix_foods_id", "foods", ["id"], if_not_exists=True)
    op.create_table(
        "users",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("username", sa.String(), nullable=False),
        sa.Column("password", sa.String(), nullable=False),
        sa.Column("sex", sa.String(), nullable=True),
        if_not_exists=True,
    )
    op.create_index("ix_users_id", "users", ["id"], if_not_exists=True)


def downgrade() -> None:
    op.drop_table("users")
    op.drop_table("foods")
