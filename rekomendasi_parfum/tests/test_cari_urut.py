"""Unit test pencarian, pengurutan, filter (**kwargs), dan rekomendasi di services.py.

Semua pengujian berjalan tanpa UI.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data_uji import data_contoh
from parfum_app.models import Parfum
from parfum_app.services import (KUNCI_URUT, ParfumService, cari_linear, hitung_total,
                                 rata_rata, urutkan, urutkan_insertion, urutkan_merge)


def buat_daftar():
    """Lima parfum contoh dengan aroma, harga, gender, dan ketersediaan berbeda."""
    def p(**ubah):
        return Parfum.dari_dict(data_contoh(**ubah))
    return [
        p(nama="Aqua Myth", merek="Xchange", aroma="Aquatic", harga=44000, gender="Pria",
          indomaret="Tersedia", alfamart="Habis"),
        p(nama="Oud Wood", merek="Braven", aroma="Woody", harga=45500, gender="Pria",
          indomaret="Tersedia", alfamart="Tersedia", harga_alfamart=45500,
          catatan_aroma="kayu hangat"),
        p(nama="Cool Water", merek="Braven", aroma="Aquatic", harga=45500, gender="",
          indomaret="Terbatas", alfamart="Tersedia", harga_alfamart=45500),
        p(nama="Rose Petal", merek="Lavira", aroma="", harga=30000, gender="Wanita",
          indomaret="Habis", alfamart="Habis"),
        p(nama="Fresh Breeze", merek="AquaNara", aroma="Fresh", harga=22000, gender="Unisex",
          indomaret="Tersedia", alfamart="Tersedia", harga_alfamart=22000),
    ]


def nama(daftar):
    """Ambil daftar nama dari list Parfum agar perbandingan mudah dibaca."""
    return [p.nama for p in daftar]


class TestPencarian(unittest.TestCase):
    """Uji linear search."""

    def test_cari_berdasarkan_nama(self):
        self.assertEqual(nama(cari_linear(buat_daftar(), "rose")), ["Rose Petal"])

    def test_tidak_peka_huruf_besar_kecil(self):
        self.assertEqual(len(cari_linear(buat_daftar(), "BRAVEN")), 2)

    def test_banyak_kata_semua_harus_cocok(self):
        self.assertEqual(nama(cari_linear(buat_daftar(), "braven aquatic")), ["Cool Water"])

    def test_kata_kunci_kosong_mengembalikan_semua(self):
        self.assertEqual(len(cari_linear(buat_daftar(), "  ")), 5)

    def test_tidak_ada_yang_cocok(self):
        self.assertEqual(cari_linear(buat_daftar(), "tidakada"), [])

    def test_cari_kolom_tertentu_dengan_args(self):
        self.assertEqual(cari_linear(buat_daftar(), "kayu", "nama"), [])
        self.assertEqual(len(cari_linear(buat_daftar(), "kayu", "catatan_aroma")), 1)


class TestPengurutan(unittest.TestCase):
    """Uji insertion sort (versi awal) dan merge sort (hasil refactoring)."""

    def test_harga_naik_dan_turun(self):
        naik = urutkan(buat_daftar(), "harga")
        turun = urutkan(buat_daftar(), "harga", menurun=True)
        self.assertEqual([p.harga for p in naik], [22000, 30000, 44000, 45500, 45500])
        self.assertEqual([p.harga for p in turun], [45500, 45500, 44000, 30000, 22000])

    def test_kedua_algoritma_sama_dengan_sorted_bawaan(self):
        for kolom, kunci in KUNCI_URUT.items():
            for menurun in (False, True):
                diharapkan = nama(sorted(buat_daftar(), key=kunci, reverse=menurun))
                for algoritma in (urutkan_insertion, urutkan_merge):
                    hasil = nama(algoritma(buat_daftar(), kunci, menurun))
                    self.assertEqual(hasil, diharapkan,
                                     f"{algoritma.__name__}, kolom {kolom}, menurun={menurun}")

    def test_pengurutan_stabil_untuk_nilai_sama(self):
        # Oud Wood dan Cool Water sama-sama 45500; urutan awalnya harus dipertahankan.
        hasil = nama(urutkan(buat_daftar(), "harga"))
        self.assertLess(hasil.index("Oud Wood"), hasil.index("Cool Water"))

    def test_daftar_asli_tidak_berubah(self):
        asli = buat_daftar()
        urutkan(asli, "harga")
        self.assertEqual(nama(asli)[0], "Aqua Myth")

    def test_daftar_kosong_dan_satu_elemen(self):
        self.assertEqual(urutkan_merge([], lambda x: x), [])
        self.assertEqual(urutkan_merge([7], lambda x: x), [7])

    def test_kolom_tidak_dikenal_ditolak(self):
        with self.assertRaises(ValueError):
            urutkan(buat_daftar(), "warna")


class TestFilterDanRekomendasi(unittest.TestCase):
    """Uji filter **kwargs, gabungan tampilan, dan rekomendasi berskor."""

    def setUp(self):
        self.service = ParfumService(buat_daftar())

    def test_filter_harga_maks(self):
        self.assertEqual(nama(self.service.filter_parfum(harga_maks=30000)),
                         ["Rose Petal", "Fresh Breeze"])

    def test_filter_toko_hanya_yang_tersedia(self):
        hasil = nama(self.service.filter_parfum(toko="Alfamart"))
        self.assertEqual(hasil, ["Oud Wood", "Cool Water", "Fresh Breeze"])

    def test_filter_semua_berarti_tanpa_filter(self):
        self.assertEqual(len(self.service.filter_parfum(aroma="Semua", gender="Semua")), 5)

    def test_kriteria_tidak_dikenal_ditolak(self):
        with self.assertRaises(ValueError):
            self.service.filter_parfum(warna="merah")

    def test_susun_tampilan_gabungan(self):
        hasil = self.service.susun_tampilan(kata_kunci="braven", kolom_urut="nama",
                                            menurun=True, toko="Alfamart")
        self.assertEqual(nama(hasil), ["Oud Wood", "Cool Water"])

    def test_rekomendasi_aroma_dan_budget(self):
        hasil = self.service.rekomendasikan(aroma="Aquatic", budget=45000)
        self.assertEqual(nama([p for p, _ in hasil]), ["Aqua Myth"])
        self.assertEqual(hasil[0][1], 50 + 30 + 20)  # aroma + budget + tersedia

    def test_rekomendasi_urut_skor_lalu_harga_termurah(self):
        hasil = self.service.rekomendasikan(budget=50000, toko="Alfamart")
        # Ketiganya skor sama (30 + 20); harga termurah tampil dulu.
        self.assertEqual(nama([p for p, _ in hasil]), ["Fresh Breeze", "Oud Wood", "Cool Water"])

    def test_rekomendasi_gender_menambah_skor(self):
        hasil = dict((p.nama, s) for p, s in self.service.rekomendasikan(gender="Pria"))
        self.assertEqual(hasil["Oud Wood"], 20 + 10)
        self.assertEqual(hasil["Fresh Breeze"], 20)

    def test_rekomendasi_budget_memakai_harga_toko_pilihan(self):
        daftar = [Parfum.dari_dict(data_contoh(nama="Murah di Alfamart", harga_indomaret=60000,
                                               harga_alfamart=30000, alfamart="Tersedia"))]
        service = ParfumService(daftar)
        self.assertEqual(len(service.rekomendasikan(budget=40000, toko="Alfamart")), 1)
        self.assertEqual(service.rekomendasikan(budget=40000, toko="Indomaret"), [])

    def test_rekomendasi_tanpa_preferensi_ditolak(self):
        with self.assertRaises(ValueError):
            self.service.rekomendasikan(aroma="Semua", toko="Semua")

    def test_rekomendasi_preferensi_tidak_dikenal_ditolak(self):
        with self.assertRaises(ValueError):
            self.service.rekomendasikan(warna="biru")

    def test_rekomendasi_dibatasi_jumlahnya(self):
        self.assertEqual(len(self.service.rekomendasikan(budget=100000, batas=2)), 2)

    def test_agregasi_args(self):
        self.assertEqual(hitung_total(10, 5, 3), 18)
        self.assertEqual(rata_rata(10, 20), 15)
        self.assertEqual(rata_rata(), 0)


if __name__ == "__main__":
    unittest.main()
