"""add booking expiration timestamp

Revision ID: d4b7e91c2a60
Revises: c91f7e3a6b20
Create Date: 2026-12-20
"""

from datetime import timedelta
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "d4b7e91c2a60"
down_revision: Union[str, Sequence[str], None] = "c91f7e3a6b20"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "bookings",
        sa.Column("expires_at", sa.DateTime(), nullable=True)
    )
    op.create_index(
        "ix_bookings_status_expires_at",
        "bookings",
        ["status", "expires_at"]
    )

    bookings = sa.table(
        "bookings",
        sa.column("id", sa.Integer()),
        sa.column("status", sa.String(length=20)),
        sa.column("booking_time", sa.DateTime()),
        sa.column("expires_at", sa.DateTime())
    )
    connection = op.get_bind()
    pending_rows = connection.execute(
        sa.select(bookings.c.id, bookings.c.booking_time).where(
            bookings.c.status == "pending"
        )
    ).all()

    for booking_id, booking_time in pending_rows:
        if booking_time is not None:
            connection.execute(
                bookings.update()
                .where(bookings.c.id == booking_id)
                .values(expires_at=booking_time + timedelta(minutes=10))
            )


def downgrade() -> None:
    op.drop_index(
        "ix_bookings_status_expires_at",
        table_name="bookings"
    )
    op.drop_column("bookings", "expires_at")
