# Checklist Screenshot Pengumpulan

Dokumen ini memisahkan bukti yang sudah tersedia di repository dan screenshot tambahan yang perlu diambil setelah aplikasi dijalankan.

## Bukti yang sudah tersedia

| Bukti | File |
|---|---|
| Halaman CSR daftar film | `P1_54_CSR_Halaman_Film.png` |
| Halaman SSR daftar film | `P1_55_SSR_Halaman_Film.png` |
| API daftar film pada Swagger | `P1_56_API_Daftar_Film.png` |
| GitHub Actions (run lama) | `P1_57_GitHub_Actions_CI.png` — ambil ulang untuk run terbaru |
| Lighthouse CSR Fast 3G | `lighthouse-csr-fast3g.json` dan laporan Markdown |
| Lighthouse SSR Fast 3G | `lighthouse-ssr-fast3g.json` dan laporan Markdown |
| Lighthouse halaman aplikasi | `lighthouse-app-desktop.json` dan laporan Markdown |

## Screenshot tambahan yang perlu diambil

1. Halaman login dan registrasi `/app`.
2. Dashboard pengguna setelah login.
3. Daftar film dan jadwal dari aplikasi frontend.
4. Peta kursi: kursi tersedia, dipilih, dan telah dipesan.
5. Booking baru berstatus `pending` sebelum pembayaran.
6. Pembayaran simulasi berhasil, status booking `confirmed`, dan e-ticket aktif.
7. Pembayaran simulasi gagal, status booking `cancelled`, dan kursi kembali tersedia.
8. Dashboard admin dengan ringkasan statistik.
9. Formulir dan hasil pengelolaan film/jadwal oleh admin.
10. Halaman laporan ringkasan dan status pemesanan.
11. Halaman audit log yang menampilkan endpoint per status HTTP.
12. Halaman monitoring WebSocket dengan dua browser/klien, online count, event koneksi, dan heartbeat.
13. Swagger: contoh endpoint terlindungi tanpa token (401) dan akses role tidak sesuai (403).
14. Hasil Pytest yang menunjukkan 60 tes backend lulus.
15. Hasil `npm test --prefix websocket-server` yang menunjukkan satu tes integrasi lulus.
16. Status Alembic `c91f7e3a6b20 (head)` dan tabel `payments` pada MySQL.
17. GitHub Actions untuk commit terbaru berstatus `success`.
18. Lighthouse aplikasi `/app` dengan Performance 96, Accessibility 100, Best Practices 100, SEO 100.

## Aturan sebelum mengambil screenshot

- Jangan tampilkan password, SECRET_KEY, SECRET_TOKEN, atau access token.
- Gunakan akun dan data uji, bukan data pribadi.
- Untuk pengujian pembayaran gagal dan kursi yang dilepas, gunakan booking uji terpisah.
- Pastikan Node.js WebSocket server di port 8765 berjalan saat mengambil bukti monitoring.
- Simpan gambar dengan nama berurutan pada `docs/evidence/` atau folder screenshot laporan.
