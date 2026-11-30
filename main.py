from ruangan import Ruangan
from jadwal import Jadwal
from pengguna import Mahasiswa, Admin
from peminjaman import Peminjaman
from manajer_ruangan import ManajerRuangan


def main():
    sistem = ManajerRuangan()

    # 1. Menambahkan ruangan.
    ruang = Ruangan("R101", "Ruang 101", 30)
    sistem.tambah_ruangan(ruang)

    # 2. Membuat data mahasiswa dan admin.
    mahasiswa = Mahasiswa("M001", "Andi", "F1E125001")
    admin = Admin("A001", "Petugas Akademik", "198001")

    # 3. Mahasiswa mengajukan peminjaman.
    jadwal_pinjam = Jadwal(
        "P001", "2026-12-01", "13:00", "15:00", ruang
    )
    peminjaman = Peminjaman(
        "PM001", jadwal_pinjam, "Diskusi tugas kelompok", mahasiswa
    )

    if sistem.ajukan_peminjaman(peminjaman):
        print("Pengajuan peminjaman berhasil dicatat.")
    else:
        print("Pengajuan peminjaman gagal.")

    # 4. Admin menyetujui pengajuan.
    if sistem.proses_persetujuan(admin, peminjaman, True):
        print("Peminjaman disetujui.")
    else:
        print("Peminjaman gagal disetujui.")

    # 5. Mahasiswa check-in dan check-out.
    if sistem.check_in(mahasiswa, jadwal_pinjam):
        print("Check-in berhasil.")
        penggunaan_aktif = sistem.daftar_penggunaan[-1]

        if sistem.check_out(penggunaan_aktif):
            print("Check-out berhasil.")
    else:
        print("Check-in gagal.")

    print("Status akhir ruangan:", ruang.cek_status())


if __name__ == "__main__":
    main()
