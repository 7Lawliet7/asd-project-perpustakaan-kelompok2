"""
buku.py - Sistem Perpustakaan Mini (Tahap 1-4).
Tahap 1: Array of Struct (list of dict) - F1..F6
Tahap 2: Riwayat Doubly Linked List - hook catat_riwayat()
Tahap 3: Stack Undo - push_undo() / clear_undo()
Tahap 4: Queue per buku - pemeriksaan antrean pada F4/F6, Q3/Q4/Q6

ATURAN INTI:
- Fungsi _inti_* HANYA mengubah data, tidak mencatat riwayat/undo.
  Dipakai oleh fitur (F1/F4/F6) maupun oleh Undo, sehingga Undo tidak
  memanggil F1/F4/F6 dan tidak menambah entri baru ke stack.
- catat_riwayat() dan push_undo() hanya dipanggil SETELAH aksi berhasil.
"""

from datetime import date
from copy import deepcopy

from riwayat import catat_riwayat, ringkasan_buku
from undo import push_undo, pop_undo, undo_stack, clear_undo
from antrean import (
    tambah_pemesan, layani_pemesan, lihat_pemesan_terdepan,
    cek_antrean, jumlah_antrean, tampilkan_semua_antrean,
    bisa_dipinjam_langsung,
)

koleksi_buku = []


# ---------------- fungsi bantu ----------------

def cari_index_kode(kode_buku):
    for index, buku in enumerate(koleksi_buku):
        if buku["kode_buku"].casefold() == kode_buku.casefold():
            return index
    return -1


def tampilkan_tabel(daftar_buku, tampilkan_ringkasan=False):
    if not daftar_buku:
        print("Belum ada buku dalam koleksi.")
        return
    headers = ["No", "Kode", "Judul", "Pengarang", "Genre", "Tahun", "Status"]
    rows = []
    for nomor, buku in enumerate(daftar_buku, start=1):
        rows.append([
            str(nomor), buku["kode_buku"], buku["judul"], buku["pengarang"],
            buku["genre"], str(buku["tahun_terbit"]),
            f'[{buku["status"].upper()}]'
        ])
    widths = [
        max(len(headers[i]), *(len(row[i]) for row in rows))
        for i in range(len(headers))
    ]

    def garis():
        print("+-" + "-+-".join("-" * w for w in widths) + "-+")

    def cetak_baris(values):
        print("| " + " | ".join(
            values[i].ljust(widths[i]) for i in range(len(values))
        ) + " |")

    garis()
    cetak_baris(headers)
    garis()
    for row in rows:
        cetak_baris(row)
    garis()
    if tampilkan_ringkasan:
        total = len(daftar_buku)
        tersedia = sum(1 for b in daftar_buku if b["status"] == "Tersedia")
        dipinjam = sum(1 for b in daftar_buku if b["status"] == "Dipinjam")
        print(f"Total buku: {total} | Tersedia: {tersedia} | Dipinjam: {dipinjam}")


# ---------------- fungsi inti (tanpa pencatatan) ----------------

def _inti_tambah(buku):
    koleksi_buku.append(buku)


def _inti_ubah_status(index, status_baru):
    koleksi_buku[index]["status"] = status_baru


def _inti_hapus(index):
    return koleksi_buku.pop(index)


def _inti_sisip(posisi, buku):
    koleksi_buku.insert(posisi, buku)


# ---------------- F1 ----------------

