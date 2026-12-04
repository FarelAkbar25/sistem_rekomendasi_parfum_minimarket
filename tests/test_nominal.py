"""Unit test batas nominal, harga per toko, dan keutuhan data asli (tanpa UI)."""

import os  # library bawaan: path file dan folder
import sys  # library bawaan: mengatur jalur impor modul
import unittest  # library bawaan: kerangka pengujian unit

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data_uji import data_contoh  # data contoh untuk pengujian
from parfum_app.models import Parfum  # class Parfum (data satu produk)
from parfum_app.services import ParfumService, harga_acuan, urutkan  # logika pencarian, pengurutan, filter, rekomendasi
from parfum_app.storage import PenyimpananCSV  # class PenyimpananCSV (baca/tulis file)
from parfum_app.validasi import (BUDGET_MIN, HARGA_MAKS, UKURAN_MAKS, validasi_nominal,  # validasi input dan batas nominal
                                 validasi_parfum)


class TestBatasNominal(unittest.TestCase):
    """Uji batas atas/bawah dan format nominal yang diketik pengguna."""

    def test_kosong_berarti_tidak_diisi(self):
        """Uji: kosong berarti tidak diisi."""
        self.assertIsNone(validasi_nominal("  ", "Budget", BUDGET_MIN, HARGA_MAKS))

    def test_format_titik_rp_dan_spasi_diterima(self):
        """Uji: format titik rp dan spasi diterima."""
        for teks in ("45000", "45.000", "Rp 45.000", "rp45000", " 45,000 "):
            self.assertEqual(validasi_nominal(teks, "Budget", BUDGET_MIN, HARGA_MAKS), 45000)

    def test_bukan_angka_ditolak(self):
        """Uji: bukan angka ditolak."""
        for teks in ("abc", "-5000", "4a5", "12.5x", "²"):
            with self.assertRaises(ValueError, msg=teks):
                validasi_nominal(teks, "Budget", BUDGET_MIN, HARGA_MAKS)

    def test_di_bawah_minimal_ditolak(self):
        """Uji: di bawah minimal ditolak."""
        for teks in ("0", "999"):
            with self.assertRaises(ValueError):
                validasi_nominal(teks, "Budget", BUDGET_MIN, HARGA_MAKS)

    def test_di_atas_maksimal_ditolak(self):
        """Uji: di atas maksimal ditolak."""
        with self.assertRaises(ValueError) as konteks:
            validasi_nominal(str(HARGA_MAKS + 1), "Budget", BUDGET_MIN, HARGA_MAKS)
        self.assertIn("10.000.000", str(konteks.exception))

    def test_batas_tepat_diterima(self):
        """Uji: batas tepat diterima."""
        self.assertEqual(validasi_nominal(str(HARGA_MAKS), "Budget", BUDGET_MIN, HARGA_MAKS),
                         HARGA_MAKS)
        self.assertEqual(validasi_nominal(str(BUDGET_MIN), "Budget", BUDGET_MIN, HARGA_MAKS),
                         BUDGET_MIN)

    def test_harga_parfum_melewati_batas_ditolak(self):
        """Uji: harga parfum melewati batas ditolak."""
        with self.assertRaises(ValueError):
            validasi_parfum(data_contoh(harga_indomaret=HARGA_MAKS + 1))
        with self.assertRaises(ValueError):
            validasi_parfum(data_contoh(harga_alfamart=HARGA_MAKS + 1))

    def test_ukuran_melewati_batas_ditolak(self):
        """Uji: ukuran melewati batas ditolak."""
        with self.assertRaises(ValueError):
            validasi_parfum(data_contoh(ukuran_ml=UKURAN_MAKS + 1))


def dua_parfum():
    """A: murah di Alfamart, mahal di Indomaret. B: kebalikannya (selisih lebih kecil)."""
    a = Parfum.dari_dict(data_contoh(nama="A", harga_indomaret=50000, harga_alfamart=20000,
                                     alfamart="Tersedia"))
    b = Parfum.dari_dict(data_contoh(nama="B", harga_indomaret=40000, harga_alfamart=30000,
                                     alfamart="Tersedia"))
    return [a, b]


