
class RekapService:

    def buat_rekap(self, admin, daftar_penggunaan):
        # Memastikan hanya Admin yang dapat membuat rekap.
        if admin.get_peran() != "Admin":
            print("Akses ditolak. Hanya Admin yang dapat membuat rekap.")
            return False

        print("\n========== REKAP PENGGUNAAN RUANGAN ==========")

        if not daftar_penggunaan:
            print("Belum ada data penggunaan ruangan.")
            return True

        jumlah_per_ruangan = {}

        for nomor, penggunaan in enumerate(daftar_penggunaan, start=1):
            ruangan = penggunaan.ruangan
            pengguna = penggunaan.pengguna
            jadwal = penggunaan.jadwal

            print(f"\nPenggunaan ke-{nomor}")
            print(f"Kode ruangan : {ruangan.kode_ruangan}")
            print(f"Nama ruangan : {ruangan.nama}")
            print(f"Pengguna     : {pengguna.nama}")
            print(f"Jadwal       : {jadwal.get_deskripsi()}")

            kode = ruangan.kode_ruangan

            if kode not in jumlah_per_ruangan:
                jumlah_per_ruangan[kode] = {
                    "nama": ruangan.nama,
                    "jumlah": 0
                }

            jumlah_per_ruangan[kode]["jumlah"] += 1

        print("\n---------- RINGKASAN PENGGUNAAN ----------")

        total = 0

        for kode, data in jumlah_per_ruangan.items():
            print(
                f"{kode} - {data['nama']}: "
                f"{data['jumlah']} kali penggunaan"
            )
            total += data["jumlah"]

        print("------------------------------------------")
        print(f"Total penggunaan ruangan: {total} kali")
        print("==========================================")

        return True
