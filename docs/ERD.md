# ENTITY RELATIONSHIP DIAGRAM (ERD)
## Sistem War Ticket Bioskop

### 1. Deskripsi

Entity Relationship Diagram (ERD) merupakan diagram yang menggambarkan struktur database serta hubungan antarentitas di dalam suatu sistem.

Pada Sistem War Ticket Bioskop, database menggunakan tujuh tabel, yaitu `users`, `movies`, `showtimes`, `bookings`, `tickets`, `payments`, dan `audit_logs`.

ERD ini disusun berdasarkan model SQLAlchemy dan konfigurasi migrasi database yang digunakan dalam aplikasi.

### 2. Diagram ERD

```mermaid
erDiagram
    USERS ||--o{ BOOKINGS : melakukan
    MOVIES ||--o{ SHOWTIMES : memiliki
    SHOWTIMES ||--o{ BOOKINGS : digunakan
    BOOKINGS ||--o{ TICKETS : menghasilkan
    BOOKINGS ||--o{ PAYMENTS : memiliki

    USERS {
        int id PK
        varchar name
        varchar email UK
        varchar hashed_password
        varchar role
        datetime created_at
    }

    MOVIES {
        int id PK
        varchar title
        varchar genre
        int duration
        text description
        date release_date
        varchar poster_url
        varchar status
    }

    SHOWTIMES {
        int id PK
        int movie_id FK
        datetime start_time
        datetime end_time
        numeric price
        varchar studio
        int total_seats
    }

    BOOKINGS {
        int id PK
        int user_id FK
        int showtime_id FK
        numeric total_price
        varchar status
        datetime booking_time
    }

    TICKETS {
        int id PK
        int booking_id FK
        int showtime_id FK
        varchar seat_number
        varchar ticket_code UK
        varchar status
        datetime issued_at
    }

    PAYMENTS {
        int id PK
        int booking_id FK
        numeric amount
        varchar payment_method
        varchar status
        varchar transaction_reference UK
        datetime created_at
        datetime paid_at
    }

    AUDIT_LOGS {
        int id PK
        varchar ip_address
        varchar endpoint
        int status_code
        datetime created_at
    }
```

Keterangan:
- PK (Primary Key): identitas unik setiap record.
- FK (Foreign Key): kolom yang menghubungkan satu tabel dengan tabel lainnya.
- UK (Unique Key): kolom yang nilainya tidak boleh duplikat.
- `||--o{` menunjukkan hubungan satu ke banyak berdasarkan struktur foreign key.

### 3. Penjelasan Tabel

**A. Tabel Users**

Tabel `users` menyimpan data pengguna sistem.

- `id`: Primary Key.
- `name`: nama pengguna.
- `email`: alamat email yang bersifat unik.
- `hashed_password`: kata sandi yang telah di-hash.
- `role`: peran pengguna.
- `created_at`: waktu pembuatan akun.

**B. Tabel Movies**

Tabel `movies` menyimpan informasi film yang tersedia.

- `id`: Primary Key.
- `title`: judul film.
- `genre`: kategori film.
- `duration`: durasi film.
- `description`: deskripsi film.
- `release_date`: tanggal rilis.
- `poster_url`: alamat poster film.
- `status`: status film.

**C. Tabel Showtimes**

Tabel `showtimes` menyimpan jadwal penayangan film.

- `id`: Primary Key.
- `movie_id`: Foreign Key yang mengacu pada `movies.id`.
- `start_time`: waktu mulai tayang.
- `end_time`: waktu selesai tayang.
- `price`: harga tiket.
- `studio`: nama atau nomor studio.
- `total_seats`: kapasitas kursi.

**D. Tabel Bookings**

Tabel `bookings` menyimpan informasi pemesanan tiket.

- `id`: Primary Key.
- `user_id`: Foreign Key yang mengacu pada `users.id`.
- `showtime_id`: Foreign Key yang mengacu pada `showtimes.id`.
- `total_price`: total harga pemesanan.
- `status`: status pemesanan.
- `booking_time`: waktu pemesanan.

**E. Tabel Tickets**

Tabel `tickets` menyimpan informasi tiket yang dihasilkan dari pemesanan.