class TestHargaPerToko(unittest.TestCase):
    """Harga yang disaring dan diurutkan harus sesuai toko yang dipilih."""

    def test_harga_acuan(self):
        """Uji: harga acuan."""
        a = dua_parfum()[0]
        self.assertEqual(harga_acuan(a), 20000)                # termurah
        self.assertEqual(harga_acuan(a, "Indomaret"), 50000)   # harga toko pilihan

    def test_filter_harga_maks_tanpa_toko_memakai_termurah(self):
        """Uji: filter harga maks tanpa toko memakai termurah."""
        hasil = ParfumService(dua_parfum()).filter_parfum(harga_maks=35000)
        self.assertEqual([p.nama for p in hasil], ["A", "B"])

    def test_filter_harga_maks_memakai_harga_toko_pilihan(self):
        """Uji: filter harga maks memakai harga toko pilihan."""
        service = ParfumService(dua_parfum())
        self.assertEqual([p.nama for p in service.filter_parfum(harga_maks=45000, toko="Indomaret")],
                         ["B"])
        self.assertEqual([p.nama for p in service.filter_parfum(harga_maks=25000, toko="Alfamart")],
                         ["A"])

    def test_harga_toko_tidak_diketahui_tidak_lolos_filter_harga(self):
        """Uji: harga toko tidak diketahui tidak lolos filter harga."""
        p = Parfum.dari_dict(data_contoh(harga_indomaret=30000, harga_alfamart="",
                                         alfamart="Tersedia"))
        self.assertEqual(ParfumService([p]).filter_parfum(harga_maks=50000, toko="Alfamart"), [])

    def test_urut_harga_mengikuti_toko(self):
        """Uji: urut harga mengikuti toko."""
        daftar = dua_parfum()
        self.assertEqual([p.nama for p in urutkan(daftar, "harga")], ["A", "B"])
        self.assertEqual([p.nama for p in urutkan(daftar, "harga", toko="Indomaret")], ["B", "A"])

    def test_susun_tampilan_budget_dan_toko(self):
        """Uji: susun tampilan budget dan toko."""
        hasil = ParfumService(dua_parfum()).susun_tampilan(
            kolom_urut="harga", toko="Indomaret", harga_maks=60000)
        self.assertEqual([p.nama for p in hasil], ["B", "A"])


class TestDataAsli(unittest.TestCase):
    """Data yang dikirim bersama aplikasi harus bersih agar tidak memunculkan error."""

    def setUp(self):
        """Siapkan data uji sebelum setiap test dijalankan."""
        self.daftar, self.peringatan = PenyimpananCSV(
            os.path.join(RAIZ, "data", "parfum.csv")).muat()

    def test_dimuat_tanpa_peringatan(self):
        """Uji: dimuat tanpa peringatan."""
        self.assertEqual(self.peringatan, [])
        self.assertGreaterEqual(len(self.daftar), 50)

    def test_semua_harga_dalam_batas(self):
        """Uji: semua harga dalam batas."""
        for p in self.daftar:
            self.assertTrue(0 < p.harga <= HARGA_MAKS, p.nama)

    def test_tidak_ada_nama_ganda(self):
        """Uji: tidak ada nama ganda."""
        nama = [p.nama.lower() for p in self.daftar]
        self.assertEqual(len(nama), len(set(nama)))

    def test_status_tersedia_selalu_punya_harga(self):
        """Uji: status tersedia selalu punya harga."""
        for p in self.daftar:
            for toko in ("Indomaret", "Alfamart"):
                if p.status_toko(toko) == "Tersedia":
                    self.assertGreater(p.harga_di(toko), 0, f"{p.nama} di {toko}")


if __name__ == "__main__":
    unittest.main()
