# API Documentation
## Sistem War Ticket Bioskop

## 1. Deskripsi API

API Sistem War Ticket Bioskop merupakan layanan backend berbasis REST API yang dikembangkan menggunakan Python dan FastAPI. API ini digunakan untuk mengelola data film, jadwal tayang, pemesanan tiket, data pengguna, dan tiket bioskop.

Sistem juga menyediakan fitur evaluasi jawaban berbasis AI, pencatatan aktivitas (audit log), komunikasi WebSocket, serta tampilan halaman menggunakan metode Client-Side Rendering (CSR) dan Server-Side Rendering (SSR).

## 2. Informasi Umum

| Keterangan | Detail |
|---|---|
| Nama Sistem | Sistem War Ticket Bioskop |
| Bahasa Pemrograman | Python |
| Framework | FastAPI |
| Arsitektur | REST API |
| Format Data | JSON |
| Database | Relational Database |
| Base URL | `http://127.0.0.1:8000` |
| OpenAPI JSON | `/openapi.json` |
| Swagger UI | `/docs` |

## 3. Daftar Endpoint API

### 3.1 Movie Management

Endpoint ini digunakan untuk mengelola data film.

| Method | Endpoint | Keterangan |
|---|---|---|
| GET | `/movies/` | Menampilkan seluruh data film |
| POST | `/movies/` | Menambahkan film baru |
| GET | `/movies/{movie_id}` | Menampilkan detail film berdasarkan ID |
| PUT | `/movies/{movie_id}` | Memperbarui data film |
| DELETE | `/movies/{movie_id}` | Menghapus data film |

**Request Body POST `/movies/`:**

```json
{
  "title": "Avengers: Endgame",
  "genre": "Action",
  "duration": 181,
  "description": "Film superhero",
  "release_date": "2019-04-26",
  "poster_url": "https://example.com/poster.jpg",
  "status": "active"
}
```

**Keterangan field:**

- `title`: Judul film, wajib diisi, maksimal 150 karakter.
- `genre`: Genre film, wajib diisi, maksimal 100 karakter.
- `duration`: Durasi film dalam menit, wajib berupa bilangan positif.
- `description`: Deskripsi film, opsional.
- `release_date`: Tanggal rilis film, opsional.
- `poster_url`: URL poster film, opsional.
- `status`: Status film, secara default bernilai `active`.

### 3.2 Showtime Management

Endpoint ini digunakan untuk mengelola jadwal penayangan film.

| Method | Endpoint | Keterangan |
|---|---|---|
| GET | `/showtimes/` | Menampilkan seluruh jadwal tayang |
| POST | `/showtimes/` | Menambahkan jadwal tayang |
| GET | `/showtimes/movie/{movie_id}` | Menampilkan jadwal berdasarkan ID film |
| GET | `/showtimes/{showtime_id}` | Menampilkan detail jadwal |
| PUT | `/showtimes/{showtime_id}` | Memperbarui jadwal tayang |
| DELETE | `/showtimes/{showtime_id}` | Menghapus jadwal tayang |

**Request Body POST `/showtimes/`:**

```json
{
  "movie_id": 1,
  "start_time": "2026-12-20T10:00:00",
  "end_time": "2026-12-20T13:00:00",
  "price": 50000,
  "studio": "Studio 1",
  "total_seats": 100
}
```

**Keterangan field:**

- `movie_id`: ID film yang ditayangkan.
- `start_time`: Waktu mulai penayangan.
- `end_time`: Waktu selesai penayangan.
- `price`: Harga tiket dengan nilai positif.
- `studio`: Nama studio, maksimal 50 karakter.
- `total_seats`: Jumlah kursi dengan nilai positif.

Sistem menolak jadwal yang waktunya bertumpang tindih pada studio yang sama. Film tidak dapat dihapus jika masih memiliki jadwal, dan jadwal tidak dapat dihapus jika sudah memiliki riwayat pemesanan.

