# KINCLONG Carwash
# HTML (front end)
# Python--flask (back end)
# MySQL (database)

Cara pemasangan:
    1. Import `schema.sql` lewat phpMyAdmin (tab Import). PERHATIAN: database `carwash_db` lama akan dihapus.
    2. `py -m pip install -r requirements.txt`
    3. Jika password MySQL tidak kosong: `$env:DB_PASS="passwordmu"` (PowerShell)
    4. `py app.py`, buka http://127.0.0.1:5000
    5. Login pertama: **admin / admin123** (bisa diganti lewat menu akun di website).

Data bisa diisi lewat phpMyAdmin atau lewat website