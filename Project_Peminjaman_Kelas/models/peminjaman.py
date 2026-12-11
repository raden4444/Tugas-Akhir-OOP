from .status import StatusPeminjaman

class Peminjaman:
    def __init__(self, id_peminjaman, jadwal, keperluan, pemohon):
        self.id_peminjaman = id_peminjaman
        self.jadwal = jadwal
        self.keperluan = keperluan
        self.pemohon = pemohon
        self.status = StatusPeminjaman.MENUNGGU
        self.alasan_penolakan = None

    def ajukan(self):
        if self.status == StatusPeminjaman.MENUNGGU:
            return True
        return False

    def batalkan(self):
        if self.status == StatusPeminjaman.MENUNGGU:
            self.status = StatusPeminjaman.DIBATALKAN
            return True
        return False

    def get_deskripsi(self):
        return (
            f"Peminjaman: {self.id_peminjaman}\n"
            f"{self.jadwal.get_deskripsi()}\n"
            f"Keperluan: {self.keperluan}\n"
            f"Pemohon: {self.pemohon.nama}\n"
            f"Status: {self.status.value}"
        )
