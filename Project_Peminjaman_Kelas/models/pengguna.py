from abc import ABC, abstractmethod
from .status import StatusPeminjaman


class Pengguna(ABC):
    def __init__(self, id_pengguna, nama):
        # Validasi ID pengguna
        if not isinstance(id_pengguna, str) or not id_pengguna.strip():
            raise ValueError("ID pengguna tidak boleh kosong.")

        # Validasi nama
        if not isinstance(nama, str) or not nama.strip():
            raise ValueError("Nama pengguna tidak boleh kosong.")

        self.id_pengguna = id_pengguna.strip()
        self.nama = nama.strip()

    @abstractmethod
    def get_peran(self):
        pass

    @abstractmethod
    def punya_hak_check_in(self, jadwal):
        pass


class Dosen(Pengguna):
    def __init__(self, id_pengguna, nama, nip):
        super().__init__(id_pengguna, nama)

        if not isinstance(nip, str) or not nip.strip():
            raise ValueError("NIP tidak boleh kosong.")

        self.nip = nip.strip()

    def get_peran(self):
        return "Dosen"

    def punya_hak_check_in(self, jadwal):
        return hasattr(jadwal, "dosen") and jadwal.dosen == self


class Mahasiswa(Pengguna):
    def __init__(self, id_pengguna, nama, nim):
        super().__init__(id_pengguna, nama)

        if not isinstance(nim, str) or not nim.strip():
            raise ValueError("NIM tidak boleh kosong.")

        self.nim = nim.strip()

    def get_peran(self):
        return "Mahasiswa"

    def punya_hak_check_in(self, jadwal):
        return False


class Admin(Pengguna):
    def __init__(self, id_pengguna, nama, nip):
        super().__init__(id_pengguna, nama)

        if not isinstance(nip, str) or not nip.strip():
            raise ValueError("NIP tidak boleh kosong.")

        self.nip = nip.strip()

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
