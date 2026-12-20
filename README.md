# Sistem War Ticket Bioskop

## Deskripsi
Sistem War Ticket Bioskop merupakan aplikasi berbasis web yang dirancang untuk membantu pengguna melakukan pemesanan tiket bioskop secara online, khususnya ketika terjadi lonjakan pemesanan tiket dalam waktu bersamaan.

## Tujuan
- Mempermudah proses pemesanan tiket bioskop.
- Mengelola data film, jadwal, studio, dan tiket.
- Menerapkan sistem antrean dan pemantauan pemesanan.
- Mengintegrasikan materi praktikum Pemrograman Lanjut.

## Teknologi
- Backend: Python dan FastAPI
- Frontend: JavaScript
- Database: MySQL
- Real-Time Server: Node.js dan `ws`
- Version Control: Git dan GitHub

## Fitur dan Implementasi
- REST API untuk pengguna, film, jadwal tayang, pemesanan, simulasi pembayaran, riwayat pembayaran, dan e-ticket.
- Audit log dengan penyimpanan database.
- Retry/fallback dengan exponential backoff dan structured JSON log pada `logs/retry_fallback.jsonl`.
- Pemeriksaan konfigurasi `SECRET_TOKEN` melalui python-dotenv tanpa menampilkan nilai rahasia. Jalankan `python -m app.utils.env_check` dari folder `backend` setelah mengatur `PYTHONPATH=.`.
- Server WebSocket Node.js (`ws`) untuk komunikasi real-time, online count, timestamp, dan heartbeat setiap lima detik.
- AI evaluator dengan mock evaluator dan layanan retry.
- Antarmuka frontend untuk login, registrasi, katalog film, jadwal, pemilihan kursi, pemesanan, pembayaran simulasi, e-ticket, dashboard, laporan, audit log, dan manajemen film/jadwal admin.
- Halaman Client-Side Rendering (CSR) dan Server-Side Rendering (SSR).
- Struktur backend modular dengan pemisahan router, service, repository, schema, model, dan interface.

## Dokumentasi
- [API Documentation](docs/API_DOCUMENTATION.md)
- [Product Requirements Document](docs/PRD.md)
- [Use Case](docs/USE_CASE.md)
- [Class Diagram](docs/CLASS_DIAGRAM.md)
- [Entity Relationship Diagram](docs/ERD.md)
- [Panduan Pengujian dan Demonstrasi](docs/TESTING_AND_DEMO_GUIDE.md)
- [Status Proyek](docs/PROJECT_STATUS.md)
- [Catatan Keamanan](docs/SECURITY.md)
- [Panduan Oral Code Defense](docs/ORAL_CODE_DEFENSE.md)
- [Hasil Lighthouse Fast 3G dan Bukti Screenshot](docs/evidence/LIGHTHOUSE_FAST3G.md)
- [Hasil Lighthouse Frontend Aplikasi](docs/evidence/LIGHTHOUSE_APP_DESKTOP.md)
- [Checklist Screenshot Pengumpulan](docs/evidence/SCREENSHOT_CHECKLIST.md)

## Persiapan Lingkungan
Dari direktori utama proyek, jalankan PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit file `.env` sesuai konfigurasi MySQL lokal. Buat database `war_ticket_bioskop`, lalu jalankan migrasi:

```powershell
$env:PYTHONPATH = "backend"
python -m alembic -c backend/alembic.ini upgrade head
```

Jangan mengunggah file `.env` atau membagikan `SECRET_KEY`, password, dan token akses.

## Menjalankan Backend
Aktifkan virtual environment, lalu dari direktori utama proyek:

```powershell
$env:PYTHONPATH = "backend"
python -m uvicorn app.main:app --app-dir backend --reload
```

Aplikasi frontend tersedia di `http://127.0.0.1:8000/app`. Dokumentasi API tersedia di `http://127.0.0.1:8000/docs`. Halaman CSR dan SSR tersedia di `/csr` dan `/ssr`.

## Menjalankan WebSocket Node.js
Buka PowerShell baru (Terminal 2) dari direktori utama proyek:

```powershell
cd websocket-server
npm ci
npm start
```

Server WebSocket berjalan pada port `8765`, sedangkan endpoint health tersedia di `http://127.0.0.1:8765/health`. Biarkan terminal ini tetap berjalan saat menggunakan halaman Monitoring Real-Time di aplikasi.

## Menjalankan Pengujian
Dari direktori utama proyek:

```powershell
$env:PYTHONPATH = "backend"
python -m pytest -v
npm ci --prefix websocket-server
npm run build --prefix websocket-server
npm test --prefix websocket-server
git diff --check
```

Panduan skenario pengujian manual dan demonstrasi tersedia pada [Panduan Pengujian dan Demonstrasi](docs/TESTING_AND_DEMO_GUIDE.md).

## Status Proyek
Implementasi backend, database, frontend, server WebSocket Node.js, dokumentasi, CSR, SSR, dan pengujian otomatis tersedia. Pengujian terakhir menghasilkan 79 tes backend lulus dan tes integrasi WebSocket Node.js lulus. Workflow CI tersedia di `.github/workflows/ci.yml`; lihat `docs/PROJECT_STATUS.md` untuk pekerjaan tersisa.