from enum import Enum

class StatusRuangan(Enum):
    KOSONG = "Kosong"
    DIPAKAI = "Dipakai"

class StatusPeminjaman(Enum):
    MENUNGGU = "Menunggu"
    DISETUJUI = "Disetujui"
    DITOLAK = "Ditolak"
    DIBATALKAN = "Dibatalkan"
