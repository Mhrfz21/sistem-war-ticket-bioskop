# USE CASE DIAGRAM
# SISTEM WAR TICKET BIOSKOP

## 1. Deskripsi Sistem

Sistem War Ticket Bioskop merupakan aplikasi berbasis web yang menyediakan layanan pengelolaan film, jadwal tayang, pengguna, pemesanan, dan tiket bioskop. Sistem juga menyediakan fitur evaluasi jawaban, pencatatan aktivitas, komunikasi WebSocket, serta halaman CSR dan SSR.

Use Case Diagram digunakan untuk menggambarkan hubungan antara aktor dengan fungsi-fungsi yang tersedia pada sistem.

## 2. Aktor

**Pengguna/Klien Sistem**

Pengguna atau klien sistem merupakan pihak yang berinteraksi dengan aplikasi melalui endpoint backend maupun halaman web yang tersedia.

Diagram ini menggunakan satu aktor umum karena sistem belum menerapkan pembagian hak akses berdasarkan role secara khusus.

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

## 4. Diagram Use Case

```mermaid
flowchart LR
    U["Pengguna / Klien Sistem"]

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
    end

    U --- UC1
    U --- UC2
    U --- UC3
    U --- UC4
    U --- UC5
    U --- UC6
    U --- UC7
    U --- UC8
    U --- UC9
    U --- UC10
    U --- UC11
    U --- UC12
    U --- UC13
    U --- UC14
```

## 5. Penjelasan Use Case

1. **Registrasi:** pengguna mengirimkan data nama, email, dan password untuk membuat akun baru.
2. **Login:** pengguna mengirimkan email dan password untuk memperoleh token autentikasi.
3. **Mengelola Film:** pengguna atau klien sistem dapat menambahkan, melihat, memperbarui, dan menghapus data film.
4. **Mengelola Jadwal:** pengguna atau klien sistem dapat mengelola jadwal penayangan film.
5. **Mengelola Pemesanan:** pengguna atau klien sistem dapat membuat pemesanan, melihat daftar pemesanan, melihat detail, dan menghapus pemesanan.
6. **Melihat Tiket:** pengguna atau klien sistem dapat melihat daftar tiket dan detail tiket berdasarkan ID.
7. **Melihat Tiket Berdasarkan Pemesanan:** pengguna atau klien sistem dapat menampilkan tiket yang terhubung dengan suatu pemesanan.
8. **Evaluasi Jawaban:** pengguna mengirimkan jawaban dan jawaban referensi untuk memperoleh hasil evaluasi dari mock evaluator.
9. **Memantau Status WebSocket:** pengguna atau klien sistem dapat memeriksa status layanan WebSocket.
10. **Komunikasi WebSocket:** klien dapat menggunakan koneksi WebSocket untuk komunikasi real-time.
11. **Mengakses Halaman CSR:** pengguna dapat membuka halaman yang menggunakan metode Client-Side Rendering.
12. **Mengakses Halaman SSR:** pengguna dapat membuka halaman yang menggunakan metode Server-Side Rendering.
13. **Melihat Audit Log:** pengguna atau klien sistem dapat mengakses catatan aktivitas request yang tersimpan.
14. **Memeriksa Kondisi Sistem:** pengguna atau klien sistem dapat memeriksa kondisi layanan backend melalui endpoint health.

## 6. Kesimpulan

Use Case Diagram Sistem War Ticket Bioskop menggambarkan interaksi antara pengguna atau klien sistem dengan berbagai fungsi aplikasi. Fungsi tersebut mencakup registrasi, login, pengelolaan film, jadwal, pemesanan, tiket, evaluasi jawaban, WebSocket, audit log, serta halaman CSR dan SSR.

Diagram ini memberikan gambaran mengenai ruang lingkup fungsional sistem dan dapat digunakan sebagai acuan dalam proses pengembangan serta pengujian aplikasi.

**Catatan:** Diagram menggambarkan fungsi yang tersedia pada aplikasi. Diagram ini tidak menyatakan bahwa seluruh endpoint dilindungi autentikasi atau memiliki pembagian hak akses berdasarkan role.