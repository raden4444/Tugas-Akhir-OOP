from datetime import datetime

class Notifikasi:
    def __init__(self, pesan, penerima):
        self.pesan = pesan
        self.penerima = penerima
        self.waktu_kirim = datetime.now()
        self.sudah_dibaca = False

    def tandai_dibaca(self):
        self.sudah_dibaca = True

    def tampilkan(self):
        return f"Notifikasi untuk {self.penerima.nama}: {self.pesan}"
