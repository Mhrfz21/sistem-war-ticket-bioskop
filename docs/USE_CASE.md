# USE CASE DIAGRAM
# SISTEM WAR TICKET BIOSKOP

## 1. Deskripsi Sistem

Sistem War Ticket Bioskop merupakan aplikasi berbasis web yang menyediakan layanan pengelolaan film, jadwal tayang, pengguna, pemesanan, dan tiket bioskop. Sistem juga menyediakan fitur evaluasi jawaban, pencatatan aktivitas, komunikasi WebSocket, serta halaman CSR dan SSR.

Use Case Diagram digunakan untuk menggambarkan hubungan antara aktor dengan fungsi-fungsi yang tersedia pada sistem.

## 2. Aktor

**Pengguna**

Melakukan registrasi/login, melihat film dan jadwal, memilih kursi, melakukan pemesanan, menjalankan pembayaran simulasi, dan melihat tiket miliknya.

**Admin**

Mengelola film dan jadwal serta melihat dashboard, laporan, dan audit log.

Kedua aktor berinteraksi dengan aplikasi melalui halaman web dan REST API sesuai hak akses masing-masing.

## 3. Daftar Use Case

| Kode | Use Case | Keterangan |
|---|---|---|
| UC-01 | Registrasi | Membuat akun pengguna baru |
| UC-02 | Login | Melakukan autentikasi pengguna |
| UC-03 | Mengelola Film | Menambah, melihat, mengubah, dan menghapus data film |
| UC-04 | Mengelola Jadwal | Menambah, melihat, mengubah, dan menghapus jadwal tayang |
| UC-05 | Mengelola Pemesanan | Membuat, melihat, dan menghapus data pemesanan |
| UC-06 | Melihat Tiket | Melihat daftar tiket dan detail tiket |
| UC-07 | Melihat Tiket Berdasarkan Pemesanan | Menampilkan tiket berdasarkan ID pemesanan |
| UC-08 | Evaluasi Jawaban | Mengirim jawaban untuk dievaluasi menggunakan mock evaluator |
| UC-09 | Memantau Status WebSocket | Memeriksa status layanan WebSocket |
| UC-10 | Komunikasi WebSocket | Melakukan komunikasi melalui koneksi WebSocket |
| UC-11 | Mengakses Halaman CSR | Mengakses halaman dengan Client-Side Rendering |
| UC-12 | Mengakses Halaman SSR | Mengakses halaman dengan Server-Side Rendering |
| UC-13 | Melihat Audit Log | Melihat catatan aktivitas request sistem |
| UC-14 | Memeriksa Kondisi Sistem | Memeriksa kondisi layanan melalui endpoint health |
| UC-15 | Memilih Kursi | Melihat ketersediaan dan memilih kursi pada jadwal tayang |
| UC-16 | Membayar Pemesanan | Menjalankan simulasi pembayaran dan melihat riwayat transaksi |
| UC-17 | Melihat Dashboard | Melihat ringkasan aktivitas pengguna atau statistik admin |
| UC-18 | Melihat Laporan | Melihat ringkasan pemesanan dan pendapatan (admin) |
| UC-19 | Mengelola Data Admin | Mengelola film dan jadwal tayang dengan hak akses admin |

## 4. Diagram Use Case

```mermaid
flowchart LR
    U["Pengguna"]
    A["Admin"]

    subgraph S["Sistem War Ticket Bioskop"]
        UC1(["Registrasi"])
        UC2(["Login"])
        UC3(["Mengelola Film"])
        UC4(["Mengelola Jadwal"])
        UC5(["Mengelola Pemesanan"])
        UC6(["Melihat Tiket"])
        UC7(["Melihat Tiket Berdasarkan Pemesanan"])
        UC8(["Evaluasi Jawaban"])
        UC9(["Memantau Status WebSocket"])
        UC10(["Komunikasi WebSocket"])
        UC11(["Mengakses Halaman CSR"])
        UC12(["Mengakses Halaman SSR"])
        UC13(["Melihat Audit Log"])
        UC14(["Memeriksa Kondisi Sistem"])
        UC15(["Memilih Kursi"])
        UC16(["Membayar Pemesanan"])
        UC17(["Melihat Dashboard"])
        UC18(["Melihat Laporan"])
        UC19(["Mengelola Data Admin"])
    end

    U --- UC1
    U --- UC2
    U --- UC5
    U --- UC6
    U --- UC7
    U --- UC8
    U --- UC9
    U --- UC10
    U --- UC11
    U --- UC12
    U --- UC14
    U --- UC15
    U --- UC16
    U --- UC17
    A --- UC2
    A --- UC3
    A --- UC4
    A --- UC6
    A --- UC7
    A --- UC9
    A --- UC10
    A --- UC13
    A --- UC14
    A --- UC17
    A --- UC18
    A --- UC19
```

