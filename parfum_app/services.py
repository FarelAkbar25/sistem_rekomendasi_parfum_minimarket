"""Modul services: logika pengolahan data (terpisah dari UI agar mudah diuji).

Isi modul:
- hitung_total, rata_rata : fungsi agregasi memakai *args
- cari_linear             : pencarian kata kunci (linear search)
- urutkan_insertion       : pengurutan versi awal (insertion sort, O(n^2))
- urutkan_merge           : pengurutan hasil refactoring (merge sort, O(n log n))
- ParfumService           : filter (**kwargs), pencarian, pengurutan, rekomendasi
"""

from .validasi import STATUS_VALID  # daftar status ketersediaan yang sah

# Kolom yang dicari secara default oleh cari_linear.
KOLOM_CARI_DEFAULT = ("nama", "merek", "jenis", "aroma", "catatan_aroma")

# Urutan status untuk pengurutan: Tersedia paling atas.
URUTAN_STATUS = {status: i for i, status in enumerate(STATUS_VALID)}

# Peta id kolom tabel -> fungsi kunci pengurutan (lambda).
# Teks diubah ke huruf kecil agar pengurutan tidak peka huruf besar/kecil.
KUNCI_URUT = {
    "nama": lambda p: p.nama.lower(),
    "merek": lambda p: p.merek.lower(),
    "jenis": lambda p: p.jenis.lower(),
    "aroma": lambda p: p.aroma.lower(),
    "gender": lambda p: p.gender.lower(),
    "ukuran": lambda p: p.ukuran_ml,
    "harga": lambda p: p.harga,
    # Status dulu (Tersedia paling atas), lalu harga di toko itu.
    "indomaret": lambda p: (URUTAN_STATUS[p.indomaret], p.harga_indomaret),
    "alfamart": lambda p: (URUTAN_STATUS[p.alfamart], p.harga_alfamart),
}

def harga_acuan(parfum, toko=None):
    """Harga yang dipakai untuk membandingkan, mengurutkan, dan menyaring.

    Jika `toko` diisi dipakai harga di toko itu; jika tidak, harga termurah yang
    diketahui. Mengembalikan 0 jika harganya tidak diketahui.
    """
    return parfum.harga_di(toko) if toko else parfum.harga


# Peta nama kriteria filter -> fungsi syarat (dipakai oleh **kwargs).
# Argumen ketiga (toko) adalah toko yang sedang dipilih, atau None jika bebas.
# Nilai 'Semua' atau kosong berarti tanpa filter.
SYARAT_FILTER = {
    "aroma": lambda p, v, toko: v in ("", "Semua") or p.aroma.lower() == str(v).lower(),
    "gender": lambda p, v, toko: v in ("", "Semua") or p.gender.lower() == str(v).lower(),
    "jenis": lambda p, v, toko: v in ("", "Semua") or p.jenis.lower() == str(v).lower(),
    "merek": lambda p, v, toko: v in ("", "Semua") or p.merek.lower() == str(v).lower(),
    "toko": lambda p, v, toko: v in ("", "Semua") or p.tersedia_di(v),
    "harga_min": lambda p, v, toko: harga_acuan(p, toko) >= v,
    "harga_maks": lambda p, v, toko: 0 < harga_acuan(p, toko) <= v,
}

# Preferensi yang dikenali oleh ParfumService.rekomendasikan (**kwargs).
PREFERENSI_VALID = ("aroma", "gender", "budget", "toko")

# Bobot skor rekomendasi (nilai maksimal = 50 + 30 + 20 + 10 = 110).
POIN_AROMA = 50
POIN_BUDGET = 30
POIN_TERSEDIA = 20
POIN_TERBATAS = 10
POIN_GENDER = 10


def hitung_total(*args):
    """Jumlahkan sejumlah angka (contoh penggunaan *args untuk agregasi)."""
    return sum(args)


def rata_rata(*angka):
    """Hitung rata-rata sejumlah angka (*args); mengembalikan 0 jika tidak ada angka."""
    return hitung_total(*angka) / len(angka) if angka else 0


