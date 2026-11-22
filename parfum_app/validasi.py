"""Modul validasi: memeriksa dan membersihkan data parfum sebelum dipakai.

Semua pelanggaran aturan memakai `raise ValueError` agar bisa ditangkap
oleh `try/except` di lapisan storage maupun UI (aplikasi tidak crash).
"""

# Kolom teks yang wajib diisi (tidak boleh kosong).
KOLOM_WAJIB = ("nama", "merek", "kategori_aroma")


def _teks(data, kolom):
    """Ambil nilai kolom sebagai teks bersih; None dianggap string kosong."""
    nilai = data.get(kolom)
    return "" if nilai is None else str(nilai).strip()


def _ke_int(data, kolom):
    """Ubah nilai kolom menjadi int, atau raise ValueError bila bukan angka bulat."""
    try:
        return int(_teks(data, kolom))
    except ValueError:
        raise ValueError(f"Kolom '{kolom}' harus berupa angka bulat")


def validasi_parfum(data):
    """Validasi satu baris data parfum (dict) dan kembalikan dict yang sudah bersih.

    Aturan:
    - nama, merek, kategori_aroma wajib diisi
    - id, harga, ukuran_ml, tahun_masuk, stok_* harus angka bulat
    - harga dan stok tidak boleh negatif, ukuran harus > 0
    - tahun_masuk harus masuk akal (2000-2100)

    Raises:
        ValueError: jika ada aturan yang dilanggar.
    """
    bersih = {}

    for kolom in KOLOM_WAJIB:
        nilai = _teks(data, kolom)
        if not nilai:
            raise ValueError(f"Kolom '{kolom}' wajib diisi")
        bersih[kolom] = nilai

    bersih["deskripsi_aroma"] = _teks(data, "deskripsi_aroma")

    for kolom in ("id", "harga", "ukuran_ml", "tahun_masuk",
                  "stok_indomaret", "stok_alfamart"):
        bersih[kolom] = _ke_int(data, kolom)

    if bersih["harga"] < 0:
        raise ValueError("Harga tidak boleh negatif")
    if bersih["ukuran_ml"] <= 0:
        raise ValueError("Ukuran (ml) harus lebih dari 0")
    if bersih["stok_indomaret"] < 0 or bersih["stok_alfamart"] < 0:
        raise ValueError("Stok tidak boleh negatif")
    if not 2000 <= bersih["tahun_masuk"] <= 2100:
        raise ValueError("Tahun masuk tidak valid")

    return bersih
