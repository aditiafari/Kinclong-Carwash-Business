# Carwash (Flask + MySQL)

0. Jika database lama sudah berisi data, jalankan `migrasi_v2.sql` (bukan schema.sql).
1. Import database baru: `mysql -u root -p < schema.sql`
2. `pip install -r requirements.txt`
3. Atur koneksi (opsional): `set DB_USER=root` dan `set DB_PASS=passwordmu` (Windows) atau `export ...` (Linux/Mac)
4. `python app.py`, lalu buka http://127.0.0.1:5000
5. Login pertama: **admin / admin123** (segera ganti lewat database).

Struktur: `app.py` (semua logika), `templates/` (tampilan), `schema.sql` (database + data contoh).
Menambah tabel CRUD baru cukup menambah satu entri di dict `T` pada `app.py`.