def tambah_buku():
    print("\n=== TAMBAH BUKU BARU ===")
    kode = input("Kode buku: ").strip()
    if not kode:
        print("Error: kode buku tidak boleh kosong.")
        return
    if cari_index_kode(kode) != -1:
        print(f"Error: kode buku '{kode}' sudah digunakan.")
        return
    judul = input("Judul: ").strip()
    if not judul:
        print("Error: judul tidak boleh kosong.")
        return
    pengarang = input("Pengarang: ").strip()
    if not pengarang:
        print("Error: pengarang tidak boleh kosong.")
        return
    genre = input("Genre: ").strip()
    if not genre:
        print("Error: genre tidak boleh kosong.")
        return
    try:
        tahun = int(input("Tahun terbit: ").strip())
    except ValueError:
        print("Error: tahun terbit harus berupa angka bulat.")
        return
    tahun_sekarang = date.today().year
    if tahun <= 0 or tahun > tahun_sekarang:
        print(f"Error: tahun terbit harus antara 1 sampai {tahun_sekarang}.")
        return

    buku = {
        "kode_buku": kode, "judul": judul, "pengarang": pengarang,
        "genre": genre, "tahun_terbit": tahun, "status": "Tersedia",
    }
    _inti_tambah(buku)
    push_undo({"aksi": "TAMBAH", "kode_buku": kode, "data_pulih": "-"})
    catat_riwayat("TAMBAH", kode, judul, "-", ringkasan_buku(buku))
    print(f"Buku '{judul}' dengan kode {kode} berhasil ditambahkan ke koleksi.")


# ---------------- F2 / F3 / F5 ----------------

def tampilkan_semua_buku():
    print("\n=== SEMUA BUKU ===")
    tampilkan_tabel(koleksi_buku, tampilkan_ringkasan=True)


def cari_buku():
    print("\n=== CARI BUKU ===")
    print("1. Berdasarkan kode buku (Exact Match)")
    print("2. Berdasarkan judul buku (Partial Match)")
    pilihan = input("Pilih mode pencarian (1/2): ").strip()
    if pilihan not in ("1", "2"):
        print("Error: pilihan pencarian harus 1 atau 2.")
        return
    kata_kunci = input("Masukkan kata kunci: ").strip()
    if not kata_kunci:
        print("Error: kata kunci tidak boleh kosong.")
        return
    if pilihan == "1":
        index = cari_index_kode(kata_kunci)
        hasil = [koleksi_buku[index]] if index != -1 else []
        jenis = "kode"
    else:
        hasil = [b for b in koleksi_buku
                 if kata_kunci.casefold() in b["judul"].casefold()]
        jenis = "judul"
    if not hasil:
        print(f"Buku dengan {jenis} '{kata_kunci}' tidak ditemukan.")
        return
    if pilihan == "1":
        print("Detail buku ditemukan:")
        for atribut, nilai in hasil[0].items():
            print(f"{atribut}: {nilai}")
    else:
        print(f"Jumlah hasil ditemukan: {len(hasil)}")
        tampilkan_tabel(hasil)


def filter_buku_genre():
    print("\n=== FILTER BUKU BERDASARKAN GENRE ===")
    genre = input("Masukkan genre yang dicari: ").strip()
    if not genre:
        print("Error: genre tidak boleh kosong.")
        return
    hasil = [b for b in koleksi_buku if genre.casefold() in b["genre"].casefold()]
    if not hasil:
        print(f"Tidak ada buku dengan genre '{genre}'.")
        return
    print(f"Menampilkan buku genre: {genre} ({len(hasil)} buku ditemukan).")
    tampilkan_tabel(hasil)


# ---------------- F4 (Q2: hormati antrean) ----------------

