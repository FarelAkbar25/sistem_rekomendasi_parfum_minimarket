"""UI modern Perfume Finder berbasis CustomTkinter.

Lapisan UI saja yang diperbarui. Algoritma pencarian, filter, sorting,
rekomendasi, validasi, model, dan penyimpanan tetap menggunakan modul lama.
"""
import tkinter as tk  # library GUI bawaan Python (StringVar, TclError)
import re  # library bawaan: regular expression untuk mengenali pencarian berupa nominal
from collections import Counter  # library bawaan: menghitung jumlah parfum per kategori aroma
from tkinter import ttk, messagebox  # ttk: tabel Treeview dan scrollbar; messagebox: kotak pesan
import customtkinter as ctk  # library pihak ketiga: widget Tkinter bergaya modern (pip install customtkinter)

from .models import Parfum  # class data satu parfum
from .services import harga_acuan, rata_rata  # harga pembanding per toko dan rata-rata (*args)
from .validasi import (  # konstanta batas/daftar nilai sah dan fungsi validasi_nominal
    BUDGET_MIN, GENDER_VALID, HARGA_MAKS, STATUS_DEFAULT, STATUS_VALID,
    validasi_nominal,
)

NAVY = "#142B4A"
NAVY_LIGHT = "#203F68"
BLUE = "#3478F6"
BG = "#F3F6FB"
WHITE = "#FFFFFF"
TEXT = "#1D2939"
MUTED = "#667085"
BORDER = "#E4EAF2"
GREEN = "#E3F5EA"
YELLOW = "#FFF2D6"
RED = "#FCE8E8"


def rupiah(nilai):
    """Format angka menjadi teks rupiah, mis. 25000 -> 'Rp 25.000'."""
    return "Rp " + f"{int(nilai):,}".replace(",", ".")


def teks_toko(status, harga):
    """Gabungkan status dan harga untuk sel tabel, mis. 'Tersedia (Rp 24.900)'."""
    return f"{status} ({rupiah(harga)})" if harga else status


