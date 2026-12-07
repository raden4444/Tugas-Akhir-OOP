# Sistem Peminjaman Ruang Kelas (Flask)

## Instalasi Windows (CMD/PowerShell)
```powershell
cd classroom-booking
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python seed.py
python -m flask --app app run --debug
```
Buka http://127.0.0.1:5000/login

## Akun demo lokal
- Admin: `admin` / `admin123`
- Mahasiswa: `mahasiswa` / `mhs12345`
- Dosen: `dosen` / `dsn12345`

Ganti semua password demo sebelum aplikasi dipakai sungguhan. Jangan deploy dengan SECRET_KEY default.

## Catatan
- SQLite dibuat otomatis di folder instance.
- Admin dapat menambah ruangan dan jadwal, memproses peminjaman, serta melihat rekap.
- Mahasiswa dapat mengajukan, melihat, membatalkan, check-in dan check-out peminjaman yang disetujui.
- Dosen dapat melihat jadwal mengajar dan check-in jadwalnya.
- Notifikasi dibuat untuk pengajuan baru, keputusan admin, dan jadwal baru.
- Ini merupakan versi pengembangan web dari konsep CLI yang diberikan. Antarmuka CLI tidak dipakai; aturan bisnis dipindahkan/diadaptasi ke aplikasi web dan database. Uji dengan data kelompok sebelum dipakai sebagai hasil final.

## Batasan versi ini
Belum ada halaman pendaftaran akun; akun mahasiswa/dosen dibuat oleh administrator atau melalui seed/manual database. Check-in/check-out perlu diuji dengan skenario waktu dan aturan operasional kampus. Proteksi CSRF, audit log, reset password, dan migrasi database perlu ditambahkan sebelum deployment publik.
