"""Data bantu untuk unit test (dipakai bersama oleh beberapa file test)."""


def data_contoh(**ubah):
    """Buat dict data parfum valid; nilai bisa diubah lewat keyword argument.

    Argumen `harga` dipakai sebagai singkatan untuk `harga_indomaret`.
    """
    data = {"nama": "Tes", "merek": "Merek", "jenis": "Eau De Parfum", "gender": "Pria",
            "aroma": "Fresh", "ukuran_ml": 100, "harga_indomaret": 40000,
            "harga_alfamart": "", "indomaret": "Tersedia", "alfamart": "Belum dicek",
            "sumber": "uji", "catatan_aroma": ""}
    if "harga" in ubah:
        data["harga_indomaret"] = ubah.pop("harga")
    data.update(ubah)
    return data
