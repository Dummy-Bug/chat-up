"""create threads table

Revision ID: 0ca1f36d2137
Revises: 8e71403eb7f6
Create Date: 2026-12-21 19:31:31.345161

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '0ca1f36d2137'
down_revision: Union[str, Sequence[str], None] = '8e71403eb7f6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "chatup_threads",

        sa.Column(
            "thread_id",
            sa.Text(),
            primary_key=True),

        sa.Column(
            "user_id",
            sa.Text(),
            sa.ForeignKey(
                "chatup_users.user_id",
                ondelete="CASCADE"),
            nullable=False,
        ),

        sa.Column(
            "title",
            sa.Text(), server_default="New Chat",
            nullable=False),

        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("chatup_threads")