def update_status_buku():
    print("\n=== UPDATE STATUS BUKU ===")
    kode = input("Masukkan kode buku: ").strip()
    if not kode:
        print("Error: kode buku tidak boleh kosong.")
        return
    index = cari_index_kode(kode)
    if index == -1:
        print(f"Error: buku dengan kode '{kode}' tidak ditemukan.")
        return
    buku = koleksi_buku[index]
    kode_resmi = buku["kode_buku"]
    print(f"Judul          : {buku['judul']}")
    print(f"Pengarang      : {buku['pengarang']}")
    print(f"Status saat ini: {buku['status']}")

    if buku["status"] == "Tersedia":
        # Q2: pemeriksaan SEBELUM konfirmasi; pinjam langsung ditolak bila ada antrean.
        if cek_antrean(kode_resmi):
            print(
                f"Buku '{buku['judul']}' tidak dapat dipinjam langsung karena "
                f"memiliki {jumlah_antrean(kode_resmi)} pemesan di antrean. "
                "Gunakan menu Layani pemesan."
            )
            return
        if input("Lanjutkan peminjaman buku? (y/n): ").strip().casefold() != "y":
            print("Peminjaman dibatalkan.")
            return
        status_lama = buku["status"]
        _inti_ubah_status(index, "Dipinjam")
        push_undo({"aksi": "PINJAM", "kode_buku": kode_resmi,
                   "data_pulih": status_lama})
        catat_riwayat("PINJAM", kode_resmi, buku["judul"], "Tersedia", "Dipinjam")
        print(f"Buku '{buku['judul']}' berhasil dipinjam.")
        return

    if buku["status"] == "Dipinjam":
        if input("Lanjutkan pengembalian buku? (y/n): ").strip().casefold() != "y":
            print("Pengembalian dibatalkan.")
            return
        status_lama = buku["status"]
        _inti_ubah_status(index, "Tersedia")
        push_undo({"aksi": "KEMBALI", "kode_buku": kode_resmi,
                   "data_pulih": status_lama})
        catat_riwayat("KEMBALI", kode_resmi, buku["judul"], "Dipinjam", "Tersedia")
        print(f"Buku '{buku['judul']}' berhasil dikembalikan.")
        # Q2: pengembalian tetap normal, hanya menambah informasi antrean.
        if cek_antrean(kode_resmi):
            print(
                f"Buku '{buku['judul']}' memiliki {jumlah_antrean(kode_resmi)} "
                "pemesan di antrean. Gunakan menu Layani pemesan."
            )
        return

    print("Status buku tidak dikenali; perubahan tidak dilakukan.")


# ---------------- F6 (Q2: hormati antrean) ----------------

def hapus_buku():
    print("\n=== HAPUS BUKU ===")
    kode = input("Masukkan kode buku yang akan dihapus: ").strip()
    if not kode:
        print("Error: kode buku tidak boleh kosong.")
        return
    index = cari_index_kode(kode)
    if index == -1:
        print(f"Buku dengan kode '{kode}' tidak ditemukan.")
        return
    buku = koleksi_buku[index]
    kode_resmi = buku["kode_buku"]
    print(f"Judul    : {buku['judul']}")
    print(f"Pengarang: {buku['pengarang']}")
    print(f"Genre    : {buku['genre']}")
    print(f"Status   : {buku['status']}")

    # Semua penolakan diperiksa SEBELUM konfirmasi.
    if buku["status"] == "Dipinjam":
        print("Buku tidak dapat dihapus karena sedang dipinjam.")
        return
    if cek_antrean(kode_resmi):
        print(
            f"Buku '{buku['judul']}' tidak dapat dihapus karena masih memiliki "
            f"{jumlah_antrean(kode_resmi)} pemesan di antrean. "
            "Layani atau keluarkan pemesan terlebih dahulu."
        )
        return
    if input("Yakin menghapus buku ini? (y/n): ").strip().casefold() != "y":
        print("Penghapusan dibatalkan.")
        return

    salinan = deepcopy(buku)          # salinan untuk pemulihan Undo
    posisi = index                    # catat posisi SEBELUM data dikeluarkan
    _inti_hapus(index)
    push_undo({"aksi": "HAPUS", "kode_buku": kode_resmi,
               "data_pulih": salinan, "posisi": posisi})
    catat_riwayat("HAPUS", kode_resmi, salinan["judul"],
                  ringkasan_buku(salinan), "-")
    print(f"Buku '{salinan['judul']}' berhasil dihapus dari koleksi.")


# ---------------- U3 + U4 ----------------

