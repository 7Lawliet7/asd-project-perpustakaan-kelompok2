"""
undo.py - Tahap 3: Stack Undo untuk Perpustakaan Mini.

Format setiap entri:
{
    "aksi": "TAMBAH" / "PINJAM" / "KEMBALI" / "HAPUS",
    "kode_buku": kode buku,
    "data_pulih": "-" / status lama / salinan dictionary buku,
    "posisi": indeks semula (khusus HAPUS)
}
"""

class Stack:
    """Struktur data Stack dengan prinsip LIFO."""

    def __init__(self):
        self._items = []

    def push(self, item):
        self._items.append(item)

    def pop(self):
        if self.is_empty():
            return None
        return self._items.pop()

    def peek(self):
        if self.is_empty():
            return None
        return self._items[-1]

    def is_empty(self):
        return len(self._items) == 0

    def size(self):
        return len(self._items)

    def clear(self):
        self._items.clear()


# Satu Stack global yang digunakan seluruh fitur aplikasi.
undo_stack = Stack()


def push_undo(item):
    """Menyimpan dictionary entri Undo ke Stack."""
    if not isinstance(item, dict):
        raise TypeError("Entri Undo harus berupa dictionary.")

    atribut_wajib = {"aksi", "kode_buku", "data_pulih"}
    if not atribut_wajib.issubset(item):
        raise ValueError(
            "Entri Undo wajib memiliki aksi, kode_buku, dan data_pulih."
        )

    aksi = item["aksi"].upper()
    if aksi not in {"TAMBAH", "PINJAM", "KEMBALI", "HAPUS"}:
        raise ValueError("Jenis aksi Undo tidak dikenal.")

    if aksi == "HAPUS" and "posisi" not in item:
        raise ValueError("Entri Undo HAPUS wajib memiliki posisi.")

    # Simpan salinan agar perubahan dari luar tidak mengubah isi Stack.
    entri = item.copy()
    entri["aksi"] = aksi
    if aksi == "HAPUS":
        entri["data_pulih"] = item["data_pulih"].copy()

    undo_stack.push(entri)


def pop_undo():
    return undo_stack.pop()


def peek_undo():
    return undo_stack.peek()


def is_undo_empty():
    return undo_stack.is_empty()


def undo_size():
    return undo_stack.size()


def clear_undo():
    """Mengosongkan Stack, khususnya setelah Q3/Q4 berhasil sesuai ketentuan."""
    undo_stack.clear()


# Alias fungsi yang dapat dipakai bila kontrak kelompok menggunakan nama ini.
def push(item):
    push_undo(item)


def pop():
    return pop_undo()


def peek():
    return peek_undo()


def is_empty():
    return is_undo_empty()


def size():
    return undo_size()


if __name__ == "__main__":
    print("=== UJI MANDIRI STACK UNDO ===")
    uji = Stack()
    uji.push({"aksi": "TAMBAH", "kode_buku": "BK001", "data_pulih": "-"})
    uji.push({"aksi": "PINJAM", "kode_buku": "BK001", "data_pulih": "Tersedia"})
    print("Jumlah item:", uji.size())
    print("Item teratas (peek):", uji.peek())
    print("Item yang di-undo (pop):", uji.pop())
    print("Sisa stack:", uji.size())
    print("Kosong?", uji.is_empty())
    uji.clear()
    print("Setelah clear, kosong?", uji.is_empty())
