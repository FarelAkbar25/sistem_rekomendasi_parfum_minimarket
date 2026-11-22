"""Modul models: Class `Parfum` yang merepresentasikan satu baris data."""

from .validasi import validasi_parfum


class Parfum:
    """Satu produk parfum beserta stok di Indomaret dan Alfamart (data simulasi)."""

    # Urutan kolom ini dipakai juga sebagai header file CSV.
    KOLOM = ("id", "nama", "merek", "kategori_aroma", "deskripsi_aroma",
             "harga", "ukuran_ml", "tahun_masuk", "stok_indomaret", "stok_alfamart")

    def __init__(self, id, nama, merek, kategori_aroma, deskripsi_aroma,
                 harga, ukuran_ml, tahun_masuk, stok_indomaret, stok_alfamart):
        """Buat objek Parfum dari nilai-nilai yang sudah tervalidasi."""
        self.id = id
        self.nama = nama
        self.merek = merek
        self.kategori_aroma = kategori_aroma
        self.deskripsi_aroma = deskripsi_aroma
        self.harga = harga
        self.ukuran_ml = ukuran_ml
        self.tahun_masuk = tahun_masuk
        self.stok_indomaret = stok_indomaret
        self.stok_alfamart = stok_alfamart

    @classmethod
    def dari_dict(cls, data):
        """Buat Parfum dari dict mentah (mis. baris CSV) setelah divalidasi.

        Raises:
            ValueError: jika data tidak lolos `validasi_parfum`.
        """
        return cls(**validasi_parfum(data))

    def ke_dict(self):
        """Ubah objek menjadi dict sesuai urutan KOLOM (siap ditulis ke CSV)."""
        return {kolom: getattr(self, kolom) for kolom in self.KOLOM}

    @property
    def total_stok(self):
        """Jumlah stok gabungan Indomaret + Alfamart."""
        return self.stok_indomaret + self.stok_alfamart

    def __repr__(self):
        return f"Parfum({self.id}, {self.nama!r}, {self.kategori_aroma!r})"
