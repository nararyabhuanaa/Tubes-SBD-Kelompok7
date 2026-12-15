# Tahap 5: Manajemen Backup, Point-In-Time Recovery (PITR), dan Analisis RPO/RTO

**Kelompok:** 7  
**Database:** `IF_05_03` (MySQL 8.0.30 pada Docker Container `tubes_sbd_mysql`)  
**Total Data Uji:** > 1.200.000 baris (7 tabel: `mhs`, `dosen`, `mata_kuliah`, `dosen_mata_kuliah`, `krs`, `users`, `audit_log`)

---

## 1. Strategi Backup & Retensi

| Jenis Backup | Mekanisme / Tools | Jadwal Eksekusi | Retensi Penyimpanan | Tujuan |
| :--- | :--- | :--- | :--- | :--- |
| **Full Backup** | `mysqldump --single-transaction --flush-logs --master-data=2` + kompresi `gzip` (`backup_auto.sh`) | Harian (pukul 02.00 WIB via `cron`) | **7 hari** (rotasi otomatis via `find -mtime +7 -delete`) | Snapshot konsisten seluruh struktur & 1,2 juta baris data tanpa mengunci tabel InnoDB (`--single-transaction`). |
| **Incremental / Transaction Log** | MySQL Binary Log (`log_bin = ON`, `binlog_format = ROW`) | Real-time (setiap transaksi komit) | Mengikuti siklus flush log harian + 7 hari arsip binlog | Mencatat perubahan data tingkat baris (*row-level*) secara berkelanjutan di antara jadwal Full Backup. |

---

## 2. Ringkasan Pengujian & Verifikasi Integritas (`CHECKSUM TABLE`)

1. **Verifikasi Awal (`5.1` & `5.2`):** Binary logging aktif dalam format `ROW`. Nilai *checksum* awal seluruh tabel dicatat sebelum simulasi (contoh: `krs = 33333190234`, `mhs = 2731201804`, `dosen = 2850774828`).
2. **Full Backup Awal (`5.3`):** `mysqldump` menghasilkan berkas `full_backup_awal.sql` berukuran **67 MB** (dan terkompresi menjadi **19 MB** pada skrip otomasi `backup_auto.sh`).
3. **Simulasi Bencana & PITR (`5.4` & `5.5`):**
   * Transaksi baru dijalankan dan stempel waktu dicatat pada **`2026-12-15 17:14:14`**, diikuti simulasi bencana penghapusan tabel (`DROP TABLE krs`).
   * Pemulihan dilakukan dengan mengembalikan `full_backup_awal.sql` lalu memutar ulang binary log `mysql-bin.000006` menggunakan `mysqlbinlog --stop-datetime="2026-12-15 17:14:14"`.
   * **Hasil Verifikasi:** Seluruh 7 tabel kembali lengkap dan hasil `CHECKSUM TABLE` pasca-pemulihan identik 100% dengan kondisi awal (`krs = 33333190234`).

---

## 3. Analisis Recovery Point Objective (RPO) & Recovery Time Objective (RTO)

* **Recovery Point Objective (RPO) — Target: `< 1 menit` (Mendekati Nol / Near-Zero Data Loss)**
  * **Analisis:** Karena `log_bin = ON` dengan `binlog_format = ROW` aktif setiap saat, setiap transaksi yang telah di-*commit* langsung tertulis ke dalam berkas binary log pada volume persisten Docker (`mysql_data`). Jika terjadi kegagalan sistem atau kesalahan manusia (*human error* seperti `DROP`/`DELETE`), data dapat dipulihkan hingga detik terakhir sebelum insiden terjadi. Potensi kehilangan data hanya terbatas pada transaksi yang belum ter-commit saat server mati mendadak (< 1 detik dengan `innodb_flush_log_at_trx_commit=1`).
* **Recovery Time Objective (RTO) — Target: `< 5 menit` (Aktual Pengujian: `± 45 detik`)**
  * **Analisis:** Berdasarkan pengujian langsung pada dataset 1,2 juta baris (67 MB dump SQL):
    1. Identifikasi waktu bencana & berkas binary log terakhir (`SHOW BINARY LOGS`): **± 10 detik**.
    2. Restore Full Backup (`full_backup_awal.sql` ke `IF_05_03`): **± 25 detik**.
    3. Replay Binary Log dengan `--stop-datetime` & verifikasi `CHECKSUM TABLE`: **± 10 detik**.
  * Total waktu pemulihan aktual sekitar **45 detik**, jauh di bawah batas toleransi maksimal sistem akademik sebesar 5 menit.