def undo_aksi_terakhir():
    entri = pop_undo()
    if entri is None:
        print("Tidak ada aksi yang bisa dibatalkan.")
        return

    aksi = entri["aksi"]
    kode = entri["kode_buku"]
    data_pulih = entri["data_pulih"]
    index = cari_index_kode(kode)

    if aksi == "TAMBAH":
        if index == -1:
            print(f"Undo gagal: buku {kode} tidak ditemukan.")
            push_undo(entri)
            return
        judul = koleksi_buku[index]["judul"]
        ringkas = ringkasan_buku(koleksi_buku[index])   # ambil SEBELUM dihapus
        _inti_hapus(index)
        catat_riwayat("UNDO", kode, judul, ringkas, "-", aksi_dibatalkan="TAMBAH")
        print(f"Undo berhasil: penambahan buku '{judul}' dibatalkan.")

    elif aksi in ("PINJAM", "KEMBALI"):
        if index == -1:
            print(f"Undo gagal: buku {kode} tidak ditemukan.")
            push_undo(entri)
            return
        status_sebelum = koleksi_buku[index]["status"]
        judul = koleksi_buku[index]["judul"]
        _inti_ubah_status(index, data_pulih)
        catat_riwayat("UNDO", kode, judul, status_sebelum, data_pulih,
                      aksi_dibatalkan=aksi)
        if aksi == "PINJAM":
            print(f"Undo berhasil: peminjaman buku '{judul}' dibatalkan. "
                  "Status dikembalikan dari Dipinjam menjadi Tersedia.")
        else:
            print(f"Undo berhasil: pengembalian buku '{judul}' dibatalkan. "
                  "Status dikembalikan dari Tersedia menjadi Dipinjam.")

    elif aksi == "HAPUS":
        if index != -1:
            print(f"Undo gagal: kode buku {kode} sudah digunakan.")
            push_undo(entri)
            return
        buku_pulih = deepcopy(data_pulih)
        judul = buku_pulih["judul"]
        ringkas = ringkasan_buku(buku_pulih)
        posisi = max(0, min(entri["posisi"], len(koleksi_buku)))
        _inti_sisip(posisi, buku_pulih)               # kembali ke posisi semula
        catat_riwayat("UNDO", kode, judul, "-", ringkas, aksi_dibatalkan="HAPUS")
        print(f"Undo berhasil: buku '{judul}' dikembalikan ke koleksi.")

    else:
        print("Undo gagal: jenis aksi tidak dikenali.")
        push_undo(entri)


# ---------------- U5 ----------------

def lihat_aksi_terakhir():
    if undo_stack.is_empty():          # cek dulu, baru peek
        print("Tidak ada aksi yang bisa dibatalkan.")
        return
    jumlah = undo_stack.size()
    entri = undo_stack.peek()          # wajib peek, ukuran stack tidak berubah
    print(f"Aksi yang bisa dibatalkan: {jumlah}")
    aksi = entri["aksi"]
    kode = entri["kode_buku"]
    if aksi in ("PINJAM", "KEMBALI"):
        print(f"Aksi terakhir: {aksi} buku {kode} (status lama: {entri['data_pulih']})")
    elif aksi == "HAPUS":
        print(f"Aksi terakhir: {aksi} buku {kode} "
              f"(judul: {entri['data_pulih'].get('judul', '-')}, posisi: {entri['posisi']})")
    else:
        print(f"Aksi terakhir: {aksi} buku {kode}")


# ---------------- Q3 ----------------

