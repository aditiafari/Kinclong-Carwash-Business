-- Jalankan SEKALI jika database lama sudah berisi data (tanpa menghapusnya)
USE carwash_db;
ALTER TABLE Pembayaran ADD COLUMN pb_jumlah_bayar INT NOT NULL DEFAULT 0 AFTER pb_metode_pembayaran;
UPDATE Pembayaran b JOIN Cuci_Kendaraan c ON c.c_id=b.pb_cuci_kendaraan SET b.pb_jumlah_bayar=c.c_total_harga;
CREATE TABLE Tarif_Dasar(
  td_id VARCHAR(5) PRIMARY KEY, td_jenis_kendaraan VARCHAR(100) NOT NULL UNIQUE, td_tarif INT NOT NULL
) ENGINE=InnoDB;
INSERT INTO Tarif_Dasar VALUES ('TD001','Sedan',20000),('TD002','SUV',30000);
