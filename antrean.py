"""
antrean.py - Tahap 4: Queue FIFO untuk antrean pemesanan buku.
Satu Queue per kode buku. Nomor pesan memakai satu counter GLOBAL:
mulai dari 1, naik hanya setelah pendaftaran berhasil, tidak dipakai ulang.
"""

from collections import deque


class Queue:
    """Queue FIFO berbasis collections.deque."""

    def __init__(self):
        self._items = deque()

    def enqueue(self, item):
        self._items.append(item)          # masuk di belakang, O(1)

    def dequeue(self):
        if self.is_empty():
            return None                   # antrean kosong: aman, tidak crash
        return self._items.popleft()      # keluar dari depan, O(1)

    def front(self):
        if self.is_empty():
            return None
        return self._items[0]             # intip depan tanpa menghapus

    def is_empty(self):
        return len(self._items) == 0

    def size(self):
        return len(self._items)

    def to_list(self):
        return list(self._items)          # salinan, hanya untuk tampilan

    def clear(self):
        self._items.clear()


antrean_per_buku = {}
_nomor_pesan_global = 0


def _ambil_antrean(kode_buku, buat=False):
    if kode_buku not in antrean_per_buku and buat:
        antrean_per_buku[kode_buku] = Queue()
    return antrean_per_buku.get(kode_buku)


def jumlah_antrean(kode_buku):
    queue = _ambil_antrean(kode_buku)
    return 0 if queue is None else queue.size()


def cek_antrean(kode_buku):
    return jumlah_antrean(kode_buku) > 0


def bisa_dipinjam_langsung(buku):
    """True hanya jika status Tersedia DAN antrean kosong. Dipakai F4/F6/Q3/Q4."""
    if not isinstance(buku, dict):
        return False
    kode = buku.get("kode_buku")
    return (
        buku.get("status") == "Tersedia"
        and bool(kode)
        and not cek_antrean(kode)
    )


def tambah_pemesan(kode_buku, nama_pemesan):
    global _nomor_pesan_global
    if not isinstance(kode_buku, str) or not kode_buku.strip():
        raise ValueError("Kode buku tidak boleh kosong.")
    if not isinstance(nama_pemesan, str) or not nama_pemesan.strip():
        raise ValueError("Nama pemesan tidak boleh kosong.")
    kode = kode_buku.strip()
    nama = nama_pemesan.strip()
    queue = _ambil_antrean(kode, buat=True)
    nomor_baru = _nomor_pesan_global + 1
    item = {"no_pesan": nomor_baru, "nama_pemesan": nama}
    queue.enqueue(item)
    _nomor_pesan_global = nomor_baru      # naik HANYA setelah berhasil masuk
    return item.copy()


def layani_pemesan(kode_buku):
    queue = _ambil_antrean(kode_buku)
    if queue is None:
        return None
    return queue.dequeue()


def lihat_pemesan_terdepan(kode_buku):
    queue = _ambil_antrean(kode_buku)
    return None if queue is None else queue.front()


def daftar_pemesan(kode_buku):
    queue = _ambil_antrean(kode_buku)
    return [] if queue is None else queue.to_list()


def semua_antrean():
    return {
        kode: queue.to_list()
        for kode, queue in antrean_per_buku.items()
        if not queue.is_empty()
    }


def tampilkan_semua_antrean(koleksi_buku):
    """Q6: tabel per buku dari to_list(), 'Berikutnya' dari front()."""
    ada_antrean = False
    for buku in koleksi_buku:
        kode = buku["kode_buku"]
        queue = _ambil_antrean(kode)
        if queue is None or queue.is_empty():
            continue
        ada_antrean = True
        daftar = queue.to_list()
        pemesan_depan = queue.front()
        print(f"\nBuku: '{buku['judul']}' ({kode}, status {buku['status']}, "
              f"menunggu {queue.size()})")
        print(f"{'Posisi':<10}{'No. Pesan':<14}{'Nama Pemesan'}")
        print("-" * 42)
        for posisi, pemesan in enumerate(daftar, start=1):
            print(f"{posisi:<10}{pemesan['no_pesan']:<14}{pemesan['nama_pemesan']}")
        print(f"Berikutnya: {pemesan_depan['nama_pemesan']}")
    if not ada_antrean:
        print("Belum ada antrean pemesanan.")


def hapus_antrean_buku(kode_buku):
    antrean_per_buku.pop(kode_buku, None)


def clear_semua_antrean():
    """Reset antrean untuk pengujian; counter global TIDAK direset."""
    antrean_per_buku.clear()


# alias kompatibilitas
def tambah_antrean(kode_buku, item):
    if not isinstance(item, dict):
        raise TypeError("Data pemesan harus berupa dictionary.")
    return tambah_pemesan(kode_buku, item.get("nama_pemesan", ""))


def layani_antrean(kode_buku):
    return layani_pemesan(kode_buku)


def lihat_depan_antrean(kode_buku):
    return lihat_pemesan_terdepan(kode_buku)


def daftar_antrean(kode_buku):
    return daftar_pemesan(kode_buku)


if __name__ == "__main__":
    print("=== UJI MANDIRI QUEUE PER BUKU ===")
    clear_semua_antrean()
    tambah_pemesan("BK001", "Andi")
    tambah_pemesan("BK002", "Budi")
    tambah_pemesan("BK001", "Citra")
    print("BK001:", daftar_pemesan("BK001"))
    print("BK002:", daftar_pemesan("BK002"))
    print("Dilayani BK001:", layani_pemesan("BK001"))
    print("Sisa BK001:", daftar_pemesan("BK001"))