### 3.3 Booking Management

Endpoint ini digunakan untuk mengelola pemesanan tiket bioskop.

| Method | Endpoint | Keterangan |
|---|---|---|
| GET | `/bookings/` | Menampilkan seluruh pemesanan |
| POST | `/bookings/` | Membuat pemesanan tiket |
| GET | `/bookings/{booking_id}` | Menampilkan detail pemesanan |
| DELETE | `/bookings/{booking_id}` | Menghapus pemesanan |

**Request Body POST `/bookings/`:**

```json
{
  "user_id": 1,
  "showtime_id": 1,
  "seat_numbers": [
    "A1",
    "A2"
  ]
}
```

**Keterangan field:**

- `user_id`: ID pengguna yang melakukan pemesanan.
- `showtime_id`: ID jadwal tayang yang dipilih.
- `seat_numbers`: Daftar nomor kursi yang dipesan dan wajib berisi minimal satu kursi.

Booking baru berstatus `pending` dan memiliki `expires_at` (default 10 menit setelah dibuat, diatur melalui `BOOKING_EXPIRY_MINUTES`). Jika batas waktu terlewati, booking diubah menjadi `expired` dan tiket reservasi dihapus saat endpoint booking, kursi, atau pembayaran berikutnya diakses.

### 3.4 Ticket Management

Endpoint ini digunakan untuk melihat informasi tiket yang telah diterbitkan.

| Method | Endpoint | Keterangan |
|---|---|---|
| GET | `/tickets/` | Menampilkan seluruh tiket |
| GET | `/tickets/{ticket_id}` | Menampilkan detail tiket berdasarkan ID |
| GET | `/tickets/booking/{booking_id}` | Menampilkan tiket berdasarkan ID pemesanan |

Informasi tiket meliputi:

- `id`: ID tiket.
- `booking_id`: ID pemesanan.
- `seat_number`: Nomor kursi.
- `ticket_code`: Kode tiket.
- `status`: Status tiket.
- `issued_at`: Waktu penerbitan tiket.

### 3.5 User Management

Endpoint ini digunakan untuk registrasi dan autentikasi pengguna.

| Method | Endpoint | Keterangan |
|---|---|---|
| POST | `/users/register` | Mendaftarkan pengguna baru |
| POST | `/users/login` | Melakukan login pengguna |

**Request Body POST `/users/register`:**

```json
{
  "name": "Andi",
  "email": "andi@example.com",
  "password": "password123"
}
```

**Keterangan field:**

- `name`: Nama pengguna, minimal 2 dan maksimal 100 karakter.
- `email`: Alamat email dengan format yang valid.
- `password`: Kata sandi dengan panjang 8 sampai 72 karakter.

**Request Body POST `/users/login`:**

```json
{
  "email": "andi@example.com",
  "password": "password123"
}
```

**Contoh Response Login:**

```json
{
  "access_token": "token_yang_dihasilkan_sistem",
  "token_type": "bearer"
}
```

Response login memberikan token akses yang dapat digunakan sesuai mekanisme autentikasi yang diterapkan pada sistem.

### 3.6 AI Evaluation

Endpoint ini digunakan untuk melakukan evaluasi jawaban berdasarkan jawaban referensi.

| Method | Endpoint | Keterangan |
|---|---|---|
| POST | `/ai-evaluation/evaluate` | Mengevaluasi jawaban pengguna |

**Request Body:**

```json
{
  "answer": "Jawaban dari pengguna",
  "reference": "Jawaban referensi"
}
```

**Informasi Response:**

- `grade`: Nilai evaluasi dalam kategori A sampai D.
- `similarity_score`: Skor kemiripan dengan rentang 0 sampai 1.
- `notes`: Catatan hasil evaluasi.

