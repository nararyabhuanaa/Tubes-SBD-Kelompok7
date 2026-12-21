# Sistem Informasi Akademik (`IF_05_03`) — Tugas Besar Sistem Basis Data

Repositori ini berisi implementasi aplikasi web sederhana beserta pengujian performa, pemulihan bencana, dan keamanan basis data pada **MySQL 8.x (InnoDB)** dengan skala data besar (**minimal 1.000.000 baris**), sebagai pengembangan dari studi kasus _Indexing Project_ (Group Assignment #1).

- **Mata Kuliah:** Sistem Basis Data
- **Kelas / Kelompok:** IF 05-03 / Kelompok 7
- **Dosen Pengampu:** Dr. Tanzilal Mustaqim, S.Kom., M.Kom (TZL)
- **Institusi:** Fakultas Informatika, Universitas Telkom (2026)

---

## Anggota Kelompok

| No  | Nama Lengkap                     | NIM            | Pembagian Tugas                                                                                                         |
| :-: | :------------------------------- | :------------- | :---------------------------------------------------------------------------------------------------------------------- |
|  1  | I Gusti Ngurah Gede Nararya B. K | `108072500014` | Tahap 1 (ERD, schema), Tahap 2 (generator data), Docker Compose, Tahap 4 (JMeter), Tahap 7 (laporan PDF)               |
|  2  | Achmad Farel Ramadhani           | `108072500071` | Tahap 3 (aplikasi web, diagram arsitektur), Tahap 6 kode aplikasi (bcrypt, .env, SQL Injection), Tahap 7 (video demo)   |
|  3  | Lalu Subaki Ahyar                | `108072500090` | Tahap 5 (backup, PITR), Tahap 6 database (CIA, RBAC, AES, audit_log), Tahap 7 (slide presentasi)                        |

---

## Gambaran Umum & Arsitektur Sistem

Aplikasi ini mengelola data akademik dasar meliputi data mahasiswa (`mhs`), mata kuliah (`mata_kuliah`), Kartu Rencana Studi (`krs` sebagai tabel transaksi utama berkapasitas $\ge 1.000.000$ baris), serta tabel transaksi dan pendukung keamanan lainnya.

### Teknologi yang Digunakan

- **DBMS:** MySQL 8.x (Engine: `InnoDB`, Binary Logging aktif)
- **Backend:** Python + FastAPI (Uvicorn, mysql-connector-python dengan connection pool)
- **Frontend:** HTML + CSS + JavaScript (tanpa framework)
- **Data Generator:** Python + Faker (`id_ID`) + `LOAD DATA LOCAL INFILE`
- **Load & Stress Testing:** Apache JMeter
- **Containerization:** Docker & Docker Compose

---

## Desain Database & Entity Relationship Diagram (Tahap 1)

Skema database `IF_05_03` didefinisikan pada `database/schema.sql` dan `docs/erd.dbml`, terdiri dari **7 tabel InnoDB** (`mhs`, `mata_kuliah`, `dosen`, `dosen_mata_kuliah`, `krs`, `users`, `audit_log`) lengkap dengan *Primary Key*, *Foreign Key*, *Check Constraint*, *Unique Constraint*, dan indeks strategis.

![ERD](docs/erd.png)

---

## Panduan Setup & Menjalankan Data Generator (Tahap 2)

### 1. Konfigurasi File `.env`

Salin file contoh `.env.example` menjadi `.env` di root repositori:

```powershell
Copy-Item .env.example .env
```

Lalu sesuaikan nilainya di `.env`:

- `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` — kredensial koneksi MySQL untuk administrasi/seeding (default: `127.0.0.1:3306`, database `IF_05_03`). Jika MySQL Laragon lokal sedang berjalan di port `3306`, ubah `DB_PORT=3307` agar tidak bentrok dengan container Docker.
- `APP_DB_USER`, `APP_DB_PASSWORD` — kredensial akun MySQL khusus aplikasi berhak minimal (`siakad_app` / `SiakadApp!2026`, dibentuk oleh `database/keamanan_tahap6.sql`).
- `AES_SECRET_KEY` — kunci rahasia (minimal 32 karakter) untuk enkripsi `mhs.no_hp` (`AES_ENCRYPT`). **Wajib identik** dengan kunci yang dipakai backend untuk `AES_DECRYPT`.
- `JWT_SECRET` — kunci rahasia autentikasi aplikasi web (Tahap 3).

> **Catatan:** File `.env` dan folder `database/seed/generated/` (berisi CSV hasil generator ~64 MB) sudah dimasukkan ke `.gitignore` dan tidak ikut di-commit ke Git.

### 2. Menjalankan MySQL via Docker Compose

Untuk memulai container MySQL 8.0.30 (`IF_05_03` otomatis diinisialisasi dari `database/schema.sql`, lengkap dengan `--local-infile=1` dan binary logging):

```powershell
docker compose up -d mysql
```

Untuk mengulang dari kondisi bersih (menghapus volume database Docker dan membuat ulang skema dari awal):

```powershell
docker compose down -v
docker compose up -d mysql
```

Pastikan status container sudah `healthy` sebelum menjalankan generator:

```powershell
docker ps --filter "name=tubes_sbd_mysql"
```

### 3. Instalasi Dependensi Python

Disarankan menggunakan virtual environment (`.venv`) di root repositori:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r database/seed/requirements.txt
```

*(Jika PowerShell menolak `Activate.ps1` karena Execution Policy, jalankan `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` terlebih dahulu, atau panggil langsung `.\.venv\Scripts\pip.exe` dan `.\.venv\Scripts\python.exe`. Pada Linux/macOS, aktifkan venv dengan `source .venv/bin/activate`.)*

### 4. Menjalankan Generator Data (1.000.000 Baris `krs`)

Jalankan perintah berikut dari root repositori:

```powershell
python database/seed/generate_data.py
```

Skrip akan melakukan 2 tahap secara otomatis:
1. Menghasilkan 6 file CSV di `database/seed/generated/` (`mhs`: 50.000, `mata_kuliah`: 3.000, `dosen`: 3.000, `dosen_mata_kuliah`: 20.000, `krs`: 1.000.000, `users`: 603).
2. Memuat seluruh CSV ke MySQL menggunakan `LOAD DATA LOCAL INFILE` berdasarkan konfigurasi di `.env` (berjalan lancar baik ke MySQL Docker maupun Laragon lokal).

**Opsi CLI yang tersedia:**
- `python database/seed/generate_data.py --generate-only` — hanya membuat file CSV tanpa memuat ke MySQL.
- `python database/seed/generate_data.py --load-only` — memuat CSV yang sudah ada ke MySQL.
- `python database/seed/generate_data.py --reset` — mengosongkan (`TRUNCATE`) seluruh tabel seed terlebih dahulu lalu mengisi ulang dari awal. Secara default, skrip **menolak dijalankan dua kali** jika tabel sudah berisi data untuk mencegah data dobel.

### 5. Verifikasi Hasil Data

Jalankan query verifikasi jumlah baris, ukuran tabel, distribusi tidak seragam, dan integritas foreign key (`orphan = 0`):

```powershell
Get-Content database/seed/verify_tahap2.sql | docker exec -i tubes_sbd_mysql mysql -uroot
```

*(Tambahkan `-p<DB_PASSWORD>` bila `DB_PASSWORD` di `.env` tidak kosong.)*

---

## Daftar Akun Uji Coba (`users`)

Generator otomatis membuat **603 akun** dengan password ter-hash menggunakan **bcrypt (`rounds=10`, format `$2b$10$...`)**:

| Role | Username | Jumlah | Password Default | Relasi (`nim` / `nidn`) |
| :--- | :--- | :---: | :--- | :--- |
| `admin` | `admin`, `admin1`, `admin2` | 3 | `AdminIF0503!2026` | `NULL` |
| `dosen` | `dosen001` s.d. `dosen100` | 100 | `DosenIF0503!2026` | `nidn` `0401000001` s.d. `0401000100` |
| `mahasiswa` | `mhs001` s.d. `mhs500` | 500 | `MhsIF0503!2026` | `nim` `108072000001` s.d. `108072000500` |

---

## Aplikasi Web (Tahap 3)

Aplikasi SIAKAD & KRS: **Python FastAPI** (backend), **HTML + JavaScript** (frontend), **MySQL 8** (database).

![Arsitektur](docs/arsitektur.png)

### Cara menjalankan (Docker Compose)

1. Siapkan `.env` (salin dari `.env.example`, isi `DB_PASSWORD`, `AES_SECRET_KEY`, `JWT_SECRET`, serta `APP_DB_USER=siakad_app` dan `APP_DB_PASSWORD=SiakadApp!2026`).
2. Nyalakan MySQL terlebih dahulu:
   ```powershell
   docker compose up -d mysql
   ```
3. Isi data (sekali saja, lihat bagian generator di atas):
   ```powershell
   python database/seed/generate_data.py
   ```
4. Terapkan konfigurasi keamanan Tahap 6 agar akun aplikasi `siakad_app` (dan RBAC/VIEW/trigger) terbentuk:
   ```powershell
   Get-Content database/keamanan_tahap6.sql -Raw | docker exec -i tubes_sbd_mysql mysql -uroot
   ```
5. Jalankan seluruh layanan termasuk aplikasi web:
   ```powershell
   docker compose up -d --build
   ```
6. Buka http://localhost:8000 (aplikasi) atau http://localhost:8000/docs (dokumentasi API).
7. Login memakai akun pada bagian **Daftar Akun Uji Coba** (misalnya `admin` / `AdminIF0503!2026`).
8. Untuk demo SQL Injection, tambahkan `ENABLE_SQLI_DEMO=true` di `.env`, lalu jalankan ulang `docker compose up -d --build`. Matikan lagi setelah demo, karena endpoint tersebut sengaja rentan dan hanya untuk lokal.

> **Catatan keamanan (Tahap 6):** Koneksi backend ke MySQL menggunakan akun khusus aplikasi (`siakad_app`) dengan hak akses minimal (*least privilege*) yang diatur melalui variabel di `.env`, bukan akun superuser `root`. Password pengguna disimpan dalam bentuk hash `bcrypt`, nomor HP mahasiswa (`mhs.no_hp`) dienkripsi menggunakan `AES_ENCRYPT`, seluruh query utama memakai *prepared statement* untuk mencegah SQL Injection, dan perubahan data dicatat ke `audit_log`.

### Cara menjalankan tanpa Docker untuk backend

```
pip install -r backend/requirements.txt
cd backend
uvicorn app.main:app --reload
```
Pastikan `DB_HOST=127.0.0.1` di `.env` dan MySQL sudah menyala.

### Fitur per role

| Role | Fitur |
|---|---|
| Admin | CRUD mahasiswa dan mata kuliah, lihat KRS, laporan, demo SQL Injection |
| Dosen | Lihat kelas, KRS kelas yang diampu, laporan |
| Mahasiswa | Ambil KRS (transaksi), lihat KRS sendiri |

### Endpoint utama

| Endpoint | Fungsi |
|---|---|
| `POST /api/login` | Login, mengembalikan token JWT |
| `GET/POST/PUT/DELETE /api/mhs` | CRUD mahasiswa (admin) |
| `GET/POST/PUT/DELETE /api/mata-kuliah` | CRUD mata kuliah |
| `GET /api/kelas` | Daftar kelas dan sisa kuota |
| `GET /api/krs` | Cari/filter KRS dengan paginasi (tabel 1 juta baris) |
| `POST /api/krs/ambil` | Transaksi: kurangi kuota dan tambah KRS |
| `GET /api/laporan/top-mk` | Laporan 10 mata kuliah terbanyak diambil |
| `GET /api/demo/rentan` dan `/api/demo/aman` | Demo SQL Injection (aktif jika `ENABLE_SQLI_DEMO=true`, hanya lokal) |

---

## Load & Stress Testing (Tahap 4)

Pengujian beban menggunakan **Apache JMeter 5.6.3** (mode non-GUI) ke endpoint lokal `http://127.0.0.1:8000` dengan durasi **2 menit (120 detik) per tahap**.

### Komponen

- `jmeter/rencana.jmx` — 4 skenario (`POST /api/login` 10%, `GET /api/krs` 50%, `GET /api/laporan/top-mk` 20%, `GET /api/kelas` → `POST /api/krs/ambil` 20%) dengan `CSV Data Set Config`, `JSON Extractor`, `Uniform Random Timer`, dan `Response Assertion`.
- `jmeter/profiles/` — 6 profil beban 2 menit: `load` (25 VU normal) dan stress bertahap `stress10`, `stress25`, `stress50`, `stress100`, `stress200`.
- `jmeter/prepare_test_data.py` — Generator 7 CSV dinamis, aktivasi `slow_query_log` (`long_query_time = 0.5`), snapshot & restore baseline (`krs = 1.000.000`, `audit_log = 2`).
- `jmeter/run_tests.ps1` — Skrip helper menjalankan tiap profil non-GUI dan menghasilkan HTML Report Dashboard di `jmeter/results/*_report/`.
- `jmeter/results/{load_report,stress200_report,stress_after_report}/` — 3 laporan HTML Dashboard utama (beban normal 25 VU, titik jenuh 200 VU, dan uji ulang 200 VU sesudah optimasi indeks) yang tersimpan langsung di repositori; file log mentah `*.jtl` diabaikan oleh `.gitignore`.
- `jmeter/verify_consistency.sql` & `database/optimasi_tahap4.sql` — Verifikasi konsistensi kuota (`sisa_kuota < 0` = 0, rekonsiliasi HTTP 201 vs `COUNT(krs)`), analisis `mysql.slow_log`, dan optimasi *covering index* `idx_krs_sem_mk`.

### Cara Menjalankan

```powershell
# 1. Siapkan slow_query_log (0,5 dtk), snapshot baseline, 7 CSV dinamis, lalu restart backend agar berlaku di pool
.\.venv\Scripts\python.exe jmeter\prepare_test_data.py --enable-slow-log --snapshot --generate
docker compose restart backend

# 2. Jalankan pengujian non-GUI (2 menit/tahap) & generate HTML Dashboard Report
cd jmeter
C:\tools\apache-jmeter-5.6.3\bin\jmeter.bat -n -t rencana.jmx -q profiles\load.properties -l results\load.jtl -e -o results\load_report -f
C:\tools\apache-jmeter-5.6.3\bin\jmeter.bat -n -t rencana.jmx -q profiles\stress200.properties -l results\stress200.jtl -e -o results\stress200_report -f

# (Atau lewat helper PowerShell:)
.\run_tests.ps1 -Profile load
.\run_tests.ps1 -Profile stress200

# 3. Verifikasi konsistensi kuota & slow query log
cd ..
Get-Content jmeter\verify_consistency.sql -Raw | docker exec -i tubes_sbd_mysql mysql -uroot --table

# 4. Terapkan covering index & bersihkan transaksi uji setelah selesai
Get-Content database\optimasi_tahap4.sql -Raw | docker exec -i tubes_sbd_mysql mysql -uroot
.\.venv\Scripts\python.exe jmeter\prepare_test_data.py --restore
```

### Ringkasan Hasil (Durasi 2 Menit/Tahap, Kriteria Lulus: `p95 < 2.000 ms` & `Error < 1%`)

| Tahap | VU | Sampel | Throughput | Med | p95 Total | p95 S3 (`top-mk`) | p99 Total | Error % | Status / Konsistensi |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| Load Test | 25 | 5.222 | 43,59 req/s | 12,0 ms | 640,8 ms | 1.159,0 ms | 1.009,8 ms | 0,00% | Lulus |
| Stress 10 | 10 | 3.246 | 27,16 req/s | 11,0 ms | 431,5 ms | 861,0 ms | 786,1 ms | 0,00% | Lulus |
| Stress 25 | 25 | 7.791 | 65,06 req/s | 12,0 ms | 425,4 ms | 975,3 ms | 926,0 ms | 0,00% | Lulus |
| Stress 50 | 50 | 18.389 | 151,39 req/s | 17,0 ms | 148,0 ms | 1.740,2 ms | 1.517,3 ms | 0,00% | Lulus |
| Stress 100 | 100 | 36.860 | 304,15 req/s | 51,0 ms | 180,0 ms | **6.300,6 ms** | 2.646,9 ms | 0,00% | Tidak (`p95 S3 > 2.000 ms`) |
| Stress 200 (Jenuh) | 200 | 32.688 | **253,56 req/s** | 270,0 ms | 1.543,0 ms | **24.741,5 ms** | 6.878,5 ms | **0,25%** | Titik jenuh (81× 503 + 2 timeout); `sisa_kuota < 0` = 0; `3.811` KRS = `3.811` HTTP 201 (`selisih = 0`) |
| **Stress 200 + `idx_krs_sem_mk`** | **200** | **42.271** | **352,92 req/s** | **300,0 ms** | **1.099,0 ms** | **1.048,2 ms** | **1.595,0 ms** | **0,00%** | **Lulus semua endpoint** (`+39,2%` TPS, `-95,8%` p95 S3, `0` error) |

---

## Backup & Recovery (Tahap 5)

Pengujian pencadangan otomatis (*automated backup*) dan pemulihan titik waktu (*Point-in-Time Recovery* / PITR) dijalankan pada database `IF_05_03` di dalam container Docker `tubes_sbd_mysql` (`log_bin = ON`, `binlog_format = ROW`).

### Komponen

- `backup/backup_auto.sh` — Skrip backup otomatis harian menggunakan `mysqldump` (`--single-transaction`, `--master-data=2`, `--flush-logs`), kompresi `.sql.gz`, retensi 7 hari, dan pencatatan log ke `backup/hasil_backup/backup_history.log`.
- `backup/hasil_backup/` — Direktori penyimpanan arsip backup terkompresi (`.sql.gz`) dan riwayat eksekusi `backup_history.log`.

### Cara Menjalankan

```bash
# 1. Jalankan skrip backup otomatis (kompresi gzip + rotasi retensi 7 hari)
chmod +x backup/backup_auto.sh
./backup/backup_auto.sh

# 2. Catat checksum referensi & simulasi bencana (DROP TABLE krs pada 2026-12-15 17:14:14)
docker exec -i tubes_sbd_mysql mysql -uroot -e "USE IF_05_03; CHECKSUM TABLE audit_log, dosen, dosen_mata_kuliah, krs, mata_kuliah, mhs, users;"

# 3. Restore full backup awal & replay binary log hingga sebelum bencana (PITR)
docker exec -i tubes_sbd_mysql mysql -uroot IF_05_03 < backup/hasil_backup/full_backup_awal.sql
docker cp tubes_sbd_mysql:/var/lib/mysql/mysql-bin.000006 backup/mysql-bin.000006
/Applications/XAMPP/xamppfiles/bin/mysqlbinlog --no-defaults --stop-datetime="2026-12-15 17:14:14" backup/mysql-bin.000006 | docker exec -i tubes_sbd_mysql mysql -uroot IF_05_03

# 4. Verifikasi ulang seluruh tabel & nilai checksum pasca-PITR
docker exec -i tubes_sbd_mysql mysql -uroot -e "USE IF_05_03; SHOW TABLES; CHECKSUM TABLE audit_log, dosen, dosen_mata_kuliah, krs, mata_kuliah, mhs, users;"
```

---

## Keamanan Basis Data & Aplikasi (Tahap 6)

Penguatan keamanan pada `IF_05_03` diterapkan pada dua lapisan, yaitu **lapisan basis data MySQL 8.x (`InnoDB`)** dan **lapisan aplikasi backend (FastAPI)**:

### Komponen

- `database/keamanan_tahap6.sql` — Skrip pembuatan 3 role (`role_admin_db`, `role_dosen`, `role_mahasiswa`), user database (`admin_akademik` termasuk `WITH GRANT OPTION`, `dosen_db`, `mhs_db`), akun khusus aplikasi berprinsip *least privilege* (`siakad_app`), `VIEW` `v_mhs_publik`, serta *trigger* audit `krs` ke tabel `audit_log`.

### Mekanisme Keamanan yang Diterapkan

- **RBAC & Pembatasan Kolom (`VIEW`):** Pemisahan hak akses 3 role beserta izin tingkat kolom (`UPDATE (nilai)` pada `krs`, `UPDATE (no_hp)` pada `mhs`), 1 izin `WITH GRANT OPTION` pada `audit_log` untuk `admin_akademik`, serta `v_mhs_publik` yang menyembunyikan kolom `no_hp`.
- **Akun Khusus Aplikasi (`siakad_app` — Least Privilege):** Koneksi *connection pool* backend terhubung ke `IF_05_03` menggunakan `siakad_app` (bukan `root`), dengan kredensial dimuat dari `.env` (`APP_DB_USER`, `APP_DB_PASSWORD`) dan hanya diberi hak DML minimal per tabel (tanpa hak DDL `DROP`/`ALTER`).
- **Enkripsi Data Sensitif (`mhs.no_hp`):** Disimpan bertipe `VARBINARY(255)` menggunakan `AES_ENCRYPT` dan didekripsi via `AES_DECRYPT` dengan kunci `AES_SECRET_KEY` dari `.env`.
- **Hashing Kata Sandi (`bcrypt`) & Manajemen Rahasia:** Password pada tabel `users` di-hash dengan `bcrypt` (`$2b$10$...`) dan diverifikasi via `bcrypt.checkpw`. Seluruh rahasia (`AES_SECRET_KEY`, `JWT_SECRET`, kredensial DB) disimpan di `.env` yang diabaikan `.gitignore` (repo hanya menyimpan `.env.example`).
- **Validasi Input & Pencegahan SQL Injection:** Validasi payload menggunakan model Pydantic dan seluruh query produksi memakai *prepared statement* terparameterisasi (`%s`). Endpoint `/api/demo/rentan` dan `/api/demo/aman` hanya aktif jika `ENABLE_SQLI_DEMO=true` (hanya lokal).
- **Audit Trail (`audit_log` & Trigger):** Trigger `trg_audit_krs_insert`, `trg_audit_krs_update`, dan `trg_audit_krs_delete` otomatis mencatat pelaku (`USER()`), aksi, ID record, serta `detail_lama` dan `detail_baru` dalam format `JSON_OBJECT`.

### Cara Menjalankan & Verifikasi

```powershell
# 1. Terapkan konfigurasi RBAC, Least Privilege, VIEW, dan Trigger Audit ke MySQL
Get-Content database/keamanan_tahap6.sql -Raw | docker exec -i tubes_sbd_mysql mysql -uroot

# 2. Verifikasi hak akses akun khusus aplikasi (siakad_app) & koneksi aktif
docker exec -i tubes_sbd_mysql mysql -uroot -e "SHOW GRANTS FOR 'siakad_app'@'%';"
docker exec -i tubes_sbd_mysql mysql -uroot -e "SHOW PROCESSLIST;"

# 3. Verifikasi dekripsi kolom sensitif mhs.no_hp (ganti <AES_SECRET_KEY> dengan nilai di .env)
docker exec -i tubes_sbd_mysql mysql -uroot -e "USE IF_05_03; SELECT nim, nama_depan, HEX(no_hp) AS terenkripsi, CAST(AES_DECRYPT(no_hp, '<AES_SECRET_KEY>') AS CHAR) AS dekripsi FROM mhs LIMIT 3;"

# 4. Verifikasi akses VIEW oleh mhs_db
docker exec -i tubes_sbd_mysql mysql -umhs_db -p'MhsDb!2026' -e "USE IF_05_03; SELECT * FROM v_mhs_publik LIMIT 3;"
```

### Ringkasan Hasil Pengujian

| Mekanisme Keamanan | Objek / Akun | Hasil Pengujian |
| :--- | :--- | :--- |
| **RBAC & `VIEW`** | `mhs_db` (`role_mahasiswa`), `v_mhs_publik` | Akses baca `v_mhs_publik` berhasil; akses langsung kolom `mhs.no_hp` dan `DELETE mata_kuliah` ditolak (`ERROR 1142`). |
| **RBAC, `WITH GRANT OPTION`, & `REVOKE`** | `admin_akademik`, `dosen_db`, `role_mahasiswa` | `admin_akademik` memiliki `SELECT ON audit_log WITH GRANT OPTION`; `dosen_db` dapat baca/`UPDATE (nilai)` `krs` dan ditolak `DELETE krs` (`ERROR 1142`); `REVOKE INSERT` pada `role_mahasiswa` langsung efektif. |
| **Least Privilege** | `siakad_app@'%'` | `SHOW PROCESSLIST` dan `SHOW GRANTS` membuktikan backend terhubung via `siakad_app` (bukan `root`) hanya dengan hak DML minimal. |
| **Enkripsi & Hashing** | `mhs.no_hp`, `users.password_hash` | `mhs.no_hp` tersimpan heksadesimal (`AES_ENCRYPT`) dan berhasil didekripsi dengan kunci `.env`; password tersimpan sebagai hash `bcrypt` (`$2b$10$...`). |
| **SQL Injection & Validasi** | `/api/demo/rentan` vs `/api/demo/aman`, Pydantic | Payload `' OR '1'='1' --` dan `' UNION SELECT ... FROM users --` berhasil mengekstrak data pada endpoint rentan, namun gagal (*Tidak ada data*) pada *prepared statement*; endpoint demo tertutup (`404`) saat `ENABLE_SQLI_DEMO=false`. |
| **Audit Trail** | `audit_log` & Trigger `krs` | Setiap operasi `INSERT`, `UPDATE`, dan `DELETE` pada `krs` otomatis tercatat lengkap dengan payload `JSON_OBJECT`. |