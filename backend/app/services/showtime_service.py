
from datetime import datetime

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

    def validate_showtime(self, start_time, end_time):
        if start_time >= end_time:
            raise InvalidMovieDataError(
                "Waktu mulai harus lebih awal dari waktu selesai"
            )

        if start_time <= datetime.now():
            raise InvalidMovieDataError(
                "Jadwal tayang harus berada di waktu mendatang"
            )

    def create_showtime(self, showtime_data):
        movie = self.movie_repository.get_by_id(
            showtime_data.movie_id
        )

        if not movie:
            raise MovieNotFoundError("Film tidak ditemukan")

        self.validate_showtime(
            showtime_data.start_time,
            showtime_data.end_time
        )

        return self.showtime_repository.create(showtime_data)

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

        self.validate_showtime(start_time, end_time)

        return self.showtime_repository.update(
            showtime,
            showtime_data
        )

    def delete_showtime(self, showtime_id):
        showtime = self.get_showtime(showtime_id)
        self.showtime_repository.delete(showtime)
        return True
