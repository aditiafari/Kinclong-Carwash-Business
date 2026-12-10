-- Jalankan SEKALI di database yang sudah berisi data (tanpa menghapusnya)
USE carwash_db;
ALTER TABLE membership ADD COLUMN nama_membership VARCHAR(50) NOT NULL DEFAULT 'Membership' AFTER id_paket;
UPDATE membership m JOIN paket_layanan p ON p.id_paket=m.id_paket SET m.nama_membership=CONCAT('Membership ', p.nama_paket);
