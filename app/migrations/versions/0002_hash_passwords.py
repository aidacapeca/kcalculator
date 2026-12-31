"""Store password hashes instead of plain text, and make usernames unique"""

import sqlalchemy as sa
from alembic import op

from security import hash_password

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.alter_column("users", "password", new_column_name="password_hash")
    connection = op.get_bind()
    for user in connection.execute(sa.text("SELECT id, password_hash FROM users")).all():
        connection.execute(
            sa.text("UPDATE users SET password_hash = :hash WHERE id = :id"),
            {"hash": hash_password(user.password_hash), "id": user.id},
        )
    op.create_index("ix_users_username", "users", ["username"], unique=True)


def downgrade() -> None:
    # The original passwords can't be recovered: the hashes stay in the column
    op.drop_index("ix_users_username", table_name="users")
    op.alter_column("users", "password_hash", new_column_name="password")
