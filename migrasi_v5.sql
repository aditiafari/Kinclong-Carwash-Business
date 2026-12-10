-- Jalankan SEKALI di database yang sudah berisi data (tanpa menghapusnya)
USE carwash_db;
ALTER TABLE ukuran_kendaraan ADD COLUMN harga_dasar DECIMAL(12,2) NOT NULL DEFAULT 0;
ALTER TABLE transaksi ADD COLUMN harga_dasar DECIMAL(12,2) NOT NULL DEFAULT 0 AFTER tanggal_pesan,
                      ADD COLUMN harga_paket DECIMAL(12,2) NOT NULL DEFAULT 0 AFTER harga_dasar;
UPDATE transaksi SET harga_paket = harga;
CREATE TABLE layanan_tambahan(
  id_tambahan INT AUTO_INCREMENT PRIMARY KEY, id_transaksi INT NOT NULL, id_paket INT NOT NULL, harga DECIMAL(12,2) NOT NULL,
  UNIQUE (id_transaksi, id_paket),
  FOREIGN KEY (id_transaksi) REFERENCES transaksi(id_transaksi) ON DELETE CASCADE,
  FOREIGN KEY (id_paket) REFERENCES paket_layanan(id_paket)) ENGINE=InnoDB;
