# Class Diagram
## Sistem War Ticket Bioskop

### 1. Deskripsi

Class Diagram menggambarkan struktur kelas backend dan komponen real-time Node.js yang digunakan dalam sistem War Ticket Bioskop. Diagram ini mencakup interface, implementasi interface, service, repository, dan model database.

Sistem menggunakan arsitektur berlapis. Repository bertugas mengakses database, service menangani proses bisnis, sedangkan interface digunakan untuk menentukan kontrak perilaku komponen tertentu.

### 2. Class Diagram

```mermaid
classDiagram
direction TB

namespace Interfaces {
    class IAIEvaluator {
        <<interface>>
        +evaluate(answer, reference) GradingSummary
    }

    class ILogTracker {
        <<interface>>
        +record_log(entry)
        +get_frequency_by_status()
    }

    class ILogWriter {
        <<interface>>
        +record_log(entry)
    }

    class ILogReader {
        <<interface>>
        +get_frequency_by_status()
    }

    class IPaymentProcessor {
        <<interface>>
        +method
        +create_transaction_reference()
    }
}

namespace Implementations {
    class MockAIEvaluator {
        +evaluate(answer, reference) GradingSummary
    }

    class MemoryLogTracker {
        -status_counter
        -endpoints_by_status
        -unique_ips
        -history
        +record_log(entry)
        +get_frequency_by_status()
    }

    class DatabaseLogTracker {
        -session_factory
        +record_log(entry)
        +get_frequency_by_status()
    }

    class QrisPaymentProcessor {
        +method
        +create_transaction_reference()
    }

    class BankTransferPaymentProcessor {
        +method
        +create_transaction_reference()
    }

    class EWalletPaymentProcessor {
        +method
        +create_transaction_reference()
    }
}

namespace Services {
    class AIEvaluationService {
        -evaluator
        +evaluate_answer(answer, reference) GradingSummary
    }

    class AuditLogService {
        -tracker
        +record_request(entry)
        +get_frequency_by_status()
    }

    class UserService {
        -user_repository
        +register(user_data)
        +login(email, password)
    }

    class MovieService {
        -repository
        +validate_movie_duration(duration)
        +create_movie(movie_data)
        +get_movies()
        +get_movie(movie_id)
        +update_movie(movie_id, movie_data)
        +delete_movie(movie_id)
    }

    class ShowtimeService {
        -showtime_repository
        -movie_repository
        +validate_showtime(start_time, end_time)
        +create_showtime(showtime_data)
        +get_showtimes()
        +get_showtime(showtime_id)
        +get_showtimes_by_movie(movie_id)
        +update_showtime(showtime_id, showtime_data)
        +delete_showtime(showtime_id)
    }

    class BookingService {
        -booking_repository
        -user_repository
        -showtime_repository
        -ticket_repository
        -ticket_service
        +create_booking(user_id, showtime_id, seat_numbers)
        +get_bookings()
        +get_booking(booking_id)
        +delete_booking(booking_id)
    }

    class BookingExpiryService {
        +expire_due_bookings(db, now)
    }

    class TicketService {
        -ticket_repository
        +create_ticket(booking_id, seat_number)
        +get_tickets()
        +get_ticket(ticket_id)
        +get_tickets_by_booking(booking_id)
    }

    class PaymentService {
        -db
        -processors
        +simulate_payment(booking_id, payment_method, simulate_result)
        +get_payment_history(booking_id)
    }

    class RetryService {
        -max_retries
        -base_delay
        +execute(operation, service_name, fallback)
        -_log_event(service_name, attempt, status, error, fallback)
    }

    class ConnectionManager {
        -active_connections
        -history
        -heartbeat_task
        +connect(websocket)
        +disconnect(websocket)
        +broadcast(message)
        +get_online_count()
        +get_history()
        -_create_event(event)
        -_periodic_broadcast()
    }

    class NodeWebSocketServer {
        -clients
        -port
        -heartbeat_ms
        +broadcast(event)
        +handle_connection(socket)
        +get_online_count()
    }
}

namespace Frontend {
    class FrontendWebSocketClient {
        -socket
        +connect()
        +disconnect()
        +updateOnlineCount(count)
        +renderEvent(event)
    }
}

namespace Repositories {
    class UserRepository {
        -db
        +create(user_data)
        +get_by_id(user_id)
        +get_by_email(email)
    }

    class MovieRepository {
        -db
        +create(movie_data)
        +get_all()
        +get_by_id(movie_id)
        +update(movie, movie_data)
        +delete(movie)
    }

    class ShowtimeRepository {
        -db
        +create(showtime_data)
        +get_all()
        +get_by_id(showtime_id)
        +get_by_movie_id(movie_id)
        +update(showtime, showtime_data)
        +delete(showtime)
    }

    class BookingRepository {
        -db
        +create(booking_data)
        +get_all()
        +get_by_id(booking_id)
        +update(booking, update_data)
        +delete(booking)
    }

    class TicketRepository {
        -db
        +create(ticket_data)
        +get_all()
        +get_by_id(ticket_id)
        +get_by_booking_id(booking_id)
        +delete(ticket)
    }
}

namespace Models {
    class User {
        +id
        +name
        +email
        +hashed_password
        +role
        +created_at
    }

    class Movie {
        +id
        +title
        +genre
        +duration
        +description
        +release_date
        +poster_url
        +status
    }

    class Showtime {
        +id
        +movie_id
        +start_time
        +end_time
        +price
        +studio
        +total_seats
    }

    class Booking {
        +id
        +user_id
        +showtime_id
        +total_price
        +status
        +booking_time
        +expires_at
    }

    class Ticket {
        +id
        +booking_id
        +showtime_id
        +seat_number
        +ticket_code
        +status
        +issued_at
    }

    class AuditLog {
        +id
        +ip_address
        +endpoint
        +status_code
        +created_at
    }

    class Payment {
        +id
        +booking_id
        +amount
        +payment_method
        +status
        +transaction_reference
        +created_at
        +paid_at
    }
}

IAIEvaluator <|.. MockAIEvaluator
IPaymentProcessor <|.. QrisPaymentProcessor
IPaymentProcessor <|.. BankTransferPaymentProcessor
IPaymentProcessor <|.. EWalletPaymentProcessor
ILogTracker <|.. MemoryLogTracker
ILogWriter <|.. MemoryLogTracker
ILogReader <|.. MemoryLogTracker

ILogTracker <|.. DatabaseLogTracker
ILogWriter <|.. DatabaseLogTracker
ILogReader <|.. DatabaseLogTracker

AIEvaluationService --> IAIEvaluator : evaluator
PaymentService --> IPaymentProcessor : injected strategies
AuditLogService --> ILogTracker : tracker

UserService --> UserRepository
MovieService --> MovieRepository

ShowtimeService --> ShowtimeRepository
ShowtimeService --> MovieRepository

BookingService --> BookingRepository
BookingService --> UserRepository
BookingService --> ShowtimeRepository
BookingService --> TicketRepository
BookingService --> TicketService
BookingService --> BookingExpiryService : expiry check

TicketService --> TicketRepository
PaymentService --> Booking
PaymentService --> Payment
PaymentService --> Ticket

UserRepository --> User
MovieRepository --> Movie
ShowtimeRepository --> Showtime
BookingRepository --> Booking
TicketRepository --> Ticket
PaymentService --> Payment : creates

DatabaseLogTracker --> AuditLog : stores

Showtime "0..*" --> "1" Movie : movie
Booking "0..*" --> "1" User : user
Booking "0..*" --> "1" Showtime : showtime
Ticket "0..*" --> "1" Booking : booking
Payment "0..*" --> "1" Booking : booking
FrontendWebSocketClient --> NodeWebSocketServer : WebSocket
```

