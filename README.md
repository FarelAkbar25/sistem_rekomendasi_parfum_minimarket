# Sistem Rekomendasi Parfum Minimarket

Proyek UAS/UAP Pemrograman Terstruktur (SIF625204): aplikasi desktop (Python + Tkinter)
untuk mencari dan memilih parfum berdasarkan aroma, serta melihat status stok di
Indomaret dan Alfamart.

> Data parfum dan stok pada `data/parfum.csv` adalah **data contoh/simulasi**, bukan data resmi toko.

## Cara menjalankan

```bash
python main.py
```

Butuh Python 3.8+ (Tkinter sudah termasuk pada instalasi Python standar di Windows/macOS).
Tidak ada library tambahan.

## Fitur saat ini

- Kolom **pencarian** (nama, merek, aroma, deskripsi), berjalan langsung saat mengetik
- **Dropdown aroma** (Fresh, Floral, Woody, dan lainnya)
- **Pengurutan** dengan klik judul kolom (klik lagi untuk membalik arah)
- Status stok per toko: Banyak / Cukup / Terbatas / Habis
- Data tersimpan di file CSV, dengan validasi dan penanganan error

## Algoritma

| Fitur | Algoritma | Lokasi |
|---|---|---|
| Pencarian kata kunci | Linear search (semua kata harus cocok) | `services.cari_linear` |
| Pengurutan kolom | Insertion sort buatan sendiri (stabil) | `services.urutkan_insertion` |
| Filter | `**kwargs` + peta lambda | `ParfumService.filter_parfum` |

## Menjalankan unit test

```bash
python -m unittest discover -s tests -v
```

## Struktur

| File | Fungsi |
|---|---|
| `main.py` | Titik masuk aplikasi |
| `parfum_app/models.py` | Class `Parfum` |
| `parfum_app/validasi.py` | Validasi input (`raise ValueError`) |
| `parfum_app/storage.py` | Baca/tulis CSV dengan `with open()` |
| `parfum_app/services.py` | Logika data: pencarian, pengurutan, filter, status stok |
| `parfum_app/ui.py` | Antarmuka Tkinter |
| `tests/` | Unit test |
| `data/parfum.csv` | Data tabular |

## Progres

- [x] File handling CSV (baca, simpan, tambah) + error handling
- [x] Class `Parfum`, validasi input
- [x] UI: kolom pencarian, dropdown aroma, tabel
- [x] Pencarian (linear search) dan pengurutan (insertion sort)
- [x] `*args`, `**kwargs`, `lambda`
- [x] Unit test (pencarian, pengurutan, filter, storage, validasi)
- [ ] Register dan login (hash password)
- [ ] Riwayat pencarian per user (sidebar setelah login)
- [ ] Form tambah parfum baru di UI
- [ ] Refactoring algoritma + tabel refactoring
- [ ] Laporan PDF dan video demo
