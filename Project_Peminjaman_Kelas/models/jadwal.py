class Jadwal:
    def __init__(
        self, id_jadwal, tanggal,
        waktu_mulai, waktu_selesai, ruangan
    ):
        # Gunakan format tanggal YYYY-MM-DD dan waktu HH:MM.
        if waktu_selesai <= waktu_mulai:
            raise ValueError("Waktu selesai harus setelah waktu mulai.")

        self.id_jadwal = id_jadwal
        self.tanggal = tanggal
        self.waktu_mulai = waktu_mulai
        self.waktu_selesai = waktu_selesai
        self.ruangan = ruangan

    def bentrok_dengan(self, jadwal_lain):
        if self.tanggal != jadwal_lain.tanggal:
            return False

        if self.ruangan.kode_ruangan != jadwal_lain.ruangan.kode_ruangan:
            return False

        return (
            self.waktu_mulai < jadwal_lain.waktu_selesai
            and self.waktu_selesai > jadwal_lain.waktu_mulai
        )

    def get_deskripsi(self):
        return (
            f"{self.id_jadwal} | {self.tanggal} | "
            f"{self.waktu_mulai}-{self.waktu_selesai} | "
            f"{self.ruangan.nama}"
        )


class JadwalKuliah(Jadwal):
    def __init__(
        self, id_jadwal, tanggal, waktu_mulai,
        waktu_selesai, ruangan, mata_kuliah, kelas, dosen
    ):
        super().__init__(
            id_jadwal, tanggal, waktu_mulai,
            waktu_selesai, ruangan
        )
        self.mata_kuliah = mata_kuliah
        self.kelas = kelas
        self.dosen = dosen

    def get_deskripsi(self):
        return (
            f"{super().get_deskripsi()} | "
            f"{self.mata_kuliah} | Kelas {self.kelas}"
        )
