# Keamanan Sistem — War Ticket Bioskop

Dokumen ini merangkum risiko keamanan utama pada aplikasi akademik dan mitigasi yang diterapkan.

## 1. Akses tanpa otorisasi dan IDOR

**Risiko:** pengguna dapat mencoba membaca atau mengubah pemesanan, tiket, atau transaksi milik pengguna lain dengan mengganti ID pada URL.

**Mitigasi:**
- JWT diverifikasi pada endpoint yang membutuhkan autentikasi.
- Endpoint booking, tiket, dan pembayaran memeriksa kepemilikan data.
- Endpoint pengelolaan film/jadwal, dashboard admin, laporan, dan audit log memerlukan role `admin`.
- Uji otomatis memeriksa respons 401 dan 403 untuk akses yang tidak sah.

## 2. Kebocoran password dan token

**Risiko:** password, secret key, atau access token yang tersimpan dalam source code/log dapat digunakan untuk mengambil alih akun.

**Mitigasi:**
- Password disimpan menggunakan hashing, bukan plaintext.
- `SECRET_KEY` dan konfigurasi database dibaca dari environment variable.
- File `.env` tidak dimasukkan ke repository; gunakan `.env.example` sebagai template.
- Token tidak ditulis ke log aplikasi dan tidak boleh terlihat pada screenshot bukti.
- Pesan kesalahan pada structured retry log disanitasi untuk menyamarkan token, password, authorization header, dan kredensial URL.

## 3. SQL Injection dan input berbahaya

**Risiko:** input yang tidak tervalidasi dapat mengubah query database atau menyebabkan data rusak.

**Mitigasi:**
- Query database menggunakan SQLAlchemy ORM dan parameter binding.
- Request divalidasi menggunakan Pydantic.
- Nilai harga, durasi, kapasitas kursi, email, dan nomor kursi divalidasi di backend.
- Error validasi dan domain dikembalikan sebagai respons HTTP yang sesuai.

## 4. Double booking dan race condition

**Risiko:** dua pengguna dapat memesan kursi yang sama pada waktu bersamaan.

**Mitigasi:**
- Booking dijalankan dalam transaksi database.
- Baris jadwal dikunci menggunakan `SELECT ... FOR UPDATE` pada database yang mendukung row-level locking.
- Unique constraint gabungan `showtime_id` dan `seat_number` mencegah duplikasi di database.
- Pengujian konkurensi dua request pada MySQL memastikan satu request berhasil dan request lain ditolak.

## 5. Penyalahgunaan simulasi pembayaran

**Risiko:** pengguna mencoba membayar booking milik orang lain atau mengirim pembayaran berulang untuk booking yang sudah selesai.

**Mitigasi:**
- Endpoint pembayaran memerlukan JWT dan memeriksa pemilik booking atau role admin.
- Pembayaran hanya dapat dilakukan untuk booking berstatus `pending`.
- Transaksi pembayaran memiliki referensi unik.
- Pembayaran sukses mengaktifkan tiket; pembayaran gagal membatalkan booking dan melepas reservasi.
- Payment gateway eksternal belum terintegrasi; simulasi ini hanya untuk demonstrasi akademik.

## 6. Batasan keamanan

Aplikasi ini merupakan proyek akademik. Sebelum digunakan sebagai layanan produksi, perlu ditambahkan HTTPS, pembatasan percobaan login, rotasi secret, kebijakan CORS yang lebih ketat, validasi origin WebSocket, monitoring keamanan, backup database, serta peninjauan keamanan independen.
