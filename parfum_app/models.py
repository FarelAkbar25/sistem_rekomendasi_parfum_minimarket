"""Modul models: Class `Parfum` yang merepresentasikan satu baris data."""

from .validasi import validasi_parfum  # fungsi validasi data mentah


class Parfum:
    """Satu produk parfum beserta harga dan ketersediaannya di Indomaret dan Alfamart."""

    # Urutan kolom ini dipakai juga sebagai header file CSV.
    KOLOM = ("nama", "merek", "jenis", "gender", "aroma", "ukuran_ml",
             "harga_indomaret", "harga_alfamart", "indomaret", "alfamart",
             "sumber", "catatan_aroma")

    def __init__(self, nama, merek, jenis, gender, aroma, ukuran_ml,
                 harga_indomaret, harga_alfamart, indomaret, alfamart,
                 sumber, catatan_aroma):
        """Buat objek Parfum dari nilai-nilai yang sudah tervalidasi.

        Harga 0 berarti harga di toko itu tidak diketahui.
        """
        self.nama = nama
        self.merek = merek
        self.jenis = jenis
        self.gender = gender
        self.aroma = aroma
        self.ukuran_ml = ukuran_ml
        self.harga_indomaret = harga_indomaret
        self.harga_alfamart = harga_alfamart
        self.indomaret = indomaret
        self.alfamart = alfamart
        self.sumber = sumber
        self.catatan_aroma = catatan_aroma

    @classmethod
    def dari_dict(cls, data):
        """Buat Parfum dari dict mentah (mis. baris CSV atau isian form) setelah divalidasi.

        Raises:
            ValueError: jika data tidak lolos `validasi_parfum`.
        """
        return cls(**validasi_parfum(data))

    def ke_dict(self):
        """Ubah objek menjadi dict sesuai urutan KOLOM (siap ditulis ke CSV)."""
        return {kolom: getattr(self, kolom) for kolom in self.KOLOM}

    @property
    def harga(self):
        """Harga termurah yang diketahui di antara kedua toko (0 jika tidak ada)."""
        harga_ada = [h for h in (self.harga_indomaret, self.harga_alfamart) if h > 0]
        return min(harga_ada) if harga_ada else 0

    def _per_toko(self, toko, nilai_indomaret, nilai_alfamart):
        """Pilih nilai milik toko yang diminta; raise ValueError jika toko tidak dikenal."""
        peta = {"indomaret": nilai_indomaret, "alfamart": nilai_alfamart}
        if toko.lower() not in peta:
            raise ValueError(f"Toko tidak dikenal: {toko}")
        return peta[toko.lower()]

    def status_toko(self, toko):
        """Status ketersediaan di toko tertentu ('Indomaret' atau 'Alfamart')."""
        return self._per_toko(toko, self.indomaret, self.alfamart)

    def harga_di(self, toko):
        """Harga di toko tertentu (0 jika tidak diketahui)."""
        return self._per_toko(toko, self.harga_indomaret, self.harga_alfamart)

    def tersedia_di(self, toko):
        """True jika parfum berstatus 'Tersedia' atau 'Terbatas' di toko tersebut."""
        return self.status_toko(toko) in ("Tersedia", "Terbatas")

    def __repr__(self):
        """Teks ringkas objek (berguna saat debugging)."""
        return f"Parfum({self.nama!r}, {self.merek!r})"
