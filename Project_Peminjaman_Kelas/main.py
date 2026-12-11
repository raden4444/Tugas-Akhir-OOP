from services.rekap_service import RekapService
from models.ruangan import Ruangan
from models.jadwal import Jadwal
from models.pengguna import Mahasiswa, Admin
from models.peminjaman import Peminjaman
from manajer_ruangan import ManajerRuangan


def main():
    sistem = ManajerRuangan()

    print("===================================")
    print(" SISTEM PEMINJAMAN RUANGAN KELAS")
    print("===================================")

    # 1. Menambahkan ruangan
    print("\n--- 1. Menambahkan Ruangan ---")

    ruang = Ruangan("R101", "Ruang 101", 30)
    sistem.tambah_ruangan(ruang)

    print(f"Ruangan berhasil ditambahkan: {ruang.nama}")
    print(f"Kapasitas: {ruang.kapasitas} orang")

    # 2. Membuat pengguna
    print("\n--- 2. Data Pengguna ---")

    mahasiswa = Mahasiswa("M001", "Andi", "F1E125001")
    admin = Admin("A001", "Petugas Akademik", "198001")

    print(f"Mahasiswa: {mahasiswa.nama}")
    print(f"Admin: {admin.nama}")

    # 3. Mahasiswa mengajukan peminjaman pertama
    print("\n--- 3. Pengajuan Peminjaman ---")

    jadwal_pinjam = Jadwal(
        "P001",
        "2026-12-01",
        "13:00",
        "15:00",
        ruang
    )

    peminjaman = Peminjaman(
        "PM001",
        jadwal_pinjam,
        "Diskusi tugas kelompok",
        mahasiswa
    )

    if sistem.ajukan_peminjaman(peminjaman):
        print("Pengajuan peminjaman berhasil dicatat.")
        print(peminjaman.get_deskripsi())
    else:
        print("Pengajuan peminjaman gagal.")

    # 4. Admin menyetujui peminjaman
    print("\n--- 4. Persetujuan Admin ---")

    if sistem.proses_persetujuan(admin, peminjaman, True):
        print("Peminjaman berhasil disetujui admin.")
        print("Status:", peminjaman.status.value)
    else:
        print("Peminjaman gagal disetujui.")

    # 5. Menguji pengajuan dengan jadwal bentrok
    print("\n--- 5. Pengujian Jadwal Bentrok ---")

    jadwal_bentrok = Jadwal(
        "P002",
        "2026-12-01",
        "14:00",
        "16:00",
        ruang
    )

    peminjaman_kedua = Peminjaman(
        "PM002",
        jadwal_bentrok,
        "Rapat organisasi",
        mahasiswa
    )

    # Mencari jadwal yang menyebabkan bentrok
    jadwal_penyebab = None

    for jadwal_lama in sistem.daftar_jadwal:
        if jadwal_bentrok.bentrok_dengan(jadwal_lama):
            jadwal_penyebab = jadwal_lama
            break

    if jadwal_penyebab is not None:
        print("Pengajuan ditolak karena jadwal ruangan bentrok.")
        print("\nInformasi jadwal yang menyebabkan bentrok:")
        print(jadwal_penyebab.get_deskripsi())

    elif sistem.ajukan_peminjaman(peminjaman_kedua):
        print("Pengajuan peminjaman kedua berhasil dicatat.")
    else:
        print("Pengajuan peminjaman kedua gagal.")

    # 6. Mahasiswa melakukan check-in
    print("\n--- 6. Check-in Ruangan ---")

    if sistem.check_in(mahasiswa, jadwal_pinjam):
        print(f"{mahasiswa.nama} berhasil melakukan check-in.")

        penggunaan_aktif = sistem.daftar_penggunaan[-1]

        print("Status ruangan:", ruang.cek_status())

        # 7. Mahasiswa melakukan check-out
        print("\n--- 7. Check-out Ruangan ---")

        if sistem.check_out(penggunaan_aktif):
            print(f"{mahasiswa.nama} berhasil melakukan check-out.")
        else:
            print("Check-out gagal.")

    else:
        print("Check-in gagal. Pengguna tidak memiliki hak akses.")

    # 8. Menampilkan status akhir
    print("\n--- 8. Status Akhir ---")

    print("Status peminjaman:", peminjaman.status.value)
    print("Status ruangan:", ruang.cek_status())

    print("\n===================================")
    print("       PROGRAM SELESAI")
    print("===================================")


if __name__ == "__main__":
    main()
