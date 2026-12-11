# Dokumentasi Manajemen Jadwal

## Kontributor
Rd. M Fadlan Al Fani

## File yang didokumentasikan
models/jadwal.py

## Class Jadwal
Class Jadwal menyimpan ID jadwal, tanggal, waktu mulai,
waktu selesai, dan ruangan.

Class ini memiliki validasi agar waktu selesai harus
lebih besar dari waktu mulai.

Method bentrok_dengan() memeriksa apakah dua jadwal
menggunakan ruangan yang sama pada waktu yang bertabrakan.

Method get_deskripsi() menampilkan informasi jadwal.

## Class JadwalKuliah
Class JadwalKuliah merupakan turunan dari class Jadwal.
Class ini menambahkan informasi mata kuliah, kelas, dan dosen.

Method get_deskripsi() menampilkan informasi tambahan
mengenai jadwal kuliah.

## Konsep OOP
- Inheritance: JadwalKuliah mewarisi class Jadwal.
- Polymorphism: JadwalKuliah memiliki implementasi
  get_deskripsi() sendiri.
