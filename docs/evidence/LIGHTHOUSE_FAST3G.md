# Bukti Pengujian CSR, SSR, dan API

Tanggal pengujian: 20 Desember 2026  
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

Konfigurasi ini merepresentasikan profil jaringan Fast 3G untuk pengujian laboratorium Lighthouse.

## Hasil Lighthouse

| Metrik | CSR | SSR |
|---|---:|---:|
| Performance Score | 100 | 100 |
| First Contentful Paint (FCP) | 1,001 s | 0,775 s |
| Largest Contentful Paint (LCP) | 1,001 s | 0,775 s |
| Total Blocking Time (TBT) | 0 ms | 49 ms |
| Speed Index | 1,001 s | 0,775 s |
| Cumulative Layout Shift (CLS) | 0 | 0 |

Hasil menunjukkan kedua halaman memperoleh Performance Score 100 pada konfigurasi pengujian ini. SSR menampilkan FCP dan LCP lebih cepat pada satu kali pengujian ini. Nilai Lighthouse dapat berubah pada pengujian ulang karena kondisi mesin dan proses lokal.

## Bukti Screenshot

1. `P1_54_CSR_Halaman_Film.png` — halaman daftar film dengan Client-Side Rendering.
2. `P1_55_SSR_Halaman_Film.png` — halaman daftar film dengan Server-Side Rendering.
3. `P1_56_API_Daftar_Film.png` — respons endpoint daftar film `GET /movies/`.

## Laporan Mentah Lighthouse

- `lighthouse-csr-fast3g.json`
- `lighthouse-ssr-fast3g.json`

File JSON menyimpan hasil audit lengkap untuk pemeriksaan lebih lanjut.
