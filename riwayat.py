"""
riwayat.py - Tahap 2: Riwayat Sistem Perpustakaan Mini.
Doubly Linked List buatan sendiri (head + tail), append-only.
Aksi yang dicatat: TAMBAH, PINJAM, KEMBALI, HAPUS, UNDO, PINJAM_ANTREAN.
Jalankan sendiri untuk uji cepat: python riwayat.py
"""

from datetime import datetime

URUTAN_AKSI = ["TAMBAH", "PINJAM", "KEMBALI", "HAPUS", "UNDO", "PINJAM_ANTREAN"]


class Node:
    """Satu node menyimpan satu dict catatan riwayat."""

    def __init__(self, data):
        self.data = data
        self.prev = None
        self.next = None


class DoublyLinkedList:
    """Rantai dua arah dengan pointer tail agar insert akhir O(1)."""

    def __init__(self):
        self.head = None
        self.tail = None
        self.ukuran = 0

    def is_empty(self):
        return self.head is None

    def insert_akhir(self, data):
        node_baru = Node(data)
        if self.is_empty():
            self.head = node_baru
            self.tail = node_baru
        else:
            node_baru.prev = self.tail      # node baru kenal tetangga kiri
            self.tail.next = node_baru      # tail lama menunjuk node baru
            self.tail = node_baru           # tail WAJIB digeser, ini kunci O(1)
        self.ukuran += 1


daftar_riwayat = DoublyLinkedList()


def ringkasan_buku(buku):
    """Ringkasan 'genre; tahun' sesuai tabel nilai_lama/nilai_baru Addendum 2."""
    return f"{buku['genre']}; {buku['tahun_terbit']}"


def catat_riwayat(aksi, kode_buku, judul, nilai_lama, nilai_baru,
                  aksi_dibatalkan="-", keterangan="-"):
    """SATU fungsi pencatatan. Dipanggil F1/F4/F6, Undo, dan Q4 pilihan y."""
    catatan = {
        "no_urut": daftar_riwayat.ukuran + 1,   # naik otomatis, tidak dipakai ulang
        "aksi": aksi,
        "kode_buku": kode_buku,
        "judul": judul,                          # disalin agar tetap terbaca setelah buku dihapus
        "nilai_lama": nilai_lama,
        "nilai_baru": nilai_baru,
        "waktu": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "aksi_dibatalkan": aksi_dibatalkan,      # hanya terisi untuk aksi UNDO
        "keterangan": keterangan,                # nama pemesan untuk PINJAM_ANTREAN
    }
    daftar_riwayat.insert_akhir(catatan)
    return catatan


def jumlah_riwayat():
    return daftar_riwayat.ukuran


# ---------- tampilan tabel (traversal langsung, tanpa menyalin ke list) ----------

LEBAR = [4, 19, 15, 7, 22, 17, 17]
JUDUL_KOLOM = ["No", "Waktu", "Aksi", "Kode", "Judul Buku", "Nilai Lama", "Nilai Baru"]
PANJANG_GARIS = sum(LEBAR) + 3 * (len(LEBAR) - 1)


def _potong(teks, lebar):
    teks = str(teks)
    return teks if len(teks) <= lebar else teks[:lebar - 2] + ".."


def _garis():
    print("-" * PANJANG_GARIS)


def _header():
    _garis()
    print(" | ".join(_potong(JUDUL_KOLOM[i], LEBAR[i]).ljust(LEBAR[i]) for i in range(len(LEBAR))))
    _garis()


def _baris(catatan):
    aksi = catatan["aksi"]
    if aksi == "UNDO":
        aksi = f"UNDO ({catatan['aksi_dibatalkan']})"   # contoh: UNDO (HAPUS)
    nilai = [catatan["no_urut"], catatan["waktu"], aksi, catatan["kode_buku"],
             catatan["judul"], catatan["nilai_lama"], catatan["nilai_baru"]]
    print(" | ".join(_potong(nilai[i], LEBAR[i]).ljust(LEBAR[i]) for i in range(len(LEBAR))))


# ---------- R2 ----------

