# Status Proyek — Sistem War Ticket Bioskop

Pembaruan: 20 Desember 2026  
Acuan: `SOAL FP PEMLAN.pdf` dan `Rancangan_Final_Project_War_Ticket_Bioskop.md`.

Dokumen ini membedakan fitur yang sudah dapat dibuktikan dari fitur yang masih harus diselesaikan. Jangan menyatakan proyek selesai hanya berdasarkan seluruh unit test lulus.

## Sudah tersedia dan telah diverifikasi

- [x] Backend Python dengan FastAPI.
- [x] Database relasional MySQL, SQLAlchemy, dan migration Alembic.
- [x] Layered architecture: router, service, repository, model, schema, interface.
- [x] Registrasi dan login pengguna; password disimpan dalam bentuk hash.
- [x] CRUD film dan jadwal tayang melalui REST API.
- [x] API booking, pembayaran simulasi, dan tiket; tiket aktif diterbitkan setelah pembayaran berhasil.
- [x] Audit log dengan MemoryLogTracker dan penyimpanan database; endpoint mengelompokkan frekuensi status serta endpoint per status.
- [x] Structured retry/fallback JSON log tersimpan pada `logs/retry_fallback.jsonl` dan diabaikan oleh Git.
- [x] Skrip pemeriksaan `SECRET_TOKEN` menggunakan python-dotenv tanpa menampilkan nilai rahasia.
- [x] Mock AI Evaluator dengan skema Pydantic.
- [x] Retry dengan exponential backoff dan fallback; skenario unit test tersedia.
- [x] Server WebSocket Node.js dengan jumlah klien, timestamp, broadcast event, dan heartbeat 5 detik.
- [x] Unit test WebSocket menggunakan dua klien.
- [x] Halaman CSR dan SSR untuk daftar film.
- [x] Dokumentasi PRD, Use Case, Class Diagram, ERD, dan API.
- [x] GitHub Actions menjalankan unit test.
- [x] 79 unit/integration test backend lulus pada pengujian lokal terakhir (20 Desember 2026); mencakup alur registrasi → login → jadwal/kursi → booking → pembayaran → tiket, validasi nomor kursi, pembayaran gagal, pelepasan kursi, expiry booking, validasi konflik jadwal, penghapusan terproteksi, strategi pembayaran, retry, konfigurasi SECRET_TOKEN, dan structured retry log.
- [x] Endpoint smoke test lokal: root, health, OpenAPI, CSR, SSR, movies, showtimes, tickets, dan bookings merespons.
- [x] Lighthouse Fast 3G terbaru untuk CSR dan SSR: Performance, Accessibility, Best Practices, dan SEO masing-masing 100; laporan tersimpan di `docs/evidence/lighthouse-csr-fast3g-after-fix.json` dan `lighthouse-ssr-fast3g-after-fix.json`.
- [x] Lighthouse frontend `/app` Desktop terbaru menghasilkan Performance 100, Accessibility 100, Best Practices 100, dan SEO 100; laporan tersimpan di `docs/evidence/lighthouse-app-desktop-after-fix.json`.
- [x] Optimasi GZip dan cache aset statis telah di-commit dan di-push.
- [x] JWT authentication: endpoint profil `/users/me` dan verifikasi token.
- [x] Pembatasan role admin pada perubahan film/jadwal, dashboard, laporan, dan audit log.
- [x] Pembatasan akses booking dan tiket berdasarkan pemilik akun atau admin.
- [x] Dashboard pengguna dan ringkasan dashboard admin melalui API.
- [x] Endpoint laporan ringkasan jumlah data dan pendapatan pemesanan terkonfirmasi.
- [x] API ketersediaan kursi per jadwal.
- [x] Migration `3b6e2a9c4f10`, `c91f7e3a6b20`, dan `d4b7e91c2a60` sudah diterapkan pada MySQL lokal; unique constraint kursi, tabel pembayaran, kolom expiry booking, dan indeks status/expiry tersedia.
- [x] Uji alur pembayaran langsung pada MySQL: pembayaran sukses mengaktifkan tiket; pembayaran gagal membatalkan booking dan menghapus reservasi tiket. Data sementara dibersihkan.
- [x] Transaksi pembuatan booking dan tiket dalam satu commit serta constraint unik `showtime_id` + `seat_number`.
- [x] Pengujian constraint database untuk menolak kursi yang sama pada jadwal yang sama.
- [x] Frontend `/app`: login, registrasi, dashboard pengguna, katalog film, jadwal, peta kursi, pemesanan, tiket, dashboard admin, laporan, audit log, dan monitoring WebSocket.
- [x] Panduan instalasi, pengujian, demonstrasi, dan bukti Lighthouse Fast 3G tersimpan di repository.

## Belum selesai terhadap soal dan rancangan final

### Fitur aplikasi dan database

