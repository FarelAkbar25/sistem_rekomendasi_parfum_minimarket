# Sistem Rekomendasi Parfum Minimarket

Proyek UAS/UAP Pemrograman Terstruktur (SIF625204): aplikasi desktop (Python + Tkinter)
untuk memilih parfum berdasarkan aroma dan melihat status stok di Indomaret dan Alfamart.

> Data parfum dan stok pada `data/parfum.csv` adalah **data contoh/simulasi**, bukan data resmi toko.

## Cara menjalankan

```bash
python main.py
```

Butuh Python 3.8+ (Tkinter sudah termasuk pada instalasi Python standar di Windows/macOS).
Tidak ada library tambahan.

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
| `parfum_app/services.py` | Logika data (filter aroma, status stok) |
| `parfum_app/ui.py` | Antarmuka Tkinter (sidebar + tabel) |
| `tests/test_dasar.py` | Unit test |
| `data/parfum.csv` | Data tabular |

## Progres

- [x] File handling CSV (baca, simpan, tambah) + error handling
- [x] Class `Parfum`, validasi input
- [x] UI: sidebar aroma + tabel + status stok
- [x] Unit test dasar
- [ ] Pencarian kata kunci
- [ ] Pengurutan kolom (algoritma sendiri)
- [ ] Rekomendasi dengan skoring (aroma, budget, stok)
- [ ] Form tambah parfum baru di UI
- [ ] Refactoring + tabel refactoring, laporan PDF, video demo
