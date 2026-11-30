from datetime import datetime

class PenggunaanRuangan:
    def __init__(self, ruangan, pengguna, jadwal):
        self.ruangan = ruangan
        self.pengguna = pengguna
        self.jadwal = jadwal
        self.waktu_check_in = datetime.now()
        self.waktu_check_out = None

    def masih_aktif(self):
        return self.waktu_check_out is None

    def check_out(self):
        if self.masih_aktif():
            self.waktu_check_out = datetime.now()
            return True
        return False
