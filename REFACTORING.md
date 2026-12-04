# Tabel Refactoring Kode

| No | Sebelum | Sesudah | Alasan dan dampak |
|---|---|---|---|
| 1 | Pengurutan memakai **insertion sort** (`urutkan_insertion`), kompleksitas O(n^2) | Pengurutan memakai **merge sort** (`urutkan_merge`), kompleksitas O(n log n); fungsi `urutkan()` memakai merge sort | Waktu bertambah jauh lebih lambat pada insertion sort saat data membesar. Contoh hasil `benchmark_sort.py`: 2000 data, insertion 0,0702 dtk vs merge 0,0034 dtk. Keduanya tetap stabil dan hasilnya sama dengan `sorted()` (diuji di unit test) |
| 2 | Filter aroma ditulis sendiri di `filter_aroma` dengan list comprehension khusus aroma | Satu fungsi `filter_parfum(**kriteria)` dengan peta syarat `SYARAT_FILTER`; `filter_aroma` lama dihapus | Menambah kriteria baru (gender, toko, harga) cukup menambah satu entri lambda, tanpa menyalin kode. Mengurangi duplikasi |
| 3 | Fungsi `data_contoh` disalin di setiap file test | Dipindah ke satu modul `tests/data_uji.py` yang diimpor bersama | Menghapus duplikasi kode di file pengujian dan memudahkan perubahan skema data |
| 4 | Stok berupa angka dengan ambang batas (`BATAS_BANYAK`, `BATAS_TERBATAS`) dan fungsi `status_stok()` | Status ketersediaan langsung berupa nilai tetap (`STATUS_VALID`) yang divalidasi satu kali di `validasi.py` | Data tidak lagi berpura-pura presisi (stok asli tidak diketahui). Logika konversi dihapus, validasi terpusat |
| 5 | Filter harga, pengurutan harga, dan rekomendasi masing-masing memakai harga termurah tanpa memperhatikan toko yang dipilih | Satu fungsi `harga_acuan(parfum, toko)` dipakai oleh filter, pengurutan, rekomendasi, dan tampilan tabel | Hasil konsisten: saat toko "Indomaret" dipilih, filter budget, urutan harga, dan angka di tabel semuanya memakai harga Indomaret. Diuji di `tests/test_nominal.py` |

> Catatan penyusun: sesuaikan tabel ini dengan riwayat commit di GitHub-mu. Tambahkan nomor
> commit pada kolom "Sesudah" bila diperlukan di laporan.
