# Sistem Rekomendasi Parfum Minimarket

Proyek UAS/UAP Pemrograman Terstruktur (SIF625204). Aplikasi desktop Python + CustomTkinter
untuk mencari parfum, menyaring berdasarkan aroma, gender, dan toko, serta meminta
rekomendasi berskor sesuai budget. Ketersediaan ditampilkan untuk Indomaret dan Alfamart.

> Data adalah hasil observasi pada 3 Desember 2026 (aplikasi Klik Indomaret dan aplikasi
> Alfagift), **bukan data real-time** dan bukan data resmi toko. Harga dan ketersediaan dapat
> berubah sewaktu-waktu dan bergantung pada toko atau area pengiriman.

## Menjalankan

```bash
python -m pip install -r requirements.txt   # sekali saja: memasang customtkinter
python main.py
```

Butuh Python 3.10+ dan satu library pihak ketiga (`customtkinter`).

## Library yang dipakai

| Library | Fungsi di proyek ini |
|---|---|
| `customtkinter` (pihak ketiga) | Widget antarmuka bergaya modern: sidebar, kartu, tombol, dropdown, form |
| `tkinter` / `tkinter.ttk` (bawaan) | Tabel `Treeview`, scrollbar, `StringVar`, kotak pesan `messagebox` |
| `csv` (bawaan) | Membaca dan menulis file data (`DictReader`, `DictWriter`) |
| `os` (bawaan) | Menyusun path file dan memeriksa keberadaan file |
| `re` (bawaan) | Mengenali pencarian berupa nominal harga |
| `unittest`, `tempfile` (bawaan) | Pengujian unit dan folder sementara untuk uji file |

## Fitur

Aplikasi punya tiga halaman terpisah yang dipilih lewat sidebar:

- **Dashboard**: ringkasan angka dan dua grafik batang (sebaran aroma dan ketersediaan toko)
- **Katalog**: hanya pencarian dan daftar parfum. Pencarian mencakup nama, merek, jenis, aroma,
  catatan aroma, atau nominal harga (`25000`, `25.000`, `Rp 25.000`), langsung saat mengetik.
  Klik judul kolom untuk mengurutkan (klik lagi untuk membalik arah)
- **Rekomendasi**: pencarian, filter dropdown (aroma, gender, toko), batas budget, dan tombol
  Rekomendasikan yang menampilkan 5 parfum teratas beserta kolom Skor (maksimal 110).
  Batas budget langsung menyaring tabel; harga yang dipakai mengikuti toko yang dipilih
  (atau harga termurah jika toko "Semua")

Fitur lain:

- **Tambah parfum** lewat form; tersimpan permanen ke CSV
- Validasi input dan penanganan error file (file hilang atau baris rusak tidak membuat crash)
- **Batas nominal**: budget Rp 1.000 sampai Rp 10.000.000, harga di data maksimal Rp 10.000.000,
  ukuran maksimal 1.000 ml. Isian di luar batas atau bukan angka ditolak dengan pesan yang jelas

## Algoritma

| Fitur | Algoritma | Lokasi |
|---|---|---|
| Pencarian | Linear search (semua kata harus cocok) | `services.cari_linear` |
| Pengurutan | Merge sort, O(n log n), hasil refactoring dari insertion sort | `services.urutkan_merge` |
| Pengurutan (versi awal) | Insertion sort, O(n^2), disimpan untuk perbandingan | `services.urutkan_insertion` |
| Filter | `**kwargs` + peta lambda | `ParfumService.filter_parfum` |
| Harga pembanding | Satu fungsi untuk filter, urut, dan rekomendasi | `services.harga_acuan` |
| Rekomendasi | Skoring: aroma +50, budget +30, tersedia +20 (terbatas +10), gender +10. Gender lawan dikeluarkan (Unisex cocok untuk semua) | `ParfumService.rekomendasikan` |

Detail perbaikan kode ada di [REFACTORING.md](REFACTORING.md).

## Struktur

