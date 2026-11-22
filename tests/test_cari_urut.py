"""Unit test untuk pencarian, pengurutan, dan filter (**kwargs) di services.py.

Semua pengujian berjalan tanpa UI.
Jalankan dari folder utama proyek:
    python -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data_uji import data_contoh
from parfum_app.models import Parfum
from parfum_app.services import (KUNCI_URUT, ParfumService, cari_linear,
                                 urutkan, urutkan_insertion)


def buat_daftar():
    """Empat parfum contoh dengan harga, aroma, dan stok yang berbeda-beda."""
    return [
        Parfum.dari_dict(data_contoh(id=1, nama="Fresh Breeze", merek="AquaNara",
                                     kategori_aroma="Fresh", deskripsi_aroma="segar ringan",
                                     harga=22000, tahun_masuk=2026,
                                     stok_indomaret=45, stok_alfamart=12)),
        Parfum.dari_dict(data_contoh(id=2, nama="Dark Oak", merek="Woodsy",
                                     kategori_aroma="Woody", deskripsi_aroma="kayu hangat",
                                     harga=35000, tahun_masuk=2025,
                                     stok_indomaret=40, stok_alfamart=33)),
        Parfum.dari_dict(data_contoh(id=3, nama="Rose Petal", merek="Lavira",
                                     kategori_aroma="Floral", deskripsi_aroma="mawar lembut",
                                     harga=30000, tahun_masuk=2026,
                                     stok_indomaret=0, stok_alfamart=0)),
        Parfum.dari_dict(data_contoh(id=4, nama="Cool Mint", merek="AquaNara",
                                     kategori_aroma="Fresh", deskripsi_aroma="mint dingin",
                                     harga=18000, tahun_masuk=2026,
                                     stok_indomaret=8, stok_alfamart=35)),
    ]


def nama(daftar):
    """Ambil daftar nama dari list Parfum agar perbandingan di test mudah dibaca."""
    return [p.nama for p in daftar]


class TestPencarian(unittest.TestCase):
    """Uji linear search."""

    def test_cari_berdasarkan_nama(self):
        self.assertEqual(nama(cari_linear(buat_daftar(), "rose")), ["Rose Petal"])

    def test_cari_tidak_peka_huruf_besar_kecil(self):
        self.assertEqual(nama(cari_linear(buat_daftar(), "WOODSY")), ["Dark Oak"])

    def test_cari_banyak_kata_semua_harus_cocok(self):
        self.assertEqual(len(cari_linear(buat_daftar(), "fresh aquanara")), 2)
        self.assertEqual(nama(cari_linear(buat_daftar(), "fresh mint")), ["Cool Mint"])

    def test_kata_kunci_kosong_mengembalikan_semua(self):
        self.assertEqual(len(cari_linear(buat_daftar(), "")), 4)
        self.assertEqual(len(cari_linear(buat_daftar(), "   ")), 4)

    def test_tidak_ada_yang_cocok(self):
        self.assertEqual(cari_linear(buat_daftar(), "tidakada"), [])

    def test_cari_kolom_tertentu_dengan_args(self):
        # "segar" hanya ada di deskripsi, tidak ada di nama.
        self.assertEqual(cari_linear(buat_daftar(), "segar", "nama"), [])
        self.assertEqual(len(cari_linear(buat_daftar(), "segar", "deskripsi_aroma")), 1)


class TestPengurutan(unittest.TestCase):
    """Uji insertion sort."""

    def test_harga_naik(self):
        hasil = urutkan(buat_daftar(), "harga")
        self.assertEqual([p.harga for p in hasil], [18000, 22000, 30000, 35000])

    def test_harga_turun(self):
        hasil = urutkan(buat_daftar(), "harga", menurun=True)
        self.assertEqual([p.harga for p in hasil], [35000, 30000, 22000, 18000])

    def test_hasil_sama_dengan_sorted_bawaan_python(self):
        for kolom, kunci in KUNCI_URUT.items():
            for menurun in (False, True):
                diharapkan = sorted(buat_daftar(), key=kunci, reverse=menurun)
                hasil = urutkan_insertion(buat_daftar(), kunci, menurun)
                # Dibandingkan lewat id karena objek hasil adalah salinan berbeda.
                self.assertEqual([p.id for p in hasil], [p.id for p in diharapkan],
                                 f"kolom {kolom}, menurun={menurun}")

    def test_daftar_asli_tidak_berubah(self):
        asli = buat_daftar()
        urutkan(asli, "harga")
        self.assertEqual([p.id for p in asli], [1, 2, 3, 4])

    def test_kolom_tidak_dikenal_ditolak(self):
        with self.assertRaises(ValueError):
            urutkan(buat_daftar(), "warna")


class TestFilter(unittest.TestCase):
    """Uji filter dengan **kwargs dan penggabungan filter+cari+urut."""

    def setUp(self):
        self.service = ParfumService(buat_daftar())

    def test_filter_harga_maks(self):
        self.assertEqual(nama(self.service.filter_parfum(harga_maks=25000)),
                         ["Fresh Breeze", "Cool Mint"])

    def test_filter_hanya_tersedia_membuang_stok_habis(self):
        self.assertNotIn("Rose Petal", nama(self.service.filter_parfum(hanya_tersedia=True)))

    def test_filter_gabungan_kriteria(self):
        hasil = self.service.filter_parfum(aroma="Fresh", harga_maks=20000)
        self.assertEqual(nama(hasil), ["Cool Mint"])

    def test_kriteria_tidak_dikenal_ditolak(self):
        with self.assertRaises(ValueError):
            self.service.filter_parfum(warna="merah")

    def test_susun_tampilan_gabungan(self):
        hasil = self.service.susun_tampilan(kata_kunci="aquanara", aroma="Fresh",
                                            kolom_urut="harga", menurun=True)
        self.assertEqual(nama(hasil), ["Fresh Breeze", "Cool Mint"])


if __name__ == "__main__":
    unittest.main()
