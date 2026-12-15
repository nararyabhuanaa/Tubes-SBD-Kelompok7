USE IF_05_03;

-- Quota bounds check
SELECT
    COUNT(*) AS jumlah_kelas_kuota_negatif,
    MIN(sisa_kuota) AS min_sisa_kuota,
    MAX(sisa_kuota) AS max_sisa_kuota
FROM dosen_mata_kuliah
WHERE sisa_kuota < 0
   OR sisa_kuota > kuota;

-- New KRS rows inserted during load/stress tests
SELECT
    COUNT(*) AS total_krs_saat_ini,
    SUM(CASE WHEN id_krs > 1000000 THEN 1 ELSE 0 END) AS krs_baru_hasil_tes,
    COUNT(DISTINCT CASE WHEN id_krs > 1000000 THEN id_dosen_mk END) AS kelas_terdampak_tes
FROM krs;

-- Quota reconciliation: (kuota - sisa_kuota) == COUNT(krs)
SELECT
    d.id_dosen_mk,
    d.kode_mk,
    d.kuota,
    d.sisa_kuota,
    (d.kuota - d.sisa_kuota) AS terpakai_di_dmk,
    COUNT(k.id_krs) AS total_krs_aktual,
    ((d.kuota - d.sisa_kuota) - COUNT(k.id_krs)) AS selisih
FROM dosen_mata_kuliah d
JOIN krs k ON k.id_dosen_mk = d.id_dosen_mk
WHERE d.id_dosen_mk IN (SELECT DISTINCT id_dosen_mk FROM krs WHERE id_krs > 1000000)
GROUP BY d.id_dosen_mk, d.kode_mk, d.kuota, d.sisa_kuota
ORDER BY ABS((d.kuota - d.sisa_kuota) - COUNT(k.id_krs)) DESC, d.sisa_kuota ASC
LIMIT 20;

-- Duplicate (nim, id_dosen_mk) check
SELECT nim, id_dosen_mk, COUNT(*) AS duplikat
FROM krs
WHERE id_krs > 1000000
GROUP BY nim, id_dosen_mk
HAVING COUNT(*) > 1;

-- Top slow queries
SELECT
    COUNT(*) AS frekuensi,
    MAX(query_time) AS max_time,
    SEC_TO_TIME(ROUND(AVG(TIME_TO_SEC(query_time)), 3)) AS avg_time,
    MAX(rows_examined) AS max_rows_examined,
    LEFT(CONVERT(sql_text USING utf8mb4), 160) AS sql_ringkas
FROM mysql.slow_log
WHERE db = 'IF_05_03'
GROUP BY LEFT(CONVERT(sql_text USING utf8mb4), 160)
ORDER BY max_time DESC
LIMIT 10;

-- Server & InnoDB status metrics
SHOW GLOBAL STATUS WHERE Variable_name IN (
    'Threads_connected',
    'Max_used_connections',
    'Slow_queries',
    'Questions',
    'Innodb_row_lock_waits',
    'Innodb_row_lock_time',
    'Innodb_row_lock_time_avg',
    'Innodb_row_lock_time_max',
    'Com_commit',
    'Com_rollback'
);