class TabelParfum:
    """Panel tabel parfum (Treeview + keterangan) yang dipakai ulang oleh halaman Katalog dan Rekomendasi."""

    def __init__(self, induk, kolom, saat_urut):
        """Bangun tabel di dalam frame halaman `induk` (grid baris 1 untuk tabel, baris 2 untuk keterangan).

        Args:
            induk: frame halaman tempat tabel diletakkan.
            kolom: daftar (id, judul, lebar) kolom yang ditampilkan.
            saat_urut: fungsi yang dipanggil dengan id kolom ketika judul kolom diklik.
        """
        self.kolom = kolom
        self.parfums = []  # parfum yang sedang tampil, urutannya sama dengan baris tabel
        panel = ctk.CTkFrame(induk, fg_color=WHITE, corner_radius=12,
                             border_width=1, border_color=BORDER)
        panel.grid(row=1, column=0, sticky="nsew")
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(0, weight=1)
        self.table = ttk.Treeview(panel, columns=[k[0] for k in kolom], show="headings")
        for key, judul, lebar in kolom:
            self.table.heading(key, text=judul,
                               command=lambda k=key: saat_urut(k) if k != "skor" else None)
            self.table.column(key, width=lebar, minwidth=45, anchor="w")
        self.table.tag_configure("both", background=GREEN)
        self.table.tag_configure("one", background=YELLOW)
        self.table.tag_configure("none", background=RED)
        self.table.grid(row=0, column=0, sticky="nsew", padx=(9, 0), pady=9)
        self.table.bind("<<TreeviewSelect>>", self.tampilkan_detail)
        sy = ttk.Scrollbar(panel, orient="vertical", command=self.table.yview)
        sy.grid(row=0, column=1, sticky="ns", padx=(0, 8), pady=9)
        self.table.configure(yscrollcommand=sy.set)
        sx = ttk.Scrollbar(panel, orient="horizontal", command=self.table.xview)
        sx.grid(row=1, column=0, sticky="ew", padx=9, pady=(0, 8))
        self.table.configure(xscrollcommand=sx.set)

        self.detail_var = tk.StringVar(value="Pilih satu parfum untuk melihat detail.")
        self.status_var = tk.StringVar()
        foot = ctk.CTkFrame(induk, fg_color="transparent")
        foot.grid(row=2, column=0, sticky="ew", pady=(7, 0))
        legenda = ctk.CTkFrame(foot, fg_color="transparent")
        legenda.pack(anchor="w")
        for warna, teks in ((GREEN, "tersedia di kedua toko"), (YELLOW, "hanya satu toko"),
                            (RED, "tidak tersedia di toko mana pun")):
            ctk.CTkFrame(legenda, width=14, height=14, corner_radius=3, fg_color=warna,
                         border_width=1, border_color="#C9D3E0").pack(side="left", padx=(0, 5))
            ctk.CTkLabel(legenda, text=teks, text_color=MUTED,
                         font=ctk.CTkFont(size=10)).pack(side="left", padx=(0, 16))
        ctk.CTkLabel(foot, textvariable=self.detail_var, text_color=TEXT,
                     font=ctk.CTkFont(size=10), wraplength=1100,
                     justify="left").pack(anchor="w", pady=(5, 2))
        ctk.CTkLabel(foot, textvariable=self.status_var, text_color=MUTED,
                     font=ctk.CTkFont(size=9)).pack(anchor="w")

    def isi(self, parfums, skors, toko, kolom_urut, menurun, teks_kosong):
        """Isi ulang tabel dengan `parfums` (beserta `skors` tiap baris) lalu perbarui judul kolom.

        Args:
            toko: 'Semua', 'Indomaret', atau 'Alfamart'; menentukan harga yang ditampilkan.
            kolom_urut: id kolom yang sedang diurutkan (None jika tidak ada); diberi panah.
            menurun: True jika urutan besar ke kecil.
            teks_kosong: pesan yang ditampilkan bila tidak ada hasil.
        """
        self.parfums = list(parfums)
        self.table.delete(*self.table.get_children())
        acuan = None if toko == "Semua" else toko
        for idx, (p, skor) in enumerate(zip(self.parfums, skors)):
            tersedia = sum(p.tersedia_di(t) for t in ("Indomaret", "Alfamart"))
            tag = "both" if tersedia == 2 else "one" if tersedia == 1 else "none"
            harga = harga_acuan(p, acuan)
            nilai = {
                "nama": p.nama, "merek": p.merek, "jenis": p.jenis, "aroma": p.aroma or "-",
                "gender": p.gender or "-", "ukuran": p.ukuran_ml or "-",
                "indomaret": teks_toko(p.indomaret, p.harga_indomaret),
                "alfamart": teks_toko(p.alfamart, p.harga_alfamart),
                "harga": rupiah(harga) if harga else "-",
                "skor": skor if skor is not None else "-",
            }
            self.table.insert("", "end", iid=str(idx), tags=(tag,),
                              values=[nilai[key] for key, _judul, _lebar in self.kolom])
        self.detail_var.set("Pilih satu parfum untuk melihat detail." if self.parfums
                            else teks_kosong)
        for key, judul, _lebar in self.kolom:
            if key == "harga":
                judul = f"Harga {toko}" if toko != "Semua" else "Termurah"
            if key == kolom_urut:
                judul += " ▼" if menurun else " ▲"
            self.table.heading(key, text=judul)

    def tampilkan_detail(self, _event=None):
        """Tampilkan detail parfum pada baris yang dipilih."""
        selected = self.table.selection()
        if not selected:
            return
        p = self.parfums[int(selected[0])]
        self.detail_var.set(
            f"{p.nama}  •  {p.merek}  •  {p.jenis}  •  Aroma: {p.catatan_aroma or p.aroma or '-'}"
            f"  •  Indomaret: {p.indomaret}  •  Alfamart: {p.alfamart}"
            f"  •  Sumber: {p.sumber or '-'}"
        )


