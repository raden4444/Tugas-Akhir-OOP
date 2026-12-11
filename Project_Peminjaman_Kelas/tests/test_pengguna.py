
import unittest
from types import SimpleNamespace

from models.pengguna import Pengguna, Dosen, Mahasiswa, Admin


class TestPengguna(unittest.TestCase):

    def test_pengguna_tidak_bisa_dibuat_langsung(self):
        with self.assertRaises(TypeError):
            Pengguna("P001", "Budi")

    def test_mahasiswa(self):
        mhs = Mahasiswa("M001", "Budi", "12345")
        self.assertEqual(mhs.get_peran(), "Mahasiswa")
        self.assertEqual(mhs.nama, "Budi")

    def test_dosen(self):
        dosen = Dosen("D001", "Andi", "98765")
        self.assertEqual(dosen.get_peran(), "Dosen")

    def test_admin(self):
        admin = Admin("A001", "Sinta", "54321")
        self.assertEqual(admin.get_peran(), "Admin")

    def test_id_kosong(self):
        with self.assertRaises(ValueError):
            Mahasiswa("", "Budi", "12345")

    def test_nama_kosong(self):
        with self.assertRaises(ValueError):
            Mahasiswa("M001", " ", "12345")

    def test_nim_kosong(self):
        with self.assertRaises(ValueError):
            Mahasiswa("M001", "Budi", "")

    def test_nip_kosong(self):
        with self.assertRaises(ValueError):
            Dosen("D001", "Andi", "")

    def test_hak_check_in_dosen(self):
        dosen = Dosen("D001", "Andi", "98765")
        jadwal = SimpleNamespace(dosen=dosen)
        self.assertTrue(dosen.punya_hak_check_in(jadwal))

    def test_mahasiswa_tidak_punya_hak_check_in(self):
        mhs = Mahasiswa("M001", "Budi", "12345")
        self.assertFalse(mhs.punya_hak_check_in(None))


if __name__ == "__main__":
    unittest.main()
