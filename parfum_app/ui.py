"""Modul ui: antarmuka Tkinter (kolom pencarian, dropdown aroma, tabel parfum).

UI hanya mengatur tampilan. Semua logika pencarian dan pengurutan ada di
services.py agar bisa diuji terpisah.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from .services import status_stok


def format_rupiah(angka):
    """Format angka menjadi teks rupiah, mis. 25000 -> 'Rp 25.000'."""
    return "Rp " + f"{angka:,}".replace(",", ".")


class ParfumApp:
    """Jendela utama: bilah pencarian di atas, tabel hasil di bawahnya."""

    # (id kolom, judul, lebar). Id kolom sama dengan kunci di services.KUNCI_URUT.
    KOLOM = (
        ("nama", "Nama", 190),
        ("merek", "Merek", 110),
        ("aroma", "Aroma", 80),
        ("harga", "Harga", 90),
        ("tahun", "Tahun", 60),
        ("indomaret", "Indomaret", 120),
        ("alfamart", "Alfamart", 120),
    )

    def __init__(self, root, service, peringatan=None):
        """Bangun seluruh tampilan.

        Args:
            root: jendela utama Tk.
            service: objek ParfumService yang menyediakan data dan logika.
            peringatan: daftar pesan masalah saat memuat data (opsional).
        """
        self.root = root
        self.service = service
        self._tampil = []          # parfum yang sedang tampil di tabel
        self._kolom_urut = None    # id kolom yang sedang dipakai mengurutkan
        self._menurun = False      # arah pengurutan

        self.var_cari = tk.StringVar()
        self.var_aroma = tk.StringVar(value="Semua")

        root.title("Sistem Rekomendasi Parfum Minimarket")
        root.geometry("1050x580")
        root.minsize(850, 460)
        root.columnconfigure(0, weight=1)
        root.rowconfigure(1, weight=1)

        self._bangun_bilah_cari()
        self._bangun_tabel()
        self._bangun_info()
        self.perbarui_tabel()

        # Pencarian langsung berjalan setiap kali teks di kolom cari berubah.
        self.var_cari.trace_add("write", lambda *_: self.perbarui_tabel())

        if peringatan:
            messagebox.showwarning("Peringatan data", "\n".join(peringatan[:5]))

    def _bangun_bilah_cari(self):
        """Bilah atas: kolom pencarian, dropdown aroma, dan tombol reset."""
        bilah = ttk.Frame(self.root, padding=(14, 14, 14, 6))
        bilah.grid(row=0, column=0, sticky="ew")
        bilah.columnconfigure(1, weight=1)

        ttk.Label(bilah, text="Cari:").grid(row=0, column=0, padx=(0, 6))
        ttk.Entry(bilah, textvariable=self.var_cari).grid(row=0, column=1, sticky="ew")

        ttk.Label(bilah, text="Aroma:").grid(row=0, column=2, padx=(14, 6))
        dropdown = ttk.Combobox(bilah, textvariable=self.var_aroma, state="readonly",
                                values=["Semua"] + self.service.daftar_aroma(), width=14)
        dropdown.grid(row=0, column=3)
        dropdown.bind("<<ComboboxSelected>>", lambda _e: self.perbarui_tabel())

        ttk.Button(bilah, text="Reset", command=self.reset).grid(row=0, column=4, padx=(14, 0))

    def _bangun_tabel(self):
        """Tabel parfum dengan scrollbar; klik judul kolom untuk mengurutkan."""
        area = ttk.Frame(self.root, padding=(14, 0, 14, 0))
        area.grid(row=1, column=0, sticky="nsew")
        area.columnconfigure(0, weight=1)
        area.rowconfigure(0, weight=1)

        self.tabel = ttk.Treeview(area, columns=[k[0] for k in self.KOLOM], show="headings")
        for id_kolom, judul, lebar in self.KOLOM:
            self.tabel.heading(id_kolom, text=judul,
                               command=lambda k=id_kolom: self.urutkan_kolom(k))
            self.tabel.column(id_kolom, width=lebar, anchor="w")
        self.tabel.grid(row=0, column=0, sticky="nsew")
        self.tabel.bind("<<TreeviewSelect>>", self.tampilkan_detail)

        gulir = ttk.Scrollbar(area, orient="vertical", command=self.tabel.yview)
        gulir.grid(row=0, column=1, sticky="ns")
        self.tabel.configure(yscrollcommand=gulir.set)

    def _bangun_info(self):
        """Bagian bawah: deskripsi parfum terpilih dan status jumlah data."""
        info = ttk.Frame(self.root, padding=(14, 8, 14, 12))
        info.grid(row=2, column=0, sticky="ew")

        self.var_detail = tk.StringVar()
        ttk.Label(info, textvariable=self.var_detail, wraplength=900,
                  justify="left").pack(anchor="w")

        self.var_status = tk.StringVar()
        ttk.Label(info, textvariable=self.var_status,
                  foreground="gray").pack(anchor="w", pady=(6, 0))

    def perbarui_tabel(self):
        """Isi ulang tabel sesuai kata kunci, aroma, dan urutan yang aktif."""
        self._tampil = self.service.susun_tampilan(
            kata_kunci=self.var_cari.get(),
            aroma=self.var_aroma.get(),
            kolom_urut=self._kolom_urut,
            menurun=self._menurun,
        )
        self.tabel.delete(*self.tabel.get_children())

        for i, p in enumerate(self._tampil):
            self.tabel.insert("", "end", iid=str(i), values=(
                p.nama, p.merek, p.kategori_aroma, format_rupiah(p.harga),
                p.tahun_masuk,
                f"{status_stok(p.stok_indomaret)} ({p.stok_indomaret})",
                f"{status_stok(p.stok_alfamart)} ({p.stok_alfamart})",
            ))

        total = len(self.service.daftar)
        self.var_status.set(f"Menampilkan {len(self._tampil)} dari {total} parfum "
                            f"(data stok bersifat simulasi)")
        if self._tampil:
            self.var_detail.set("Pilih satu parfum untuk melihat deskripsi aroma.")
        else:
            self.var_detail.set("Tidak ada parfum yang cocok. Coba kata kunci atau aroma lain.")
        self._perbarui_judul_kolom()

    def urutkan_kolom(self, id_kolom):
        """Urutkan berdasarkan kolom yang diklik; klik lagi untuk membalik arah."""
        if self._kolom_urut == id_kolom:
            self._menurun = not self._menurun
        else:
            self._kolom_urut = id_kolom
            self._menurun = False
        self.perbarui_tabel()

    def _perbarui_judul_kolom(self):
        """Tambahkan penanda panah pada judul kolom yang sedang dipakai mengurutkan."""
        for id_kolom, judul, _lebar in self.KOLOM:
            if id_kolom == self._kolom_urut:
                judul += " ▼" if self._menurun else " ▲"
            self.tabel.heading(id_kolom, text=judul)

    def reset(self):
        """Kosongkan pencarian, kembalikan aroma ke 'Semua', dan hapus pengurutan."""
        self._kolom_urut = None
        self._menurun = False
        self.var_aroma.set("Semua")
        self.var_cari.set("")  # memicu perbarui_tabel lewat trace
        self.perbarui_tabel()

    def tampilkan_detail(self, _event=None):
        """Tampilkan deskripsi aroma dan toko dengan stok terbanyak untuk baris terpilih."""
        pilihan = self.tabel.selection()
        if not pilihan:
            return
        p = self._tampil[int(pilihan[0])]
        toko = self.service.toko_stok_terbanyak(p)
        info_toko = "stok sama di kedua toko" if toko == "Sama" else f"stok lebih banyak di {toko}"
        self.var_detail.set(f"{p.nama} ({p.ukuran_ml} ml): {p.deskripsi_aroma} | {info_toko}")
