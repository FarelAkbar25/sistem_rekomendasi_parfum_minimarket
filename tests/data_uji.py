"""Data bantu untuk unit test (dipakai bersama oleh beberapa file test)."""


def data_contoh(**ubah):
    """Buat dict data parfum valid; nilai bisa diubah lewat keyword argument."""
    data = {"id": 1, "nama": "Tes", "merek": "Merek", "kategori_aroma": "Fresh",
            "deskripsi_aroma": "x", "harga": 10000, "ukuran_ml": 100,
            "tahun_masuk": 2026, "stok_indomaret": 20, "stok_alfamart": 5}
    data.update(ubah)
    return data
