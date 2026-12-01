# Team Plan Sistem Peminjaman Ruang Kelas

## 1. Tujuan
Membangun aplikasi berbasis web untuk mempermudah
proses pengajuan dan pengelolaan peminjaman ruang kelas.

## 2. Durasi
Disesuaikan dengan jadwal pengerjaan proyek.

## 3. Lingkup
- Login dan logout mahasiswa serta admin.
- Registrasi mahasiswa.
- Pengelolaan data ruang kelas.
- Pengajuan peminjaman ruang kelas.
- Persetujuan dan penolakan pengajuan.
- Validasi bentrok jadwal.
- Pencarian dan riwayat peminjaman.
- Penggunaan SQLite dan MySQL.

## 4. Peran
- Koordinator proyek.
- Backend dan database.
- Frontend dan tampilan.
- Pengujian dan dokumentasi.

## 5. Aturan Sistem
- Satu ruang tidak boleh memiliki dua peminjaman
  yang disetujui pada waktu yang bertabrakan.
- Pengajuan mahasiswa harus diperiksa admin.
- Mahasiswa hanya dapat melihat dan mengelola
  pengajuan miliknya sesuai aturan sistem.
- Password disimpan dalam bentuk hash.

## 6. Definition of Done
- Fitur berjalan sesuai kebutuhan.
- Validasi input berfungsi.
- Pengujian dilakukan.
- Dokumentasi diperbarui.
- Tidak ada password atau file .env dalam commit.