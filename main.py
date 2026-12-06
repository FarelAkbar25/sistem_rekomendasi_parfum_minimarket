"""Titik masuk Sistem Rekomendasi Parfum Minimarket. Jalankan: python main.py."""
import os  # library bawaan untuk menyusun path file data
import customtkinter as ctk  # library pihak ketiga: widget Tkinter bergaya modern
from parfum_app.services import ParfumService  # logika data (cari, urut, filter, rekomendasi)
from parfum_app.storage import PenyimpananCSV  # baca/tulis file CSV
from parfum_app.ui import ParfumApp  # antarmuka aplikasi

FILE_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "parfum.csv")


def main():
    """Muat data CSV dan jalankan aplikasi desktop."""
    penyimpanan = PenyimpananCSV(FILE_DATA)
    daftar, peringatan = penyimpanan.muat()
    root = ctk.CTk()
    ParfumApp(root, ParfumService(daftar), penyimpanan, peringatan)
    root.mainloop()


if __name__ == "__main__":
    main()
