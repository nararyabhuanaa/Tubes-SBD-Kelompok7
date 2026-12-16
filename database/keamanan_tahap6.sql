-- ============================================================================
-- TAHAP 6: IMPLEMENTASI KEAMANAN DATABASE (RBAC, LEAST PRIVILEGE, VIEW, AUDIT)
-- Database: IF_05_03 | Kelompok 7
-- ============================================================================

USE IF_05_03;

-- ----------------------------------------------------------------------------
-- 1. ROLE-BASED ACCESS CONTROL (RBAC) - PEMBUATAN ROLE & HAK AKSES
-- ----------------------------------------------------------------------------
DROP ROLE IF EXISTS 'role_admin_db', 'role_dosen', 'role_mahasiswa';
CREATE ROLE 'role_admin_db', 'role_dosen', 'role_mahasiswa';

-- Role 1: Admin Akademik (Akses penuh pada data akademik utama)
GRANT SELECT, INSERT, UPDATE, DELETE ON IF_05_03.mhs TO 'role_admin_db';
GRANT SELECT, INSERT, UPDATE, DELETE ON IF_05_03.dosen TO 'role_admin_db';
GRANT SELECT, INSERT, UPDATE, DELETE ON IF_05_03.mata_kuliah TO 'role_admin_db';
GRANT SELECT, INSERT, UPDATE, DELETE ON IF_05_03.dosen_mata_kuliah TO 'role_admin_db';
GRANT SELECT, INSERT, UPDATE, DELETE ON IF_05_03.krs TO 'role_admin_db';
GRANT SELECT, INSERT, UPDATE, DELETE ON IF_05_03.users TO 'role_admin_db';
GRANT SELECT ON IF_05_03.audit_log TO 'role_admin_db';

-- Role 2: Dosen (Lihat jadwal ajar, daftar mahasiswa publik, & input nilai KRS)
GRANT SELECT ON IF_05_03.dosen TO 'role_dosen';
GRANT SELECT ON IF_05_03.mata_kuliah TO 'role_dosen';
GRANT SELECT ON IF_05_03.dosen_mata_kuliah TO 'role_dosen';
GRANT SELECT ON IF_05_03.krs TO 'role_dosen';
GRANT UPDATE (nilai) ON IF_05_03.krs TO 'role_dosen';

-- Role 3: Mahasiswa (Lihat katalog MK, kelola KRS sendiri, & ubah no_hp sendiri)
GRANT SELECT ON IF_05_03.mata_kuliah TO 'role_mahasiswa';
GRANT SELECT, INSERT ON IF_05_03.krs TO 'role_mahasiswa';
GRANT UPDATE (no_hp) ON IF_05_03.mhs TO 'role_mahasiswa';

-- ----------------------------------------------------------------------------
-- 2. PEMBUATAN USER & PENERAPAN DEFAULT ROLE (HOST '%')
-- ----------------------------------------------------------------------------
DROP USER IF EXISTS 'admin_akademik'@'%', 'dosen_db'@'%', 'mhs_db'@'%';

CREATE USER 'admin_akademik'@'%' IDENTIFIED BY 'AdminAkademik!2026';
CREATE USER 'dosen_db'@'%' IDENTIFIED BY 'DosenDb!2026';
CREATE USER 'mhs_db'@'%' IDENTIFIED BY 'MhsDb!2026';

GRANT 'role_admin_db' TO 'admin_akademik'@'%';
GRANT 'role_dosen' TO 'dosen_db'@'%';
GRANT 'role_mahasiswa' TO 'mhs_db'@'%';

SET DEFAULT ROLE ALL TO 'admin_akademik'@'%', 'dosen_db'@'%', 'mhs_db'@'%';

-- Pemenuhan syarat rubrik: satu pengaturan akses dengan WITH GRANT OPTION
GRANT SELECT ON IF_05_03.audit_log TO 'admin_akademik'@'%' WITH GRANT OPTION;

-- ----------------------------------------------------------------------------
-- 3. PRINSIP LEAST PRIVILEGE - AKUN KHUSUS APLIKASI WEB (siakad_app)
-- ----------------------------------------------------------------------------
DROP USER IF EXISTS 'siakad_app'@'%';
CREATE USER 'siakad_app'@'%' IDENTIFIED BY 'SiakadApp!2026';

GRANT SELECT, INSERT, UPDATE, DELETE ON IF_05_03.mhs TO 'siakad_app'@'%';
GRANT SELECT, INSERT, UPDATE, DELETE ON IF_05_03.mata_kuliah TO 'siakad_app'@'%';
GRANT SELECT, INSERT ON IF_05_03.krs TO 'siakad_app'@'%';
GRANT SELECT, UPDATE ON IF_05_03.dosen_mata_kuliah TO 'siakad_app'@'%';
GRANT SELECT ON IF_05_03.dosen TO 'siakad_app'@'%';
GRANT SELECT ON IF_05_03.users TO 'siakad_app'@'%';
GRANT SELECT, INSERT ON IF_05_03.audit_log TO 'siakad_app'@'%';

-- ----------------------------------------------------------------------------
-- 4. PEMBATASAN AKSES KOLOM SENSITIF VIA VIEW (TANPA KOLOM no_hp)
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_mhs_publik AS
SELECT
    nim,
    nama_depan,
    nama_belakang,
    jenis_kelamin,
    asal
FROM mhs;

GRANT SELECT ON IF_05_03.v_mhs_publik TO 'role_dosen', 'role_mahasiswa';

FLUSH PRIVILEGES;

-- ----------------------------------------------------------------------------
-- 5. AUDIT TRAIL OTOMATIS (TRIGGER PADA TABEL KRS - FORMAT JSON VALID)
-- ----------------------------------------------------------------------------
DROP TRIGGER IF EXISTS trg_audit_krs_insert;
DROP TRIGGER IF EXISTS trg_audit_krs_update;
DROP TRIGGER IF EXISTS trg_audit_krs_delete;

DELIMITER $$

CREATE TRIGGER trg_audit_krs_insert
AFTER INSERT ON krs
FOR EACH ROW
BEGIN
    INSERT INTO audit_log (pelaku, aksi, nama_tabel, id_record, detail_lama, detail_baru)
    VALUES (
        CURRENT_USER(),
        'INSERT',
        'krs',
        CAST(NEW.id_krs AS CHAR),
        NULL,
        JSON_OBJECT('nim', NEW.nim, 'kode_mk', NEW.kode_mk, 'nilai', NEW.nilai)
    );
END$$

CREATE TRIGGER trg_audit_krs_update
AFTER UPDATE ON krs
FOR EACH ROW
BEGIN
    INSERT INTO audit_log (pelaku, aksi, nama_tabel, id_record, detail_lama, detail_baru)
    VALUES (
        CURRENT_USER(),
        'UPDATE',
        'krs',
        CAST(NEW.id_krs AS CHAR),
        JSON_OBJECT('nilai', OLD.nilai),
        JSON_OBJECT('nilai', NEW.nilai)
    );
END$$

CREATE TRIGGER trg_audit_krs_delete
AFTER DELETE ON krs
FOR EACH ROW
BEGIN
    INSERT INTO audit_log (pelaku, aksi, nama_tabel, id_record, detail_lama, detail_baru)
    VALUES (
        CURRENT_USER(),
        'DELETE',
        'krs',
        CAST(OLD.id_krs AS CHAR),
        JSON_OBJECT('nim', OLD.nim, 'kode_mk', OLD.kode_mk, 'nilai', OLD.nilai),
        NULL
    );
END$$

DELIMITER ;
