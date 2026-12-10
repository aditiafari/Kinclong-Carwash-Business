# Carwash (Flask + MySQL)

0. Jika database sudah berisi data dari versi sebelumnya, jalankan `migrasi_v5.sql` (tanpa menghapus data), lalu isi Harga Dasar di menu Ukuran Kendaraan dan sesuaikan menu Tarif (kini berisi harga tambahan paket). Lewati langkah 1.
1. Import `schema.sql` lewat phpMyAdmin (tab Import). PERHATIAN: database `carwash_db` lama akan dihapus.
2. `py -m pip install -r requirements.txt`
3. Jika password MySQL tidak kosong: `$env:DB_PASS="passwordmu"` (PowerShell)
4. `py app.py`, buka http://127.0.0.1:5000
5. Login pertama: **admin / admin123** (segera ganti lewat menu Akun).

Urutan mengisi data: Ukuran Kendaraan (atur batas volume) > Jenis Layanan > Paket Layanan > Tarif > Membership (pilih paket layanan) > Karyawan (kasir, pencuci, manajer) > Pelanggan > Kendaraan > Anggota Membership > Bahan > Bahan Masuk, lalu buat Transaksi.
