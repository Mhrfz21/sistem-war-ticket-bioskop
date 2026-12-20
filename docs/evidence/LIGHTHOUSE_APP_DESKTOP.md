# Lighthouse — Frontend Aplikasi

Pengujian dilakukan pada halaman `http://127.0.0.1:8000/app` menggunakan Lighthouse 13.6.0, Chrome Headless, profil Desktop, dan simulated throttling.

## Hasil pengujian

| Kategori | Skor |
|---|---:|
| Performance | 96 |
| Accessibility | 100 |
| Best Practices | 100 |
| SEO | 100 |

## Metrik utama

| Metrik | Hasil |
|---|---:|
| First Contentful Paint | 1.0 s |
| Largest Contentful Paint | 1.0 s |
| Total Blocking Time | 0 ms |
| Speed Index | 1.3 s |
| Cumulative Layout Shift | 0 |

Audit warna/kontras dan kesalahan console sudah lulus setelah perbaikan. Hasil dapat berubah pada perangkat dan kondisi jaringan yang berbeda.

## Berkas bukti

- Laporan JSON: `lighthouse-app-desktop.json`
- Halaman yang diuji: login/registrasi awal aplikasi, sebelum pengguna masuk.
- Pengujian ini terpisah dari audit Fast 3G untuk halaman CSR dan SSR.