def pesan_buku():
    print("\n=== PESAN BUKU ===")
    kode = input("Masukkan kode buku: ").strip()
    if not kode:
        print("Kode buku tidak boleh kosong.")
        return
    index = cari_index_kode(kode)
    if index == -1:
        print(f"Buku dengan kode '{kode}' tidak ditemukan dalam koleksi.")
        return
    buku = koleksi_buku[index]
    kode_resmi = buku["kode_buku"]
    if bisa_dipinjam_langsung(buku):
        print(f"Buku '{buku['judul']}' tersedia dan tidak ada antrean. "
              "Gunakan menu Update status untuk meminjam.")
        return
    nama = input("Nama pemesan: ").strip()
    if not nama:
        print("Nama pemesan tidak boleh kosong.")
        return
    try:
        item = tambah_pemesan(kode_resmi, nama)
    except (TypeError, ValueError) as error:
        print(f"Pendaftaran gagal: {error}")
        return
    clear_undo()                       # Q3 sukses: stack undo dikosongkan
    posisi = jumlah_antrean(kode_resmi)
    print(f"Pemesan {item['nama_pemesan']} masuk antrean buku '{buku['judul']}' "
          f"(no. pesan {item['no_pesan']}, posisi {posisi}).")
    print("Stack Undo dikosongkan setelah pendaftaran antrean berhasil.")


# ---------------- Q4 + Q5 ----------------

def layani_pemesan_buku():
    print("\n=== LAYANI PEMESAN ===")
    kode = input("Masukkan kode buku: ").strip()
    if not kode:
        print("Kode buku tidak boleh kosong.")
        return
    index = cari_index_kode(kode)
    if index == -1:
        print(f"Buku dengan kode '{kode}' tidak ditemukan dalam koleksi.")
        return
    buku = koleksi_buku[index]
    kode_resmi = buku["kode_buku"]

    # Semua validasi SEBELUM pemesan ditampilkan.
    if not cek_antrean(kode_resmi):
        print(f"Tidak ada pemesan untuk buku '{buku['judul']}'.")
        return
    if buku["status"] != "Tersedia":
        print(f"Buku '{buku['judul']}' masih berstatus Dipinjam. "
              "Pemesan baru bisa dilayani setelah buku dikembalikan.")
        return

    pemesan = lihat_pemesan_terdepan(kode_resmi)      # front(), tanpa dequeue
    print(f"Pemesan terdepan: {pemesan['nama_pemesan']} (no. pesan {pemesan['no_pesan']})")

    while True:
        pilihan = input("Pilih tindakan: (y) pinjamkan, (t) tidak jadi, (n) kembali: ").strip().casefold()
        if pilihan in ("y", "t", "n"):
            break
        print("Pilihan tidak valid. Masukkan y, t, atau n.")

    if pilihan == "n":
        print(f"Proses dibatalkan. Pemesan {pemesan['nama_pemesan']} "
              "tetap berada di urutan terdepan.")
        return

    if pilihan == "t":
        keluar = layani_pemesan(kode_resmi)           # dequeue hanya setelah t
        print(f"Pemesan {keluar['nama_pemesan']} dikeluarkan dari antrean (tidak jadi).")
        return

    dilayani = layani_pemesan(kode_resmi)             # dequeue hanya setelah y
    _inti_ubah_status(index, "Dipinjam")              # fungsi inti, BUKAN F4
    catat_riwayat("PINJAM_ANTREAN", kode_resmi, buku["judul"],
                  "Tersedia", "Dipinjam", keterangan=dilayani["nama_pemesan"])
    clear_undo()                                      # Q5: stack undo dikosongkan
    print(f"Buku '{buku['judul']}' dipinjamkan kepada {dilayani['nama_pemesan']} "
          f"(no. pesan {dilayani['no_pesan']}). Status diubah: Tersedia menjadi Dipinjam.")
    print("Stack Undo dikosongkan setelah pelayanan peminjaman berhasil.")


# ---------------- Q6 ----------------

def lihat_antrean_pemesanan():
    print("\n=== ANTREAN PEMESANAN SELURUH BUKU ===")
    tampilkan_semua_antrean(koleksi_buku)


# ---------------- alias kompatibilitas ----------------

def undo_aksi():
    undo_aksi_terakhir()


def daftar_pemesan_buku():
    pesan_buku()


def proses_antrean_buku():
    layani_pemesan_buku()


def lihat_semua_antrean():
    lihat_antrean_pemesanan()