def cari_linear(daftar, kata_kunci, *kolom):
    """Cari parfum dengan metode LINEAR SEARCH (memeriksa satu per satu dari awal).

    Aturan pencarian:
    - tidak peka huruf besar/kecil
    - kata kunci dipecah per spasi; SEMUA kata harus ditemukan
      (boleh di kolom yang berbeda)
    - kata kunci kosong mengembalikan seluruh daftar

    Args:
        daftar: list objek Parfum yang dicari.
        kata_kunci: teks pencarian dari pengguna.
        *kolom: nama atribut yang dicari (opsional). Jika kosong dipakai
            KOLOM_CARI_DEFAULT.

    Returns:
        list Parfum yang cocok, urutan asli dipertahankan.

    Kompleksitas: O(n * k) dengan n = jumlah data, k = jumlah kolom.
    """
    kata_list = kata_kunci.lower().split()
    if not kata_list:
        return list(daftar)

    kolom_dicari = kolom if kolom else KOLOM_CARI_DEFAULT
    hasil = []
    for parfum in daftar:  # periksa satu per satu
        teks_kolom = [str(getattr(parfum, k)).lower() for k in kolom_dicari]
        if all(any(kata in teks for teks in teks_kolom) for kata in kata_list):
            hasil.append(parfum)
    return hasil


def urutkan_insertion(daftar, kunci, menurun=False):
    """Urutkan dengan INSERTION SORT (versi awal sebelum refactoring).

    Setiap elemen disisipkan ke posisi yang tepat pada bagian kiri yang sudah
    terurut. Stabil. Kompleksitas O(n^2) pada kasus terburuk.

    Args:
        daftar: list yang diurutkan (tidak diubah, hasil berupa salinan).
        kunci: fungsi (lambda) pengambil nilai pembanding dari tiap elemen.
        menurun: True untuk urutan besar ke kecil.
    """
    hasil = list(daftar)
    for i in range(1, len(hasil)):
        sisip = hasil[i]
        nilai = kunci(sisip)
        j = i - 1
        # Geser elemen yang posisinya salah ke kanan.
        while j >= 0 and (kunci(hasil[j]) < nilai if menurun else kunci(hasil[j]) > nilai):
            hasil[j + 1] = hasil[j]
            j -= 1
        hasil[j + 1] = sisip
    return hasil


def urutkan_merge(daftar, kunci, menurun=False):
    """Urutkan dengan MERGE SORT (hasil refactoring dari insertion sort).

    Daftar dibagi dua secara rekursif, tiap bagian diurutkan, lalu digabung
    kembali dengan membandingkan elemen terdepan kedua bagian. Stabil: jika nilai
    sama, elemen dari bagian kiri didahulukan. Kompleksitas O(n log n).

    Args:
        daftar: list yang diurutkan (tidak diubah, hasil berupa salinan).
        kunci: fungsi (lambda) pengambil nilai pembanding dari tiap elemen.
        menurun: True untuk urutan besar ke kecil.
    """
    if len(daftar) <= 1:
        return list(daftar)

    tengah = len(daftar) // 2
    kiri = urutkan_merge(daftar[:tengah], kunci, menurun)
    kanan = urutkan_merge(daftar[tengah:], kunci, menurun)

    hasil, i, j = [], 0, 0
    while i < len(kiri) and j < len(kanan):
        a, b = kunci(kiri[i]), kunci(kanan[j])
        ambil_kiri = a >= b if menurun else a <= b
        if ambil_kiri:
            hasil.append(kiri[i])
            i += 1
        else:
            hasil.append(kanan[j])
            j += 1
    hasil.extend(kiri[i:])   # sisa salah satu bagian langsung ditambahkan
    hasil.extend(kanan[j:])
    return hasil


def urutkan(daftar, kolom, menurun=False, toko=None):
    """Urutkan daftar Parfum berdasarkan id kolom tabel (mis. 'harga', 'nama').

    Memakai merge sort. Untuk kolom 'harga', jika `toko` diisi maka yang diurutkan
    adalah harga di toko itu (bukan harga termurah).

    Raises:
        ValueError: jika id kolom tidak dikenal.
    """
    if kolom not in KUNCI_URUT:
        raise ValueError(f"Kolom pengurutan tidak dikenal: {kolom}")
    kunci = (lambda p: harga_acuan(p, toko)) if kolom == "harga" else KUNCI_URUT[kolom]
    return urutkan_merge(daftar, kunci, menurun)


def _aktif(nilai):
    """Kembalikan None jika nilai kosong atau 'Semua', selain itu nilai aslinya."""
    return None if nilai in (None, "", "Semua") else nilai


