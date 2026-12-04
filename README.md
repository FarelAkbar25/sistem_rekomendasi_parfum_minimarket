# Sistem Rekomendasi Parfum Minimarket

Proyek UAS/UAP Pemrograman Terstruktur (SIF625204). Aplikasi desktop Python + Tkinter
untuk mencari parfum, menyaring berdasarkan aroma, gender, dan toko, serta meminta
rekomendasi berskor sesuai budget. Ketersediaan ditampilkan untuk Indomaret dan Alfamart.

> Data adalah hasil observasi pada 3 Desember 2026 (aplikasi Klik Indomaret dan aplikasi
> Alfagift), **bukan data real-time** dan bukan data resmi toko. Harga dan ketersediaan dapat
> berubah sewaktu-waktu dan bergantung pada toko atau area pengiriman.

## Menjalankan

```bash
python main.py
```

Butuh Python 3.8+ (Tkinter sudah termasuk di instalasi standar Windows/macOS). Tidak ada
library tambahan.

## Fitur

- **Pencarian** kata kunci (nama, merek, jenis, aroma, catatan aroma), langsung saat mengetik
- **Filter** lewat dropdown: aroma, gender, dan toko (hanya yang tersedia di toko itu)
- **Batas budget** langsung menyaring tabel saat diketik. Harga yang dipakai mengikuti toko
  yang dipilih (atau harga termurah jika toko "Semua"). Format `45000`, `45.000`, dan
  `Rp 45.000` sama-sama diterima
- **Pengurutan** dengan klik judul kolom (klik lagi untuk membalik arah)
- **Rekomendasi** 5 teratas berdasarkan aroma, gender, toko, dan budget (skor maksimal 110)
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
| Rekomendasi | Skoring: aroma +50, budget +30, tersedia +20 (terbatas +10), gender +10 | `ParfumService.rekomendasikan` |

Detail perbaikan kode ada di [REFACTORING.md](REFACTORING.md).

## Struktur

| File | Fungsi |
|---|---|
| `main.py` | Titik masuk aplikasi |
| `parfum_app/models.py` | Class `Parfum` |
| `parfum_app/validasi.py` | Validasi input dan batas nominal (`raise ValueError`) |
| `parfum_app/storage.py` | Class `PenyimpananCSV`, baca/tulis CSV dengan `with open()` (mode `r`, `w`, `a`) |
| `parfum_app/services.py` | Class `ParfumService`, pencarian, pengurutan, filter, rekomendasi |
| `parfum_app/ui.py` | Class `ParfumApp` (Tkinter) |
| `tests/` | Unit test (`unittest`) |
| `data/parfum.csv` | Data tabular (56 parfum) |
| `benchmark_sort.py` | Perbandingan kecepatan insertion sort dan merge sort |

## Data

Kolom `data/parfum.csv`: `nama, merek, jenis, gender, aroma, ukuran_ml, harga_indomaret,
harga_alfamart, indomaret, alfamart, sumber, catatan_aroma`.

- 56 produk: 26 ada di kedua toko, 19 hanya teramati di Alfamart, 11 hanya teramati di Indomaret
- `indomaret` dan `alfamart` berisi: Tersedia, Terbatas, Habis, Tidak diamati, atau Belum dicek.
  "Tidak diamati" berarti produk tidak terlihat pada data yang dikumpulkan, **bukan** berarti habis
- Harga kosong (0) berarti harga di toko itu tidak diketahui; kolom "Termurah" memakai harga
  terendah yang diketahui
- `aroma`, `gender`, dan `ukuran_ml` boleh kosong (ditampilkan sebagai `-`)
- Beberapa nama produk di Alfagift terpotong di layar; ditandai pada kolom `sumber`. Baris dengan
  catatan "kecocokan produk Alfamart perlu dicek" dicocokkan berdasarkan nama yang mirip
- File boleh diedit di Excel. Pemisah `,` maupun `;` dikenali otomatis

## Unit test

```bash
python -m unittest discover -s tests -v
```
