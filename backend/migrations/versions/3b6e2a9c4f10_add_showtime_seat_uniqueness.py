"""add showtime seat uniqueness to tickets

Revision ID: 3b6e2a9c4f10
Revises: 1a3f85d215d4
Create Date: 2026-12-20
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "3b6e2a9c4f10"
down_revision: Union[str, Sequence[str], None] = "1a3f85d215d4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "tickets",
        sa.Column("showtime_id", sa.Integer(), nullable=True)
    )

    op.execute(sa.text("""
        UPDATE tickets
        SET showtime_id = (
            SELECT bookings.showtime_id
            FROM bookings
            WHERE bookings.id = tickets.booking_id
        )
    """))

    op.alter_column(
        "tickets",
        "showtime_id",
        existing_type=sa.Integer(),
        nullable=False
    )

    op.create_foreign_key(
        "fk_tickets_showtime_id_showtimes",
        "tickets",
        "showtimes",
        ["showtime_id"],
        ["id"]
    )

    op.create_unique_constraint(
        "uq_ticket_showtime_seat",
        "tickets",
        ["showtime_id", "seat_number"]
    )


def downgrade() -> None:
    op.drop_constraint(
        "uq_ticket_showtime_seat",
        "tickets",
        type_="unique"
    )
    op.drop_constraint(
        "fk_tickets_showtime_id_showtimes",
        "tickets",
        type_="foreignkey"
    )
    op.drop_column("tickets", "showtime_id")
