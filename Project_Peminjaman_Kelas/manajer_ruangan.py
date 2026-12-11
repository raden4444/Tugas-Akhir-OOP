from models.penggunaan_ruangan import PenggunaanRuangan
from models.notifikasi import Notifikasi
from models.status import StatusPeminjaman


class ManajerRuangan:
    def __init__(self):
        self.daftar_ruangan = []
        self.daftar_jadwal = []
        self.daftar_peminjaman = []
        self.daftar_penggunaan = []
        self.daftar_notifikasi = []

    def tambah_ruangan(self, ruangan):
        if ruangan in self.daftar_ruangan:
            return False
        self.daftar_ruangan.append(ruangan)
        return True

    def tambah_jadwal(self, jadwal):
        if jadwal.ruangan not in self.daftar_ruangan:
            return False

        for jadwal_lama in self.daftar_jadwal:
            if jadwal.bentrok_dengan(jadwal_lama):
                return False

        self.daftar_jadwal.append(jadwal)
        return True

    def cari_ruangan_kosong(
        self, tanggal=None, waktu_mulai=None, waktu_selesai=None
    ):
        hasil = []

        for ruangan in self.daftar_ruangan:
            if ruangan.cek_status() != "Kosong":
                continue

            # Jika tanggal dan jam diberikan, periksa bentrok jadwal.
            if tanggal and waktu_mulai and waktu_selesai:
                jadwal_dicari = type("JadwalSementara", (), {
                    "tanggal": tanggal,
                    "waktu_mulai": waktu_mulai,
                    "waktu_selesai": waktu_selesai,
                    "ruangan": ruangan,
                })()

                bentrok = any(
                    jadwal_dicari.tanggal == j.tanggal
                    and jadwal_dicari.ruangan.kode_ruangan == j.ruangan.kode_ruangan
                    and jadwal_dicari.waktu_mulai < j.waktu_selesai
                    and jadwal_dicari.waktu_selesai > j.waktu_mulai
                    for j in self.daftar_jadwal
                )
                if bentrok:
                    continue

            hasil.append(ruangan)

        return hasil

    def ajukan_peminjaman(self, peminjaman):
        if peminjaman.jadwal.ruangan not in self.daftar_ruangan:
            return False

        if peminjaman.status != StatusPeminjaman.MENUNGGU:
            return False

        for jadwal in self.daftar_jadwal:
            if peminjaman.jadwal.bentrok_dengan(jadwal):
                return False

        self.daftar_peminjaman.append(peminjaman)
        return True

    def proses_persetujuan(self, admin, peminjaman, disetujui, alasan=""):
        if peminjaman not in self.daftar_peminjaman:
            return False

        if peminjaman.status != StatusPeminjaman.MENUNGGU:
            return False

        if disetujui:
            # Cek ulang bentrok ketika persetujuan dilakukan.
            if not self.tambah_jadwal(peminjaman.jadwal):
                return False
            admin.setujui(peminjaman)
        else:
            admin.tolak(peminjaman, alasan)

        return True

    def check_in(self, pengguna, jadwal):
        if jadwal not in self.daftar_jadwal:
            return False

        # Dosen hanya dapat check-in untuk jadwal kuliahnya sendiri.
        boleh_check_in = pengguna.punya_hak_check_in(jadwal)

        # Mahasiswa hanya dapat check-in jika peminjaman miliknya disetujui.
        if not boleh_check_in:
            boleh_check_in = any(
                p.pemohon == pengguna
                and p.jadwal is jadwal
                and p.status == StatusPeminjaman.DISETUJUI
                for p in self.daftar_peminjaman
            )

        if not boleh_check_in:
            return False

        ruangan = jadwal.ruangan
        if not ruangan.tandai_dipakai():
            return False

        penggunaan = PenggunaanRuangan(ruangan, pengguna, jadwal)
        self.daftar_penggunaan.append(penggunaan)
        return True

    def check_out(self, penggunaan):
        if penggunaan not in self.daftar_penggunaan:
            return False

        if not penggunaan.masih_aktif():
            return False

        if not penggunaan.check_out():
            return False

        penggunaan.ruangan.tandai_kosong()
        return True

    def kirim_notifikasi_jadwal(self):
        jumlah = 0

        for jadwal in self.daftar_jadwal:
            penerima = getattr(jadwal, "dosen", None)
            if penerima is not None:
                pesan = f"Pengingat jadwal: {jadwal.get_deskripsi()}"
                notifikasi = Notifikasi(pesan, penerima)
                self.daftar_notifikasi.append(notifikasi)
                jumlah += 1

        return jumlah
