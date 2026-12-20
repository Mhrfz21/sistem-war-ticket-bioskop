# Bukti Pengujian CSR, SSR, dan API

Tanggal pengujian ulang: 20 Desember 2026
Aplikasi: Sistem War Ticket Bioskop  
Lighthouse: 13.6.0  
Lingkungan: Chrome Headless, server lokal `http://127.0.0.1:8000`

## Konfigurasi Fast 3G

- Form factor: Mobile
- Resolusi emulasi: 412 × 823, device scale factor 1.75
- Metode throttling: Simulated
- Latensi jaringan (RTT): 150 ms
- Throughput unduh: 1.638,4 Kbps (sekitar 1,6 Mbps)
- CPU slowdown: 4×

Konfigurasi CSR dan SSR dibuat sama agar kedua pendekatan dapat dibandingkan secara adil.

## Hasil Lighthouse terbaru

| Metrik | CSR | SSR |
|---|---:|---:|
| Performance Score | 100 | 100 |
| Accessibility | 100 | 100 |
| Best Practices | 100 | 100 |
| SEO | 100 | 100 |
| First Contentful Paint (FCP) | 1,033 s | 0,775 s |
| Largest Contentful Paint (LCP) | 1,033 s | 0,775 s |
| Total Blocking Time (TBT) | 0 ms | 30 ms |
| Speed Index | 1,056 s | 0,775 s |
| Cumulative Layout Shift (CLS) | 0 | 0 |
| Server Response Time | 97 ms | 13 ms |

Pada pengujian ini, kedua halaman memperoleh Performance Score 100. SSR menampilkan FCP dan LCP sekitar 0,26 detik lebih cepat daripada CSR. Perbedaan tersebut sesuai karakteristik rendering: SSR mengirim data film bersama HTML awal, sedangkan CSR mengambil data melalui JavaScript setelah halaman dimuat. Hasil Lighthouse dapat berubah mengikuti kondisi mesin dan proses lokal.

Tidak ada kesalahan console pada kedua pengujian terbaru. Halaman CSR juga telah menggunakan atribut `defer` pada skrip agar parsing HTML tidak tertahan oleh pemuatan JavaScript.

## Bukti Screenshot

1. `P1_54_CSR_Halaman_Film.png` — halaman daftar film dengan Client-Side Rendering.
2. `P1_55_SSR_Halaman_Film.png` — halaman daftar film dengan Server-Side Rendering.
3. `P1_56_API_Daftar_Film.png` — respons endpoint daftar film `GET /movies/`.

## Laporan Mentah Lighthouse terbaru

- `lighthouse-csr-fast3g-after-fix.json`
- `lighthouse-ssr-fast3g-after-fix.json`

Laporan sebelumnya tetap disimpan sebagai riwayat pengujian:

- `lighthouse-csr-fast3g.json`
- `lighthouse-ssr-fast3g.json`

Screenshot ringkasan Lighthouse CSR dan SSR akhir tetap perlu diambil dari Chrome setelah perubahan lokal selesai.
