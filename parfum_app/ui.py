"""Modul ui: antarmuka Tkinter (pencarian, filter, rekomendasi, tabel, form tambah).

UI hanya mengatur tampilan. Semua logika pencarian, pengurutan, dan rekomendasi
ada di services.py agar bisa diuji terpisah.
"""

import tkinter as tk                      # library GUI bawaan Python
from tkinter import ttk, messagebox       # ttk: widget modern; messagebox: kotak pesan

from .models import Parfum  # class Parfum (data satu produk)
from .services import harga_acuan, rata_rata  # fungsi harga acuan dan rata-rata
from .validasi import (BUDGET_MIN, GENDER_VALID, HARGA_MAKS, STATUS_DEFAULT, STATUS_VALID,  # konstanta batas, daftar nilai sah, dan validasi nominal
                       format_angka, validasi_nominal)

JENIS_LIST = ("Eau De Parfum", "Eau De Toilette", "Extrait De Parfum",
              "Spray Cologne", "Body Spray")
WARNA_HEADER = "#1f4e79"
WARNA_BARIS_GANJIL = "#eef3fa"


def format_rupiah(angka):
    """Format angka menjadi teks rupiah, mis. 25000 -> 'Rp 25.000'."""
    return "Rp " + format_angka(int(angka))


def teks_toko(status, harga):
    """Gabungkan status dan harga untuk sel tabel, mis. 'Tersedia (Rp 24.900)'."""
    return f"{status} ({format_rupiah(harga)})" if harga > 0 else status


