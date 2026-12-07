DROP DATABASE IF EXISTS carwash_db;
CREATE DATABASE carwash_db CHARACTER SET utf8mb4;
USE carwash_db;

CREATE TABLE pelanggan(
  id_pelanggan INT AUTO_INCREMENT PRIMARY KEY, nama VARCHAR(100) NOT NULL,
  no_hp VARCHAR(15) UNIQUE, tanggal_daftar DATE NOT NULL) ENGINE=InnoDB;

CREATE TABLE membership(
  id_membership INT AUTO_INCREMENT PRIMARY KEY, id_pelanggan INT NOT NULL UNIQUE,
  tanggal_bergabung DATE NOT NULL, status_member VARCHAR(10) NOT NULL DEFAULT 'aktif',
  CONSTRAINT ck_member CHECK (status_member IN ('aktif','nonaktif')),
  FOREIGN KEY (id_pelanggan) REFERENCES pelanggan(id_pelanggan)) ENGINE=InnoDB;

CREATE TABLE ukuran_kendaraan(
  id_ukuran INT AUTO_INCREMENT PRIMARY KEY, nama_ukuran VARCHAR(20) NOT NULL UNIQUE,
  keterangan VARCHAR(100)) ENGINE=InnoDB;

CREATE TABLE kendaraan(
  id_kendaraan INT AUTO_INCREMENT PRIMARY KEY, id_pelanggan INT NOT NULL, id_ukuran INT NOT NULL,
  plat_nomor VARCHAR(15) NOT NULL UNIQUE,
  FOREIGN KEY (id_pelanggan) REFERENCES pelanggan(id_pelanggan),
  FOREIGN KEY (id_ukuran) REFERENCES ukuran_kendaraan(id_ukuran)) ENGINE=InnoDB;

CREATE TABLE karyawan(
  id_karyawan INT AUTO_INCREMENT PRIMARY KEY, nama VARCHAR(100) NOT NULL, no_hp VARCHAR(15) UNIQUE,
  peran VARCHAR(10) NOT NULL, tanggal_masuk DATE NOT NULL, status_kerja VARCHAR(10) NOT NULL DEFAULT 'aktif',
  CONSTRAINT ck_peran CHECK (peran IN ('kasir','pencuci','manajer')),
  CONSTRAINT ck_kerja CHECK (status_kerja IN ('aktif','nonaktif'))) ENGINE=InnoDB;

CREATE TABLE jenis_layanan(
  id_jenis INT AUTO_INCREMENT PRIMARY KEY, nama_jenis VARCHAR(20) NOT NULL UNIQUE,
  waktu_bayar VARCHAR(20) NOT NULL, syarat_kunjungan_gratis INT NOT NULL DEFAULT 0,
  CONSTRAINT ck_waktu CHECK (waktu_bayar IN ('di_awal','di_akhir')),
  CONSTRAINT ck_syarat CHECK (syarat_kunjungan_gratis >= 0)) ENGINE=InnoDB;

CREATE TABLE paket_layanan(
  id_paket INT AUTO_INCREMENT PRIMARY KEY, id_jenis INT NOT NULL, nama_paket VARCHAR(50) NOT NULL,
  deskripsi VARCHAR(255), status_paket VARCHAR(10) NOT NULL DEFAULT 'aktif',
  CONSTRAINT ck_paket CHECK (status_paket IN ('aktif','nonaktif')),
  FOREIGN KEY (id_jenis) REFERENCES jenis_layanan(id_jenis)) ENGINE=InnoDB;

CREATE TABLE bahan(
  id_bahan INT AUTO_INCREMENT PRIMARY KEY, nama_bahan VARCHAR(50) NOT NULL UNIQUE, satuan VARCHAR(10) NOT NULL,
  stok DECIMAL(10,2) NOT NULL DEFAULT 0, stok_minimum DECIMAL(10,2) NOT NULL DEFAULT 0,
  CONSTRAINT ck_stok CHECK (stok >= 0)) ENGINE=InnoDB;

CREATE TABLE tarif(
  id_paket INT NOT NULL, id_ukuran INT NOT NULL, harga DECIMAL(12,2) NOT NULL,
  PRIMARY KEY (id_paket, id_ukuran),
  FOREIGN KEY (id_paket) REFERENCES paket_layanan(id_paket),
  FOREIGN KEY (id_ukuran) REFERENCES ukuran_kendaraan(id_ukuran)) ENGINE=InnoDB;

CREATE TABLE transaksi(
  id_transaksi INT AUTO_INCREMENT PRIMARY KEY, id_kendaraan INT NOT NULL, id_paket INT NOT NULL, id_kasir INT NOT NULL,
  tanggal_pesan DATETIME NOT NULL, harga DECIMAL(12,2) NOT NULL, is_gratis BOOLEAN NOT NULL DEFAULT FALSE,
  status VARCHAR(10) NOT NULL DEFAULT 'menunggu', waktu_mulai DATETIME NULL, waktu_selesai DATETIME NULL,
  CONSTRAINT ck_status CHECK (status IN ('menunggu','diproses','selesai','batal')),
  FOREIGN KEY (id_kendaraan) REFERENCES kendaraan(id_kendaraan),
  FOREIGN KEY (id_paket) REFERENCES paket_layanan(id_paket),
  FOREIGN KEY (id_kasir) REFERENCES karyawan(id_karyawan)) ENGINE=InnoDB;

