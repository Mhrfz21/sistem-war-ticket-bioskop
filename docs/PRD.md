# PROJECT REQUIREMENT DOCUMENT (PRD)
# SISTEM WAR TICKET BIOSKOP

## 1. Nama Aplikasi

**Sistem War Ticket Bioskop**

Sistem War Ticket Bioskop merupakan aplikasi berbasis web yang dikembangkan untuk mengelola informasi film, jadwal tayang, pengguna, pemesanan, dan tiket bioskop. Sistem menggunakan Python FastAPI sebagai backend, JavaScript untuk kebutuhan tampilan, serta database relasional untuk penyimpanan data.

## 2. Latar Belakang

Pemesanan tiket bioskop secara daring membutuhkan sistem yang mampu mengelola informasi film, jadwal tayang, data pengguna, dan transaksi pemesanan secara terstruktur. Ketika banyak pengguna mengakses sistem dalam waktu bersamaan, pengelolaan data dan pencatatan aktivitas menjadi hal yang penting.

Oleh karena itu, dikembangkan Sistem War Ticket Bioskop sebagai proyek pembelajaran untuk menerapkan konsep pemrograman berorientasi objek, arsitektur berlapis, REST API, pengelolaan database, pengujian perangkat lunak, dan komunikasi real-time.

## 3. Permasalahan

Permasalahan yang menjadi dasar pengembangan aplikasi ini adalah:

1. Pengelolaan data film dan jadwal tayang membutuhkan sistem yang terstruktur.
2. Data pengguna dan pemesanan perlu dikelola secara terintegrasi.
3. Informasi tiket perlu terhubung dengan data pemesanan.
4. Aktivitas permintaan ke sistem perlu dicatat untuk keperluan pemantauan.
5. Sistem membutuhkan pengujian untuk memastikan fungsi berjalan sesuai kebutuhan.
6. Diperlukan penerapan rendering halaman web dan komunikasi real-time sebagai bagian dari pembelajaran.

## 4. Tujuan Pengembangan

1. Membangun aplikasi pengelolaan pemesanan tiket bioskop berbasis web.
2. Menyediakan fungsi pengelolaan data film.
3. Menyediakan fungsi pengelolaan jadwal tayang.
4. Mengelola registrasi dan autentikasi pengguna.
5. Mengelola data pemesanan dan informasi tiket.
6. Menghubungkan data pengguna, film, jadwal, pemesanan, dan tiket melalui database relasional.
7. Menerapkan audit log untuk mencatat aktivitas request.
8. Menerapkan WebSocket untuk komunikasi real-time.
9. Menerapkan konsep Client-Side Rendering (CSR) dan Server-Side Rendering (SSR).
10. Menyediakan fitur evaluasi jawaban menggunakan mock AI evaluator.
11. Menerapkan pengujian otomatis dan Continuous Integration menggunakan GitHub Actions.

## 5. Target Pengguna

Target pengguna sistem meliputi:

- **Pengguna:** melakukan registrasi dan login serta menggunakan fungsi sistem yang tersedia melalui API.
- **Klien aplikasi:** mengakses endpoint pengelolaan film, jadwal tayang, pemesanan, dan tiket.
- **Pengembang:** melakukan pemeliharaan, pengujian, dan pengembangan sistem.

Sistem memiliki role `user` dan `admin`. Pengguna dapat mengelola pemesanan miliknya, sedangkan admin dapat mengelola film/jadwal serta melihat dashboard, laporan, dan audit log.

## 6. Functional Requirements

| Kode | Kebutuhan Fungsional |
|---|---|
| FR-01 | Sistem menyediakan registrasi pengguna. |
| FR-02 | Sistem menyediakan autentikasi login. |
| FR-03 | Sistem dapat menambahkan data film. |
| FR-04 | Sistem dapat melihat daftar dan detail film. |
| FR-05 | Sistem dapat mengubah dan menghapus data film. |
| FR-06 | Sistem dapat menambahkan jadwal tayang. |
| FR-07 | Sistem dapat melihat daftar dan detail jadwal tayang. |
| FR-08 | Sistem dapat mengubah dan menghapus jadwal tayang. |
| FR-09 | Sistem dapat mencari jadwal berdasarkan film. |
| FR-10 | Sistem dapat membuat dan melihat data pemesanan. |
| FR-11 | Sistem dapat melihat detail dan menghapus pemesanan. |
| FR-12 | Sistem dapat melihat daftar tiket. |
| FR-13 | Sistem dapat melihat tiket berdasarkan ID tiket dan ID pemesanan. |
| FR-14 | Sistem mencatat aktivitas request melalui audit log. |
| FR-15 | Sistem menyediakan evaluasi jawaban menggunakan mock AI evaluator. |
| FR-16 | Sistem menyediakan mekanisme retry dan fallback sesuai implementasi evaluasi. |
| FR-17 | Sistem menyediakan komunikasi real-time melalui WebSocket. |
| FR-18 | Sistem menyediakan halaman Client-Side Rendering (CSR) dan Server-Side Rendering (SSR). |
| FR-19 | Sistem menyediakan endpoint pemeriksaan kondisi layanan. |
| FR-20 | Sistem menerapkan otorisasi berbasis role admin dan kepemilikan data pengguna. |
| FR-21 | Sistem menyediakan dashboard pengguna dan dashboard ringkasan admin. |
| FR-22 | Sistem menyediakan simulasi pembayaran dan riwayat transaksi. |
| FR-23 | Sistem menyediakan peta ketersediaan kursi dan mencegah double booking. |
| FR-24 | Sistem menerbitkan tiket aktif setelah pembayaran simulasi berhasil. |
| FR-25 | Sistem menyediakan server WebSocket Node.js dengan heartbeat berkala dan jumlah klien online. |

