from sqlalchemy.orm import Session

from app.interfaces.payment_processor import IPaymentProcessor
from app.models.booking import Booking
from app.models.payment import Payment
from app.models.ticket import Ticket
from app.core.exceptions import BookingNotFoundError, InvalidPaymentError
from app.services.retry_service import RetryService
from app.utils.time import utc_now_naive


class PaymentService:
    def __init__(
        self,
        db: Session,
        processors: dict[str, IPaymentProcessor],
        retry_service: RetryService | None = None
    ):
        self.db = db
        self.processors = processors
        self.retry_service = retry_service or RetryService(max_retries=3, base_delay=0.1)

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

        if (
            booking.status == "pending"
            and booking.expires_at is not None
            and booking.expires_at <= utc_now_naive()
        ):
            booking.status = "expired"
            self.db.query(Ticket).filter(
                Ticket.booking_id == booking.id,
                Ticket.status == "pending"
            ).delete(synchronize_session=False)
            self.db.commit()
            raise InvalidPaymentError(
                "Pemesanan telah kedaluwarsa; kursi dikembalikan"
            )

        if booking.status != "pending":
            raise InvalidPaymentError(
                "Pembayaran hanya dapat diproses untuk pemesanan berstatus pending"
            )

        if simulate_result not in {"success", "failed"}:
            raise InvalidPaymentError("Hasil simulasi pembayaran tidak valid")

        processor = self.processors.get(payment_method)
        if processor is None:
            raise InvalidPaymentError("Metode pembayaran tidak didukung")

        gateway_result = self.retry_service.execute(
            operation=processor.create_transaction_reference,
            service_name=f"payment_gateway_{processor.method}",
            fallback=lambda: f"FALLBACK-{processor.method.upper()}-{booking.id}"
        )
        transaction_reference = gateway_result["result"]

        payment_status = "paid" if simulate_result == "success" else "failed"
        payment = Payment(
            booking_id=booking.id,
            amount=booking.total_price,
            payment_method=processor.method,
            status=payment_status,
            transaction_reference=transaction_reference,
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
