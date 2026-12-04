"""Modul storage: baca/tulis data parfum ke file CSV secara permanen.

Seluruh operasi file memakai context manager `with open()`.
"""

import csv  # library bawaan Python untuk membaca/menulis file CSV
import os   # library bawaan Python untuk cek keberadaan file dan membuat folder

from .models import Parfum  # class Parfum (data satu produk)


class PenyimpananCSV:
    """Mengelola penyimpanan daftar Parfum ke satu file CSV."""

    def __init__(self, path):
        """Simpan lokasi file CSV yang akan dipakai."""
        self.path = path

    def _pemisah(self):
        """Deteksi pemisah kolom dari baris header: ';' (Excel Indonesia) atau ','."""
        try:
            with open(self.path, "r", newline="", encoding="utf-8-sig") as berkas:
                header = berkas.readline()
        except OSError:
            return ","
        return ";" if ";" in header and "," not in header else ","

    def muat(self):
        """Baca semua parfum dari CSV (mode 'r').

        Tidak melempar error ke UI. Masalah dikumpulkan sebagai daftar peringatan:
        file hilang, baris rusak, atau file tidak terbaca.

        Returns:
            tuple: (daftar_parfum, daftar_peringatan)
        """
        daftar, peringatan = [], []
        try:
            pemisah = self._pemisah()
            # utf-8-sig membuang tanda BOM yang kadang ditambahkan Excel.
            with open(self.path, "r", newline="", encoding="utf-8-sig") as berkas:
                pembaca = csv.DictReader(berkas, delimiter=pemisah)
                # Baris 1 adalah header, jadi data mulai dari baris 2.
                for no_baris, baris in enumerate(pembaca, start=2):
                    try:
                        daftar.append(Parfum.dari_dict(baris))
                    except ValueError as err:
                        peringatan.append(f"Baris {no_baris} dilewati: {err}")
        except FileNotFoundError:
            peringatan.append(f"File data tidak ditemukan: {self.path}")
        except (csv.Error, UnicodeDecodeError, OSError) as err:
            peringatan.append(f"File data tidak bisa dibaca: {err}")
        return daftar, peringatan

    def simpan(self, daftar):
        """Tulis ulang seluruh daftar Parfum ke CSV (mode 'w')."""
        folder = os.path.dirname(self.path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(self.path, "w", newline="", encoding="utf-8") as berkas:
            penulis = csv.DictWriter(berkas, fieldnames=Parfum.KOLOM)
            penulis.writeheader()
            for parfum in daftar:
                penulis.writerow(parfum.ke_dict())

    def tambah(self, parfum):
        """Tambahkan satu parfum di akhir file (mode 'a').

        Header ditulis otomatis jika file belum ada atau masih kosong.
        """
        sudah_ada = os.path.exists(self.path) and os.path.getsize(self.path) > 0
        pemisah = self._pemisah() if sudah_ada else ","
        with open(self.path, "a", newline="", encoding="utf-8") as berkas:
            penulis = csv.DictWriter(berkas, fieldnames=Parfum.KOLOM, delimiter=pemisah)
            if not sudah_ada:
                penulis.writeheader()
            penulis.writerow(parfum.ke_dict())
