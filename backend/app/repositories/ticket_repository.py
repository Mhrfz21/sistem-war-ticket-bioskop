
from sqlalchemy.orm import Session

from app.models.ticket import Ticket


class TicketRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, ticket_data: dict, commit: bool = True):
        ticket = Ticket(**ticket_data)
        self.db.add(ticket)

        if commit:
            self.db.commit()
            self.db.refresh(ticket)
        else:
            self.db.flush()

        return ticket

    def get_all(self):
        return self.db.query(Ticket).all()

    def get_by_id(self, ticket_id: int):
        return (
            self.db.query(Ticket)
            .filter(Ticket.id == ticket_id)
            .first()
        )

    def get_by_booking_id(self, booking_id: int):
        return (
            self.db.query(Ticket)
            .filter(Ticket.booking_id == booking_id)
            .all()
        )

    def delete(self, ticket: Ticket):
        self.db.delete(ticket)
        self.db.commit()
