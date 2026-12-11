from abc import ABC, abstractmethod #penerapan OOP abstraksi
from .status import StatusPeminjaman
# abstraksi menyembunyikan detail implementasi dan mentetapkan hal-hal yang wajib dimiliki seuaatu class

class Pengguna(ABC):
    def __init__(self, id_pengguna, nama):
        self.id_pengguna = id_pengguna
        self.nama = nama

# setiap class turunan wajib memiliki kedua method ini, 
# karena semua pengguna harus memiliki identitas peran dan mekanisme pemeriksaaan hak check-in, tetapi hasilnya tidak harus sama
    @abstractmethod
    def get_peran(self):
        pass

    @abstractmethod
    def punya_hak_check_in(self, jadwal):
        pass

# penerapan OOP inheritance: memungkinkan sebuah class mewarisi atribut dan method dari class lain
# ketiga aktor (dosen, mahasiswa, dan admin) sama-sama pengguna dan memiliki atribut umum yg sama, namun dengan peran dan hak akses yg berbeda
class Dosen(Pengguna):
    def __init__(self, id_pengguna, nama, nip):
        super().__init__(id_pengguna, nama)
        self.nip = nip

    def get_peran(self):
        return "Dosen"

    def punya_hak_check_in(self, jadwal):
        return hasattr(jadwal, "dosen") and jadwal.dosen == self


class Mahasiswa(Pengguna):
    def __init__(self, id_pengguna, nama, nim):
        super().__init__(id_pengguna, nama)
        self.nim = nim

    def get_peran(self):
        return "Mahasiswa"

    # Hak check-in mahasiswa diperiksa oleh ManajerRuangan:
    # mahasiswa harus menjadi pemohon peminjaman yang sudah disetujui.
    def punya_hak_check_in(self, jadwal):
        return False


class Admin(Pengguna):
    def __init__(self, id_pengguna, nama, nip):
        super().__init__(id_pengguna, nama)
        self.nip = nip

    def get_peran(self):
        return "Admin"

    def punya_hak_check_in(self, jadwal):
        return False

    def setujui(self, peminjaman):
        peminjaman.status = StatusPeminjaman.DISETUJUI
        return True

    def tolak(self, peminjaman, alasan=""):
        peminjaman.status = StatusPeminjaman.DITOLAK
        peminjaman.alasan_penolakan = alasan
        return True