Fitur ini menggunakan MockAIEvaluator untuk melakukan simulasi evaluasi. Dengan demikian, fitur tersebut tidak dapat dianggap sebagai integrasi langsung dengan layanan AI eksternal.

### 3.7 WebSocket

WebSocket digunakan untuk mendukung komunikasi secara real-time antara client dan server.

| Jenis | Endpoint | Keterangan |
|---|---|---|
| WebSocket | `/ws` | Jalur komunikasi WebSocket |
| GET | `/ws/status` | Memeriksa status layanan WebSocket |

WebSocket memungkinkan komunikasi dua arah tanpa harus terus-menerus melakukan permintaan HTTP baru.

### 3.8 Rendering

Endpoint rendering digunakan untuk menyediakan halaman dengan pendekatan CSR dan SSR.

| Method | Endpoint | Keterangan |
|---|---|---|
| GET | `/csr` | Menampilkan halaman dengan Client-Side Rendering |
| GET | `/ssr` | Menampilkan halaman dengan Server-Side Rendering |
| GET | `/app` | Menampilkan aplikasi frontend terintegrasi |

**Client-Side Rendering (CSR)** merupakan metode rendering ketika proses pembentukan tampilan halaman dilakukan di sisi browser atau client.

**Server-Side Rendering (SSR)** merupakan metode rendering ketika halaman dibentuk terlebih dahulu di sisi server sebelum dikirimkan kepada client.

### 3.9 Audit Log

| Method | Endpoint | Keterangan |
|---|---|---|
| GET | `/audit-logs` | Menampilkan total request, frekuensi status, endpoint per status, IP unik, dan riwayat aktivitas (khusus admin) |

Audit log digunakan untuk mencatat aktivitas yang terjadi pada sistem sehingga aktivitas tersebut dapat ditinjau kembali untuk kebutuhan pemantauan dan pemeriksaan.

### 3.10 System Endpoint

| Method | Endpoint | Keterangan |
|---|---|---|
| GET | `/` | Menampilkan informasi utama sistem |
| GET | `/health` | Memeriksa kondisi layanan API |

Endpoint `/health` dapat digunakan untuk mengetahui apakah layanan backend dapat diakses.

## 4. Struktur Data dan Validasi

API menggunakan Pydantic untuk melakukan validasi terhadap data yang diterima.

Validasi dilakukan berdasarkan tipe data, panjang karakter, format email, nilai numerik, dan kelengkapan field.

Beberapa aturan validasi yang diterapkan antara lain:

1. Judul film wajib diisi dengan panjang maksimal 150 karakter.
2. Genre film wajib diisi dengan panjang maksimal 100 karakter.
3. Durasi film harus berupa bilangan positif.
4. Harga tiket harus bernilai positif.
5. Jumlah kursi harus berupa bilangan positif.
6. Pemesanan harus memiliki minimal satu nomor kursi.
7. Email pengguna harus memiliki format email yang valid.
8. Password registrasi harus memiliki panjang 8 sampai 72 karakter.
9. ID film, ID pengguna, dan ID jadwal harus berupa bilangan positif.

Apabila data yang dikirimkan tidak sesuai dengan ketentuan, FastAPI akan memberikan response kesalahan validasi.

## 5. HTTP Status Code

Beberapa kode status HTTP yang digunakan dalam API antara lain:

| Status Code | Keterangan |
|---|---|
| 200 | Request berhasil diproses |
| 201 | Data berhasil dibuat |
| 204 | Request berhasil tanpa response body |
| 400 | Request tidak dapat diproses |
| 409 | Konflik data atau penghapusan data yang masih digunakan |
| 401 | Pengguna belum terautentikasi |
| 403 | Akses tidak diizinkan |
| 404 | Data atau endpoint tidak ditemukan |
| 422 | Data tidak memenuhi aturan validasi |
| 500 | Terjadi kesalahan pada server |

Status code aktual bergantung pada implementasi setiap endpoint.

## 6. Dokumentasi API dengan Swagger