## 5. Penjelasan Use Case

1. **Registrasi:** pengguna mengirimkan data nama, email, dan password untuk membuat akun baru.
2. **Login:** pengguna mengirimkan email dan password untuk memperoleh token autentikasi.
3. **Mengelola Film:** admin dapat menambahkan, melihat, memperbarui, dan menghapus data film.
4. **Mengelola Jadwal:** admin dapat menambah, melihat, memperbarui harga/studio/kapasitas kursi, dan menghapus jadwal penayangan film.
5. **Mengelola Pemesanan:** pengguna atau klien sistem dapat membuat pemesanan, melihat daftar pemesanan, melihat detail, dan menghapus pemesanan.
6. **Melihat Tiket:** pengguna atau klien sistem dapat melihat daftar tiket dan detail tiket berdasarkan ID.
7. **Melihat Tiket Berdasarkan Pemesanan:** pengguna atau klien sistem dapat menampilkan tiket yang terhubung dengan suatu pemesanan.
8. **Evaluasi Jawaban:** pengguna mengirimkan jawaban dan jawaban referensi untuk memperoleh hasil evaluasi dari mock evaluator.
9. **Memantau Status WebSocket:** pengguna atau klien sistem dapat memeriksa status layanan WebSocket.
10. **Komunikasi WebSocket:** klien dapat menggunakan koneksi WebSocket untuk komunikasi real-time.
11. **Mengakses Halaman CSR:** pengguna dapat membuka halaman yang menggunakan metode Client-Side Rendering.
12. **Mengakses Halaman SSR:** pengguna dapat membuka halaman yang menggunakan metode Server-Side Rendering.
13. **Melihat Audit Log:** admin dapat mengakses catatan aktivitas request yang tersimpan.
14. **Memeriksa Kondisi Sistem:** pengguna atau klien sistem dapat memeriksa kondisi layanan backend melalui endpoint health.
15. **Memilih Kursi:** pengguna melihat peta kursi, status tersedia/terisi, dan memilih kursi untuk jadwal tertentu.
16. **Membayar Pemesanan:** pengguna menjalankan simulasi pembayaran QRIS, transfer, atau e-wallet. Pembayaran sukses menerbitkan tiket; pembayaran gagal membatalkan booking dan melepas reservasi.
17. **Melihat Dashboard:** pengguna melihat ringkasan pemesanan miliknya, sedangkan admin melihat statistik sistem.
18. **Melihat Laporan:** admin melihat ringkasan jumlah pengguna, film, jadwal, pemesanan, tiket, dan pendapatan terkonfirmasi.
19. **Mengelola Data Admin:** admin dapat menambah, mengubah, dan menghapus data film serta jadwal tayang.

## 6. Kesimpulan

Use Case Diagram Sistem War Ticket Bioskop menggambarkan interaksi antara pengguna atau klien sistem dengan berbagai fungsi aplikasi. Fungsi tersebut mencakup registrasi, login, pengelolaan film, jadwal, pemesanan, tiket, evaluasi jawaban, WebSocket, audit log, serta halaman CSR dan SSR.

Diagram ini memberikan gambaran mengenai ruang lingkup fungsional sistem dan dapat digunakan sebagai acuan dalam proses pengembangan serta pengujian aplikasi.

**Catatan:** pengguna biasa hanya mengakses data miliknya sendiri. Fungsi pengelolaan film/jadwal, dashboard admin, laporan, dan audit log dibatasi untuk role admin.