| File | Fungsi |
|---|---|
| `main.py` | Titik masuk aplikasi |
| `parfum_app/models.py` | Class `Parfum` |
| `parfum_app/validasi.py` | Validasi input dan batas nominal (`raise ValueError`) |
| `parfum_app/storage.py` | Class `PenyimpananCSV`, baca/tulis CSV dengan `with open()` (mode `r`, `w`, `a`) |
| `parfum_app/services.py` | Class `ParfumService`, pencarian, pengurutan, filter, rekomendasi |
| `parfum_app/ui.py` | Class `ParfumApp` (CustomTkinter) |
| `tests/` | Unit test (`unittest`) |
| `data/parfum.csv` | Data tabular (56 parfum) |
| `benchmark_sort.py` | Perbandingan kecepatan insertion sort dan merge sort |

## Data

Kolom `data/parfum.csv`: `nama, merek, jenis, gender, aroma, ukuran_ml, harga_indomaret,
harga_alfamart, indomaret, alfamart, sumber, catatan_aroma`.

- 56 produk: 25 ada di kedua toko, 19 hanya teramati di Alfamart, 12 hanya teramati di Indomaret
- `indomaret` dan `alfamart` berisi: Tersedia, Terbatas, Habis, Tidak tersedia, atau Belum dicek.
  "Tidak tersedia" berarti produk tidak ditemukan di toko itu pada data observasi (belum tentu
  stoknya habis). Tulisan lama "Tidak diamati" pada file CSV tetap terbaca dan otomatis diganti
- Harga kosong (0) berarti harga di toko itu tidak diketahui; kolom Harga di tabel memakai harga
  terendah yang diketahui (atau harga toko yang dipilih)
- `aroma` terisi untuk seluruh 56 produk dalam 9 kategori (Woody 17, Aquatic 10, Fresh 9, Citrus 5,
  Oriental 4, Fruity 4, Spicy 3, Sweet 2, Floral 2). Kategori dan `catatan_aroma` diisi manual oleh
  pengembang dari deskripsi produk (aplikasi/situs toko dan situs merek), bukan penilaian ahli.
  Tiga produk tidak punya catatan aroma
- `gender` terisi untuk seluruh produk: Pria 52, Wanita 3 (lini perempuan Vitalis), Unisex 1
  (Scarlett X Series Alive, meski nama di Alfagift memuat "Pria"). Dasarnya label pada nama
  produk atau segmentasi pasar brand
- `ukuran_ml` boleh kosong (ditampilkan sebagai `-`)
- Beberapa nama produk di Alfagift terpotong di layar; ditandai pada kolom `sumber`. Baris dengan
  catatan "kecocokan produk Alfamart perlu dicek" dicocokkan berdasarkan nama yang mirip
- File boleh diedit di Excel. Pemisah `,` maupun `;` dikenali otomatis

## Unit test

```bash
python -m unittest discover -s tests -v
```


## Menjalankan versi UI modern (CustomTkinter)

UI diperbarui menggunakan CustomTkinter, sedangkan logika pencarian, filter,
sorting, rekomendasi, validasi, dan penyimpanan CSV tetap memakai modul yang
sudah ada.

1. Pastikan Python 3.10 atau lebih baru sudah terpasang.
2. Buka terminal di folder `rekomendasi_parfum`.
3. Instal dependensi UI:

```bash
python -m pip install -r requirements.txt
```

4. Jalankan aplikasi:

```bash
python main.py
```

Jalankan unit test dari folder proyek:

```bash
python -m unittest discover -s tests -v
```

Catatan: data harga dan ketersediaan merupakan data observasi dalam CSV,
bukan informasi stok atau harga real-time.

### Struktur antarmuka

`ParfumApp` mengatur navigasi dan tiga halaman, sedangkan class `TabelParfum` membangun tabel
(Treeview, warna baris ketersediaan, keterangan, detail) yang dipakai ulang oleh halaman
Katalog dan Rekomendasi. Algoritma pencarian, pengurutan, filter, dan rekomendasi tetap berada di
`services.py` sehingga bisa diuji tanpa UI.