FastAPI menyediakan dokumentasi API secara otomatis melalui Swagger UI.

Dokumentasi dapat diakses melalui alamat:

`http://127.0.0.1:8000/docs`

Selain itu, spesifikasi OpenAPI dalam format JSON dapat diakses melalui:

`http://127.0.0.1:8000/openapi.json`

Swagger UI memungkinkan pengguna untuk:

1. Melihat daftar endpoint API.
2. Melihat metode HTTP yang tersedia.
3. Melihat parameter dan request body.
4. Melihat struktur response.
5. Mencoba menjalankan endpoint API secara langsung.

## 7. Profil, Dashboard, dan Laporan

| Method | Endpoint | Keterangan | Akses |
|---|---|---|---|
| GET | `/users/me` | Melihat profil akun yang sedang login | User/Admin |
| GET | `/dashboard/me` | Ringkasan pemesanan dan tiket milik akun sendiri | User/Admin |
| GET | `/dashboard/admin` | Ringkasan statistik aplikasi | Admin |
| GET | `/reports/summary` | Ringkasan laporan jumlah data dan pendapatan pemesanan terkonfirmasi | Admin |
| GET | `/bookings/my` | Riwayat pemesanan milik akun yang sedang login | User/Admin |
| GET | `/showtimes/{showtime_id}/seats` | Ketersediaan kursi pada jadwal tertentu | Publik |
| POST | `/payments/{booking_id}/simulate` | Simulasi pembayaran QRIS/transfer/e-wallet melalui strategi `IPaymentProcessor`; hasil sukses menerbitkan tiket, gagal membatalkan booking dan melepas kursi | Pemilik booking/Admin |
| GET | `/payments/booking/{booking_id}` | Riwayat pembayaran untuk satu booking | Pemilik booking/Admin |

Endpoint yang memodifikasi film dan jadwal (`POST`, `PUT`, dan `DELETE` pada `/movies` dan `/showtimes`) memerlukan token Bearer milik akun dengan role `admin`. Endpoint booking, tiket, dan pembayaran memerlukan token; pengguna biasa hanya dapat melihat/mengelola booking, pembayaran, serta tiket miliknya, sedangkan admin dapat melihat data seluruh pengguna. Booking baru berstatus `pending` dan tiket berstatus reservasi sampai pembayaran simulasi berhasil. Pembayaran berhasil mengubah booking menjadi `confirmed` dan menerbitkan tiket aktif; pembayaran gagal mengubah booking menjadi `cancelled` serta melepas kursi. Endpoint `/audit-logs`, `/dashboard/admin`, dan `/reports/summary` khusus admin.

**Membuat akun admin untuk lingkungan lokal:** daftarkan akun melalui `POST /users/register`, lalu ubah role akun tersebut secara manual pada database lokal:

```sql
UPDATE users
SET role = 'admin'
WHERE email = 'email-admin-lokal@example.com';
```

Ganti alamat email dengan akun lokal yang telah didaftarkan. Jangan menyediakan pilihan role admin pada endpoint registrasi publik.

## 8. Kesimpulan

API Sistem War Ticket Bioskop menyediakan layanan backend untuk mengelola film, jadwal penayangan, pemesanan tiket, pengguna, dan informasi tiket. Selain fungsi utama tersebut, sistem juga memiliki fitur evaluasi jawaban, audit log, komunikasi WebSocket, serta rendering halaman menggunakan CSR dan SSR.

Penggunaan FastAPI dan Pydantic membantu proses pengembangan API, pengelolaan endpoint, serta validasi data. Dokumentasi Swagger dan OpenAPI juga memudahkan proses pengujian dan pemahaman terhadap layanan yang tersedia.

Dengan adanya dokumentasi ini, pengembang maupun pengguna dapat memahami fungsi setiap endpoint dan struktur data yang digunakan oleh Sistem War Ticket Bioskop.