CREATE TABLE penugasan(
  id_transaksi INT NOT NULL, id_karyawan INT NOT NULL, tugas VARCHAR(10) NOT NULL,
  PRIMARY KEY (id_transaksi, id_karyawan),
  CONSTRAINT ck_tugas CHECK (tugas IN ('cuci','vakum','poles')),
  FOREIGN KEY (id_transaksi) REFERENCES transaksi(id_transaksi) ON DELETE CASCADE,
  FOREIGN KEY (id_karyawan) REFERENCES karyawan(id_karyawan)) ENGINE=InnoDB;

CREATE TABLE pembayaran(
  id_pembayaran INT AUTO_INCREMENT PRIMARY KEY, id_transaksi INT NOT NULL UNIQUE,
  metode VARCHAR(10) NOT NULL, jumlah_bayar DECIMAL(12,2) NOT NULL, tanggal_bayar DATETIME NOT NULL,
  CONSTRAINT ck_metode CHECK (metode IN ('tunai','transfer','qris')),
  FOREIGN KEY (id_transaksi) REFERENCES transaksi(id_transaksi)) ENGINE=InnoDB;

CREATE TABLE bahan_masuk(
  id_bahan_masuk INT AUTO_INCREMENT PRIMARY KEY, id_bahan INT NOT NULL, id_manajer INT NOT NULL,
  tanggal_masuk DATE NOT NULL, jumlah DECIMAL(10,2) NOT NULL, keterangan VARCHAR(255),
  CONSTRAINT ck_masuk CHECK (jumlah > 0),
  FOREIGN KEY (id_bahan) REFERENCES bahan(id_bahan),
  FOREIGN KEY (id_manajer) REFERENCES karyawan(id_karyawan)) ENGINE=InnoDB;

CREATE TABLE pemakaian_bahan(
  id_transaksi INT NOT NULL, id_bahan INT NOT NULL, jumlah DECIMAL(10,2) NOT NULL,
  PRIMARY KEY (id_transaksi, id_bahan), CONSTRAINT ck_pakai CHECK (jumlah > 0),
  FOREIGN KEY (id_transaksi) REFERENCES transaksi(id_transaksi) ON DELETE CASCADE,
  FOREIGN KEY (id_bahan) REFERENCES bahan(id_bahan)) ENGINE=InnoDB;

CREATE TABLE pengguna(
  u_id INT AUTO_INCREMENT PRIMARY KEY, u_username VARCHAR(50) NOT NULL UNIQUE,
  u_password VARCHAR(255) NOT NULL, u_peran VARCHAR(10) NOT NULL DEFAULT 'kasir',
  CONSTRAINT ck_upr CHECK (u_peran IN ('admin','kasir'))) ENGINE=InnoDB;

-- Data contoh
INSERT INTO ukuran_kendaraan VALUES (1,'Kecil','City car'),(2,'Sedang','Sedan/MPV'),(3,'Besar','SUV/Pickup');
INSERT INTO jenis_layanan VALUES (1,'Cuci','di_akhir',5),(2,'Detailing','di_awal',0);
INSERT INTO paket_layanan VALUES (1,1,'Cuci Reguler','Sabun dan bilas','aktif'),(2,1,'Cuci Premium','Cuci dan vakum','aktif'),(3,2,'Poles Body','Poles dan wax','aktif');
INSERT INTO tarif VALUES (1,1,25000),(1,2,30000),(1,3,40000),(2,1,45000),(2,2,55000),(2,3,70000),(3,1,150000),(3,2,200000),(3,3,250000);
INSERT INTO pelanggan VALUES (1,'Budi Santoso','081234567890','2026-01-10'),(2,'Siti Aminah','081298765432','2026-02-05');
INSERT INTO membership VALUES (1,1,'2026-11-01','aktif');
INSERT INTO kendaraan VALUES (1,1,2,'L 1234 AB'),(2,2,3,'W 5678 CD');
INSERT INTO karyawan VALUES (1,'Rina','081100000001','kasir','2025-06-01','aktif'),(2,'Andi Pratama','081100000002','pencuci','2025-06-01','aktif'),(3,'Pak Hendra','081100000003','manajer','2024-01-15','aktif');
INSERT INTO bahan VALUES (1,'Sabun Mobil','liter',20,5),(2,'Wax','kg',5,1);
INSERT INTO bahan_masuk(id_bahan,id_manajer,tanggal_masuk,jumlah,keterangan) VALUES (1,3,'2026-12-01',20,'Stok awal'),(2,3,'2026-12-01',5,'Stok awal');
