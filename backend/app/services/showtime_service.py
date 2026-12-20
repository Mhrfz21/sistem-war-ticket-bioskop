
from datetime import datetime, timezone

from app.repositories.showtime_repository import ShowtimeRepository
from app.repositories.movie_repository import MovieRepository
from app.core.exceptions import (
    MovieNotFoundError,
    ShowtimeNotFoundError,
    InvalidMovieDataError
)


class ShowtimeService:

    def __init__(
        self,
        showtime_repository: ShowtimeRepository,
        movie_repository: MovieRepository
    ):
        self.showtime_repository = showtime_repository
        self.movie_repository = movie_repository

    @staticmethod
    def normalize_datetime(value):
        if value.tzinfo is not None:
            return value.astimezone(timezone.utc).replace(tzinfo=None)
        return value

    def validate_showtime(self, start_time, end_time):
        start_time = self.normalize_datetime(start_time)
        end_time = self.normalize_datetime(end_time)

        if start_time >= end_time:
            raise InvalidMovieDataError(
                "Waktu mulai harus lebih awal dari waktu selesai"
            )

        now = datetime.now(timezone.utc).replace(tzinfo=None)
        if start_time <= now:
            raise InvalidMovieDataError(
                "Jadwal tayang harus berada di waktu mendatang"
            )

        return start_time, end_time

    def create_showtime(self, showtime_data):
        movie = self.movie_repository.get_by_id(
            showtime_data.movie_id
        )

        if not movie:
            raise MovieNotFoundError("Film tidak ditemukan")

        start_time, end_time = self.validate_showtime(
            showtime_data.start_time,
            showtime_data.end_time
        )
        normalized_data = showtime_data.model_copy(update={
            "start_time": start_time,
            "end_time": end_time
        })

        return self.showtime_repository.create(normalized_data)

    def get_showtimes(self):
        return self.showtime_repository.get_all()

    def get_showtime(self, showtime_id):
        showtime = self.showtime_repository.get_by_id(showtime_id)

        if not showtime:
            raise ShowtimeNotFoundError(
                "Jadwal tayang tidak ditemukan"
            )

        return showtime

    def get_showtimes_by_movie(self, movie_id):
        movie = self.movie_repository.get_by_id(movie_id)

        if not movie:
            raise MovieNotFoundError("Film tidak ditemukan")

        return self.showtime_repository.get_by_movie_id(movie_id)

    def update_showtime(self, showtime_id, showtime_data):
        showtime = self.get_showtime(showtime_id)

        update_data = showtime_data.model_dump(exclude_unset=True)

        movie_id = update_data.get("movie_id", showtime.movie_id)

        movie = self.movie_repository.get_by_id(movie_id)

        if not movie:
            raise MovieNotFoundError("Film tidak ditemukan")

        start_time = update_data.get(
            "start_time", showtime.start_time
        )
        end_time = update_data.get(
            "end_time", showtime.end_time
        )

        start_time, end_time = self.validate_showtime(start_time, end_time)
        update_data["start_time"] = start_time
        update_data["end_time"] = end_time
        normalized_data = showtime_data.model_copy(update=update_data)

        return self.showtime_repository.update(
            showtime,
            normalized_data
        )

    def delete_showtime(self, showtime_id):
        showtime = self.get_showtime(showtime_id)
        self.showtime_repository.delete(showtime)
        return True