def tampilkan_seluruh_riwayat():
    if daftar_riwayat.is_empty():
        print("Belum ada riwayat.")
        return
    _header()
    hitungan = {aksi: 0 for aksi in URUTAN_AKSI}
    current = daftar_riwayat.head
    while current is not None:                 # maju dari head ke tail
        _baris(current.data)
        aksi = current.data["aksi"]
        hitungan[aksi] = hitungan.get(aksi, 0) + 1
        current = current.next
    _garis()
    ringkas = " | ".join(f"{aksi} {hitungan.get(aksi, 0)}" for aksi in URUTAN_AKSI)
    print(f"Ringkasan: {ringkas} | Total {daftar_riwayat.ukuran}")


# ---------- R3 ----------

def _riwayat_per_buku(kode):
    if not kode:
        print("Kode buku tidak boleh kosong.")
        return
    jumlah = 0
    current = daftar_riwayat.head
    while current is not None:                 # pass 1: hitung yang cocok
        if current.data["kode_buku"] == kode:  # exact match
            jumlah += 1
        current = current.next
    if jumlah == 0:
        print(f"Tidak ada riwayat untuk buku dengan kode '{kode}'.")
        return
    _header()
    current = daftar_riwayat.head
    while current is not None:                 # pass 2: cetak, tetap traversal
        if current.data["kode_buku"] == kode:
            _baris(current.data)
        current = current.next
    _garis()
    print(f"Menampilkan {jumlah} riwayat untuk buku {kode}.")


def tampilkan_riwayat_per_buku():
    kode = input("Masukkan kode buku: ").strip()
    _riwayat_per_buku(kode)


# ---------- R4 ----------

def _riwayat_terbaru(n):
    if daftar_riwayat.is_empty():
        print("Belum ada riwayat.")
        return
    ditampilkan = min(n, daftar_riwayat.ukuran)   # N lebih besar: tampil semua tanpa error
    _header()
    current = daftar_riwayat.tail
    langkah = 0
    while current is not None and langkah < ditampilkan:   # mundur lewat prev
        _baris(current.data)
        current = current.prev
        langkah += 1
    _garis()
    print(f"Menampilkan {ditampilkan} riwayat terbaru.")


def tampilkan_riwayat_terbaru():
    teks = input("Jumlah catatan terbaru yang ditampilkan: ").strip()
    try:
        n = int(teks)
    except ValueError:
        print("Jumlah catatan harus berupa angka bulat lebih dari 0.")
        return
    if n <= 0:
        print("Jumlah catatan harus berupa angka bulat lebih dari 0.")
        return
    _riwayat_terbaru(n)


if __name__ == "__main__":
    print("=== UJI MANDIRI RIWAYAT ===")
    contoh = {"genre": "Teknologi", "tahun_terbit": 2020}
    catat_riwayat("TAMBAH", "BK001", "Algoritma Dasar", "-", ringkasan_buku(contoh))
    catat_riwayat("PINJAM", "BK001", "Algoritma Dasar", "Tersedia", "Dipinjam")
    catat_riwayat("KEMBALI", "BK001", "Algoritma Dasar", "Dipinjam", "Tersedia")
    catat_riwayat("HAPUS", "BK001", "Algoritma Dasar", ringkasan_buku(contoh), "-")
    catat_riwayat("UNDO", "BK001", "Algoritma Dasar", "-", ringkasan_buku(contoh),
                  aksi_dibatalkan="HAPUS")
    catat_riwayat("PINJAM_ANTREAN", "BK002", "Basis Data", "Tersedia", "Dipinjam",
                  keterangan="Rina")
    print("\n--- R2 ---")
    tampilkan_seluruh_riwayat()
    print("\n--- R3 ditemukan ---")
    _riwayat_per_buku("BK001")
    print("\n--- R3 tidak ditemukan ---")
    _riwayat_per_buku("BK999")
    print("\n--- R4 n=3 ---")
    _riwayat_terbaru(3)
    print("\n--- R4 n=100 (lebih besar dari jumlah) ---")
    _riwayat_terbaru(100)