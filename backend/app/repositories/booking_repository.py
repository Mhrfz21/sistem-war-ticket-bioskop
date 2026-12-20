
from sqlalchemy.orm import Session

from app.models.booking import Booking


class BookingRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, booking_data: dict):
        booking = Booking(**booking_data)
        self.db.add(booking)
        self.db.commit()
        self.db.refresh(booking)
        return booking

    def get_all(self):
        return self.db.query(Booking).all()

    def get_by_id(self, booking_id: int):
        return (
            self.db.query(Booking)
            .filter(Booking.id == booking_id)
            .first()
        )

    def update(self, booking: Booking, update_data: dict):
        for key, value in update_data.items():
            setattr(booking, key, value)

        self.db.commit()
        self.db.refresh(booking)
        return booking

    def delete(self, booking: Booking):
        self.db.delete(booking)
        self.db.commit()
