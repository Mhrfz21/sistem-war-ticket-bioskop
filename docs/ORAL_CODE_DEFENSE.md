# Panduan Oral Code Defense — Sistem War Ticket Bioskop

Dokumen ini berisi pertanyaan yang mungkin muncul saat dosen meminta penjelasan kode. Jawaban dibuat singkat agar mudah dipahami dan dikembangkan saat wawancara.

## 1. Gambaran Umum

**T: Apa tujuan aplikasi ini?**

J: Aplikasi ini membantu pengguna melihat film dan jadwal, memilih kursi, membuat pemesanan, melakukan simulasi pembayaran, dan menerima e-ticket. Admin mengelola film/jadwal serta memantau laporan dan aktivitas sistem.

**T: Teknologi apa yang digunakan?**

J: Backend menggunakan Python dan FastAPI, database MySQL melalui SQLAlchemy dan Alembic, frontend menggunakan HTML/CSS/JavaScript, dan server real-time menggunakan Node.js dengan pustaka `ws`.

## 2. Arsitektur dan SOLID

**T: Mengapa kode dipisahkan menjadi router, service, repository, model, schema, dan interface?**

J: Agar setiap bagian memiliki tanggung jawab yang jelas. Router menangani HTTP, service menjalankan aturan bisnis, repository mengakses database, model mewakili tabel, schema memvalidasi request/response, dan interface menjadi kontrak perilaku.

**T: Bagaimana penerapan Single Responsibility Principle?**

J: Setiap kelas memiliki satu fokus. Contohnya `BookingService` menangani aturan pemesanan, sedangkan `TicketService` membuat tiket dan `PaymentService` memproses pembayaran.

**T: Bagaimana Open/Closed Principle diterapkan?**

J: Pemroses pembayaran menggunakan interface `IPaymentProcessor`. QRIS, transfer bank, dan e-wallet merupakan tiga implementasi berbeda. Metode baru dapat ditambahkan tanpa mengubah alur utama `PaymentService`.

**T: Bagaimana Liskov Substitution Principle dibuktikan?**

J: Ketiga pemroses pembayaran memenuhi kontrak `IPaymentProcessor` dan dapat dipakai melalui pemanggil yang sama. Pengujian `test_payment_processors.py` memeriksa kontrak tersebut.

**T: Bagaimana Interface Segregation Principle diterapkan?**

J: Fungsi audit log dipisah menjadi `ILogWriter` untuk pencatatan dan `ILogReader` untuk pembacaan. Implementasi hanya menggunakan kontrak yang dibutuhkan.

**T: Bagaimana Dependency Inversion diterapkan?**

J: `PaymentService` menerima kumpulan strategi yang bertipe abstraksi `IPaymentProcessor`, bukan membuat ketergantungan pada satu metode pembayaran tertentu. `AIEvaluationService` juga bergantung pada interface evaluator.

## 3. Database dan Pemesanan

**T: Apa hubungan utama pada database?**

J: Satu pengguna dapat memiliki banyak booking. Satu film dapat memiliki banyak jadwal. Satu booking dapat memiliki tiket dan catatan pembayaran. Audit log menyimpan aktivitas request.

**T: Bagaimana sistem mencegah double booking?**

J: Pembuatan booking dilakukan dalam transaksi. Baris jadwal dikunci dengan `SELECT FOR UPDATE` pada MySQL, dan database memiliki unique constraint gabungan `showtime_id` dan `seat_number`. Jadi dua request yang memperebutkan kursi sama tidak dapat sama-sama berhasil.

**T: Mengapa masih perlu unique constraint jika sudah memakai row lock?**

J: Row lock membantu mengatur transaksi yang berjalan bersamaan, sedangkan unique constraint menjadi perlindungan terakhir di level database jika ada jalur kode lain atau kondisi race yang tidak terduga.

**T: Apa yang terjadi ketika pengguna memesan kursi?**

J: Booking dibuat dengan status `pending` dan kursi direservasi. Tiket belum aktif sebelum pembayaran simulasi berhasil.

## 4. Pembayaran dan Tiket

**T: Apakah aplikasi terhubung ke payment gateway sungguhan?**

J: Belum. Aplikasi menyediakan simulasi QRIS, transfer, dan e-wallet untuk demonstrasi akademik.

**T: Apa yang terjadi jika pembayaran berhasil?**

J: Catatan pembayaran menjadi `paid`, booking menjadi `confirmed`, dan tiket diaktifkan.

**T: Apa yang terjadi jika pembayaran gagal?**

J: Pembayaran menjadi `failed`, booking menjadi `cancelled`, dan tiket reservasi dihapus sehingga kursi dapat dipesan kembali.

**T: Bagaimana mencegah pembayaran berulang?**

J: Pembayaran hanya diproses untuk booking yang masih berstatus `pending`. Booking yang sudah selesai tidak dapat dibayar lagi.

## 5. Autentikasi dan Keamanan

**T: Bagaimana login bekerja?**

J: Password diverifikasi menggunakan hash. Jika benar, backend mengeluarkan JWT. Frontend menyertakan token pada header Bearer untuk endpoint yang memerlukan autentikasi.

