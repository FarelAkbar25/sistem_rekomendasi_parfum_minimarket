"""Pengujian dasar (unittest) untuk validasi, storage, dan services.

Dijalankan dari folder utama proyek dengan:
    python -m unittest discover -s tests -v
"""

import os
import sys
import tempfile
import unittest

# Agar package parfum_app bisa diimpor dari folder tests.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from parfum_app.models import Parfum
from parfum_app.services import ParfumService, hitung_total, status_stok
from parfum_app.storage import PenyimpananCSV
from parfum_app.validasi import validasi_parfum


def data_contoh(**ubah):
    """Buat dict data parfum valid; nilai bisa diubah lewat keyword argument."""
    data = {"id": 1, "nama": "Tes", "merek": "Merek", "kategori_aroma": "Fresh",
            "deskripsi_aroma": "x", "harga": 10000, "ukuran_ml": 100,
            "tahun_masuk": 2026, "stok_indomaret": 20, "stok_alfamart": 5}
    data.update(ubah)
    return data


class TestDasar(unittest.TestCase):
    """Kumpulan uji untuk logika data (tanpa UI)."""

    def test_harga_negatif_ditolak(self):
        with self.assertRaises(ValueError):
            validasi_parfum(data_contoh(harga=-1))

    def test_nama_kosong_ditolak(self):
        with self.assertRaises(ValueError):
            validasi_parfum(data_contoh(nama="  "))

    def test_file_hilang_tidak_crash(self):
        daftar, peringatan = PenyimpananCSV("tidak_ada/file.csv").muat()
        self.assertEqual(daftar, [])
        self.assertEqual(len(peringatan), 1)

    def test_simpan_lalu_muat_kembali(self):
        with tempfile.TemporaryDirectory() as folder:
            penyimpanan = PenyimpananCSV(os.path.join(folder, "p.csv"))
            penyimpanan.simpan([Parfum.dari_dict(data_contoh())])
            penyimpanan.tambah(Parfum.dari_dict(data_contoh(id=2, nama="Dua")))
            daftar, peringatan = penyimpanan.muat()
        self.assertEqual([p.nama for p in daftar], ["Tes", "Dua"])
        self.assertEqual(peringatan, [])

    def test_baris_rusak_dilewati(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "p.csv")
            with open(path, "w", encoding="utf-8") as berkas:
                berkas.write(",".join(Parfum.KOLOM) + "\n")
                berkas.write("1,A,M,Fresh,d,abc,100,2026,1,1\n")  # harga bukan angka
            daftar, peringatan = PenyimpananCSV(path).muat()
        self.assertEqual(daftar, [])
        self.assertEqual(len(peringatan), 1)

    def test_filter_aroma(self):
        service = ParfumService([
            Parfum.dari_dict(data_contoh(id=1, kategori_aroma="Fresh")),
            Parfum.dari_dict(data_contoh(id=2, kategori_aroma="Woody")),
        ])
        self.assertEqual(len(service.filter_aroma("fresh")), 1)
        self.assertEqual(len(service.filter_aroma("Semua")), 2)

    def test_status_stok_dan_total(self):
        self.assertEqual(status_stok(0), "Habis")
        self.assertEqual(status_stok(50), "Banyak")
        self.assertEqual(hitung_total(10, 5, 3), 18)


if __name__ == "__main__":
    unittest.main()
