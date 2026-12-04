"""Unit test dasar: validasi, model, dan storage (tanpa UI).

Jalankan dari folder utama proyek:
    python -m unittest discover -s tests -v
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data_uji import data_contoh
from parfum_app.models import Parfum
from parfum_app.storage import PenyimpananCSV
from parfum_app.validasi import validasi_parfum


class TestValidasi(unittest.TestCase):
    """Uji aturan validasi input."""

    def test_harga_negatif_ditolak(self):
        with self.assertRaises(ValueError):
            validasi_parfum(data_contoh(harga=-1))

    def test_nama_kosong_ditolak(self):
        with self.assertRaises(ValueError):
            validasi_parfum(data_contoh(nama="  "))

    def test_harga_bukan_angka_ditolak(self):
        with self.assertRaises(ValueError):
            validasi_parfum(data_contoh(harga="abc"))

    def test_status_tidak_dikenal_ditolak(self):
        with self.assertRaises(ValueError):
            validasi_parfum(data_contoh(indomaret="Melimpah"))

    def test_gender_tidak_dikenal_ditolak(self):
        with self.assertRaises(ValueError):
            validasi_parfum(data_contoh(gender="Robot"))

    def test_status_kosong_menjadi_belum_dicek(self):
        self.assertEqual(validasi_parfum(data_contoh(alfamart=""))["alfamart"], "Belum dicek")

    def test_ukuran_boleh_kosong_menjadi_nol(self):
        self.assertEqual(validasi_parfum(data_contoh(ukuran_ml=""))["ukuran_ml"], 0)

    def test_ukuran_negatif_ditolak(self):
        with self.assertRaises(ValueError):
            validasi_parfum(data_contoh(ukuran_ml=-5))

    def test_minimal_satu_harga_harus_diisi(self):
        with self.assertRaises(ValueError):
            validasi_parfum(data_contoh(harga_indomaret="", harga_alfamart=""))

    def test_gender_dan_aroma_boleh_kosong(self):
        bersih = validasi_parfum(data_contoh(gender="", aroma=""))
        self.assertEqual((bersih["gender"], bersih["aroma"]), ("", ""))


class TestModel(unittest.TestCase):
    """Uji class Parfum."""

    def test_status_dan_tersedia_di(self):
        p = Parfum.dari_dict(data_contoh(indomaret="Tersedia", alfamart="Habis"))
        self.assertTrue(p.tersedia_di("Indomaret"))
        self.assertFalse(p.tersedia_di("alfamart"))

    def test_harga_termurah_dan_harga_per_toko(self):
        p = Parfum.dari_dict(data_contoh(harga_indomaret=48500, harga_alfamart=29900))
        self.assertEqual(p.harga, 29900)
        self.assertEqual(p.harga_di("Indomaret"), 48500)

    def test_harga_termurah_abaikan_harga_tidak_diketahui(self):
        p = Parfum.dari_dict(data_contoh(harga_indomaret=0, harga_alfamart=50000))
        self.assertEqual(p.harga, 50000)

    def test_toko_tidak_dikenal(self):
        with self.assertRaises(ValueError):
            Parfum.dari_dict(data_contoh()).status_toko("Toko X")


class TestStorage(unittest.TestCase):
    """Uji baca/tulis CSV dan penanganan error file."""

    def test_file_hilang_tidak_crash(self):
        daftar, peringatan = PenyimpananCSV("tidak_ada/file.csv").muat()
        self.assertEqual(daftar, [])
        self.assertEqual(len(peringatan), 1)

    def test_simpan_tambah_lalu_muat(self):
        with tempfile.TemporaryDirectory() as folder:
            penyimpanan = PenyimpananCSV(os.path.join(folder, "p.csv"))
            penyimpanan.simpan([Parfum.dari_dict(data_contoh())])
            penyimpanan.tambah(Parfum.dari_dict(data_contoh(nama="Dua")))
            daftar, peringatan = penyimpanan.muat()
        self.assertEqual([p.nama for p in daftar], ["Tes", "Dua"])
        self.assertEqual(peringatan, [])

    def test_baris_rusak_dilewati(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "p.csv")
            with open(path, "w", encoding="utf-8") as berkas:
                berkas.write(",".join(Parfum.KOLOM) + "\n")
                berkas.write("A,M,Eau De Parfum,,,100,abc,,Tersedia,Habis,,\n")  # harga rusak
            daftar, peringatan = PenyimpananCSV(path).muat()
        self.assertEqual(daftar, [])
        self.assertEqual(len(peringatan), 1)

    def test_csv_berpemisah_titik_koma_dari_excel(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "p.csv")
            with open(path, "w", encoding="utf-8-sig") as berkas:  # BOM + titik koma
                berkas.write(";".join(Parfum.KOLOM) + "\n")
                berkas.write("A;M;Eau De Parfum;Pria;Fresh;100;40000;;Tersedia;Habis;s;\n")
            penyimpanan = PenyimpananCSV(path)
            penyimpanan.tambah(Parfum.dari_dict(data_contoh(nama="B")))
            daftar, peringatan = penyimpanan.muat()
        self.assertEqual([p.nama for p in daftar], ["A", "B"])
        self.assertEqual(peringatan, [])


if __name__ == "__main__":
    unittest.main()