- [x] Dashboard ringkasan pengguna/admin dan API laporan sudah tersedia; penyempurnaan laporan bisnis masih diperlukan.
- [x] Role-based authorization melindungi seluruh endpoint admin yang tersedia (film, jadwal, dashboard, laporan, audit log); endpoint booking, tiket, dan pembayaran memeriksa pemilik data atau role admin.
- [x] Studio dikelola sebagai bagian dari data jadwal tayang; kapasitas kursi disimpan pada jadwal, peta kursi dibuat konsisten dari kapasitas, dan backend memvalidasi nomor kursi sebelum booking. Master studio/kursi terpisah merupakan perluasan di luar ruang lingkup minimum.
- [x] API ketersediaan kursi berdasarkan jadwal tersedia.
- [x] Alur booking `pending`, `confirmed`, `cancelled`, dan `expired` sudah tersedia; batas waktu default 10 menit dapat diatur melalui `BOOKING_EXPIRY_MINUTES`. Kedaluwarsa diproses saat endpoint booking, kursi, atau pembayaran berikutnya diakses.
- [x] Simulasi pembayaran QRIS/transfer/e-wallet menggunakan tiga strategi `IPaymentProcessor` (OCP/LSP/DIP), dengan hasil sukses/gagal dan riwayat pembayaran.
- [x] Kode tiket unik ditampilkan pada UI e-ticket.
- [x] Riwayat dan detail pemesanan dibatasi pada pengguna yang sedang login atau admin.
- [x] Transaksi pembuatan booking/tiket, row-level lock pada jadwal, dan unique constraint per jadwal-kursi telah diterapkan.
- [x] Pengujian konkuren langsung pada MySQL: dua request memperebutkan kursi yang sama; tepat satu berhasil dan satu ditolak. Data uji dibersihkan setelah pengujian.

### Frontend dan real-time

- [x] Beranda dan navigasi aplikasi.
- [x] Halaman registrasi dan login yang terhubung ke API.
- [x] Dashboard pengguna.
- [x] Dashboard admin dan ringkasan statistik.
- [x] UI admin mendukung CRUD film serta tambah/edit harga/hapus jadwal. Detail studio dan kapasitas disimpan pada jadwal; seat map dibangkitkan otomatis dan tervalidasi oleh backend.
- [x] UI pemilihan kursi dan status kursi dari API ketersediaan.
- [x] Checkout dan simulasi pembayaran berhasil/gagal melalui halaman riwayat booking; integrasi payment gateway eksternal belum ada.
- [x] E-ticket dan riwayat pemesanan.
- [x] Halaman laporan ringkasan dan audit log memenuhi kebutuhan laporan dasar; grafik tren merupakan pengembangan lanjutan.
- [x] Klien WebSocket frontend menampilkan online count, event heartbeat, dan status koneksi.
- [x] Server WebSocket Node.js (`ws`) terpisah pada port 8765; heartbeat 5 detik, online count, timestamp, dan broadcast ke semua klien.
- [x] Uji integrasi dua klien Node.js: online count naik/turun dan heartbeat diterima; health endpoint server aktif pada mesin lokal.

### Testing, CI, dokumentasi, dan demonstrasi

- [x] Integration test seluruh alur registrasi → login → jadwal/kursi → booking → pembayaran simulasi → tiket.
- [x] Pengujian akses admin, profil, dan pembatasan booking/tiket antar pengguna.
- [x] GitHub Actions Project CI untuk commit `75da70b` berhasil; workflow menjalankan backend tests, compile Python, pemeriksaan JavaScript, build check Node.js, dan uji integrasi WebSocket dua klien. Perubahan lokal terbaru sudah lolos pemeriksaan yang sama, tetapi CI GitHub untuk perubahan terbaru baru tersedia setelah commit dan push.
- [x] Screenshot GitHub Actions tersedia (`docs/evidence/P1_57_GitHub_Actions_CI.png`); perlu screenshot ulang setelah commit lanjutan.
- [~] Berdasarkan progres pengambilan bukti, screenshot 1–15 telah diselesaikan. Screenshot 16 migrasi MySQL, 17 GitHub Actions untuk commit terbaru, serta 18–20 Lighthouse `/app`, `/csr`, dan `/ssr` masih perlu diambil; lihat `docs/evidence/SCREENSHOT_CHECKLIST.md`.
- [x] PRD, Use Case, Class Diagram, ERD, API Documentation, dan Security Notes diselaraskan dengan fitur terbaru.
- [x] Panduan demo tersedia; akun uji lokal untuk role user dan admin sudah disiapkan dan diverifikasi.
- [x] Panduan Oral Code Defense dan checklist screenshot pengumpulan sudah tersedia.
- [x] Panduan pertanyaan dan jawaban Oral Code Defense tersedia di `docs/ORAL_CODE_DEFENSE.md`.
- [ ] Latihan Oral Code Defense secara langsung.
- [ ] Deployment bersifat anjuran; jika tidak dilakukan, demonstrasi lokal harus siap.

## Catatan rilis Git

- Branch aktif: `main`.
- Commit implementasi: `75da70b`; GitHub Actions Project CI success, run `50612528373`.
- Commit dokumentasi: `f9f4e4f`; GitHub Actions Project CI success, run `50612881066`.
- Branch `main` sudah di-push dan tersinkron dengan `origin/main`.

- Tag `v1.0.0` tidak dipindahkan. Buat tag rilis baru hanya setelah seluruh fitur wajib benar-benar selesai.

## Definisi selesai

Proyek dapat dinyatakan siap demonstrasi setelah seluruh kebutuhan wajib pada soal terpenuhi, pengujian integrasi dan konkurensi lulus, dokumentasi sesuai implementasi, serta bukti demo dan CI untuk commit terakhir tersedia. Pengembangan opsional tetap dapat dicatat sebagai batasan.
