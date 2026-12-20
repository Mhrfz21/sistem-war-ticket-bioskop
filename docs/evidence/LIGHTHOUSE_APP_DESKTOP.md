# Lighthouse — Frontend Aplikasi

Pengujian ulang dilakukan pada 20 Desember 2026 menggunakan Lighthouse 13.6.0, Chrome Headless, profil Desktop, dan simulated throttling. Halaman yang diuji adalah `http://127.0.0.1:8000/app`.

## Hasil pengujian terbaru

| Kategori | Skor |
|---|---:|
| Performance | 100 |
| Accessibility | 100 |
| Best Practices | 100 |
| SEO | 100 |

## Metrik utama

| Metrik | Hasil |
|---|---:|
| First Contentful Paint | 0,23 s |
| Largest Contentful Paint | 0,23 s |
| Total Blocking Time | 0 ms |
| Speed Index | 0,40 s |
| Cumulative Layout Shift | 0 |
| Server Response Time | 8 ms |

LCP pada pengujian ini adalah elemen teks heading utama (`h1`). Hasil ini menunjukkan halaman login awal dapat ditampilkan dengan cepat pada profil Desktop. Skor dan metrik Lighthouse dapat berubah sesuai kondisi mesin dan proses lokal.

## Berkas bukti

- Laporan JSON terbaru: `lighthouse-app-desktop-after-fix.json`
- Laporan sebelumnya: `lighthouse-app-desktop.json`
- Halaman yang diuji: login/registrasi awal aplikasi, sebelum pengguna masuk.
- Screenshot ringkasan Lighthouse akhir tetap perlu diambil dari Chrome setelah perubahan lokal selesai.
