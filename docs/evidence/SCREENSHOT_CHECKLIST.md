# Checklist Screenshot Pengumpulan

Dokumen ini hanya memuat bukti yang memang tersedia pada aplikasi atau dapat dihasilkan dari perintah proyek. Jangan mengambil screenshot run lama sebagai bukti untuk perubahan terbaru.

## Bukti yang sudah tersedia di repository

| Bukti | File | Status |
|---|---|---|
| Halaman CSR daftar film | `P1_54_CSR_Halaman_Film.png` | Tersedia |
| Halaman SSR daftar film | `P1_55_SSR_Halaman_Film.png` | Tersedia |
| API daftar film pada Swagger | `P1_56_API_Daftar_Film.png` | Tersedia |
| GitHub Actions | `P1_57_GitHub_Actions_CI.png` | Run lama; bukan bukti CI untuk perubahan lokal terbaru |
| Lighthouse CSR Fast 3G | `lighthouse-csr-fast3g-after-fix.json`, laporan Markdown | Data terbaru tersedia; screenshot ringkasan akhir masih perlu diambil |
| Lighthouse SSR Fast 3G | `lighthouse-ssr-fast3g-after-fix.json`, laporan Markdown | Data terbaru tersedia; screenshot ringkasan akhir masih perlu diambil |
| Lighthouse halaman aplikasi | `lighthouse-app-desktop-after-fix.json`, laporan Markdown | Data terbaru tersedia; screenshot ringkasan akhir masih perlu diambil |

## Bukti yang dapat diambil setelah verifikasi akhir

| No. | Bukti yang harus terlihat | Halaman / sumber | Nama file yang disiapkan |
|---:|---|---|---|
| 1 | Halaman login dan registrasi | `/app` | `P1_01_Login_Register.png` |
| 2 | Dashboard pengguna setelah login | Menu Ringkasan | `P1_02_Dashboard_User.png` |
| 3 | Daftar film dan jadwal | Menu Daftar Film dan Jadwal & Kursi | `P1_03_Film_Jadwal.png` |
| 4 | Kursi tersedia, dipilih, dan terisi | Menu Jadwal & Kursi | `P1_04_Peta_Kursi.png` |
| 5 | Booking pending dan batas pembayaran | Menu Pemesanan Saya | `P1_05_Booking_Pending.png` |
| 6 | Pembayaran berhasil, booking confirmed, e-ticket | Tombol Simulasikan berhasil (QRIS) dan Tiket Saya | `P1_06_Pembayaran_Berhasil.png` |
| 7 | Pembayaran gagal, booking cancelled, payment failed | Tombol Simulasikan gagal (QRIS) dan Pemesanan Saya | `P1_07_Pembayaran_Gagal.png` |
| 8 | Dashboard admin | Menu Dashboard Admin | `P1_08_Dashboard_Admin.png` |
| 9 | Pengelolaan film dan jadwal | Form dan tabel pada Dashboard Admin | `P1_09_Manajemen_Film_Jadwal.png` |
| 10 | Laporan ringkasan dan status pemesanan | Menu Laporan | `P1_10_Laporan.png` |
| 11 | Audit log dan pengelompokan status HTTP | Menu Audit Log | `P1_11_Audit_Log.png` |
| 12 | Dua klien, online count, event, heartbeat | Menu Monitoring Real-Time pada dua browser/klien | `P1_12_WebSocket.png` |
| 13 | Contoh 401 tanpa token dan 403 role tidak sesuai | Swagger `/docs` | `P1_13_API_Security.png` |
| 14 | Hasil Pytest 79 passed | Terminal pada folder proyek | `P1_14_Pytest.png` |
| 15 | Hasil tes WebSocket 1 passed | Terminal pada folder proyek | `P1_15_WebSocket_Test.png` |
| 16 | Alembic head `d4b7e91c2a60`, tabel payments dan kolom expires_at | Terminal / MySQL | `P1_16_Database_Migration.png` |
| 17 | GitHub Actions sukses untuk commit perubahan terbaru | GitHub Actions | `P1_17_GitHub_Actions_Terbaru.png` |
| 18 | Hasil Lighthouse terbaru halaman `/app` | Chrome Lighthouse Desktop | `P1_18_Lighthouse_App.png` |
| 19 | Hasil Lighthouse terbaru halaman `/csr`, Fast 3G | Chrome Lighthouse | `P1_19_Lighthouse_CSR.png` |
| 20 | Hasil Lighthouse terbaru halaman `/ssr`, Fast 3G | Chrome Lighthouse | `P1_20_Lighthouse_SSR.png` |

## Catatan agar bukti tidak gagal

- Pembayaran berhasil dan gagal harus menggunakan dua booking uji yang berbeda.
- Kedua skenario pembayaran sekarang tersedia langsung pada tombol di halaman **Pemesanan Saya**. Pembayaran gagal tidak memerlukan Swagger.
- Booking pending memiliki batas waktu default 10 menit. Ambil bukti pending sebelum batas waktu habis.
- Untuk bukti kursi kembali tersedia, periksa kembali peta kursi setelah pembayaran gagal.
- Bukti GitHub Actions nomor 17 baru tersedia setelah perubahan lokal di-commit dan di-push. Jangan gunakan screenshot run lama sebagai bukti perubahan terbaru.
- Laporan Lighthouse terbaru sudah dijalankan ulang setelah perbaikan: `/app` Desktop serta `/csr` dan `/ssr` Fast 3G. Ambil screenshot ringkasan dari hasil terbaru, bukan dari run lama.
- Jangan tampilkan password, SECRET_KEY, SECRET_TOKEN, access token, atau data pribadi pada screenshot.
- Pastikan server backend, MySQL, dan WebSocket berjalan ketika mengambil bukti yang memerlukannya.
