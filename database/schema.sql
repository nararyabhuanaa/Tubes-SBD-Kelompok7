CREATE DATABASE IF NOT EXISTS IF_05_03
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;
USE IF_05_03;

-- 1. Tabel Master: Mahasiswa
CREATE TABLE mhs (
    nim BIGINT PRIMARY KEY,
    nama_depan VARCHAR(50) NOT NULL,
    nama_belakang VARCHAR(50) NOT NULL,
    jenis_kelamin CHAR(1) NOT NULL,
    no_hp VARBINARY(255) NOT NULL,
    asal VARCHAR(50) NOT NULL,
    CONSTRAINT chk_mhs_jk CHECK (jenis_kelamin IN ('L', 'P'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. Tabel Master: Mata Kuliah
CREATE TABLE mata_kuliah (
    kode_mk VARCHAR(10) PRIMARY KEY,
    nama_mk VARCHAR(100) NOT NULL,
    sks INT NOT NULL,
    CONSTRAINT chk_mk_sks CHECK (sks BETWEEN 1 AND 6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. Tabel Master: Dosen
CREATE TABLE dosen (
    nidn VARCHAR(15) PRIMARY KEY,
    nama_dosen VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    prodi VARCHAR(60) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. Tabel Transaksi Pengajaran Dosen per Mata Kuliah
CREATE TABLE dosen_mata_kuliah (
    id_dosen_mk INT AUTO_INCREMENT PRIMARY KEY,
    nidn VARCHAR(15) NOT NULL,
    kode_mk VARCHAR(10) NOT NULL,
    tahun_ajaran VARCHAR(15) NOT NULL,
    semester_ajar ENUM('Ganjil', 'Genap') NOT NULL,
    kuota INT NOT NULL,
    sisa_kuota INT NOT NULL,
    CONSTRAINT chk_dmk_kuota CHECK (kuota > 0),
    CONSTRAINT chk_dmk_sisa_kuota CHECK (sisa_kuota >= 0 AND sisa_kuota <= kuota),
    CONSTRAINT uq_dmk_pengajaran UNIQUE (nidn, kode_mk, tahun_ajaran, semester_ajar),
    CONSTRAINT fk_dmk_nidn FOREIGN KEY (nidn)
        REFERENCES dosen (nidn)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    CONSTRAINT fk_dmk_kode_mk FOREIGN KEY (kode_mk)
        REFERENCES mata_kuliah (kode_mk)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. Tabel Transaksi Utama: KRS
CREATE TABLE krs (
    id_krs BIGINT AUTO_INCREMENT PRIMARY KEY,
    nim BIGINT NOT NULL,
    kode_mk VARCHAR(10) NOT NULL,
    id_dosen_mk INT NOT NULL,
    semester INT NOT NULL,
    nilai CHAR(2) NULL,
    tanggal_ambil DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_krs_semester CHECK (semester BETWEEN 1 AND 14),
    CONSTRAINT chk_krs_nilai CHECK (nilai IS NULL OR nilai IN ('A', 'A-', 'B+', 'B', 'B-', 'C+', 'C', 'D', 'E')),
    CONSTRAINT uq_krs_mhs_kelas UNIQUE (nim, id_dosen_mk),
    CONSTRAINT fk_krs_nim FOREIGN KEY (nim)
        REFERENCES mhs (nim)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    CONSTRAINT fk_krs_kode_mk FOREIGN KEY (kode_mk)
        REFERENCES mata_kuliah (kode_mk)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    CONSTRAINT fk_krs_id_dosen_mk FOREIGN KEY (id_dosen_mk)
        REFERENCES dosen_mata_kuliah (id_dosen_mk)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 6. Tabel Autentikasi Multi-Role
CREATE TABLE users (
    id_user INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('admin', 'dosen', 'mahasiswa') NOT NULL,
    nim BIGINT NULL UNIQUE,
    nidn VARCHAR(15) NULL UNIQUE,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_users_nim FOREIGN KEY (nim)
        REFERENCES mhs (nim)
        ON DELETE SET NULL
        ON UPDATE CASCADE,
    CONSTRAINT fk_users_nidn FOREIGN KEY (nidn)
        REFERENCES dosen (nidn)
        ON DELETE SET NULL
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 7. Tabel Audit Log
CREATE TABLE audit_log (
    id_log BIGINT AUTO_INCREMENT PRIMARY KEY,
    pelaku VARCHAR(100) NOT NULL,
    aksi ENUM('INSERT', 'UPDATE', 'DELETE') NOT NULL,
    nama_tabel VARCHAR(50) NOT NULL,
    id_record VARCHAR(50) NOT NULL,
    detail_lama JSON NULL,
    detail_baru JSON NULL,
    waktu DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Index Strategis
CREATE INDEX idx_mhs_asal ON mhs (asal);

CREATE INDEX idx_mk_nama_mk ON mata_kuliah (nama_mk);

CREATE INDEX idx_dosen_prodi ON dosen (prodi);
CREATE INDEX idx_dosen_nama ON dosen (nama_dosen);

CREATE INDEX idx_dmk_kode_mk ON dosen_mata_kuliah (kode_mk);
CREATE INDEX idx_dmk_periode ON dosen_mata_kuliah (tahun_ajaran, semester_ajar);

CREATE INDEX idx_krs_kode_mk ON krs (kode_mk);
CREATE INDEX idx_krs_id_dosen_mk ON krs (id_dosen_mk);
CREATE INDEX idx_krs_tanggal_ambil ON krs (tanggal_ambil);
CREATE INDEX idx_krs_sem_tgl ON krs (semester, tanggal_ambil);

CREATE INDEX idx_audit_tabel_waktu ON audit_log (nama_tabel, waktu);
