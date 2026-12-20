import secrets

from sqlalchemy.orm import Session

from app.models.booking import Booking
from app.models.payment import Payment
from app.models.ticket import Ticket
from app.core.exceptions import BookingNotFoundError, InvalidPaymentError
from app.utils.time import utc_now_naive


class PaymentService:
    def __init__(self, db: Session):
        self.db = db

    def simulate_payment(
        self,
        booking_id: int,
        payment_method: str,
        simulate_result: str
    ) -> Payment:
        booking = (
            self.db.query(Booking)
            .filter(Booking.id == booking_id)
            .with_for_update()
            .first()
        )
        if booking is None:
            raise BookingNotFoundError("Pemesanan tidak ditemukan")

        if booking.status != "pending":
            raise InvalidPaymentError(
                "Pembayaran hanya dapat diproses untuk pemesanan berstatus pending"
            )

        if simulate_result not in {"success", "failed"}:
            raise InvalidPaymentError("Hasil simulasi pembayaran tidak valid")

        payment_status = "paid" if simulate_result == "success" else "failed"
        payment = Payment(
            booking_id=booking.id,
            amount=booking.total_price,
            payment_method=payment_method,
            status=payment_status,
            transaction_reference=f"SIM-{secrets.token_hex(10).upper()}",
            paid_at=utc_now_naive() if payment_status == "paid" else None
        )

        try:
            self.db.add(payment)
            tickets = (
                self.db.query(Ticket)
                .filter(Ticket.booking_id == booking.id)
                .all()
            )

            if payment_status == "paid":
                booking.status = "confirmed"
                for ticket in tickets:
                    ticket.status = "active"
            else:
                booking.status = "cancelled"
                self.db.query(Ticket).filter(
                    Ticket.booking_id == booking.id
                ).delete(synchronize_session=False)

            self.db.commit()
            self.db.refresh(payment)
            return payment
        except Exception:
            self.db.rollback()
            raise

    def get_payment_history(self, booking_id: int) -> list[Payment]:
        return (
            self.db.query(Payment)
            .filter(Payment.booking_id == booking_id)
            .order_by(Payment.created_at.desc())
            .all()
        )
