# Panduan Pengujian dan Demonstrasi
## Sistem War Ticket Bioskop

Dokumen ini menjadi panduan menjalankan aplikasi, melakukan pemeriksaan fungsi, dan menyiapkan demonstrasi proyek. Gunakan database lokal/pengujian, bukan database produksi.

## 1. Persiapan Lingkungan

1. Pastikan Python dan MySQL sudah terpasang.
2. Buka PowerShell pada direktori utama proyek.
3. Buat virtual environment jika belum tersedia:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
4. Pasang dependensi:
   ```powershell
   python -m pip install -r requirements.txt
   ```
5. Salin konfigurasi:
   ```powershell
   Copy-Item .env.example .env
   ```
6. Edit `.env`: isi koneksi database MySQL dan ganti `SECRET_KEY` dengan nilai acak yang hanya digunakan lokal. Jangan unggah `.env` ke Git.
7. Buat database MySQL bernama `war_ticket_bioskop` jika belum ada.
8. Jalankan migrasi dari direktori utama:
   ```powershell
   $env:PYTHONPATH = "backend"
   python -m alembic -c backend/alembic.ini upgrade head
   ```

## 2. Menjalankan Aplikasi

Aktifkan virtual environment, kemudian dari direktori utama jalankan:

```powershell
$env:PYTHONPATH = "backend"
python -m uvicorn app.main:app --app-dir backend --reload
```

Untuk menguji fitur admin, daftarkan akun biasa melalui halaman `/app`, lalu ubah role akun tersebut di database lokal:

```sql
UPDATE users SET role = 'admin' WHERE email = 'email-admin-lokal@example.com';
```

Gunakan email akun lokal yang benar. Registrasi publik tidak menyediakan pilihan role admin.

Alamat yang tersedia:
- API: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`
- Aplikasi frontend: `http://127.0.0.1:8000/app`
- CSR: `http://127.0.0.1:8000/csr`
- SSR: `http://127.0.0.1:8000/ssr`

## 3. Pengujian Otomatis

Buka terminal baru pada direktori utama, aktifkan virtual environment, lalu jalankan:

```powershell
$env:PYTHONPATH = "backend"
python -m pytest -v
git diff --check

# Pengujian server WebSocket Node.js
npm ci --prefix websocket-server
npm run build --prefix websocket-server
npm test --prefix websocket-server
```

Untuk memeriksa variabel `SECRET_TOKEN` tanpa menampilkan nilainya, jalankan dari folder `backend`:

```powershell
$env:PYTHONPATH = "."
python -m app.utils.env_check
```

Hasil yang diharapkan pada kondisi kode saat panduan ini dibuat: **79 tes backend lulus** dan satu tes integrasi WebSocket Node.js lulus. Peringatan deprecation dari dependensi/model dapat muncul dan perlu dievaluasi terpisah dari status lulus/gagal tes.

## 4. Skenario Demonstrasi Manual

Gunakan frontend untuk alur pemesanan dan pembayaran, serta Swagger UI untuk pemeriksaan endpoint. Gunakan data database lokal dan periksa respons setiap langkah sebelum melanjutkan.

1. **Health check** — jalankan `GET /health`; respons yang diharapkan menunjukkan status `healthy`.
2. **Registrasi pengguna** — jalankan `POST /users/register` dengan nama, email unik, dan password minimal 8 karakter.
3. **Login** — jalankan `POST /users/login` menggunakan akun yang baru dibuat; periksa token yang dihasilkan.
4. **Daftar film** — jalankan `GET /movies/`; catat salah satu `movie_id` yang benar-benar tersedia.
5. **Daftar jadwal** — jalankan `GET /showtimes/`; catat salah satu `showtime_id` yang benar-benar tersedia.
6. **Pemesanan** — login terlebih dahulu, lalu gunakan token Bearer pada tombol Authorize di Swagger. Jalankan `POST /bookings/` dengan `user_id` milik akun yang login, `showtime_id`, dan daftar kursi yang belum dipesan. Contoh bentuk body:
   ```json
   {
     "user_id": 1,
     "showtime_id": 1,
     "seat_numbers": ["A1"]
   }
   ```
   Ganti ID dengan data valid dari database lokal. Gunakan nomor kursi uji yang belum dipakai pada jadwal tersebut.
7. **Pembayaran simulasi berhasil** — pada halaman `Pemesanan Saya` di frontend, pilih tombol **Simulasikan berhasil (QRIS)** pada booking berstatus `pending`. Booking berubah menjadi `confirmed` dan tiket diterbitkan.
8. **Tiket** — buka menu `Tiket Saya` untuk melihat e-ticket aktif. Kode tiket juga tersedia melalui `GET /tickets/booking/{booking_id}`.
9. **Pembayaran gagal** — buat booking uji lain. Pada halaman `Pemesanan Saya`, pilih **Simulasikan gagal (QRIS)** lalu setujui konfirmasi. Booking berubah menjadi `cancelled`, catatan pembayaran menjadi `failed`, dan kursi kembali tersedia. Tidak perlu Swagger untuk skenario ini.
10. **Kedaluwarsa booking** — booking berstatus `pending` memiliki batas waktu default 10 menit. Setelah melewati batas, endpoint booking, kursi, atau pembayaran berikutnya akan mengubah status menjadi `expired` dan melepaskan kursi.
11. **Riwayat pembayaran** — jalankan `GET /payments/booking/{booking_id}` untuk melihat transaksi simulasi.
12. **Validasi kursi** — ulangi pemesanan dengan kursi yang sama pada jadwal yang sama. Sistem seharusnya menolak kursi yang sudah dipesan. Lakukan hanya pada database pengujian.
13. **Pemesanan bersamaan** — kirim dua request booking secara bersamaan untuk jadwal dan kursi yang sama menggunakan dua sesi/klien berbeda. Pada MySQL, satu request harus berhasil dan request lainnya ditolak. Hasil uji langsung pada database lokal telah menunjukkan perilaku tersebut; data sementara dibersihkan setelah uji.
14. **AI evaluator** — jalankan `POST /ai-evaluation/evaluate` dengan field `answer` dan `reference`. Jelaskan bahwa implementasi saat ini menggunakan mock evaluator, bukan layanan AI eksternal.
15. **Audit log** — jalankan `GET /audit-logs` dan periksa catatan request.
16. **WebSocket Node.js** — pastikan Terminal 2 menjalankan `npm start` dari folder `websocket-server`. Buka halaman Monitoring Real-Time di aplikasi; koneksi menggunakan `ws://127.0.0.1:8765`. Buka dua browser/klien, periksa online count, event masuk/keluar, dan heartbeat otomatis setiap lima detik. Health server dapat diperiksa melalui `GET http://127.0.0.1:8765/health`.
17. **CSR dan SSR** — buka kedua alamat di atas. CSR mengambil data film dari API pada browser; SSR mengirim HTML yang telah berisi data film dari server.

