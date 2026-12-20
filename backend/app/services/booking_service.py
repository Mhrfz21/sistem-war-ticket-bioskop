
from datetime import timedelta
from decimal import Decimal

from app.core.config import settings
from app.repositories.booking_repository import BookingRepository
from app.repositories.queue_repository import QueueRepository
from app.repositories.user_repository import UserRepository
from app.repositories.showtime_repository import ShowtimeRepository
from app.repositories.ticket_repository import TicketRepository
from app.services.queue_service import QueueService
from app.services.ticket_service import TicketService
from app.services.booking_expiry_service import expire_due_bookings
from app.utils.time import utc_now_naive
from app.utils.seat_layout import generate_seat_numbers

from app.core.exceptions import (
    UserNotFoundError,
    ShowtimeNotFoundError,
    BookingNotFoundError,
    InvalidBookingError,
    InvalidQueueError,
)


class BookingService:
    def __init__(
        self,
        booking_repository: BookingRepository,
        user_repository: UserRepository,
        showtime_repository: ShowtimeRepository,
        ticket_repository: TicketRepository,
        ticket_service: TicketService,
        queue_service: QueueService | None = None,
    ):
        self.booking_repository = booking_repository
        self.user_repository = user_repository
        self.showtime_repository = showtime_repository
        self.ticket_repository = ticket_repository
        self.ticket_service = ticket_service
        self.queue_service = queue_service or QueueService(
            QueueRepository(booking_repository.db),
            showtime_repository,
            user_repository,
        )

    def create_booking(
        self,
        user_id: int,
        showtime_id: int,
        seat_numbers: list[str]
    ):
        db = self.booking_repository.db
        expire_due_bookings(db)

        user = self.user_repository.get_by_id(user_id)

        if not user:
            raise UserNotFoundError("Pengguna tidak ditemukan")

        # Lock baris jadwal agar dua transaksi tidak memesan jadwal yang sama bersamaan.
        showtime = self.showtime_repository.get_by_id_for_update(showtime_id)

        if not showtime:
            raise ShowtimeNotFoundError("Jadwal tayang tidak ditemukan")

        # Pastikan pengguna memiliki nomor antrian aktif untuk jadwal ini.
        self.queue_service.consume_active_queue(user_id, showtime_id, commit=False)

        if not seat_numbers:
            raise InvalidBookingError("Pilih minimal satu kursi")

        if len(seat_numbers) != len(set(seat_numbers)):
            raise InvalidBookingError("Nomor kursi tidak boleh duplikat")

        if len(seat_numbers) > showtime.total_seats:
            raise InvalidBookingError(
                "Jumlah kursi melebihi kapasitas studio"
            )

        valid_seats = set(generate_seat_numbers(showtime.total_seats))
        for seat in seat_numbers:
            if seat not in valid_seats:
                raise InvalidBookingError(
                    f"Kursi {seat} tidak tersedia pada jadwal ini"
                )

        booked_seats = self.ticket_repository.get_booked_seat_numbers(
            showtime_id
        )

        for seat in seat_numbers:
            if seat in booked_seats:
                raise InvalidBookingError(
                    f"Kursi {seat} sudah dipesan"
                )

        total_price = Decimal(str(showtime.price)) * len(seat_numbers)

        db = self.booking_repository.db

        try:
            booking = self.booking_repository.create({
                "user_id": user_id,
                "showtime_id": showtime_id,
                "total_price": total_price,
                "status": "pending",
                "expires_at": utc_now_naive() + timedelta(
                    minutes=settings.BOOKING_EXPIRY_MINUTES
                )
            }, commit=False)

            for seat in seat_numbers:
                self.ticket_service.create_ticket(
                    booking.id,
                    seat,
                    showtime_id,
                    commit=False,
                    status="pending"
                )

            db.commit()
            db.refresh(booking)
            return booking

        except (InvalidBookingError, InvalidQueueError):
            db.rollback()
            raise
        except Exception:
            db.rollback()
            raise

    def get_bookings(self):
        expire_due_bookings(self.booking_repository.db)
        return self.booking_repository.get_all()

    def get_bookings_by_user_id(self, user_id: int):
        expire_due_bookings(self.booking_repository.db)
        return self.booking_repository.get_by_user_id(user_id)

    def get_booking(self, booking_id: int):
        expire_due_bookings(self.booking_repository.db)
        booking = self.booking_repository.get_by_id(booking_id)

        if not booking:
            raise BookingNotFoundError("Pemesanan tidak ditemukan")

        return booking

    def cancel_booking(self, booking_id: int):
        booking = self.get_booking(booking_id)

        if booking.status != "pending":
            raise InvalidBookingError(
                "Hanya pemesanan berstatus pending yang dapat dibatalkan"
            )

        tickets = self.ticket_repository.get_by_booking_id(booking_id)
        for ticket in tickets:
            if ticket.status == "pending":
                self.ticket_repository.delete(ticket)

        booking.status = "cancelled"
        self.booking_repository.db.commit()
        self.booking_repository.db.refresh(booking)
        return booking

    def delete_booking(self, booking_id: int):
        booking = self.get_booking(booking_id)

        tickets = self.ticket_repository.get_by_booking_id(booking_id)

        for ticket in tickets:
            self.ticket_repository.delete(ticket)

        self.booking_repository.delete(booking)

        return True
