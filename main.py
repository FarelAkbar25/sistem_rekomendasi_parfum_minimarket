"""Titik masuk Sistem Rekomendasi Parfum Minimarket. Jalankan dengan: python main.py"""

import os             # library bawaan untuk menyusun path file
import tkinter as tk  # library GUI bawaan Python

from parfum_app.services import ParfumService  # logika pencarian, pengurutan, filter, rekomendasi
from parfum_app.storage import PenyimpananCSV  # class PenyimpananCSV (baca/tulis file)
from parfum_app.ui import ParfumApp  # class ParfumApp (antarmuka Tkinter)

# Lokasi file data relatif terhadap main.py, agar jalan dari folder mana pun.
FILE_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "parfum.csv")


def main():
    """Muat data dari CSV, lalu tampilkan jendela aplikasi."""
    penyimpanan = PenyimpananCSV(FILE_DATA)
    daftar, peringatan = penyimpanan.muat()

    root = tk.Tk()
    ParfumApp(root, ParfumService(daftar), penyimpanan, peringatan)
    root.mainloop()


if __name__ == "__main__":
    main()
