"""Modul services: logika pengolahan data (terpisah dari UI agar mudah diuji).

Berisi:
- status_stok, hitung_total          : fungsi bantu stok
- cari_linear                        : algoritma pencarian (linear search)
- urutkan_insertion                  : algoritma pengurutan (insertion sort)
- ParfumService                      : filter, pencarian, dan pengurutan data
"""

# Ambang batas label stok (data simulasi, bisa diubah sesuai kebutuhan).
BATAS_BANYAK = 30
BATAS_TERBATAS = 10

# Kolom yang dicari secara default oleh cari_linear.
KOLOM_CARI_DEFAULT = ("nama", "merek", "kategori_aroma", "deskripsi_aroma")

# Peta id kolom tabel -> fungsi kunci pengurutan (lambda).
# Teks diubah ke huruf kecil agar pengurutan tidak peka huruf besar/kecil.
KUNCI_URUT = {
    "nama": lambda p: p.nama.lower(),
    "merek": lambda p: p.merek.lower(),
    "aroma": lambda p: p.kategori_aroma.lower(),
    "harga": lambda p: p.harga,
    "tahun": lambda p: p.tahun_masuk,
    "indomaret": lambda p: p.stok_indomaret,
    "alfamart": lambda p: p.stok_alfamart,
}

# Peta nama kriteria filter -> fungsi syarat (dipakai oleh **kwargs).
SYARAT_FILTER = {
    "aroma": lambda p, v: v in ("", "Semua") or p.kategori_aroma.lower() == str(v).lower(),
    "harga_min": lambda p, v: p.harga >= v,
    "harga_maks": lambda p, v: p.harga <= v,
    "tahun_masuk": lambda p, v: p.tahun_masuk == v,
    "hanya_tersedia": lambda p, v: p.total_stok > 0 if v else True,
}


def status_stok(jumlah):
    """Ubah angka stok menjadi label: 'Banyak', 'Cukup', 'Terbatas', atau 'Habis'."""
    if jumlah <= 0:
        return "Habis"
    if jumlah < BATAS_TERBATAS:
        return "Terbatas"
    if jumlah < BATAS_BANYAK:
        return "Cukup"
    return "Banyak"


def hitung_total(*args):
    """Jumlahkan sejumlah angka (contoh penggunaan *args untuk agregasi)."""
    return sum(args)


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
        *kolom: nama atribut yang dicari (opsional). Jika kosong, dipakai
            KOLOM_CARI_DEFAULT (nama, merek, aroma, deskripsi).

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
        cocok = all(any(kata in teks for teks in teks_kolom) for kata in kata_list)
        if cocok:
            hasil.append(parfum)
    return hasil


def urutkan_insertion(daftar, kunci, menurun=False):
    """Urutkan daftar dengan algoritma INSERTION SORT (buatan sendiri).

    Setiap elemen disisipkan ke posisi yang tepat pada bagian kiri yang sudah
    terurut. Algoritma ini stabil: data dengan nilai sama tetap berurutan seperti
    semula.

    Args:
        daftar: list yang akan diurutkan (tidak diubah, hasil berupa salinan).
        kunci: fungsi (lambda) yang mengambil nilai pembanding dari tiap elemen.
        menurun: True untuk urutan besar ke kecil.

    Kompleksitas: O(n^2) kasus terburuk, O(n) jika data sudah hampir terurut.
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


def urutkan(daftar, kolom, menurun=False):
    """Urutkan daftar Parfum berdasarkan id kolom tabel (mis. 'harga', 'nama').

    Raises:
        ValueError: jika id kolom tidak dikenal.
    """
    if kolom not in KUNCI_URUT:
        raise ValueError(f"Kolom pengurutan tidak dikenal: {kolom}")
    return urutkan_insertion(daftar, KUNCI_URUT[kolom], menurun)


class ParfumService:
    """Mengelola daftar Parfum di memori: filter, pencarian, pengurutan, info stok."""

    def __init__(self, daftar):
        """Simpan salinan daftar Parfum agar daftar asli tidak ikut berubah."""
        self.daftar = list(daftar)

    def daftar_aroma(self):
        """Kembalikan daftar kategori aroma unik, terurut abjad."""
        return sorted({p.kategori_aroma for p in self.daftar},
                      key=lambda aroma: aroma.lower())

    def filter_parfum(self, **kriteria):
        """Filter parfum memakai kriteria bebas lewat **kwargs.

        Kriteria yang dikenal (nilai None diabaikan):
            aroma           : nama kategori aroma ('Semua' = tanpa filter)
            harga_min       : harga minimal
            harga_maks      : harga maksimal
            tahun_masuk     : tahun parfum masuk
            hanya_tersedia  : True untuk membuang parfum yang stoknya habis di kedua toko

        Contoh: filter_parfum(aroma="Fresh", harga_maks=25000)

        Raises:
            ValueError: jika ada nama kriteria yang tidak dikenal.
        """
        for nama in kriteria:
            if nama not in SYARAT_FILTER:
                raise ValueError(f"Kriteria filter tidak dikenal: {nama}")

        hasil = list(self.daftar)
        for nama, nilai in kriteria.items():
            if nilai is None:
                continue
            syarat = SYARAT_FILTER[nama]
            hasil = [p for p in hasil if syarat(p, nilai)]
        return hasil

    def filter_aroma(self, aroma=None):
        """Kembalikan parfum dengan kategori aroma tertentu ('Semua'/kosong = semua)."""
        return self.filter_parfum(aroma=aroma or "Semua")

    def susun_tampilan(self, kata_kunci="", aroma=None, kolom_urut=None,
                       menurun=False, **kriteria):
        """Gabungkan filter, pencarian, dan pengurutan untuk ditampilkan di tabel.

        Urutan proses: filter (aroma + **kriteria) -> cari kata kunci -> urutkan.
        """
        hasil = self.filter_parfum(aroma=aroma, **kriteria)
        hasil = cari_linear(hasil, kata_kunci)
        if kolom_urut:
            hasil = urutkan(hasil, kolom_urut, menurun)
        return hasil

    def toko_stok_terbanyak(self, parfum):
        """Tentukan toko dengan stok lebih banyak: 'Indomaret', 'Alfamart', atau 'Sama'."""
        if parfum.stok_indomaret > parfum.stok_alfamart:
            return "Indomaret"
        if parfum.stok_alfamart > parfum.stok_indomaret:
            return "Alfamart"
        return "Sama"
