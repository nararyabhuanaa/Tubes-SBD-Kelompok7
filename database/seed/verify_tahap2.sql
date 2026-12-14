USE IF_05_03;

SELECT 'mhs' AS tabel, COUNT(*) AS jumlah_baris FROM mhs
UNION ALL SELECT 'mata_kuliah', COUNT(*) FROM mata_kuliah
UNION ALL SELECT 'dosen', COUNT(*) FROM dosen
UNION ALL SELECT 'dosen_mata_kuliah', COUNT(*) FROM dosen_mata_kuliah
UNION ALL SELECT 'krs', COUNT(*) FROM krs
UNION ALL SELECT 'users', COUNT(*) FROM users
UNION ALL SELECT 'audit_log', COUNT(*) FROM audit_log;

SELECT
    table_name AS tabel,
    table_rows AS estimasi_baris,
    ROUND(data_length / 1024 / 1024, 2) AS data_mb,
    ROUND(index_length / 1024 / 1024, 2) AS index_mb,
    ROUND((data_length + index_length) / 1024 / 1024, 2) AS total_mb
FROM information_schema.TABLES
WHERE table_schema = 'IF_05_03'
ORDER BY total_mb DESC;

SELECT
    asal,
    COUNT(*) AS jumlah_mhs,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM mhs), 2) AS persen
FROM mhs
GROUP BY asal
ORDER BY jumlah_mhs DESC
LIMIT 10;

SELECT
    semester,
    COUNT(*) AS jumlah_krs,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM krs), 2) AS persen
FROM krs
GROUP BY semester
ORDER BY semester;

SELECT
    COALESCE(nilai, 'NULL (Aktif)') AS nilai,
    COUNT(*) AS jumlah_krs,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM krs), 2) AS persen
FROM krs
GROUP BY nilai
ORDER BY jumlah_krs DESC;

SELECT
    (SELECT COUNT(*) FROM krs k LEFT JOIN mhs m ON k.nim = m.nim WHERE m.nim IS NULL) AS orphan_krs_mhs,
    (SELECT COUNT(*) FROM krs k LEFT JOIN mata_kuliah mk ON k.kode_mk = mk.kode_mk WHERE mk.kode_mk IS NULL) AS orphan_krs_mk,
    (SELECT COUNT(*) FROM krs k LEFT JOIN dosen_mata_kuliah d ON k.id_dosen_mk = d.id_dosen_mk WHERE d.id_dosen_mk IS NULL) AS orphan_krs_dmk,
    (SELECT COUNT(*) FROM dosen_mata_kuliah d LEFT JOIN dosen ds ON d.nidn = ds.nidn WHERE ds.nidn IS NULL) AS orphan_dmk_dosen,
    (SELECT COUNT(*) FROM dosen_mata_kuliah d LEFT JOIN mata_kuliah mk ON d.kode_mk = mk.kode_mk WHERE mk.kode_mk IS NULL) AS orphan_dmk_mk,
    (SELECT MIN(sisa_kuota) FROM dosen_mata_kuliah) AS min_sisa_kuota,
    (SELECT COUNT(*) FROM dosen_mata_kuliah WHERE sisa_kuota > 0) AS kelas_masih_tersedia;
