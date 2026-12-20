
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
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
    service: TicketService = Depends(get_ticket_service)
):
    return service.get_tickets()


@router.get("/{ticket_id}", response_model=TicketResponse)
def get_ticket(
    ticket_id: int,
    service: TicketService = Depends(get_ticket_service)
):
    try:
        return service.get_ticket(ticket_id)
    except TicketNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))


@router.get("/booking/{booking_id}", response_model=list[TicketResponse])
def get_tickets_by_booking(
    booking_id: int,
    service: TicketService = Depends(get_ticket_service)
):
    return service.get_tickets_by_booking(booking_id)