class ParfumApp:
    """Jendela utama aplikasi rekomendasi parfum."""

    COLUMNS = [
        ("nama", "Nama parfum", 210), ("merek", "Merek", 105),
        ("jenis", "Jenis", 125), ("aroma", "Aroma", 95),
        ("gender", "Gender", 75), ("ukuran", "ml", 50),
        ("indomaret", "Indomaret", 145), ("alfamart", "Alfamart", 145),
        ("harga", "Harga", 100), ("skor", "Skor", 55),
    ]
    CATALOG_COLUMNS = [c for c in COLUMNS if c[0] != "skor"]  # Katalog tidak punya kolom skor

    def __init__(self, root, service, penyimpanan=None, peringatan=None):
        """Bangun jendela utama (sidebar, header, ringkasan, katalog, dashboard) dari ParfumService dan PenyimpananCSV."""
        self.root = root
        self.service = service
        self.penyimpanan = penyimpanan
        self.recommendation_mode = False
        self.recommendation_results = []
        self.sort_column = None      # pengurutan halaman Rekomendasi
        self.sort_desc = False
        self.cat_sort_column = None  # pengurutan halaman Katalog
        self.cat_sort_desc = False

        self.cat_search_var = tk.StringVar()  # kolom cari halaman Katalog
        self.search_var = tk.StringVar()      # kolom cari halaman Rekomendasi
        self.aroma_var = tk.StringVar(value="Semua")
        self.gender_var = tk.StringVar(value="Semua")
        self.store_var = tk.StringVar(value="Semua")
        self.budget_var = tk.StringVar()

        root.title("Perfume Finder | Sistem Rekomendasi Parfum Minimarket")
        root.geometry("1280x720")
        root.minsize(1100, 640)
        root.after(100, self._maksimalkan)
        root.configure(fg_color=BG)
        root.grid_columnconfigure(1, weight=1)
        root.grid_rowconfigure(0, weight=1)

        self._setup_style()
        self._build_sidebar()
        self.main = ctk.CTkFrame(root, fg_color=BG, corner_radius=0)
        self.main.grid(row=0, column=1, sticky="nsew")
        self.main.grid_columnconfigure(0, weight=1)
        self.main.grid_rowconfigure(2, weight=1)
        self._build_header()
        self._build_summary()
        self._build_content()
        self.cat_search_var.trace_add("write", lambda *_: self.refresh_catalog())
        self.search_var.trace_add("write", lambda *_: self._on_filter_change())
        self.budget_var.trace_add("write", lambda *_: self._on_filter_change())
        self.refresh_catalog()
        self.refresh_recommendation()
        self.show_dashboard()
        if peringatan:
            messagebox.showwarning("Peringatan data", "\n".join(peringatan[:8]), parent=root)

    def _maksimalkan(self):
        """Maksimalkan jendela (Windows) agar seluruh isi terlihat; diabaikan jika tidak didukung."""
        try:
            self.root.state("zoomed")
        except tk.TclError:
            pass  # sistem operasi tidak mendukung: biarkan ukuran bawaan

    def _setup_style(self):
        """Atur tema CustomTkinter dan gaya tabel (Treeview)."""
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", rowheight=34, font=("Segoe UI", 10),
                        background=WHITE, fieldbackground=WHITE,
                        foreground=TEXT, borderwidth=0)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                        background="#EAF0F8", foreground=NAVY,
                        padding=(8, 10), relief="flat")
        style.map("Treeview", background=[("selected", "#DCEAFE")],
                  foreground=[("selected", NAVY)])

    def _build_sidebar(self):
        """Bangun sidebar navigasi: Dashboard, Katalog, Rekomendasi, dan Tambah parfum."""
        self.sidebar = ctk.CTkFrame(self.root, width=235, fg_color=NAVY, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        ctk.CTkLabel(self.sidebar, text="✦  PERFUME FINDER", text_color=WHITE,
                     font=ctk.CTkFont(size=19, weight="bold")).pack(anchor="w", padx=20, pady=(30, 2))
        ctk.CTkLabel(self.sidebar, text="SMART FRAGRANCE SYSTEM", text_color="#AFC6E8",
                     font=ctk.CTkFont(size=9, weight="bold")).pack(anchor="w", padx=23, pady=(0, 30))
        self._nav("▦   Dashboard", self.show_dashboard)
        self._nav("⌕   Katalog parfum", self.show_catalog)
        self._nav("✧   Rekomendasi", self.show_recommendation)
        self._nav("＋   Tambah parfum", self.open_add_form)
        ctk.CTkFrame(self.sidebar, height=1, fg_color="#38516F").pack(fill="x", padx=18, pady=22)
        ctk.CTkLabel(self.sidebar, text="SUMBER DATA", text_color="#AFC6E8",
                     font=ctk.CTkFont(size=9, weight="bold")).pack(anchor="w", padx=22)
        ctk.CTkLabel(self.sidebar, text="Observasi produk parfum\nIndomaret & Alfamart",
                     text_color="#D5DFEC", justify="left",
                     font=ctk.CTkFont(size=11)).pack(anchor="w", padx=22, pady=8)
        ctk.CTkLabel(self.sidebar, text="Desktop application  •  v1.0",
                     text_color="#9EB0C7", font=ctk.CTkFont(size=9)).pack(
                         side="bottom", anchor="w", padx=20, pady=20)

    def _nav(self, text, command):
        """Buat satu tombol menu di sidebar yang memanggil `command` saat diklik."""
        ctk.CTkButton(self.sidebar, text=text, command=command, anchor="w",
                      height=43, corner_radius=9, fg_color="transparent",
                      hover_color=NAVY_LIGHT, text_color="#F0F4FA",
                      font=ctk.CTkFont(size=12)).pack(fill="x", padx=12, pady=3)

    def _build_header(self):
        """Bangun bilah judul di bagian atas halaman."""
        bar = ctk.CTkFrame(self.main, fg_color=WHITE, corner_radius=0, height=82)
        bar.grid(row=0, column=0, sticky="ew")
        bar.grid_propagate(False)
        ctk.CTkLabel(bar, text="Sistem Rekomendasi Parfum Minimarket",
                     text_color=NAVY, font=ctk.CTkFont(size=22, weight="bold")).pack(
                         side="left", padx=26, pady=23)
        ctk.CTkLabel(bar, text="●  DATA OBSERVASI", text_color="#16834A",
                     font=ctk.CTkFont(size=10, weight="bold")).pack(side="right", padx=25)

    def _build_summary(self):
        """Bangun empat kartu ringkasan: total produk, jumlah per toko, dan rata-rata harga."""
        self.summary = ctk.CTkFrame(self.main, fg_color="transparent")
        self.summary.grid(row=1, column=0, sticky="ew", padx=20, pady=(16, 2))
        self.summary.grid_columnconfigure((0, 1, 2, 3), weight=1)
        self.stat_values = []
        data = [
            ("TOTAL PRODUK", lambda: str(len(self.service.daftar))),
            ("INDOMARET", lambda: str(sum(p.tersedia_di("Indomaret") for p in self.service.daftar))),
            ("ALFAMART", lambda: str(sum(p.tersedia_di("Alfamart") for p in self.service.daftar))),
            ("RATA-RATA HARGA", self._average_price),
        ]
        for col, (label, getter) in enumerate(data):
            card = ctk.CTkFrame(self.summary, fg_color=WHITE, corner_radius=12,
                                border_width=1, border_color=BORDER)
            card.grid(row=0, column=col, sticky="ew", padx=5, pady=4)
            ctk.CTkLabel(card, text=label, text_color=MUTED,
                         font=ctk.CTkFont(size=9, weight="bold")).pack(anchor="w", padx=14, pady=(12, 2))
            value = ctk.CTkLabel(card, text=getter(), text_color=NAVY,
                                 font=ctk.CTkFont(size=21, weight="bold"))
            value.pack(anchor="w", padx=14, pady=(0, 12))
            self.stat_values.append((value, getter))

    def _average_price(self):
        """Hitung rata-rata harga termurah semua parfum (memakai rata_rata dengan *args)."""
        prices = [harga_acuan(p) for p in self.service.daftar if harga_acuan(p) > 0]
        return rupiah(rata_rata(*prices)) if prices else "-"

    def _build_content(self):
        """Bangun tiga halaman terpisah: Katalog (cari + daftar), Rekomendasi (filter + skor), dan Dashboard."""
        self.catalog_page = self._new_page()
        self._build_catalog_search()
        self.catalog_table = TabelParfum(self.catalog_page, self.CATALOG_COLUMNS, self.sort_catalog)

        self.recommendation_page = self._new_page()
        self._build_filters()
        self.rec_table = TabelParfum(self.recommendation_page, self.COLUMNS, self.sort_by)

        self.dashboard_page = ctk.CTkFrame(self.main, fg_color=BG, corner_radius=0)
        self.dashboard_page.grid(row=2, column=0, sticky="nsew", padx=24, pady=22)
        self.dashboard_page.grid_columnconfigure((0, 1), weight=1)
        hero = ctk.CTkFrame(self.dashboard_page, fg_color=NAVY, corner_radius=16)
        hero.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 16))
        ctk.CTkLabel(hero, text="Temukan parfum yang cocok untukmu",
                     text_color=WHITE, font=ctk.CTkFont(size=25, weight="bold")
                     ).pack(anchor="w", padx=24, pady=(22, 5))
        ctk.CTkLabel(hero,
                     text="Jelajahi produk, bandingkan harga, dan temukan rekomendasi berdasarkan "
                          "preferensimu. Pilih menu di sebelah kiri untuk memulai.",
                     text_color="#D5E2F2", font=ctk.CTkFont(size=12)
                     ).pack(anchor="w", padx=24, pady=(0, 24))

        # Dua grafik batang (visualisasi data); navigasi cukup lewat sidebar agar tidak ganda.
        self.charts = ctk.CTkFrame(self.dashboard_page, fg_color=BG, corner_radius=0)
        self.charts.grid(row=1, column=0, columnspan=2, sticky="nsew")
        self.charts.grid_columnconfigure((0, 1), weight=1)
        self._render_charts()
        info = ctk.CTkFrame(self.dashboard_page, fg_color=WHITE, corner_radius=12,
                            border_width=1, border_color=BORDER)
        info.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(14, 0))
        ctk.CTkLabel(info, text="Tentang data", text_color=NAVY,
                     font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=18, pady=(14, 4))
        ctk.CTkLabel(info,
                     text="Dataset berisi produk parfum hasil observasi Indomaret dan Alfamart. "
                          "Harga dan ketersediaan merupakan data observasi, bukan data real-time.",
                     text_color=MUTED, wraplength=950, justify="left",
                     font=ctk.CTkFont(size=11)).pack(anchor="w", padx=18, pady=(0, 16))
        self.catalog_page.grid_remove()
        self.recommendation_page.grid_remove()

    def _new_page(self):
        """Buat frame halaman dengan satu kolom lebar dan baris tabel yang melar."""
        page = ctk.CTkFrame(self.main, fg_color=BG, corner_radius=0)
        page.grid(row=2, column=0, sticky="nsew", padx=20, pady=(7, 15))
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(1, weight=1)
        return page

    def _build_catalog_search(self):
        """Bangun panel pencarian halaman Katalog: satu kolom cari dan tombol Reset."""
        panel = ctk.CTkFrame(self.catalog_page, fg_color=WHITE, corner_radius=12,
                             border_width=1, border_color=BORDER)
        panel.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        panel.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(panel, text="Cari parfum", text_color=TEXT,
                     font=ctk.CTkFont(size=10, weight="bold")).grid(
                         row=0, column=0, padx=(14, 8), pady=14, sticky="w")
        ctk.CTkEntry(panel, textvariable=self.cat_search_var, height=36,
                     placeholder_text="Nama, merek, jenis, aroma, atau harga (mis. 25000)..."
                     ).grid(row=0, column=1, padx=(0, 10), pady=14, sticky="ew")
        ctk.CTkButton(panel, text="Reset", command=self.reset_catalog, width=90, height=36,
                      fg_color="#E8EEF6", hover_color="#D8E2EF", text_color=NAVY).grid(
                          row=0, column=2, padx=(0, 14), pady=14)

    def _chart_data(self):
        """Hitung data grafik Dashboard: jumlah parfum per aroma dan per kondisi ketersediaan toko."""
        daftar = self.service.daftar
        per_aroma = Counter(p.aroma for p in daftar if p.aroma)
        aroma = sorted(per_aroma.items(), key=lambda item: (-item[1], item[0]))
        ada = [(p.tersedia_di("Indomaret"), p.tersedia_di("Alfamart")) for p in daftar]
        toko = [
            ("Ada di kedua toko", sum(1 for indo, alfa in ada if indo and alfa)),
            ("Hanya di Indomaret", sum(1 for indo, alfa in ada if indo and not alfa)),
            ("Hanya di Alfamart", sum(1 for indo, alfa in ada if alfa and not indo)),
            ("Tidak tersedia", sum(1 for indo, alfa in ada if not indo and not alfa)),
        ]
        return aroma, toko

    def _render_charts(self):
        """Gambar ulang dua kartu grafik batang di Dashboard (dipanggil saat halaman dibuka)."""
        for widget in self.charts.winfo_children():
            widget.destroy()
        aroma, toko = self._chart_data()
        self._bar_card(0, "SEBARAN AROMA", "Jumlah parfum per kategori aroma", aroma, BLUE)
        self._bar_card(1, "KETERSEDIAAN TOKO", "Jumlah parfum menurut toko yang menyediakan",
                       toko, "#12A150")

    def _bar_card(self, col, title, subtitle, items, color):
        """Buat kartu grafik batang horizontal; panjang batang sebanding dengan jumlahnya."""
        card = ctk.CTkFrame(self.charts, fg_color=WHITE, corner_radius=12,
                            border_width=1, border_color=BORDER)
        card.grid(row=0, column=col, sticky="nsew", padx=6, pady=4)
        card.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(card, text=title, text_color=NAVY,
                     font=ctk.CTkFont(size=14, weight="bold")).grid(
                         row=0, column=0, columnspan=3, sticky="w", padx=18, pady=(16, 1))
        ctk.CTkLabel(card, text=subtitle, text_color=MUTED, font=ctk.CTkFont(size=11)).grid(
            row=1, column=0, columnspan=3, sticky="w", padx=18, pady=(0, 8))
        terbesar = max((jumlah for _, jumlah in items), default=1) or 1
        for baris, (label, jumlah) in enumerate(items, start=2):
            ctk.CTkLabel(card, text=label, text_color=TEXT, width=130, anchor="w",
                         font=ctk.CTkFont(size=11)).grid(row=baris, column=0, sticky="w",
                                                         padx=(18, 8), pady=3)
            batang = ctk.CTkProgressBar(card, height=12, corner_radius=6,
                                        fg_color="#EAF0F8", progress_color=color)
            batang.set(jumlah / terbesar)
            batang.grid(row=baris, column=1, sticky="ew", pady=3)
            ctk.CTkLabel(card, text=str(jumlah), text_color=NAVY, width=34, anchor="e",
                         font=ctk.CTkFont(size=11, weight="bold")).grid(
                             row=baris, column=2, padx=(8, 18), pady=3)
        ctk.CTkFrame(card, height=8, fg_color="transparent").grid(row=len(items) + 2, column=0)

    def _build_filters(self):
        """Bangun panel pencarian, dropdown filter, kolom budget, serta tombol Rekomendasikan dan Reset."""
        panel = ctk.CTkFrame(self.recommendation_page, fg_color=WHITE, corner_radius=12,
                             border_width=1, border_color=BORDER)
        panel.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        panel.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(panel, text="Cari parfum", text_color=TEXT,
                     font=ctk.CTkFont(size=10, weight="bold")).grid(
                         row=0, column=0, padx=(14, 8), pady=(12, 6), sticky="w")
        ctk.CTkEntry(panel, textvariable=self.search_var,
                     placeholder_text="Nama, merek, jenis, atau aroma...",
                     height=34).grid(row=0, column=1, columnspan=5,
                                     padx=(0, 14), pady=(12, 6), sticky="ew")
        self.aroma_menu = self._filter_option(panel, "Aroma", self.aroma_var,
                                              ["Semua"] + self.service.daftar_aroma(), 1, 0)
        self._filter_option(panel, "Gender", self.gender_var,
                            ["Semua"] + list(GENDER_VALID), 1, 2)
        self._filter_option(panel, "Toko", self.store_var,
                            ["Semua", "Indomaret", "Alfamart"], 1, 4)
        ctk.CTkLabel(panel, text="Budget maks. (Rp)", text_color=TEXT,
                     font=ctk.CTkFont(size=10, weight="bold")).grid(
                         row=2, column=0, padx=(14, 8), pady=(6, 13), sticky="w")
        ctk.CTkEntry(panel, textvariable=self.budget_var,
                     placeholder_text="Contoh: 50000", height=34, width=145).grid(
                         row=2, column=1, padx=(0, 8), pady=(6, 13), sticky="w")
        ctk.CTkButton(panel, text="✧  Rekomendasikan", command=self.recommend,
                      fg_color=BLUE, hover_color="#245FC8", height=34).grid(
                          row=2, column=2, padx=4, pady=(6, 13), sticky="ew")
        ctk.CTkButton(panel, text="Reset", command=self.reset,
                      fg_color="#E8EEF6", hover_color="#D8E2EF",
                      text_color=NAVY, height=34).grid(
                          row=2, column=3, padx=4, pady=(6, 13), sticky="ew")

    def _filter_option(self, panel, label, variable, values, row, col):
        """Buat label + dropdown filter dan kembalikan dropdown-nya agar isinya bisa diperbarui."""
        ctk.CTkLabel(panel, text=label, text_color=TEXT,
                     font=ctk.CTkFont(size=10, weight="bold")).grid(
                         row=row, column=col, padx=(14, 6), pady=6, sticky="w")
        menu = ctk.CTkOptionMenu(panel, variable=variable, values=values,
                                 width=135, height=32, fg_color="#EAF0F8",
                                 button_color=BLUE, button_hover_color="#245FC8",
                                 text_color=NAVY, command=lambda _: self._on_filter_change())
        menu.grid(row=row, column=col + 1, padx=(0, 7), pady=6, sticky="w")
        return menu

    def _budget(self):
        """Baca kolom budget; kembalikan (nilai atau None, pesan kesalahan atau None)."""
        try:
            return validasi_nominal(self.budget_var.get(), "Budget", BUDGET_MIN, HARGA_MAKS), None
        except ValueError as exc:
            return None, str(exc)

    def _cari_parfum(self, query, kolom_urut, menurun, **filter):
        """Cari + filter + urut; pencarian berupa nominal (mis. 'Rp 25.000') dicocokkan ke harga."""
        digits = re.sub(r"\D", "", query)
        numeric = bool(query) and bool(digits) and bool(re.fullmatch(r"(?i)(?:rp\s*)?[0-9.,\s]+", query))
        rows = self.service.susun_tampilan(kata_kunci="" if numeric else query,
                                           kolom_urut=kolom_urut, menurun=menurun, **filter)
        if numeric:
            toko = filter.get("toko")
            toko = None if toko in (None, "", "Semua") else toko
            rows = [p for p in rows if digits in str(harga_acuan(p, toko))]
        return rows

    def refresh_catalog(self):
        """Isi tabel Katalog: hanya pencarian (nama, merek, jenis, aroma, atau harga) dan pengurutan."""
        if not hasattr(self, "catalog_table"):
            return
        rows = self._cari_parfum(self.cat_search_var.get().strip(),
                                 self.cat_sort_column, self.cat_sort_desc)
        self.catalog_table.isi(rows, [None] * len(rows), "Semua", self.cat_sort_column,
                               self.cat_sort_desc, "Tidak ada parfum yang cocok. Coba kata kunci lain.")
        self.catalog_table.status_var.set(
            f"Menampilkan {len(rows)} dari {len(self.service.daftar)} parfum"
            "  •  Data observasi, bukan real-time")
        self._update_stats()

    def refresh_recommendation(self):
        """Isi tabel Rekomendasi: hasil berskor (mode rekomendasi) atau pencarian + filter + pengurutan."""
        if not hasattr(self, "rec_table"):
            return
        toko = self.store_var.get()
        if self.recommendation_mode:
            rows = [p for p, _ in self.recommendation_results]
            scores = [score for _, score in self.recommendation_results]
            urut = None
            status = f"Menampilkan {len(rows)} hasil rekomendasi berdasarkan preferensi."
        else:
            budget, error = self._budget()
            rows = self._cari_parfum(self.search_var.get().strip(), self.sort_column, self.sort_desc,
                                     aroma=self.aroma_var.get(), gender=self.gender_var.get(),
                                     toko=toko, harga_maks=budget)
            scores = [None] * len(rows)
            urut = self.sort_column
            peringatan = (f"  •  Budget tidak valid ({error}); filter budget diabaikan"
                          if error and self.budget_var.get().strip() else "")
            status = (f"Menampilkan {len(rows)} dari {len(self.service.daftar)} parfum"
                      + (f"  •  Budget maksimal {rupiah(budget)}" if budget else "")
                      + peringatan + "  •  Data observasi, bukan real-time")
        self.rec_table.isi(rows, scores, toko, urut, self.sort_desc,
                           "Tidak ada parfum yang cocok. Coba ubah pencarian atau filter.")
        self.rec_table.status_var.set(status)
        self._update_stats()
    def _update_stats(self):
        """Perbarui angka pada kartu ringkasan."""
        for value, getter in self.stat_values:
            value.configure(text=getter())

    def _on_filter_change(self):
        """Dipanggil saat input halaman Rekomendasi berubah: keluar dari mode rekomendasi lalu segarkan tabel."""
        self.recommendation_mode = False
        self.refresh_recommendation()
    def sort_by(self, column):
        """Urutkan tabel Rekomendasi berdasarkan kolom yang diklik; klik lagi untuk membalik arah."""
        self.sort_desc = not self.sort_desc if self.sort_column == column else False
        self.sort_column = column
        self._on_filter_change()

    def sort_catalog(self, column):
        """Urutkan tabel Katalog berdasarkan kolom yang diklik; klik lagi untuk membalik arah."""
        self.cat_sort_desc = not self.cat_sort_desc if self.cat_sort_column == column else False
        self.cat_sort_column = column
        self.refresh_catalog()

    def reset_catalog(self):
        """Kosongkan pencarian Katalog dan hapus pengurutannya."""
        self.cat_sort_column = None
        self.cat_sort_desc = False
        self.cat_search_var.set("")
        self.refresh_catalog()
    def recommend(self):
        """Tampilkan 5 parfum teratas menurut preferensi; input yang salah ditangani dengan kotak pesan."""
        budget, error = self._budget()
        if error:
            messagebox.showerror("Budget tidak valid", error, parent=self.root)
            return
        try:
            results = self.service.rekomendasikan(
                batas=5, aroma=self.aroma_var.get(), gender=self.gender_var.get(),
                toko=self.store_var.get(), budget=budget,
            )
        except ValueError as exc:
            messagebox.showinfo("Rekomendasi", str(exc), parent=self.root)
            return
        if not results:
            messagebox.showinfo("Rekomendasi", "Tidak ada parfum yang cocok. Coba ubah preferensi.", parent=self.root)
            return
        self.recommendation_mode = True
        self.recommendation_results = results
        self.refresh_recommendation()

    def reset(self):
        """Kosongkan pencarian dan semua filter halaman Rekomendasi, serta hapus pengurutannya."""
        self.recommendation_mode = False
        self.sort_column = None
        self.sort_desc = False
        self.search_var.set("")
        self.aroma_var.set("Semua")
        self.gender_var.set("Semua")
        self.store_var.set("Semua")
        self.budget_var.set("")
        self.refresh_recommendation()

    def _show_page(self, page):
        """Tampilkan satu halaman dan sembunyikan dua halaman lainnya."""
        for kandidat in (self.dashboard_page, self.catalog_page, self.recommendation_page):
            if kandidat is page:
                kandidat.grid()
                kandidat.tkraise()
            else:
                kandidat.grid_remove()

    def show_dashboard(self):
        """Tampilkan halaman Dashboard (grafik selalu dihitung ulang dari data terbaru)."""
        self._render_charts()
        self._show_page(self.dashboard_page)

    def show_catalog(self):
        """Tampilkan halaman Katalog: pencarian dan daftar parfum saja."""
        self.refresh_catalog()
        self._show_page(self.catalog_page)

    def show_recommendation(self):
        """Tampilkan halaman Rekomendasi: pencarian, filter, budget, tombol Rekomendasikan, dan daftar."""
        self.refresh_recommendation()
        ada_pilihan = (any(v not in ("", "Semua") for v in
                           (self.aroma_var.get(), self.gender_var.get(), self.store_var.get()))
                       or bool(self.budget_var.get().strip()))
        if not ada_pilihan and not self.recommendation_mode:
            self.rec_table.status_var.set("Pilih aroma, gender, toko, atau budget, lalu klik Rekomendasikan.")
        self._show_page(self.recommendation_page)

    def open_add_form(self):
        """Buka form tambah parfum; data divalidasi lalu disimpan ke CSV (mode 'a')."""
        if self.penyimpanan is None:
            messagebox.showerror("Penyimpanan", "Penyimpanan CSV belum tersedia.", parent=self.root)
            return
        win = ctk.CTkToplevel(self.root)
        win.title("Tambah parfum")
        win.geometry("540x700")
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()
        ctk.CTkLabel(win, text="Tambah produk parfum", text_color=NAVY,
                     font=ctk.CTkFont(size=21, weight="bold")).pack(anchor="w", padx=22, pady=(20, 4))
        ctk.CTkLabel(win, text="Masukkan detail produk untuk disimpan ke dataset CSV.",
                     text_color=MUTED, font=ctk.CTkFont(size=10)).pack(anchor="w", padx=22, pady=(0, 12))
        form = ctk.CTkScrollableFrame(win, fg_color=WHITE)
        form.pack(fill="both", expand=True, padx=18, pady=8)
        fields = [
            ("nama", "Nama parfum", None, ""), ("merek", "Merek", None, ""),
            ("jenis", "Jenis parfum", ["Eau De Parfum", "Eau De Toilette", "Extrait De Parfum", "Spray Cologne", "Body Spray"], "Eau De Parfum"),
            ("gender", "Gender", ["", *GENDER_VALID], ""),
            ("aroma", "Aroma", None, ""), ("ukuran_ml", "Ukuran (ml)", None, ""),
            ("harga_indomaret", "Harga Indomaret (Rp)", None, ""),
            ("harga_alfamart", "Harga Alfamart (Rp)", None, ""),
            ("indomaret", "Status Indomaret", list(STATUS_VALID), STATUS_DEFAULT),
            ("alfamart", "Status Alfamart", list(STATUS_VALID), STATUS_DEFAULT),
            ("catatan_aroma", "Catatan aroma", None, ""),
        ]
        variables = {}
        for key, label, options, default in fields:
            ctk.CTkLabel(form, text=label, text_color=TEXT,
                         font=ctk.CTkFont(size=10, weight="bold")).pack(anchor="w", padx=12, pady=(8, 2))
            var = tk.StringVar(value=default)
            widget = (ctk.CTkOptionMenu(form, variable=var, values=options, width=450)
                      if options else ctk.CTkEntry(form, textvariable=var, width=450))
            widget.pack(anchor="w", padx=12, pady=(0, 3))
            variables[key] = var

        def save():
            """Validasi isian, simpan ke CSV, perbarui dropdown aroma, lalu segarkan tampilan."""
            data = {key: var.get() for key, var in variables.items()}
            data["sumber"] = "Input manual lewat aplikasi"
            try:
                for key in ("harga_indomaret", "harga_alfamart"):
                    amount = validasi_nominal(data[key], key, minimal=0, maksimal=HARGA_MAKS)
                    data[key] = "" if amount is None else amount
                perfume = Parfum.dari_dict(data)
                self.penyimpanan.tambah(perfume)
            except (ValueError, OSError) as exc:
                messagebox.showerror("Data tidak valid", str(exc), parent=win)
                return
            self.service.tambah(perfume)
            self.aroma_menu.configure(values=["Semua"] + self.service.daftar_aroma())
            win.destroy()
            self.refresh_catalog()
            self.refresh_recommendation()
            messagebox.showinfo("Berhasil", "Parfum berhasil ditambahkan.", parent=self.root)

        ctk.CTkButton(win, text="Simpan produk", command=save, height=40,
                      fg_color=BLUE, hover_color="#245FC8").pack(fill="x", padx=18, pady=15)
