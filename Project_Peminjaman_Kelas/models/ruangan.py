from .status import StatusRuangan


class Ruangan:
    def __init__(self, kode_ruangan, nama, kapasitas):
        # Validasi kode ruangan
        if not isinstance(kode_ruangan, str) or not kode_ruangan.strip():
            raise ValueError("Kode ruangan tidak boleh kosong.")

        # Validasi nama ruangan
        if not isinstance(nama, str) or not nama.strip():
            raise ValueError("Nama ruangan tidak boleh kosong.")

        # Validasi kapasitas
        if isinstance(kapasitas, bool) or not isinstance(kapasitas, int) or kapasitas <= 0:
            raise ValueError("Kapasitas harus berupa bilangan bulat positif.")

        self.kode_ruangan = kode_ruangan.strip()
        self.nama = nama.strip()
        self.kapasitas = kapasitas
        self.status = StatusRuangan.KOSONG

    def cek_status(self):
        return self.status.value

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
