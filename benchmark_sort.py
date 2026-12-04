"""Membandingkan kecepatan insertion sort (awal) dan merge sort (hasil refactoring).

Jalankan: python benchmark_sort.py
"""

import random   # membuat data acak
import time     # mengukur waktu dengan perf_counter

from parfum_app.services import urutkan_insertion, urutkan_merge  # logika pencarian, pengurutan, filter, rekomendasi


def ukur(algoritma, data):
    """Kembalikan waktu (detik) yang dibutuhkan algoritma untuk mengurutkan data."""
    mulai = time.perf_counter()
    algoritma(data, lambda x: x)
    return time.perf_counter() - mulai


if __name__ == "__main__":
    random.seed(1)
    print(f"{'jumlah data':>12} | {'insertion (dtk)':>16} | {'merge (dtk)':>12}")
    for n in (100, 500, 1000, 2000):
        data = [random.randint(1, 100000) for _ in range(n)]
        print(f"{n:>12} | {ukur(urutkan_insertion, data):>16.4f} | {ukur(urutkan_merge, data):>12.4f}")
