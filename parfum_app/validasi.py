"""Modul validasi: memeriksa dan membersihkan data parfum sebelum dipakai.

Semua pelanggaran aturan memakai `raise ValueError` agar bisa ditangkap oleh
`try/except` di storage maupun UI (aplikasi tidak crash).
"""

# Kolom teks yang wajib diisi.
KOLOM_WAJIB = ("nama", "merek", "jenis")

# Nilai yang diperbolehkan untuk status ketersediaan per toko.
STATUS_VALID = ("Tersedia", "Terbatas", "Habis", "Tidak tersedia", "Belum dicek")
STATUS_DEFAULT = "Belum dicek"
# Istilah lama yang masih dibaca otomatis (mis. dari file CSV versi sebelumnya).
STATUS_ALIAS = {"tidak diamati": "Tidak tersedia"}

# Nilai yang diperbolehkan untuk gender (boleh juga dikosongkan).
GENDER_VALID = ("Pria", "Wanita", "Unisex")

# Batas nominal agar input tidak masuk akal (mis. salah ketik jumlah nol).
HARGA_MAKS = 10_000_000   # Rp 10 juta
BUDGET_MIN = 1_000        # Rp 1.000
UKURAN_MAKS = 1_000       # ml


def format_angka(angka):
    """Tulis angka dengan titik pemisah ribuan, mis. 10000000 -> '10.000.000'."""
    return f"{angka:,}".replace(",", ".")


def _teks(data, kolom):
    """Ambil nilai kolom sebagai teks bersih; None dianggap string kosong."""
    nilai = data.get(kolom)
    return "" if nilai is None else str(nilai).strip()


def _ke_int(data, kolom):
    """Ubah nilai kolom menjadi int; kosong dianggap 0 (tidak diketahui).

    Raises:
        ValueError: jika nilai terisi tetapi bukan angka bulat.
    """
    teks = _teks(data, kolom)
    if not teks:
        return 0
    try:
        return int(teks)
    except ValueError:
        raise ValueError(f"Kolom '{kolom}' harus berupa angka bulat")


def validasi_nominal(teks, nama="Nilai", minimal=1, maksimal=HARGA_MAKS):
    """Ubah teks nominal dari pengguna menjadi int, dengan batas minimal dan maksimal.

    Awalan 'Rp', spasi, titik, dan koma dibuang, jadi '45.000' dan 'Rp 45000' keduanya sah.

    Returns:
        int, atau None jika teks kosong (artinya: tidak diisi).

    Raises:
        ValueError: jika bukan angka, di bawah `minimal`, atau di atas `maksimal`.
    """
    bersih = teks.strip().lower().replace("rp", "")
    for pemisah in (".", ",", " "):
        bersih = bersih.replace(pemisah, "")
    if not bersih:
        return None
    if not (bersih.isascii() and bersih.isdigit()):
        raise ValueError(f"{nama} harus berupa angka bulat, misalnya 40000")
    nilai = int(bersih)
    if nilai < minimal:
        raise ValueError(f"{nama} minimal Rp {format_angka(minimal)}")
    if nilai > maksimal:
        raise ValueError(f"{nama} maksimal Rp {format_angka(maksimal)}")
    return nilai


def _pilih(nilai, daftar_valid, kolom, default, alias=None):
    """Cocokkan nilai dengan daftar yang valid (tidak peka huruf besar/kecil).

    Nilai kosong diganti `default`; `alias` memetakan istilah lama ke istilah baru.
    Nilai di luar daftar memicu ValueError.
    """
    if not nilai:
        return default
    if alias:
        nilai = alias.get(nilai.lower(), nilai)
    peta = {v.lower(): v for v in daftar_valid}
    if nilai.lower() not in peta:
        raise ValueError(f"Kolom '{kolom}' harus salah satu dari: {', '.join(daftar_valid)}")
    return peta[nilai.lower()]


def validasi_parfum(data):
    """Validasi satu baris data parfum (dict) dan kembalikan dict yang sudah bersih.

    Aturan:
    - nama, merek, jenis wajib diisi
    - ukuran_ml, harga_indomaret, harga_alfamart berupa angka bulat; kosong = 0
      (tidak diketahui). Nilai tidak boleh negatif, tidak boleh melewati batas
      (HARGA_MAKS, UKURAN_MAKS), dan minimal satu harga harus diisi
    - gender kosong atau salah satu dari GENDER_VALID
    - status indomaret/alfamart salah satu dari STATUS_VALID (kosong = 'Belum dicek')

    Raises:
        ValueError: jika ada aturan yang dilanggar.
    """
    bersih = {}

    for kolom in KOLOM_WAJIB:
        nilai = _teks(data, kolom)
        if not nilai:
            raise ValueError(f"Kolom '{kolom}' wajib diisi")
        bersih[kolom] = nilai

    bersih["gender"] = _pilih(_teks(data, "gender"), GENDER_VALID, "gender", "")
    bersih["aroma"] = _teks(data, "aroma")
    bersih["catatan_aroma"] = _teks(data, "catatan_aroma")
    bersih["sumber"] = _teks(data, "sumber")

    for kolom in ("ukuran_ml", "harga_indomaret", "harga_alfamart"):
        bersih[kolom] = _ke_int(data, kolom)
    if bersih["ukuran_ml"] < 0:
        raise ValueError("Ukuran (ml) tidak boleh negatif")
    if bersih["ukuran_ml"] > UKURAN_MAKS:
        raise ValueError(f"Ukuran maksimal {format_angka(UKURAN_MAKS)} ml")
    if bersih["harga_indomaret"] < 0 or bersih["harga_alfamart"] < 0:
        raise ValueError("Harga tidak boleh negatif")
    if max(bersih["harga_indomaret"], bersih["harga_alfamart"]) > HARGA_MAKS:
        raise ValueError(f"Harga maksimal Rp {format_angka(HARGA_MAKS)}")
    if bersih["harga_indomaret"] == 0 and bersih["harga_alfamart"] == 0:
        raise ValueError("Isi minimal satu harga (Indomaret atau Alfamart)")

    for toko in ("indomaret", "alfamart"):
        bersih[toko] = _pilih(_teks(data, toko), STATUS_VALID, toko, STATUS_DEFAULT, STATUS_ALIAS)

    return bersih