class ParfumApp:
    """Jendela utama: bilah pencarian dan filter di atas, tabel hasil di bawahnya."""

    # (id kolom, judul, lebar). Id kolom sama dengan kunci di services.KUNCI_URUT.
    KOLOM = (
        ("nama", "Nama", 340),
        ("merek", "Merek", 80),
        ("jenis", "Jenis", 115),
        ("aroma", "Aroma", 70),
        ("gender", "Gender", 55),
        ("ukuran", "ml", 40),
        ("indomaret", "Indomaret", 160),
        ("alfamart", "Alfamart", 160),
        ("harga", "Harga", 95),
        ("skor", "Skor", 45),
    )

    def __init__(self, root, service, penyimpanan=None, peringatan=None):
        """Bangun seluruh tampilan.

        Args:
            root: jendela utama Tk.
            service: objek ParfumService (data dan logika).
            penyimpanan: objek PenyimpananCSV untuk menyimpan parfum baru (opsional).
            peringatan: daftar pesan masalah saat memuat data (opsional).
        """
        self.root = root
        self.service = service
        self.penyimpanan = penyimpanan
        self._tampil = []          # parfum yang sedang tampil di tabel
        self._skor = []            # skor tiap baris (hanya terisi pada mode rekomendasi)
        self._kolom_urut = None    # id kolom yang sedang dipakai mengurutkan
        self._menurun = False      # arah pengurutan
        self._mode_rekom = False   # True saat tabel menampilkan hasil rekomendasi
        self._hasil_rekom = []

        self.var_cari = tk.StringVar()
        self.var_aroma = tk.StringVar(value="Semua")
        self.var_gender = tk.StringVar(value="Semua")
        self.var_toko = tk.StringVar(value="Semua")
        self.var_budget = tk.StringVar()

        root.title("Sistem Rekomendasi Parfum Minimarket")
        root.geometry("1300x680")
        root.minsize(1200, 520)
        root.columnconfigure(0, weight=1)
        root.rowconfigure(2, weight=1)

        self._atur_gaya()
        self._bangun_judul()
        self._bangun_bilah()
        self._bangun_tabel()
        self._bangun_info()
        self.perbarui_tabel()

        # Pencarian dan batas budget berjalan langsung saat isiannya berubah.
        self.var_cari.trace_add("write", lambda *_: self.saring())
        self.var_budget.trace_add("write", lambda *_: self.saring())

        if peringatan:
            messagebox.showwarning("Peringatan data", "\n".join(peringatan[:5]))

    # ------------------------------------------------------------------ tampilan
    def _atur_gaya(self):
        """Atur tema dan warna widget ttk."""
        gaya = ttk.Style()
        try:
            gaya.theme_use("clam")
        except tk.TclError:
            pass  # tema tidak tersedia: pakai tema bawaan
        gaya.configure("Treeview", rowheight=26, font=("Segoe UI", 10))
        gaya.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                       background=WARNA_HEADER, foreground="white")
        gaya.map("Treeview.Heading", background=[("active", "#2e6da4")])

    def _bangun_judul(self):
        """Baris paling atas: judul aplikasi."""
        bingkai = ttk.Frame(self.root, padding=(14, 12, 14, 0))
        bingkai.grid(row=0, column=0, sticky="ew")
        ttk.Label(bingkai, text="Sistem Rekomendasi Parfum Minimarket",
                  font=("Segoe UI", 15, "bold"), foreground=WARNA_HEADER).pack(anchor="w")
        ttk.Label(bingkai, text="Cari parfum, saring berdasarkan aroma, gender, toko, dan "
                                "batas budget, atau minta rekomendasi.",
                  foreground="gray").pack(anchor="w")

    def _bangun_bilah(self):
        """Bilah kontrol: pencarian, dropdown filter, budget, dan tombol aksi."""
        bilah = ttk.Frame(self.root, padding=(14, 10, 14, 6))
        bilah.grid(row=1, column=0, sticky="ew")
        bilah.columnconfigure(1, weight=1)

        ttk.Label(bilah, text="Cari:").grid(row=0, column=0, padx=(0, 6), sticky="w")
        ttk.Entry(bilah, textvariable=self.var_cari).grid(row=0, column=1, columnspan=10,
                                                          sticky="ew")

        self.cb_aroma = self._dropdown(bilah, "Aroma:", self.var_aroma,
                                       ["Semua"] + self.service.daftar_aroma(), 1, 0)
        self._dropdown(bilah, "Gender:", self.var_gender, ["Semua"] + list(GENDER_VALID), 1, 2)
        self._dropdown(bilah, "Toko:", self.var_toko, ["Semua", "Indomaret", "Alfamart"], 1, 4)

        ttk.Label(bilah, text="Budget maks (Rp):").grid(row=1, column=6, padx=(14, 6),
                                                         pady=(8, 0))
        ttk.Entry(bilah, textvariable=self.var_budget, width=13).grid(row=1, column=7,
                                                                      pady=(8, 0))
        ttk.Button(bilah, text="Rekomendasikan",
                   command=self.rekomendasikan).grid(row=1, column=8, padx=(10, 0), pady=(8, 0))
        ttk.Button(bilah, text="Tambah Parfum",
                   command=self.buka_form_tambah).grid(row=1, column=9, padx=(6, 0), pady=(8, 0))
        ttk.Button(bilah, text="Reset", command=self.reset).grid(row=1, column=10,
                                                                  padx=(6, 0), pady=(8, 0))

    def _dropdown(self, induk, label, variabel, nilai, baris, kolom):
        """Buat label + dropdown (Combobox) dan hubungkan ke penyaringan tabel."""
        ttk.Label(induk, text=label).grid(row=baris, column=kolom, padx=(0, 6), pady=(8, 0),
                                          sticky="w")
        kotak = ttk.Combobox(induk, textvariable=variabel, state="readonly",
                             values=nilai, width=13)
        kotak.grid(row=baris, column=kolom + 1, padx=(0, 14), pady=(8, 0), sticky="w")
        kotak.bind("<<ComboboxSelected>>", lambda _e: self.saring())
        return kotak

    def _bangun_tabel(self):
        """Tabel parfum dengan scrollbar; klik judul kolom untuk mengurutkan."""
        area = ttk.Frame(self.root, padding=(14, 0, 14, 0))
        area.grid(row=2, column=0, sticky="nsew")
        area.columnconfigure(0, weight=1)
        area.rowconfigure(0, weight=1)

        self.tabel = ttk.Treeview(area, columns=[k[0] for k in self.KOLOM], show="headings")
        for id_kolom, judul, lebar in self.KOLOM:
            if id_kolom == "skor":
                self.tabel.heading(id_kolom, text=judul)
            else:
                self.tabel.heading(id_kolom, text=judul,
                                   command=lambda k=id_kolom: self.urutkan_kolom(k))
            self.tabel.column(id_kolom, width=lebar, anchor="w")
        self.tabel.tag_configure("ganjil", background=WARNA_BARIS_GANJIL)
        self.tabel.grid(row=0, column=0, sticky="nsew")
        self.tabel.bind("<<TreeviewSelect>>", self.tampilkan_detail)

        gulir = ttk.Scrollbar(area, orient="vertical", command=self.tabel.yview)
        gulir.grid(row=0, column=1, sticky="ns")
        self.tabel.configure(yscrollcommand=gulir.set)

    def _bangun_info(self):
        """Bagian bawah: peringatan input, detail parfum terpilih, dan status data."""
        info = ttk.Frame(self.root, padding=(14, 8, 14, 12))
        info.grid(row=3, column=0, sticky="ew")

        self.var_peringatan = tk.StringVar()
        ttk.Label(info, textvariable=self.var_peringatan,
                  foreground="#b3261e").pack(anchor="w")

        self.var_detail = tk.StringVar()
        ttk.Label(info, textvariable=self.var_detail, wraplength=1200,
                  justify="left").pack(anchor="w")

        self.var_status = tk.StringVar()
        ttk.Label(info, textvariable=self.var_status,
                  foreground="gray").pack(anchor="w", pady=(6, 0))

    # --------------------------------------------------------------------- aksi
    def _toko_aktif(self):
        """Nama toko yang dipilih di dropdown, atau None jika 'Semua'."""
        toko = self.var_toko.get()
        return None if toko in ("", "Semua") else toko

    def _baca_budget(self):
        """Baca kolom budget.

        Returns:
            tuple: (nilai budget atau None jika kosong, pesan kesalahan atau '').
        """
        try:
            return validasi_nominal(self.var_budget.get(), "Budget", BUDGET_MIN, HARGA_MAKS), ""
        except ValueError as err:
            return None, str(err)

    def saring(self):
        """Keluar dari mode rekomendasi (jika aktif) lalu tampilkan hasil filter/cari."""
        self._mode_rekom = False
        self.perbarui_tabel()

    def perbarui_tabel(self):
        """Isi ulang tabel sesuai mode: rekomendasi, atau filter + cari + urut."""
        toko = self._toko_aktif()
        budget, pesan_budget = None, ""

        if self._mode_rekom:
            self._tampil = [p for p, _ in self._hasil_rekom]
            self._skor = [skor for _, skor in self._hasil_rekom]
        else:
            budget, pesan_budget = self._baca_budget()
            self._tampil = self.service.susun_tampilan(
                kata_kunci=self.var_cari.get(),
                kolom_urut=self._kolom_urut,
                menurun=self._menurun,
                aroma=self.var_aroma.get(),
                gender=self.var_gender.get(),
                toko=self.var_toko.get(),
                harga_maks=budget,
            )
            self._skor = [None] * len(self._tampil)

        self.tabel.delete(*self.tabel.get_children())
        for i, (p, skor) in enumerate(zip(self._tampil, self._skor)):
            harga = harga_acuan(p, toko)
            self.tabel.insert("", "end", iid=str(i), tags=("ganjil",) if i % 2 else (), values=(
                p.nama, p.merek, p.jenis, p.aroma or "-", p.gender or "-",
                p.ukuran_ml or "-",
                teks_toko(p.indomaret, p.harga_indomaret),
                teks_toko(p.alfamart, p.harga_alfamart),
                format_rupiah(harga) if harga > 0 else "-",
                "-" if skor is None else skor,
            ))

        self.var_peringatan.set(
            f"Perhatian: {pesan_budget}. Batas budget diabaikan sampai isiannya benar."
            if pesan_budget else "")

        total = len(self.service.daftar)
        if self._mode_rekom:
            self.var_status.set(f"Rekomendasi: {len(self._tampil)} teratas berdasarkan aroma, "
                                f"gender, budget, dan ketersediaan (skor maksimal 110)")
        else:
            harga_ada = [h for h in (harga_acuan(p, toko) for p in self._tampil) if h > 0]
            rata = format_rupiah(rata_rata(*harga_ada)) if harga_ada else "-"
            batas = f" | Budget maks {format_rupiah(budget)}" if budget else ""
            self.var_status.set(f"Menampilkan {len(self._tampil)} dari {total} parfum{batas} | "
                                f"Rata-rata harga {rata} | Data hasil observasi, bukan real-time")

        if self._tampil:
            self.var_detail.set("Pilih satu parfum untuk melihat detailnya.")
        else:
            self.var_detail.set("Tidak ada parfum yang cocok. Coba kata kunci atau filter lain.")
        self._perbarui_judul_kolom()

    def urutkan_kolom(self, id_kolom):
        """Urutkan berdasarkan kolom yang diklik; klik lagi untuk membalik arah."""
        if self._kolom_urut == id_kolom:
            self._menurun = not self._menurun
        else:
            self._kolom_urut = id_kolom
            self._menurun = False
        self.saring()

    def _perbarui_judul_kolom(self):
        """Atur judul kolom: nama harga mengikuti toko, plus panah pada kolom terurut."""
        toko = self._toko_aktif()
        for id_kolom, judul, _lebar in self.KOLOM:
            if id_kolom == "harga":
                judul = f"Harga {toko}" if toko else "Termurah"
            if id_kolom == self._kolom_urut and not self._mode_rekom:
                judul += " ▼" if self._menurun else " ▲"
            self.tabel.heading(id_kolom, text=judul)

    def rekomendasikan(self):
        """Tampilkan 5 parfum teratas menurut preferensi (aroma, gender, toko, budget)."""
        budget, pesan = self._baca_budget()
        if pesan:
            messagebox.showerror("Budget tidak valid", pesan)
            return

        try:
            hasil = self.service.rekomendasikan(
                batas=5, aroma=self.var_aroma.get(), gender=self.var_gender.get(),
                toko=self.var_toko.get(), budget=budget)
        except ValueError as err:
            messagebox.showinfo("Rekomendasi", str(err))
            return

        if not hasil:
            messagebox.showinfo("Rekomendasi", "Tidak ada parfum yang memenuhi preferensi itu. "
                                               "Coba longgarkan budget atau pilihan lain.")
            return
        self._hasil_rekom = hasil
        self._mode_rekom = True
        self.perbarui_tabel()

    def reset(self):
        """Kosongkan pencarian dan filter, hapus pengurutan, kembali ke tampilan awal."""
        self._kolom_urut = None
        self._menurun = False
        self.var_aroma.set("Semua")
        self.var_gender.set("Semua")
        self.var_toko.set("Semua")
        self.var_budget.set("")
        self.var_cari.set("")  # memicu saring() lewat trace
        self.saring()

    def tampilkan_detail(self, _event=None):
        """Tampilkan detail parfum pada baris yang dipilih."""
        pilihan = self.tabel.selection()
        if not pilihan:
            return
        p = self._tampil[int(pilihan[0])]
        catatan = p.catatan_aroma or "belum ada catatan aroma"
        ukuran = f"{p.ukuran_ml} ml" if p.ukuran_ml else "ukuran tidak diketahui"
        self.var_detail.set(f"{p.nama} ({ukuran}, {p.jenis}) | Aroma: {catatan} | "
                            f"Indomaret: {p.indomaret}, Alfamart: {p.alfamart} | "
                            f"Sumber: {p.sumber or '-'}")

    def _segarkan_pilihan_aroma(self):
        """Perbarui isi dropdown aroma setelah ada parfum baru."""
        self.cb_aroma["values"] = ["Semua"] + self.service.daftar_aroma()

    # --------------------------------------------------------------- form tambah
    def buka_form_tambah(self):
        """Buka jendela form untuk menambah parfum baru dan menyimpannya ke CSV."""
        if self.penyimpanan is None:
            messagebox.showerror("Tidak bisa menyimpan", "Penyimpanan data belum diatur.")
            return

        jendela = tk.Toplevel(self.root)
        jendela.title("Tambah Parfum")
        jendela.resizable(False, False)

        # (id field, label, pilihan dropdown atau None untuk isian teks, nilai awal)
        bidang = (
            ("nama", "Nama", None, ""),
            ("merek", "Merek", None, ""),
            ("jenis", "Jenis", JENIS_LIST, JENIS_LIST[0]),
            ("gender", "Gender", ("",) + GENDER_VALID, ""),
            ("aroma", "Aroma (mis. Aquatic)", None, ""),
            ("ukuran_ml", "Ukuran (ml, boleh kosong)", None, ""),
            ("harga_indomaret", "Harga Indomaret (Rp)", None, ""),
            ("harga_alfamart", "Harga Alfamart (Rp)", None, ""),
            ("indomaret", "Indomaret", STATUS_VALID, STATUS_DEFAULT),
            ("alfamart", "Alfamart", STATUS_VALID, STATUS_DEFAULT),
            ("catatan_aroma", "Catatan aroma", None, ""),
        )
        variabel = {}
        for baris, (kunci, label, pilihan, awal) in enumerate(bidang):
            ttk.Label(jendela, text=label).grid(row=baris, column=0, sticky="w",
                                                padx=12, pady=4)
            var = tk.StringVar(value=awal)
            if pilihan:
                widget = ttk.Combobox(jendela, textvariable=var, values=list(pilihan),
                                      state="readonly", width=28)
            else:
                widget = ttk.Entry(jendela, textvariable=var, width=31)
            widget.grid(row=baris, column=1, padx=(0, 12), pady=4)
            variabel[kunci] = var

        def simpan():
            """Validasi isian, simpan ke CSV (mode 'a'), lalu segarkan tabel."""
            data = {kunci: var.get() for kunci, var in variabel.items()}
            data["sumber"] = "Input manual lewat aplikasi"
            # Harga boleh ditulis '45.000' atau 'Rp 45000'; dinormalkan dulu.
            try:
                for kolom in ("harga_indomaret", "harga_alfamart"):
                    nilai = validasi_nominal(data[kolom], kolom.replace("_", " ").title(),
                                             minimal=0, maksimal=HARGA_MAKS)
                    data[kolom] = "" if nilai is None else nilai
                parfum = Parfum.dari_dict(data)
            except ValueError as err:
                messagebox.showerror("Data tidak valid", str(err), parent=jendela)
                return
            try:
                self.penyimpanan.tambah(parfum)
            except OSError as err:
                messagebox.showerror("Gagal menyimpan", str(err), parent=jendela)
                return
            self.service.tambah(parfum)
            self._segarkan_pilihan_aroma()
            self.saring()
            jendela.destroy()

        ttk.Button(jendela, text="Simpan", command=simpan).grid(
            row=len(bidang), column=0, columnspan=2, pady=(8, 12))
