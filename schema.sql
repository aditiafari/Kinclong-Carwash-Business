DROP DATABASE IF EXISTS carwash_db;
CREATE DATABASE carwash_db CHARACTER SET utf8mb4;
USE carwash_db;

CREATE TABLE Pelanggan(
  p_id VARCHAR(5) PRIMARY KEY, p_nama VARCHAR(200) NOT NULL,
  p_nomor_hp VARCHAR(14), p_tanggal_daftar DATE NOT NULL
) ENGINE=InnoDB;

CREATE TABLE Kendaraan(
  kd_id VARCHAR(5) PRIMARY KEY, kd_plat_nomor VARCHAR(14) NOT NULL UNIQUE,
  kd_jenis_kendaraan VARCHAR(100), kd_volume DECIMAL(13,3),
  kd_pelanggan VARCHAR(5) NOT NULL,
  CONSTRAINT fk_kd_pelanggan FOREIGN KEY (kd_pelanggan) REFERENCES Pelanggan(p_id) ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE Karyawan(
  k_id VARCHAR(5) PRIMARY KEY, k_nama VARCHAR(200) NOT NULL, k_nomor_hp VARCHAR(14),
  k_tanggal_masuk DATE NOT NULL, k_jabatan VARCHAR(100),
  k_status_kerja ENUM('aktif','nonaktif') NOT NULL DEFAULT 'aktif'
) ENGINE=InnoDB;

CREATE TABLE Layanan(
  l_id VARCHAR(5) PRIMARY KEY, l_nama_layanan VARCHAR(150) NOT NULL, l_deskripsi TEXT,
  l_tarif_layanan INT NOT NULL, l_status_layanan ENUM('aktif','nonaktif') NOT NULL DEFAULT 'aktif'
) ENGINE=InnoDB;

CREATE TABLE Paket_Membership(
  pm_id VARCHAR(5) PRIMARY KEY, pm_nama VARCHAR(150) NOT NULL, pm_harga INT NOT NULL,
  pm_durasi INT NOT NULL COMMENT 'hari', pm_persen_diskon DECIMAL(4,2) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE Membership(
  m_id VARCHAR(5) PRIMARY KEY, m_tanggal_mulai DATE NOT NULL, m_tanggal_berakhir DATE NOT NULL,
  m_status ENUM('aktif','nonaktif','kedaluwarsa') NOT NULL DEFAULT 'aktif',
  m_pelanggan VARCHAR(5) NOT NULL, m_paket_membership VARCHAR(5) NOT NULL,
  CONSTRAINT fk_m_pelanggan FOREIGN KEY (m_pelanggan) REFERENCES Pelanggan(p_id) ON DELETE RESTRICT,
  CONSTRAINT fk_m_paket FOREIGN KEY (m_paket_membership) REFERENCES Paket_Membership(pm_id) ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE Cuci_Kendaraan(
  c_id VARCHAR(5) PRIMARY KEY, c_tanggal_pesan DATE NOT NULL,
  c_harga_dasar INT NOT NULL DEFAULT 0, c_harga_layanan INT NOT NULL DEFAULT 0,
  c_persen_diskon DECIMAL(4,2) NOT NULL DEFAULT 0, c_total_harga INT NOT NULL DEFAULT 0,
  c_status_pemesanan ENUM('menunggu','diproses','selesai','dibatalkan') NOT NULL DEFAULT 'menunggu',
  c_kendaraan VARCHAR(5) NOT NULL, c_membership VARCHAR(5) NULL, c_karyawan VARCHAR(5) NOT NULL,
  CONSTRAINT fk_c_kendaraan FOREIGN KEY (c_kendaraan) REFERENCES Kendaraan(kd_id) ON DELETE RESTRICT,
  CONSTRAINT fk_c_membership FOREIGN KEY (c_membership) REFERENCES Membership(m_id) ON DELETE RESTRICT,
  CONSTRAINT fk_c_karyawan FOREIGN KEY (c_karyawan) REFERENCES Karyawan(k_id) ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE Detail_Cuci(
  dc_id INT AUTO_INCREMENT PRIMARY KEY, dc_cuci VARCHAR(5) NOT NULL, dc_layanan VARCHAR(5) NOT NULL,
  dc_harga INT NOT NULL,
  CONSTRAINT fk_dc_cuci FOREIGN KEY (dc_cuci) REFERENCES Cuci_Kendaraan(c_id) ON DELETE CASCADE,
  CONSTRAINT fk_dc_layanan FOREIGN KEY (dc_layanan) REFERENCES Layanan(l_id) ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE Pembayaran(
  pb_id VARCHAR(5) PRIMARY KEY, pb_metode_pembayaran VARCHAR(100) NOT NULL, pb_jumlah_bayar INT NOT NULL DEFAULT 0, pb_tanggal_bayar DATE,
  pb_status_pembayaran ENUM('belum_bayar','lunas','dibatalkan') NOT NULL DEFAULT 'belum_bayar',
  pb_cuci_kendaraan VARCHAR(5) NULL, pb_membership VARCHAR(5) NULL,
  CONSTRAINT fk_pb_cuci FOREIGN KEY (pb_cuci_kendaraan) REFERENCES Cuci_Kendaraan(c_id) ON DELETE RESTRICT,
  CONSTRAINT fk_pb_membership FOREIGN KEY (pb_membership) REFERENCES Membership(m_id) ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE Pengguna(
  u_id INT AUTO_INCREMENT PRIMARY KEY, u_username VARCHAR(50) NOT NULL UNIQUE,
  u_password VARCHAR(255) NOT NULL, u_peran ENUM('admin','kasir') NOT NULL DEFAULT 'kasir'
) ENGINE=InnoDB;

CREATE TABLE Tarif_Dasar(
  td_id VARCHAR(5) PRIMARY KEY, td_jenis_kendaraan VARCHAR(100) NOT NULL UNIQUE, td_tarif INT NOT NULL
) ENGINE=InnoDB;

-- Data contoh
INSERT INTO Tarif_Dasar VALUES ('TD001','Sedan',20000),('TD002','SUV',30000);
INSERT INTO Pelanggan VALUES ('P0001','Budi Santoso','081234567890','2026-01-10'),('P0002','Siti Aminah','081298765432','2026-02-05');
INSERT INTO Kendaraan VALUES ('V0001','L 1234 AB','Sedan',2.5,'P0001'),('V0002','W 5678 CD','SUV',3.2,'P0002');
INSERT INTO Karyawan VALUES ('K0001','Andi Pratama','081111222333','2025-06-01','Pencuci','aktif');
INSERT INTO Layanan VALUES ('L0001','Cuci Biasa','Cuci eksterior',30000,'aktif'),('L0002','Wax','Pelapis kilap',50000,'aktif'),('L0003','Vakum Interior','Bersih kabin',25000,'aktif');
INSERT INTO Paket_Membership VALUES ('PK001','Silver',200000,30,10.00),('PK002','Gold',500000,90,20.00);
INSERT INTO Membership VALUES ('M0001','2026-11-01','2026-12-01','aktif','P0001','PK001');