## 7. Non-Functional Requirements

1. **Keamanan:** menggunakan autentikasi, hashing password, validasi data, pengaturan CORS, dan konfigurasi rahasia melalui environment variable sesuai implementasi.
2. **Maintainability:** menggunakan arsitektur berlapis dan pemisahan tanggung jawab antarkomponen.
3. **Reliability:** menyediakan penanganan kesalahan, mekanisme retry dan fallback, serta pencatatan aktivitas.
4. **Performance:** menyediakan pengujian performa halaman CSR dan SSR menggunakan Lighthouse.
5. **Testability:** menyediakan pengujian otomatis menggunakan Pytest.
6. **Integration:** menyediakan integrasi backend FastAPI, frontend JavaScript, dan database relasional.
7. **Version Control:** menggunakan Git dan GitHub untuk pengelolaan versi kode.
8. **Continuous Integration:** menjalankan pengujian otomatis melalui GitHub Actions.

## 8. Ruang Lingkup Sistem

Ruang lingkup aplikasi meliputi:

- Registrasi dan login pengguna.
- Pengelolaan data film.
- Pengelolaan jadwal tayang.
- Pencarian jadwal berdasarkan film.
- Pembuatan dan pengelolaan pemesanan.
- Simulasi pembayaran QRIS, transfer, dan e-wallet.
- Riwayat pembayaran dan penerbitan e-ticket setelah pembayaran sukses.
- Reservasi kursi dan pencegahan pemesanan kursi ganda.
- Pencatatan audit log.
- Evaluasi jawaban menggunakan mock evaluator.
- Mekanisme retry dan fallback.
- Komunikasi real-time menggunakan WebSocket.
- Implementasi halaman CSR dan SSR.
- Pemeriksaan kondisi layanan.
- Pengujian backend dan Continuous Integration.

## 9. Batasan Sistem

1. Evaluasi jawaban masih menggunakan mock AI evaluator dan belum terhubung dengan model AI eksternal.
2. Sistem menyediakan simulasi pembayaran internal dan belum mengintegrasikan payment gateway eksternal.
3. Dashboard pengguna dan admin tersedia pada frontend; CRUD master studio dan pengaturan layout kursi khusus belum tersedia.
4. Sistem belum menyediakan integrasi dengan layanan pemesanan tiket bioskop eksternal.
5. Halaman CSR dan SSR difokuskan pada penyajian data film.
6. Pengujian performa dilakukan dalam lingkungan pengujian menggunakan Lighthouse.
7. Sistem dikembangkan sebagai proyek akademik dan belum dinyatakan sebagai layanan produksi berskala besar.
8. Ketersediaan fitur dan hak akses mengikuti implementasi backend yang telah dibuat.

## 10. Teknologi yang Digunakan

| Teknologi | Fungsi |
|---|---|
| Python | Bahasa pemrograman backend |
| FastAPI | Framework REST API |
| JavaScript | Pengembangan tampilan web |
| SQLAlchemy | ORM untuk pengelolaan database |
| Database Relasional | Penyimpanan data aplikasi |
| Pytest | Pengujian otomatis |
| Git | Pengelolaan versi kode |
| GitHub | Penyimpanan repository |
| GitHub Actions | Continuous Integration |
| Node.js + ws | Server WebSocket real-time dan heartbeat berkala |
| Lighthouse | Pengujian performa halaman web |

## 11. Kesimpulan

Project Requirement Document ini menjelaskan kebutuhan, tujuan, ruang lingkup, dan batasan pengembangan Sistem War Ticket Bioskop. Sistem dirancang untuk mengelola data film, jadwal tayang, pengguna, pemesanan, dan tiket melalui backend berbasis FastAPI.

Selain fungsi utama tersebut, proyek ini menerapkan autentikasi dan otorisasi berbasis role, dashboard, laporan, audit log, reservasi kursi, pembayaran simulasi, e-ticket, evaluasi jawaban, retry/fallback, server WebSocket Node.js, CSR, SSR, pengujian otomatis, serta Continuous Integration. Dokumen ini menjadi acuan dalam proses pengembangan, pengujian, dan pemeliharaan sistem.

---

**Dokumen:** Project Requirement Document (PRD)
**Nama Proyek:** Sistem War Ticket Bioskop
**Teknologi:** Python, FastAPI, JavaScript, SQLAlchemy, Database Relasional, Git, GitHub Actions