**T: Bagaimana sistem membedakan pengguna dan admin?**

J: Backend memeriksa role pada dependency otorisasi. Pengguna biasa hanya dapat mengakses data miliknya, sedangkan endpoint manajemen dan laporan admin memerlukan role `admin`.

**T: Mengapa secret tidak ditulis di source code?**

J: Secret disimpan di file `.env` lokal atau environment variable. File `.env` tidak diunggah ke Git. Skrip `env_check.py` hanya menampilkan status konfigurasi tanpa mencetak nilai rahasia.

## 6. Retry, Fallback, dan AI Evaluator

**T: Mengapa memakai retry?**

J: Hanya gangguan sementara seperti `ConnectionError` dan `TimeoutError` yang dicoba kembali dengan jeda exponential backoff. Kesalahan permanen tidak diulang; sistem langsung beralih ke fallback bila tersedia.

**T: Apa itu fallback?**

J: Jika percobaan utama tetap gagal, sistem menggunakan hasil alternatif agar alur aplikasi dapat menangani kegagalan secara terkontrol.

**T: Bagaimana aktivitas retry dicatat?**

J: Data retry dicatat sebagai JSON terstruktur per baris pada `logs/retry_fallback.jsonl`, sehingga mudah dibaca dan dianalisis.

**T: Apakah AI evaluator memakai model AI eksternal?**

J: Konfigurasi demonstrasi saat ini menggunakan mock evaluator. Interface disiapkan agar implementasi evaluator lain dapat dipasang tanpa mengubah service utama.

## 7. WebSocket, CSR, dan SSR

**T: Mengapa menggunakan WebSocket?**

J: WebSocket menjaga koneksi dua arah sehingga server dapat mengirim jumlah klien online, event koneksi, timestamp, dan heartbeat tanpa menunggu polling HTTP.

**T: Mengapa server WebSocket terpisah dengan Node.js?**

J: Materi meminta implementasi JavaScript/Node.js. Karena itu server `ws` berjalan terpisah pada port 8765, sedangkan API tetap berjalan pada port 8000.

**T: Apa perbedaan CSR dan SSR?**

J: CSR membentuk konten di browser setelah mengambil data dari API. SSR membentuk HTML berisi data di server sebelum mengirimkannya ke browser.

## 8. Pengujian dan CI

**T: Bagaimana membuktikan fitur bekerja?**

J: Backend memiliki unit dan integration test. Pengujian Node.js menggunakan dua klien WebSocket untuk memeriksa online count, disconnect event, dan heartbeat. GitHub Actions menjalankan pengujian backend, pemeriksaan sintaks, build check, dan test WebSocket.

**T: Apa hasil pengujian lokal terakhir?**

J: 79 tes backend lulus dan satu tes integrasi Node.js WebSocket lulus. Pengujian konkurensi langsung pada MySQL juga menunjukkan satu request berhasil dan request lain ditolak saat memesan kursi yang sama.

**T: Apa arti hasil Lighthouse?**

J: Lighthouse mengukur performa, aksesibilitas, best practices, dan SEO. Hasil dapat berubah berdasarkan perangkat, throttling, dan kondisi jaringan. Perbandingan CSR/SSR harus menggunakan konfigurasi yang sama.

## 9. Batasan yang Harus Diakui

- Pembayaran masih simulasi; belum ada payment gateway eksternal.
- CRUD master studio dan pengaturan layout kursi terpisah belum tersedia. Studio dan kapasitas kursi dikelola melalui jadwal tayang.
- Booking `pending` memiliki batas pembayaran default 10 menit (`BOOKING_EXPIRY_MINUTES`). Booking kedaluwarsa dan tiket reservasi dilepas saat endpoint booking, kursi, atau pembayaran berikutnya diakses.
- AI evaluator yang dipakai untuk demonstrasi masih mock evaluator.
- Aplikasi belum dinyatakan siap untuk produksi; HTTPS, rate limiting login, validasi origin WebSocket, dan hardening deployment masih perlu ditambahkan.

## 10. Urutan Demonstrasi Singkat

1. Tunjukkan halaman login/registrasi pada `/app`.
2. Login sebagai pengguna, tampilkan film, jadwal, peta kursi, dan buat booking.
3. Jalankan pembayaran simulasi berhasil, lalu tunjukkan booking confirmed dan e-ticket.
4. Tunjukkan pembayaran gagal pada booking uji lain dan kursi kembali tersedia.
5. Login sebagai admin, tunjukkan manajemen film/jadwal, laporan, dan audit log.
6. Jalankan dua browser pada halaman monitoring real-time dan tunjukkan online count serta heartbeat.
7. Tunjukkan Swagger, hasil 79 tes backend, tes WebSocket Node.js, dan GitHub Actions.

**Saran:** jangan menghafal seluruh jawaban. Pahami alur dan tunjukkan file yang relevan ketika dosen meminta bukti, terutama `booking_service.py`, `payment_service.py`, `auth.py`, `retry_service.py`, dan `websocket-server/server.js`.
