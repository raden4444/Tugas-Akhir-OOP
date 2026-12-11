feature/notification

from datetime import datetime

main
class Notifikasi:
    def __init__(self, pesan, penerima):
        self.pesan = pesan
        self.penerima = penerima
        self.waktu_kirim = datetime.now()
        self.sudah_dibaca = False

    def tandai_dibaca(self):
feature/notification
        """Mengubah status notifikasi menjadi sudah dibaca."""
        self.sudah_dibaca = True

    def tandai_belum_dibaca(self):
        """Mengubah status notifikasi menjadi belum dibaca."""
        self.sudah_dibaca = False

    def tampilkan(self):
        """Mengembalikan informasi notifikasi."""
        status = "Sudah dibaca" if self.sudah_dibaca else "Belum dibaca"

        return (
            f"Notifikasi untuk {self.penerima.nama}\n"
            f"Pesan: {self.pesan}\n"
            f"Waktu: {self.waktu_kirim.strftime('%d-%m-%Y %H:%M:%S')}\n"
            f"Status: {status}"
        )

    def __str__(self):
        return self.tampilkan()
        self.sudah_dibaca = True

    def tampilkan(self):
        return f"Notifikasi untuk {self.penerima.nama}: {self.pesan}"
 main