- `id`: Primary Key.
- `booking_id`: Foreign Key yang mengacu pada `bookings.id`.
- `showtime_id`: Foreign Key yang mengacu pada `showtimes.id`.
- `seat_number`: nomor kursi. Kombinasi `showtime_id` dan `seat_number` bersifat unik.
- `ticket_code`: kode tiket yang bersifat unik.
- `status`: status tiket.
- `issued_at`: waktu penerbitan tiket.

**F. Tabel Payments**

Tabel `payments` menyimpan riwayat simulasi pembayaran untuk pemesanan.

- `id`: Primary Key.
- `booking_id`: Foreign Key yang mengacu pada `bookings.id`.
- `amount`: jumlah pembayaran.
- `payment_method`: metode simulasi, seperti QRIS, transfer, atau e-wallet.
- `status`: status pembayaran (`paid` atau `failed`).
- `transaction_reference`: referensi transaksi unik.
- `created_at`: waktu pembuatan transaksi.
- `paid_at`: waktu pembayaran berhasil, jika berhasil.

**G. Tabel Audit Logs**

Tabel `audit_logs` menyimpan catatan aktivitas request pada sistem.

- `id`: Primary Key.
- `ip_address`: alamat IP pengirim request.
- `endpoint`: alamat endpoint yang diakses.
- `status_code`: kode respons HTTP.
- `created_at`: waktu pencatatan aktivitas.

### 4. Penjelasan Hubungan Antarentitas

1. **Users dan Bookings:** satu pengguna dapat melakukan beberapa pemesanan. Setiap pemesanan mengacu pada satu pengguna.
2. **Movies dan Showtimes:** satu film dapat memiliki beberapa jadwal tayang. Setiap jadwal tayang mengacu pada satu film.
3. **Showtimes dan Bookings:** satu jadwal tayang dapat digunakan dalam beberapa pemesanan. Setiap pemesanan mengacu pada satu jadwal tayang.
4. **Bookings dan Tickets:** satu pemesanan dapat menghasilkan beberapa tiket. Setiap tiket mengacu pada satu pemesanan.
5. **Bookings dan Payments:** satu pemesanan dapat memiliki beberapa catatan percobaan pembayaran; setiap pembayaran terkait satu pemesanan.
6. **Audit Logs:** tabel ini berdiri sendiri dan tidak memiliki Foreign Key ke tabel lainnya.

### 5. Primary Key dan Foreign Key

| Tabel | Primary Key | Foreign Key |
|---|---|---|
| users | id | - |
| movies | id | - |
| showtimes | id | movie_id |
| bookings | id | user_id, showtime_id |
| tickets | id | booking_id, showtime_id |
| payments | id | booking_id |
| audit_logs | id | - |

### 6. Normalisasi dan Integritas Data

Database menggunakan pemisahan data berdasarkan entitas agar informasi pengguna, film, jadwal tayang, pemesanan, tiket, dan aktivitas sistem tidak tercampur dalam satu tabel.

Integritas data diterapkan melalui:
- Primary Key untuk identitas setiap record.
- Foreign Key untuk menjaga hubungan antartabel.
- Unique pada email pengguna.
- Unique pada kode tiket.
- Unique gabungan `showtime_id` dan `seat_number` untuk mencegah satu kursi dipesan lebih dari sekali pada jadwal yang sama.
- Unique pada referensi transaksi pembayaran.
- Pengaturan kolom wajib dan opsional sesuai kebutuhan data.
- Nilai default pada beberapa kolom, seperti status dan waktu pencatatan.

Struktur tabel ini membantu menjaga konsistensi data, mengurangi pengulangan informasi, serta mendukung pengelolaan database secara terorganisasi.

### 7. Kesimpulan

ERD Sistem War Ticket Bioskop menggambarkan tujuh tabel yang mendukung registrasi pengguna, pengelolaan film dan jadwal, pemesanan, reservasi kursi, pembayaran simulasi, penerbitan tiket, serta pencatatan aktivitas sistem.

Penggunaan Primary Key, Foreign Key, batasan Unique, serta pengaturan kolom wajib dan opsional membantu menjaga konsistensi dan integritas data. Dengan struktur tersebut, database dapat mendukung proses utama aplikasi Sistem War Ticket Bioskop.