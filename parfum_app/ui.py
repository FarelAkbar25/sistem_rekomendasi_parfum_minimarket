"""Modul ui: antarmuka Tkinter (sidebar pilihan aroma + tabel parfum)."""

import tkinter as tk
from tkinter import ttk, messagebox

from .services import status_stok


def format_rupiah(angka):
    """Format angka menjadi teks rupiah, mis. 25000 -> 'Rp 25.000'."""
    return "Rp " + f"{angka:,}".replace(",", ".")


class ParfumApp:
    """Jendela utama: sidebar di kiri untuk memilih aroma, tabel hasil di kanan."""

    def __init__(self, root, service, peringatan=None):
        """Bangun seluruh tampilan.

        Args:
            root: jendela utama Tk.
            service: objek ParfumService yang menyediakan data dan logika.
            peringatan: daftar pesan masalah saat memuat data (opsional).
        """
        self.root = root
        self.service = service
        self._tampil = []  # parfum yang sedang tampil di tabel
        self.var_aroma = tk.StringVar(value="Semua")

        root.title("Sistem Rekomendasi Parfum Minimarket")
        root.geometry("1050x580")
        root.minsize(850, 460)
        root.columnconfigure(1, weight=1)
        root.rowconfigure(0, weight=1)

        self._bangun_sidebar()
        self._bangun_konten()
        self.perbarui_tabel()

        if peringatan:
            messagebox.showwarning("Peringatan data", "\n".join(peringatan[:5]))

    def _bangun_sidebar(self):
        """Sidebar kiri: pilihan aroma berupa radio button."""
        sidebar = ttk.Frame(self.root, padding=14)
        sidebar.grid(row=0, column=0, sticky="ns")

        ttk.Label(sidebar, text="Pilih Aroma",
                  font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(0, 8))

        for aroma in ["Semua"] + self.service.daftar_aroma():
            ttk.Radiobutton(sidebar, text=aroma, value=aroma,
                            variable=self.var_aroma,
                            command=self.perbarui_tabel).pack(anchor="w", pady=2)

    def _bangun_konten(self):
        """Area kanan: tabel parfum, kotak deskripsi, dan status bar."""
        konten = ttk.Frame(self.root, padding=(0, 14, 14, 14))
        konten.grid(row=0, column=1, sticky="nsew")
        konten.columnconfigure(0, weight=1)
        konten.rowconfigure(0, weight=1)

        kolom = ("nama", "merek", "aroma", "harga", "tahun", "indomaret", "alfamart")
        judul = ("Nama", "Merek", "Aroma", "Harga", "Tahun", "Indomaret", "Alfamart")
        lebar = (190, 110, 80, 90, 60, 120, 120)

        self.tabel = ttk.Treeview(konten, columns=kolom, show="headings")
        for k, j, w in zip(kolom, judul, lebar):
            self.tabel.heading(k, text=j)
            self.tabel.column(k, width=w, anchor="w")
        self.tabel.grid(row=0, column=0, sticky="nsew")
        self.tabel.bind("<<TreeviewSelect>>", self.tampilkan_detail)

        gulir = ttk.Scrollbar(konten, orient="vertical", command=self.tabel.yview)
        gulir.grid(row=0, column=1, sticky="ns")
        self.tabel.configure(yscrollcommand=gulir.set)

        self.var_detail = tk.StringVar(value="Pilih satu parfum untuk melihat deskripsi aroma.")
        ttk.Label(konten, textvariable=self.var_detail, wraplength=700,
                  justify="left").grid(row=1, column=0, columnspan=2,
                                       sticky="w", pady=(10, 0))

        self.var_status = tk.StringVar()
        ttk.Label(konten, textvariable=self.var_status,
                  foreground="gray").grid(row=2, column=0, columnspan=2,
                                          sticky="w", pady=(6, 0))

    def perbarui_tabel(self):
        """Isi ulang tabel sesuai aroma yang dipilih di sidebar."""
        self._tampil = self.service.filter_aroma(self.var_aroma.get())
        self.tabel.delete(*self.tabel.get_children())

        for i, p in enumerate(self._tampil):
            self.tabel.insert("", "end", iid=str(i), values=(
                p.nama, p.merek, p.kategori_aroma, format_rupiah(p.harga),
                p.tahun_masuk,
                f"{status_stok(p.stok_indomaret)} ({p.stok_indomaret})",
                f"{status_stok(p.stok_alfamart)} ({p.stok_alfamart})",
            ))

        self.var_status.set(f"Menampilkan {len(self._tampil)} parfum "
                            f"(data stok bersifat simulasi)")
        self.var_detail.set("Pilih satu parfum untuk melihat deskripsi aroma.")

    def tampilkan_detail(self, _event=None):
        """Tampilkan deskripsi aroma dan toko dengan stok terbanyak untuk baris terpilih."""
        pilihan = self.tabel.selection()
        if not pilihan:
            return
        p = self._tampil[int(pilihan[0])]
        toko = self.service.toko_stok_terbanyak(p)
        info_toko = "stok sama di kedua toko" if toko == "Sama" else f"stok lebih banyak di {toko}"
        self.var_detail.set(f"{p.nama} ({p.ukuran_ml} ml): {p.deskripsi_aroma} | {info_toko}")
