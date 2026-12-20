
from sqlalchemy.orm import Session

from app.models.booking import Booking
from app.models.showtime import Showtime
from app.schemas.showtime import ShowtimeCreate, ShowtimeUpdate


class ShowtimeRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(self, showtime_data: ShowtimeCreate):
        showtime = Showtime(**showtime_data.model_dump())

        self.db.add(showtime)
        self.db.commit()
        self.db.refresh(showtime)

        return showtime

    def get_all(self):
        return self.db.query(Showtime).all()

    def get_by_id(self, showtime_id: int):
        return self.db.query(Showtime).filter(
            Showtime.id == showtime_id
        ).first()

    def get_by_id_for_update(self, showtime_id: int):
        return (
            self.db.query(Showtime)
            .filter(Showtime.id == showtime_id)
            .with_for_update()
            .first()
        )

    def get_by_movie_id(self, movie_id: int):
        return self.db.query(Showtime).filter(
            Showtime.movie_id == movie_id
        ).all()

    def has_schedule_conflict(
        self,
        studio: str,
        start_time,
        end_time,
        exclude_id: int | None = None
    ) -> bool:
        query = self.db.query(Showtime.id).filter(
            Showtime.studio == studio,
            Showtime.start_time < end_time,
            Showtime.end_time > start_time
        )
        if exclude_id is not None:
            query = query.filter(Showtime.id != exclude_id)
        return query.first() is not None

    def has_bookings(self, showtime_id: int) -> bool:
        return self.db.query(Booking.id).filter(
            Booking.showtime_id == showtime_id
        ).first() is not None

    def update(self, showtime: Showtime, showtime_data: ShowtimeUpdate):
        update_data = showtime_data.model_dump(exclude_unset=True, exclude_none=True)

        for key, value in update_data.items():
            setattr(showtime, key, value)

        self.db.commit()
        self.db.refresh(showtime)

        return showtime

    def delete(self, showtime: Showtime):
        self.db.delete(showtime)
        self.db.commit()
