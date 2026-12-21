"""add index on threads user_id

Revision ID: 00bb98482db0
Revises: 0ca1f36d2137
Create Date: 2026-12-21 19:35:18.143998

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '00bb98482db0'
down_revision: Union[str, Sequence[str], None] = '0ca1f36d2137'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_index(
        "ix_chatup_threads_user_id",

        "chatup_threads",

        ["user_id"],
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(
        "ix_chatup_threads_user_id",

        table_name="chatup_threads",
    )
