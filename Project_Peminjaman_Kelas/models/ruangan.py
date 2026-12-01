from status import StatusRuangan

class Ruangan:
    def __init__(self, kode_ruangan, nama, kapasitas):
        if kapasitas <= 0:
            raise ValueError("Kapasitas harus lebih dari 0.")

        self.kode_ruangan = kode_ruangan
        self.nama = nama
        self.kapasitas = kapasitas
        self.status = StatusRuangan.KOSONG

    def cek_status(self):
        return self.status.value

    # penerapan OOP enkapsulaasi: bertujuan membungkus data dan perilaku dalam satu class sekaligus mengendalikan akses terhadap data tsb
    def tandai_dipakai(self):
        if self.status == StatusRuangan.KOSONG:
            self.status = StatusRuangan.DIPAKAI
            return True
        return False

    def tandai_kosong(self):
        if self.status == StatusRuangan.DIPAKAI:
            self.status = StatusRuangan.KOSONG
            return True
        return False
# ruangan yg sudah DIPAKAI tidak boleh sembarangan diubah menjadi DIPAKAI lagi
