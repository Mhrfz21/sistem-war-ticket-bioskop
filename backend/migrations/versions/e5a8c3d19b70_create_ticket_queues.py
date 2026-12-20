"""create ticket_queues table

Revision ID: e5a8c3d19b70
Revises: d4b7e91c2a60
Create Date: 2026-12-21 02:00:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "e5a8c3d19b70"
down_revision: Union[str, Sequence[str], None] = "d4b7e91c2a60"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "ticket_queues",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("showtime_id", sa.Integer(), nullable=False),
        sa.Column("queue_number", sa.Integer(), nullable=False),
        sa.Column("queue_code", sa.String(length=32), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("activated_at", sa.DateTime(), nullable=True),
        sa.Column("expires_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["showtime_id"], ["showtimes.id"]),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("showtime_id", "queue_number", name="uq_queue_showtime_number"),
    )
    op.create_index("ix_ticket_queues_id", "ticket_queues", ["id"])
    op.create_index("ix_ticket_queues_queue_code", "ticket_queues", ["queue_code"], unique=True)
    op.create_index("ix_queue_showtime_status", "ticket_queues", ["showtime_id", "status"])


def downgrade() -> None:
    op.drop_index("ix_queue_showtime_status", table_name="ticket_queues")
    op.drop_index("ix_ticket_queues_queue_code", table_name="ticket_queues")
    op.drop_index("ix_ticket_queues_id", table_name="ticket_queues")
    op.drop_table("ticket_queues")
