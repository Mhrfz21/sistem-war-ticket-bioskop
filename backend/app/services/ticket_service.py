
import secrets

from sqlalchemy.exc import IntegrityError

from app.repositories.ticket_repository import TicketRepository
from app.core.exceptions import (
    TicketNotFoundError,
    InvalidBookingError
)


class TicketService:
    def __init__(self, ticket_repository: TicketRepository):
        self.ticket_repository = ticket_repository

    def create_ticket(self, booking_id: int, seat_number: str):
        ticket_data = {
            "booking_id": booking_id,
            "seat_number": seat_number,
            "ticket_code": secrets.token_hex(8).upper(),
            "status": "active"
        }

        try:
            return self.ticket_repository.create(ticket_data)
        except IntegrityError:
            raise InvalidBookingError(
                "Tiket gagal dibuat karena data tidak valid atau kode duplikat"
            )

    def get_tickets(self):
        return self.ticket_repository.get_all()

    def get_ticket(self, ticket_id: int):
        ticket = self.ticket_repository.get_by_id(ticket_id)

        if not ticket:
            raise TicketNotFoundError("Tiket tidak ditemukan")

        return ticket

    def get_tickets_by_booking(self, booking_id: int):
        return self.ticket_repository.get_by_booking_id(booking_id)