### 3. Penjelasan Komponen

#### A. Interfaces

Interface digunakan untuk menentukan kontrak method yang harus diterapkan oleh kelas implementasinya.

- `IAIEvaluator`: menentukan method evaluasi jawaban.
- `ILogTracker`: menentukan method pencatatan dan pembacaan audit log.
- `ILogWriter`: menentukan method untuk mencatat log.
- `ILogReader`: menentukan method untuk membaca frekuensi log berdasarkan status.

#### B. Implementations

- `MockAIEvaluator`: implementasi evaluasi jawaban menggunakan perhitungan kemiripan kata.
- `MemoryLogTracker`: menyimpan data audit log sementara menggunakan struktur data memori.
- `DatabaseLogTracker`: menyimpan dan membaca audit log melalui database menggunakan SQLAlchemy.

`MemoryLogTracker` dan `DatabaseLogTracker` mengimplementasikan tiga interface, yaitu `ILogTracker`, `ILogWriter`, dan `ILogReader`.

#### C. Services

Service bertanggung jawab menangani proses bisnis sistem.

- `UserService`: menangani registrasi dan login pengguna.
- `MovieService`: menangani pengelolaan data film dan validasi durasi.
- `ShowtimeService`: menangani jadwal tayang serta validasi film dan waktu tayang.
- `BookingService`: menangani pemesanan, validasi kursi, transaksi booking, dan reservasi kursi pending.
- `TicketService`: menangani pembuatan dan pengelolaan tiket yang diaktifkan setelah pembayaran berhasil.
- `PaymentService`: menangani simulasi pembayaran melalui strategi `IPaymentProcessor`, perubahan status pemesanan, penerbitan tiket setelah pembayaran sukses, dan pembatalan serta pelepasan reservasi saat pembayaran gagal.
- `BookingExpiryService`: mengubah booking pending yang melewati batas waktu menjadi expired dan menghapus tiket reservasinya agar kursi dapat dipesan kembali.
- `AIEvaluationService`: menghubungkan proses evaluasi jawaban dengan implementasi `IAIEvaluator`.
- `AuditLogService`: mengelola pencatatan dan pembacaan audit log.
- `RetryService`: menangani percobaan ulang operasi ketika terjadi kegagalan dan menyediakan mekanisme fallback.
- `ConnectionManager`: implementasi WebSocket FastAPI yang tetap tersedia untuk pengujian backend.
- `NodeWebSocketServer`: server Node.js (`ws`) yang digunakan frontend untuk online count, event koneksi, timestamp, dan heartbeat lima detik.

