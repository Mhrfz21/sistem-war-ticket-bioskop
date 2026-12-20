
class MovieNotFoundError(Exception):
    """Terjadi ketika data film tidak ditemukan."""
    pass


class ShowtimeNotFoundError(Exception):
    """Terjadi ketika data jadwal tayang tidak ditemukan."""
    pass


class UserNotFoundError(Exception):
    """Terjadi ketika data pengguna tidak ditemukan."""
    pass


class BookingNotFoundError(Exception):
    """Terjadi ketika data pemesanan tidak ditemukan."""
    pass


class TicketNotFoundError(Exception):
    """Terjadi ketika data tiket tidak ditemukan."""
    pass


class InvalidMovieDataError(Exception):
    """Terjadi ketika data tidak memenuhi aturan bisnis."""
    pass


class InvalidBookingError(Exception):
    """Terjadi ketika proses pemesanan tidak memenuhi aturan bisnis."""
    pass


class InvalidPaymentError(Exception):
    """Terjadi ketika simulasi pembayaran tidak memenuhi aturan bisnis."""
    pass


class QueueNotFoundError(Exception):
    """Terjadi ketika data antrian tidak ditemukan."""
    pass


class InvalidQueueError(Exception):
    """Terjadi ketika aturan antrian tidak terpenuhi."""
    pass
