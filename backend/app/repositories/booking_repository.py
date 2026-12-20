
from sqlalchemy.orm import Session

from app.models.booking import Booking


class BookingRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, booking_data: dict, commit: bool = True):
        booking = Booking(**booking_data)
        self.db.add(booking)

        if commit:
            self.db.commit()
            self.db.refresh(booking)
        else:
            self.db.flush()

        return booking

    def get_all(self):
        return self.db.query(Booking).all()

    def get_by_user_id(self, user_id: int):
        return (
            self.db.query(Booking)
            .filter(Booking.user_id == user_id)
            .order_by(Booking.booking_time.desc())
            .all()
        )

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
