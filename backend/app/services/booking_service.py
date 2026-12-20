
from decimal import Decimal

from app.repositories.booking_repository import BookingRepository
from app.repositories.user_repository import UserRepository
from app.repositories.showtime_repository import ShowtimeRepository
from app.repositories.ticket_repository import TicketRepository
from app.services.ticket_service import TicketService

from app.core.exceptions import (
    UserNotFoundError,
    ShowtimeNotFoundError,
    BookingNotFoundError,
    InvalidBookingError
)


class BookingService:
    def __init__(
        self,
        booking_repository: BookingRepository,
        user_repository: UserRepository,
        showtime_repository: ShowtimeRepository,
        ticket_repository: TicketRepository,
        ticket_service: TicketService
    ):
        self.booking_repository = booking_repository
        self.user_repository = user_repository
        self.showtime_repository = showtime_repository
        self.ticket_repository = ticket_repository
        self.ticket_service = ticket_service

    def create_booking(
        self,
        user_id: int,
        showtime_id: int,
        seat_numbers: list[str]
    ):
        user = self.user_repository.get_by_id(user_id)

        if not user:
            raise UserNotFoundError("Pengguna tidak ditemukan")

        # Lock baris jadwal agar dua transaksi tidak memesan jadwal yang sama bersamaan.
        showtime = self.showtime_repository.get_by_id_for_update(showtime_id)

        if not showtime:
            raise ShowtimeNotFoundError("Jadwal tayang tidak ditemukan")

        if not seat_numbers:
            raise InvalidBookingError("Pilih minimal satu kursi")

        if len(seat_numbers) != len(set(seat_numbers)):
            raise InvalidBookingError("Nomor kursi tidak boleh duplikat")

        if len(seat_numbers) > showtime.total_seats:
            raise InvalidBookingError(
                "Jumlah kursi melebihi kapasitas studio"
            )

        existing_tickets = self.ticket_repository.get_all()

        booked_seats = {
            ticket.seat_number
            for ticket in existing_tickets
            if ticket.booking.showtime_id == showtime_id
            and ticket.status == "active"
        }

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
                "status": "confirmed"
            }, commit=False)

            for seat in seat_numbers:
                self.ticket_service.create_ticket(
                    booking.id,
                    seat,
                    showtime_id,
                    commit=False
                )

            db.commit()
            db.refresh(booking)
            return booking

        except InvalidBookingError:
            db.rollback()
            raise
        except Exception:
            db.rollback()
            raise

    def get_bookings(self):
        return self.booking_repository.get_all()

    def get_bookings_by_user_id(self, user_id: int):
        return self.booking_repository.get_by_user_id(user_id)

    def get_booking(self, booking_id: int):
        booking = self.booking_repository.get_by_id(booking_id)

        if not booking:
            raise BookingNotFoundError("Pemesanan tidak ditemukan")

        return booking

    def delete_booking(self, booking_id: int):
        booking = self.get_booking(booking_id)

        tickets = self.ticket_repository.get_by_booking_id(booking_id)

        for ticket in tickets:
            self.ticket_repository.delete(ticket)

        self.booking_repository.delete(booking)

        return True
