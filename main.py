"""
Sistem Perpustakaan Mini - Tahap 1 sampai Tahap 4.
Jalankan dengan: python main.py
"""

from buku import (
    tambah_buku, tampilkan_semua_buku, cari_buku, update_status_buku,
    filter_buku_genre, hapus_buku, undo_aksi_terakhir, lihat_aksi_terakhir,
    pesan_buku, layani_pemesan_buku, lihat_antrean_pemesanan,
)
from riwayat import (
    tampilkan_seluruh_riwayat, tampilkan_riwayat_per_buku, tampilkan_riwayat_terbaru,
)


def tampilkan_menu():
    print("\n" + "=" * 54)
    print("             SISTEM PERPUSTAKAAN MINI")
    print("=" * 54)
    print("1. Tambah buku baru")
    print("2. Tampilkan semua buku")
    print("3. Cari buku")
    print("4. Update status buku (pinjam/kembali)")
    print("5. Filter buku berdasarkan genre")
    print("6. Hapus buku")
    print("-" * 54)
    print("7. Tampilkan seluruh riwayat (R2)")
    print("8. Riwayat per buku (R3)")
    print("9. Riwayat terbaru (R4)")
    print("-" * 54)
    print("10. Undo aksi terakhir (U3)")
    print("11. Lihat aksi terakhir (U5)")
    print("-" * 54)
    print("12. Pesan buku (Q3)")
    print("13. Layani pemesan (Q4)")
    print("14. Lihat antrean pemesanan (Q6)")
    print("0. Keluar")
    print("=" * 54)


def main():
    while True:
        tampilkan_menu()
        pilihan = input("Pilih menu (0-14): ").strip()
        if pilihan == "1":
            tambah_buku()
        elif pilihan == "2":
            tampilkan_semua_buku()
        elif pilihan == "3":
            cari_buku()
        elif pilihan == "4":
            update_status_buku()
        elif pilihan == "5":
            filter_buku_genre()
        elif pilihan == "6":
            hapus_buku()
        elif pilihan == "7":
            tampilkan_seluruh_riwayat()
        elif pilihan == "8":
            tampilkan_riwayat_per_buku()
        elif pilihan == "9":
            tampilkan_riwayat_terbaru()
        elif pilihan == "10":
            undo_aksi_terakhir()
        elif pilihan == "11":
            lihat_aksi_terakhir()
        elif pilihan == "12":
            pesan_buku()
        elif pilihan == "13":
            layani_pemesan_buku()
        elif pilihan == "14":
            lihat_antrean_pemesanan()
        elif pilihan == "0":
            print("Terima kasih. Program Sistem Perpustakaan Mini selesai.")
            break
        else:
            print("Pilihan tidak valid. Masukkan angka 0 sampai 14.")


if __name__ == "__main__":
    main()