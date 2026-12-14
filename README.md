# Carwash (Flask + MySQL)

1. Import `schema.sql` lewat phpMyAdmin (tab Import). PERHATIAN: database `carwash_db` lama akan dihapus.
2. `py -m pip install -r requirements.txt`
3. Jika password MySQL tidak kosong: `$env:DB_PASS="passwordmu"` (PowerShell)
4. `py app.py`, buka http://127.0.0.1:5000
5. Login pertama: **admin / admin123** (segera ganti lewat menu Akun).

Urutan mengisi data: Ukuran Kendaraan (batas volume maksimum) > Layanan > Tarif Layanan > Paket Layanan > Karyawan (kasir, pencuci, operator, manajer) > Pelanggan > Kendaraan > Membership (daftarkan kendaraan) > Bahan > Bahan Masuk, lalu buat Transaksi.
