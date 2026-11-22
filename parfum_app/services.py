"""Modul services: logika pengolahan data (terpisah dari UI agar mudah diuji)."""

# Ambang batas label stok (data simulasi, bisa diubah sesuai kebutuhan).
BATAS_BANYAK = 30
BATAS_TERBATAS = 10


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


class ParfumService:
    """Mengelola daftar Parfum di memori: filter aroma, info stok, dan seterusnya."""

    def __init__(self, daftar):
        """Simpan salinan daftar Parfum agar daftar asli tidak ikut berubah."""
        self.daftar = list(daftar)

    def daftar_aroma(self):
        """Kembalikan daftar kategori aroma unik, terurut abjad."""
        return sorted({p.kategori_aroma for p in self.daftar},
                      key=lambda aroma: aroma.lower())

    def filter_aroma(self, aroma=None):
        """Kembalikan parfum dengan kategori aroma tertentu.

        Jika aroma kosong atau 'Semua', seluruh daftar dikembalikan.
        """
        if not aroma or aroma == "Semua":
            return list(self.daftar)
        return [p for p in self.daftar
                if p.kategori_aroma.lower() == aroma.lower()]

    def toko_stok_terbanyak(self, parfum):
        """Tentukan toko dengan stok lebih banyak: 'Indomaret', 'Alfamart', atau 'Sama'."""
        if parfum.stok_indomaret > parfum.stok_alfamart:
            return "Indomaret"
        if parfum.stok_alfamart > parfum.stok_indomaret:
            return "Alfamart"
        return "Sama"

    # TODO (tahap berikutnya): cari(), urutkan(), rekomendasi dengan skoring,
    # filter dengan **kwargs.