Catatan: endpoint pengelolaan film, jadwal, dan audit log mengikuti konfigurasi aplikasi saat ini. Jangan menganggap seluruh endpoint memerlukan token hanya karena endpoint login menghasilkan token.

## 5. Pemeriksaan Performa Lighthouse

Lakukan audit terpisah pada:
- `http://127.0.0.1:8000/csr`
- `http://127.0.0.1:8000/ssr`

Gunakan konfigurasi perangkat, throttling, dan versi Lighthouse yang sama agar hasil CSR dan SSR dapat dibandingkan secara adil. Tutup sesi Performance trace lain sebelum menjalankan Lighthouse dari DevTools. Simpan laporan JSON dan screenshot ringkasan masing-masing halaman.

Hasil Lighthouse Fast 3G terbaru tersedia di [`evidence/LIGHTHOUSE_FAST3G.md`](evidence/LIGHTHOUSE_FAST3G.md), beserta screenshot halaman CSR, SSR, API, dan laporan JSON mentah.

Hasil CLI desktop sebelumnya:
- CSR: Performance 98, Accessibility 100, Best Practices 96, SEO 90.
- SSR: Performance 99, Accessibility 100, Best Practices 96, SEO 90.

Angka desktop tersebut menggunakan konfigurasi yang berbeda dan tidak dibandingkan langsung dengan hasil Fast 3G. Skor Lighthouse merupakan estimasi lab dan dapat berubah pada pengujian ulang.

## 6. Batasan yang Perlu Dijelaskan Saat Demonstrasi

- Evaluasi jawaban memakai MockAIEvaluator.
- Payment gateway eksternal belum diintegrasikan. Alur pembayaran simulasi QRIS/transfer/e-wallet sudah tersedia; pembayaran sukses menerbitkan tiket dan pembayaran gagal membatalkan booking serta melepas kursi.
- Dashboard admin ringkasan sudah tersedia, tetapi CRUD studio dan kursi belum tersedia.
- Halaman CSR dan SSR difokuskan pada penyajian data film.
- Proyek merupakan implementasi akademik dan belum dinyatakan siap sebagai layanan produksi berskala besar.

## 7. Daftar Bukti Screenshot

Simpan gambar asli dan jangan menampilkan password, SECRET_KEY, token akses, atau data pribadi.

- [ ] Halaman login aplikasi `/app`.
- [ ] Halaman dashboard pengguna setelah login.
- [ ] Katalog film dan jadwal tayang pada aplikasi.
- [ ] Peta kursi yang memperlihatkan kursi tersedia, dipilih, dan sudah dipesan.
- [ ] Booking berstatus pending sebelum pembayaran.
- [ ] Pembayaran simulasi berhasil dan booking berubah menjadi confirmed.
- [ ] Pembayaran simulasi gagal dan kursi kembali tersedia.
- [ ] Riwayat pembayaran, riwayat pemesanan, dan e-ticket.
- [ ] Dashboard admin dan ringkasan laporan.
- [ ] Formulir tambah/edit/hapus film atau jadwal pada halaman admin.
- [ ] Halaman audit log dan monitoring WebSocket.
- [ ] Aplikasi berjalan dan halaman Swagger terbuka.
- [ ] Respons `GET /health` berhasil.
- [ ] Registrasi pengguna berhasil.
- [ ] Login menghasilkan token (sensor/sembunyikan token pada screenshot).
- [ ] Daftar film dari `GET /movies/`.
- [ ] Daftar jadwal dari `GET /showtimes/`.
- [ ] Pemesanan tiket berhasil.
- [ ] Tiket hasil pemesanan tampil.
- [ ] Penolakan pemesanan kursi yang telah dipakai.
- [ ] Hasil evaluasi mock AI.
- [ ] Audit log menampilkan aktivitas.
- [ ] WebSocket dua klien dan status koneksi.
- [ ] Halaman CSR di browser.
- [ ] Halaman SSR di browser.
- [ ] Hasil Pytest menunjukkan seluruh tes lulus.
- [ ] GitHub Actions menunjukkan workflow sukses.
- [ ] Lighthouse CSR: ringkasan kategori dan metrik.
- [ ] Lighthouse SSR: ringkasan kategori dan metrik.

Folder bukti yang disarankan: `docs/evidence/`. Beri nama file secara berurutan, misalnya `01-swagger.png`, `02-health.png`, dan seterusnya.