class ParfumService:
    """Mengelola daftar Parfum di memori: filter, pencarian, pengurutan, rekomendasi."""

    def __init__(self, daftar):
        """Simpan salinan daftar Parfum agar daftar asli tidak ikut berubah."""
        self.daftar = list(daftar)

    def tambah(self, parfum):
        """Tambahkan satu Parfum ke daftar di memori."""
        self.daftar.append(parfum)

    def daftar_aroma(self):
        """Kembalikan kategori aroma unik yang terisi, terurut abjad."""
        return sorted({p.aroma for p in self.daftar if p.aroma},
                      key=lambda aroma: aroma.lower())

    def filter_parfum(self, **kriteria):
        """Filter parfum memakai kriteria bebas lewat **kwargs.

        Kriteria yang dikenal (nilai None diabaikan): aroma, gender, jenis, merek,
        toko (hanya yang tersedia di toko itu), harga_min, harga_maks.
        Kriteria harga memakai harga di toko pilihan (atau termurah jika toko bebas);
        parfum yang harganya tidak diketahui tidak lolos filter harga_maks.

        Contoh: filter_parfum(aroma="Aquatic", harga_maks=45000)

        Raises:
            ValueError: jika ada nama kriteria yang tidak dikenal.
        """
        for nama in kriteria:
            if nama not in SYARAT_FILTER:
                raise ValueError(f"Kriteria filter tidak dikenal: {nama}")

        toko = _aktif(kriteria.get("toko"))
        hasil = list(self.daftar)
        for nama, nilai in kriteria.items():
            if nilai is None:
                continue
            syarat = SYARAT_FILTER[nama]
            hasil = [p for p in hasil if syarat(p, nilai, toko)]
        return hasil

    def susun_tampilan(self, kata_kunci="", kolom_urut=None, menurun=False, **kriteria):
        """Gabungkan filter, pencarian, dan pengurutan untuk ditampilkan di tabel.

        Urutan proses: filter (**kriteria) -> cari kata kunci -> urutkan.
        """
        hasil = self.filter_parfum(**kriteria)
        hasil = cari_linear(hasil, kata_kunci)
        if kolom_urut:
            hasil = urutkan(hasil, kolom_urut, menurun, _aktif(kriteria.get("toko")))
        return hasil

    def rekomendasikan(self, batas=5, **preferensi):
        """Beri rekomendasi parfum berdasarkan skor dari preferensi pengguna.

        Preferensi (lewat **kwargs): aroma, gender, budget (harga maksimal), toko.

        Syarat wajib (jika diisi): aroma harus sama; gender harus cocok (parfum Unisex
        cocok untuk semua gender, dan yang gendernya belum diisi tetap lolos tanpa poin);
        harga <= budget (harga di toko pilihan, atau harga termurah); dan parfum harus
        tersedia di toko yang dipilih.
        Skor: aroma cocok +50, masuk budget +30, tersedia +20 (terbatas +10),
        gender cocok +10. Skor sama diurutkan dari harga termurah.

        Returns:
            list of (Parfum, skor), paling banyak `batas` item, skor tertinggi dulu.

        Raises:
            ValueError: jika ada preferensi tak dikenal atau tidak ada yang diisi.
        """
        for nama in preferensi:
            if nama not in PREFERENSI_VALID:
                raise ValueError(f"Preferensi tidak dikenal: {nama}")

        aroma = _aktif(preferensi.get("aroma"))
        gender = _aktif(preferensi.get("gender"))
        budget = preferensi.get("budget")
        toko = _aktif(preferensi.get("toko"))
        if not (aroma or gender or budget or toko):
            raise ValueError("Isi minimal satu preferensi (aroma, gender, budget, atau toko)")

        hasil = []
        for p in self.daftar:
            if aroma and p.aroma.lower() != aroma.lower():
                continue
            if gender and p.gender and p.gender.lower() not in (gender.lower(), "unisex"):
                continue  # gender lawan tidak direkomendasikan
            # Harga acuan: harga di toko pilihan, atau harga termurah jika toko bebas.
            acuan = harga_acuan(p, toko)
            if budget is not None and (acuan == 0 or acuan > budget):
                continue
            if toko and not p.tersedia_di(toko):
                continue

            komponen = []  # poin dari tiap kriteria, dijumlahkan dengan *args
            if aroma:
                komponen.append(POIN_AROMA)
            if budget is not None:
                komponen.append(POIN_BUDGET)
            komponen.append(self._poin_ketersediaan(p, toko))
            if gender and p.gender.lower() in (gender.lower(), "unisex"):
                komponen.append(POIN_GENDER)
            hasil.append((p, hitung_total(*komponen)))

        # Skor tertinggi dulu; jika sama, harga termurah dulu (kunci berupa tuple).
        hasil = urutkan_merge(hasil, lambda pasangan: (pasangan[1], -pasangan[0].harga),
                              menurun=True)
        return hasil[:batas]

    @staticmethod
    def _poin_ketersediaan(parfum, toko):
        """Poin ketersediaan: 20 jika tersedia, 10 jika terbatas, 0 jika lainnya."""
        status = [parfum.status_toko(toko)] if toko else [parfum.indomaret, parfum.alfamart]
        if "Tersedia" in status:
            return POIN_TERSEDIA
        if "Terbatas" in status:
            return POIN_TERBATAS
        return 0