#### D. Repositories

Repository menjadi penghubung antara service dan database.

- `UserRepository`: mengakses data pengguna.
- `MovieRepository`: mengakses data film.
- `ShowtimeRepository`: mengakses data jadwal tayang.
- `BookingRepository`: mengakses data pemesanan.
- `TicketRepository`: mengakses data tiket.

Setiap repository menerima objek `Session` melalui constructor untuk melakukan operasi database.

#### E. Models

Model merupakan representasi tabel database yang digunakan sistem.

- `User`: menyimpan informasi pengguna.
- `Movie`: menyimpan informasi film.
- `Showtime`: menyimpan jadwal penayangan film.
- `Booking`: menyimpan informasi pemesanan tiket.
- `Ticket`: menyimpan informasi tiket yang diterbitkan setelah pembayaran berhasil.
- `Payment`: menyimpan riwayat pembayaran simulasi untuk setiap pemesanan.
- `AuditLog`: menyimpan catatan aktivitas request API.

### 4. Relasi Antar Kelas

Relasi antar kelas dalam sistem dapat dijelaskan sebagai berikut:

1. `MockAIEvaluator` mengimplementasikan interface `IAIEvaluator`.
2. `MemoryLogTracker` dan `DatabaseLogTracker` mengimplementasikan interface `ILogTracker`, `ILogWriter`, dan `ILogReader`.
3. `AIEvaluationService` menggunakan `IAIEvaluator` melalui dependency injection.
4. `AuditLogService` menggunakan `ILogTracker` untuk pencatatan dan pembacaan audit log.
5. Setiap service utama menggunakan repository yang sesuai untuk mengakses database.
6. `BookingService` menggunakan beberapa repository dan `TicketService` untuk membuat booking berstatus pending serta reservasi kursi.
7. `PaymentService` mengubah status booking dan tiket berdasarkan hasil simulasi pembayaran.
8. `NodeWebSocketServer` mengirim event koneksi dan heartbeat ke seluruh klien frontend.
9. `DatabaseLogTracker` menyimpan data ke model `AuditLog`.
10. Satu `Movie` dapat memiliki banyak `Showtime`.
11. Satu `User` dapat memiliki banyak `Booking`.
12. Satu `Showtime` dapat digunakan dalam banyak `Booking`.
13. Satu `Booking` dapat memiliki banyak `Ticket` dan `Payment`.

### 5. Kesimpulan

Class Diagram Sistem War Ticket Bioskop menunjukkan pembagian tanggung jawab antara interface, implementasi, service, repository, dan model database. Struktur tersebut membantu menjaga modularitas program, mempermudah pengelolaan kode, serta mendukung penerapan prinsip pemrograman berorientasi objek dan dependency injection.