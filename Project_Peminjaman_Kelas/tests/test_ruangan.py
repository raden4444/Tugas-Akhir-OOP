import unittest
from models.ruangan import Ruangan
from models.status import StatusRuangan


class TestRuangan(unittest.TestCase):

    def setUp(self):
        self.ruangan = Ruangan("R101", "Ruang Kuliah 1", 40)

    def test_data_ruangan(self):
        self.assertEqual(self.ruangan.kode_ruangan, "R101")
        self.assertEqual(self.ruangan.nama, "Ruang Kuliah 1")
        self.assertEqual(self.ruangan.kapasitas, 40)

    def test_kapasitas_tidak_valid(self):
        with self.assertRaises(ValueError):
            Ruangan("R101", "Ruang Kuliah 1", -10)

    def test_kode_kosong(self):
        with self.assertRaises(ValueError):
            Ruangan("", "Ruang Kuliah 1", 40)

    def test_tandai_dipakai(self):
        hasil = self.ruangan.tandai_dipakai()

        self.assertTrue(hasil)
        self.assertEqual(
            self.ruangan.status,
            StatusRuangan.DIPAKAI
        )

    def test_tandai_dipakai_dua_kali(self):
        self.ruangan.tandai_dipakai()

        hasil = self.ruangan.tandai_dipakai()

        self.assertFalse(hasil)

    def test_tandai_kosong(self):
        self.ruangan.tandai_dipakai()

        hasil = self.ruangan.tandai_kosong()

        self.assertTrue(hasil)
        self.assertEqual(
            self.ruangan.status,
            StatusRuangan.KOSONG
        )


if __name__ == "__main__":
    unittest.main()
