
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth import get_current_user
from app.core.exceptions import TicketNotFoundError

from app.repositories.ticket_repository import TicketRepository
from app.services.ticket_service import TicketService
from app.schemas.ticket import TicketResponse


router = APIRouter(prefix="/tickets", tags=["Tickets"])


def get_ticket_service(db: Session = Depends(get_db)):
    ticket_repository = TicketRepository(db)
    return TicketService(ticket_repository)


@router.get("/", response_model=list[TicketResponse])
def get_tickets(
    service: TicketService = Depends(get_ticket_service),
    current_user = Depends(get_current_user)
):
    tickets = service.get_tickets()
    if current_user.role == "admin":
        return tickets
    return [
        ticket for ticket in tickets
        if ticket.booking.user_id == current_user.id and ticket.status == "active"
    ]


@router.get("/{ticket_id}", response_model=TicketResponse)
def get_ticket(
    ticket_id: int,
    service: TicketService = Depends(get_ticket_service),
    current_user = Depends(get_current_user)
):
    try:
        ticket = service.get_ticket(ticket_id)
        if current_user.role != "admin":
            if ticket.booking.user_id != current_user.id:
                raise HTTPException(status_code=403, detail="Tidak boleh mengakses tiket pengguna lain")
            if ticket.status != "active":
                raise HTTPException(status_code=404, detail="Tiket belum diterbitkan")
        return ticket
    except TicketNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))


@router.get("/booking/{booking_id}", response_model=list[TicketResponse])
def get_tickets_by_booking(
    booking_id: int,
    service: TicketService = Depends(get_ticket_service),
    current_user = Depends(get_current_user)
):
    tickets = service.get_tickets_by_booking(booking_id)
    if current_user.role != "admin":
        if tickets and tickets[0].booking.user_id != current_user.id:
            raise HTTPException(status_code=403, detail="Tidak boleh mengakses tiket pengguna lain")
        return [ticket for ticket in tickets if ticket.status == "active"]
    return tickets
