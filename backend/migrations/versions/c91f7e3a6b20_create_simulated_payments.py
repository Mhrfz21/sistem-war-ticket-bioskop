"""create simulated payments table

Revision ID: c91f7e3a6b20
Revises: 3b6e2a9c4f10
Create Date: 2026-12-20
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c91f7e3a6b20"
down_revision: Union[str, Sequence[str], None] = "3b6e2a9c4f10"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "payments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("booking_id", sa.Integer(), nullable=False),
        sa.Column("amount", sa.Numeric(10, 2), nullable=False),
        sa.Column("payment_method", sa.String(length=30), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("transaction_reference", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("paid_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(
            ["booking_id"],
            ["bookings.id"],
            name="fk_payments_booking_id_bookings",
            ondelete="CASCADE"
        ),
        sa.UniqueConstraint(
            "transaction_reference",
            name="uq_payments_transaction_reference"
        )
    )
    op.create_index(
        "ix_payments_booking_id",
        "payments",
        ["booking_id"]
    )


def downgrade() -> None:
    op.drop_index("ix_payments_booking_id", table_name="payments")
    op.drop_table("payments")
