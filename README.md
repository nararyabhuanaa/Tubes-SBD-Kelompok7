# Sistem Informasi Akademik (`IF_05_03`) — Tugas Besar Sistem Basis Data

Repositori ini berisi implementasi aplikasi web **Sistem Informasi Akademik & KRS (`IF_05_03`)** beserta pembangkitan data berskala besar (**1.000.000 baris `krs`**), pengujian performa (Apache JMeter), pemulihan bencana (Backup & PITR), dan pengamanan basis data pada **MySQL 8.0.30 (`InnoDB`)**, sebagai pengembangan dari studi kasus _Indexing Project_ (Group Assignment #1).

- **Mata Kuliah:** Sistem Basis Data
- **Kelas / Kelompok:** IF 05-03 / Kelompok 7
- **Dosen Pengampu:** Dr. Tanzilal Mustaqim, S.Kom., M.Kom (TZL)
- **Institusi:** Fakultas Informatika, Universitas Telkom (2026)

---

## Daftar Isi

- [Anggota Kelompok](#anggota-kelompok)
- [Gambaran Umum & Teknologi](#gambaran-umum--teknologi)
- [Struktur Repositori](#struktur-repositori)
- [Quick Start (Instalasi dari Awal)](#quick-start-instalasi-dari-awal)
- [Desain Database & ERD (Tahap 1)](#desain-database--erd-tahap-1)
- [Pembangkitan Data 1 Juta Baris (Tahap 2)](#pembangkitan-data-1-juta-baris-tahap-2)
- [Aplikasi Web (Tahap 3)](#aplikasi-web-tahap-3)
- [Load & Stress Testing (Tahap 4)](#load--stress-testing-tahap-4)
- [Backup & Recovery (Tahap 5)](#backup--recovery-tahap-5)
- [Keamanan Basis Data & Aplikasi (Tahap 6)](#keamanan-basis-data--aplikasi-tahap-6)

---

## Anggota Kelompok

| No | Nama Lengkap | NIM | Pembagian Tugas |
| :-: | :--- | :--- | :--- |
| 1 | I Gusti Ngurah Gede Nararya B. K | `108072500014` | Tahap 1 (ERD, `schema.sql`), Tahap 2 (generator data), Docker Compose, Tahap 4 (JMeter), Tahap 7 (laporan PDF) |
| 2 | Achmad Farel Ramadhani | `108072500071` | Tahap 3 (aplikasi web, diagram arsitektur), Tahap 6 kode aplikasi (`bcrypt`, `.env`, SQL Injection), Tahap 7 (video demo) |
| 3 | Lalu Subaki Ahyar | `108072500090` | Tahap 5 (backup, PITR), Tahap 6 database (CIA, RBAC, AES, `audit_log`), Tahap 7 (slide presentasi) |

---

## Gambaran Umum & Teknologi

Aplikasi ini mengelola data akademik inti meliputi mahasiswa (`mhs`), mata kuliah (`mata_kuliah`), dosen (`dosen`), kelas pengajaran (`dosen_mata_kuliah`), Kartu Rencana Studi (`krs` berkapasitas **1.000.000 baris**), pengguna multi-role (`users`), dan log audit keamanan (`audit_log`).

| Lapisan | Teknologi |
| :--- | :--- |
| **DBMS** | MySQL `8.0.30` (`ENGINE=InnoDB`, `utf8mb4`, `log_bin = ON`, `binlog_format = ROW`) |
| **Backend** | Python + FastAPI (Uvicorn `4 workers`, `mysql-connector-python` pool `DB_POOL_SIZE = 25`) |
| **Frontend** | HTML + CSS + JavaScript (tanpa framework) |
| **Data Generator** | Python + Faker (`id_ID`) + `bcrypt` + `LOAD DATA LOCAL INFILE` |
| **Load & Stress Testing** | Apache JMeter `5.6.3` (mode non-GUI + HTML Report Dashboard) |
| **Containerization** | Docker & Docker Compose |

---

## Struktur Repositori

```text
Tubes-SBD-Kelompok7/
├── .env.example                    # Template konfigurasi environment (salin ke .env)
├── .gitignore                      # Mengabaikan .env, .venv, *.jtl, backup dump, CSV 1 juta baris
├── docker-compose.yml              # Layanan tubes_sbd_mysql (3306) & tubes_sbd_backend (8000)
├── backend/
│   ├── Dockerfile                  # Build image FastAPI + frontend
│   ├── requirements.txt            # Dependensi Python backend
│   ├── buat_user.py                # Utilitas pembuatan akun
│   └── app/main.py                 # REST API FastAPI (15 endpoint, JWT, pool, transaksi atomik)
├── frontend/
│   └── index.html                  # Antarmuka web multi-role (Admin, Dosen, Mahasiswa)
├── database/
│   ├── schema.sql                  # DDL 7 tabel InnoDB + constraint & indeks (Tahap 1)
│   ├── optimasi_tahap4.sql         # Covering index idx_krs_sem_mk pada krs (Tahap 4)
│   ├── keamanan_tahap6.sql         # RBAC 3 role, siakad_app, VIEW, & audit trigger (Tahap 6)
│   └── seed/
│       ├── generate_data.py        # Generator 1.000.000 baris krs + LOAD DATA LOCAL INFILE (Tahap 2)
│       ├── requirements.txt        # Dependensi Python generator data
│       └── verify_tahap2.sql       # Verifikasi baris, ukuran, distribusi, & orphan = 0
├── docs/
│   ├── erd.dbml                    # Sumber ERD Crow's Foot (DBML)
│   ├── erd.png                     # Diagram ERD (Tahap 1)
│   └── arsitektur.jpg              # Diagram arsitektur aplikasi (Tahap 3)
├── jmeter/
│   ├── rencana.jmx                 # Test Plan 4 skenario (S1–S4) dengan CSV, JWT, Assertion
│   ├── prepare_test_data.py        # Aktivasi slow_query_log, snapshot/restore, & generator 7 CSV
│   ├── run_tests.ps1               # Helper eksekusi profil JMeter non-GUI
│   ├── verify_consistency.sql      # Verifikasi sisa_kuota >= 0, duplikat = 0, & selisih = 0
│   ├── data/*.csv                  # 7 file CSV data uji dinamis
│   ├── profiles/*.properties       # 6 profil beban 2 menit (load, stress10..stress200)
│   └── results/                    # 3 HTML Dashboard utama (load, stress200, stress_after)
└── backup/
    ├── backup_auto.sh              # Skrip backup harian mysqldump + gzip + rotasi 7 hari (Tahap 5)
    └── hasil_backup/
        └── backup_history.log      # Log riwayat eksekusi backup otomatis
```

---

## Quick Start (Instalasi dari Awal)

Ikuti 6 langkah berurutan ini setelah melakukan `git clone` untuk menjalankan seluruh sistem dari kondisi kosong hingga siap digunakan:

### 1. Clone Repositori & Siapkan `.env`
```powershell
git clone https://github.com/nararyabhuanaa/Tubes-SBD-Kelompok7.git
cd Tubes-SBD-Kelompok7
Copy-Item .env.example .env
```
Sesuaikan nilai di `.env`:
- `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` — kredensial administrasi/seeding MySQL (default: `127.0.0.1:3306`, `IF_05_03`, `root`, password kosong). Jika MySQL Laragon berjalan di port `3306`, ubah `DB_PORT=3307`.
- `APP_DB_USER`, `APP_DB_PASSWORD` — kredensial akun khusus aplikasi berhak minimal (`siakad_app` / `<APP_DB_PASSWORD>`, dibentuk oleh `database/keamanan_tahap6.sql`).
- `AES_SECRET_KEY` — kunci rahasia (minimal 32 karakter) untuk enkripsi `mhs.no_hp` (`AES_ENCRYPT` / `AES_DECRYPT`).
- `JWT_SECRET` — kunci rahasia penandatanganan token JWT.

> **Catatan:** File `.env` dan folder `database/seed/generated/` (~64 MB CSV) sudah diabaikan oleh `.gitignore`.

### 2. Nyalakan MySQL 8.0.30 via Docker Compose
Container `tubes_sbd_mysql` akan otomatis mengeksekusi `database/schema.sql`, mengaktifkan `--local-infile=1`, dan menyalakan binary logging (`ROW`):
```powershell
docker compose up -d mysql
docker ps --filter "name=tubes_sbd_mysql"
```
*(Tunggu hingga status container berubah menjadi **`(healthy)`**. Untuk mengulang dari kondisi database kosong total, jalankan `docker compose down -v` lalu `docker compose up -d mysql`.)*

### 3. Buat Virtual Environment & Jalankan Generator 1 Juta Baris
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r database/seed/requirements.txt
python database/seed/generate_data.py
```
*(Jika PowerShell menolak `Activate.ps1` karena Execution Policy, jalankan `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` terlebih dahulu, atau panggil langsung `.\.venv\Scripts\pip.exe` dan `.\.venv\Scripts\python.exe`. Pada Linux/macOS, aktifkan venv dengan `source .venv/bin/activate`.)*

### 4. Terapkan Skrip Keamanan (Membuat Akun Aplikasi `siakad_app`)
```powershell
Get-Content database/keamanan_tahap6.sql -Raw | docker exec -i tubes_sbd_mysql mysql -uroot
```

### 5. Jalankan Aplikasi Web (Backend FastAPI + Frontend)
```powershell
docker compose up -d --build
```
Buka **`http://localhost:8000`** (aplikasi web) atau **`http://localhost:8000/docs`** (dokumentasi Swagger API).

### 6. Daftar Akun Uji Coba (`users`)
Generator otomatis membuat **603 akun** dengan kata sandi ter-hash menggunakan **`bcrypt` (`rounds=10`, format `$2b$10$...`)**:

| Role | Username | Jumlah | Password Default | Relasi (`nim` / `nidn`) |
| :--- | :--- | :-: | :--- | :--- |
| `admin` | `admin`, `admin1`, `admin2` | 3 | `AdminIF0503!2026` | `NULL` |
| `dosen` | `dosen001` s.d. `dosen100` | 100 | `DosenIF0503!2026` | `nidn` `0401000001` s.d. `0401000100` |
| `mahasiswa` | `mhs001` s.d. `mhs500` | 500 | `MhsIF0503!2026` | `nim` `108072000001` s.d. `108072000500` |

---

## Desain Database & ERD (Tahap 1)

Skema database `IF_05_03` didefinisikan pada `database/schema.sql` dan `docs/erd.dbml`, terdiri dari **7 tabel `InnoDB`** (`mhs`, `mata_kuliah`, `dosen`, `dosen_mata_kuliah`, `krs`, `users`, `audit_log`) lengkap dengan *Primary Key*, *Foreign Key* (`ON DELETE RESTRICT`, `ON UPDATE CASCADE`), *Check Constraint*, *Unique Constraint*, dan indeks strategis.

![ERD](docs/erd.png)

---

## Pembangkitan Data 1 Juta Baris (Tahap 2)

Skrip `database/seed/generate_data.py` bekerja dalam 2 tahap otomatis:
1. Menghasilkan 6 file CSV berdistribusi tidak seragam (*weighted* & *power-law*) di `database/seed/generated/`: `mhs` (**50.000**), `mata_kuliah` (**3.000**), `dosen` (**3.000**), `dosen_mata_kuliah` (**20.000**), `krs` (**1.000.000**), dan `users` (**603**).
2. Memuat seluruh CSV ke MySQL melalui **`LOAD DATA LOCAL INFILE`** (sekaligus mengenkripsi `mhs.no_hp` dengan `AES_ENCRYPT` dan mengonversi nilai kosong `krs.nilai` menjadi `NULL`).

### Opsi CLI `generate_data.py`
- `python database/seed/generate_data.py --generate-only` — hanya membuat 6 file CSV tanpa memuat ke MySQL.
- `python database/seed/generate_data.py --load-only` — memuat CSV yang sudah ada ke MySQL.
- `python database/seed/generate_data.py --reset` — mengosongkan (`TRUNCATE`) tabel seed lalu mengisi ulang dari awal (secara default skrip menolak jalan jika tabel sudah terisi untuk mencegah data dobel).

### Verifikasi Hasil Data
Jalankan query verifikasi jumlah baris, ukuran tabel, distribusi tidak seragam, dan integritas *foreign key* (`orphan = 0`):
```powershell
Get-Content database/seed/verify_tahap2.sql -Raw | docker exec -i tubes_sbd_mysql mysql -uroot --table
```
*(Tambahkan `-p<DB_PASSWORD>` jika `DB_PASSWORD` di `.env` tidak kosong.)*

---

## Aplikasi Web (Tahap 3)

Aplikasi SIAKAD & KRS dibangun menggunakan **Python FastAPI** (backend), **HTML + JavaScript** (frontend), dan **MySQL 8.0.30** (database).

![Arsitektur](docs/arsitektur.jpg)

> **Catatan keamanan & demo SQL Injection:** Koneksi backend ke MySQL memakai akun khusus berhak minimal (`siakad_app` dari `.env`, bukan `root`), seluruh query produksi memakai query berparameter (`%s`), dan endpoint demo `/api/demo/rentan` hanya aktif bila `ENABLE_SQLI_DEMO=true` di `.env` lalu di-rebuild (`docker compose up -d --build`). Matikan kembali setelah demo.

### Menjalankan Backend Tanpa Docker (Opsional)
```powershell
pip install -r backend/requirements.txt
cd backend
uvicorn app.main:app --reload
```
*(Pastikan `DB_HOST=127.0.0.1` di `.env` dan layanan MySQL sudah berjalan.)*

### Fitur per Role

| Role | Fitur |
| :--- | :--- |
| **Admin** | CRUD mahasiswa dan mata kuliah, lihat & filter KRS (paginasi), laporan Top-10 MK, demo SQL Injection |
| **Dosen** | Lihat daftar kelas, KRS kelas yang diampu, laporan Top-10 MK |
| **Mahasiswa** | Ambil KRS (transaksi atomik multi-tabel), lihat riwayat KRS sendiri |

### Endpoint Utama

| Endpoint | Fungsi |
| :--- | :--- |
| `POST /api/login` | Login multi-role, mengembalikan token JWT |
| `GET/POST/PUT/DELETE /api/mhs` | CRUD mahasiswa (admin; `no_hp` dienkripsi AES) |
| `GET/POST/PUT/DELETE /api/mata-kuliah` | CRUD mata kuliah |
| `GET /api/kelas` | Daftar kelas dan sisa kuota (`dosen_mata_kuliah`) |
| `GET /api/krs` | Pencarian & filter KRS dengan paginasi `LIMIT/OFFSET` (tabel 1 juta baris) |
| `POST /api/krs/ambil` | Transaksi atomik (`UPDATE ... WHERE sisa_kuota > 0`, kurangi `sisa_kuota`, tambah `krs`) |
| `GET /api/laporan/top-mk` | Laporan agregasi 10 mata kuliah terbanyak diambil per semester |
| `GET /api/demo/rentan` & `/api/demo/aman` | Demo SQL Injection sebelum vs sesudah *prepared statement* (aktif hanya jika `ENABLE_SQLI_DEMO=true`) |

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

### Cara Menjalankan (Mode Non-GUI)

> **Catatan durasi:** Perintah di bawah menggunakan durasi resmi **2 menit (120 detik)** per tahap sesuai `jmeter/profiles/*.properties`. Untuk demo/latihan singkat, tambahkan `-Jduration=20 -Jrampup=5` pada perintah `jmeter.bat`.

#### 1. Siapkan Slow Query Log, Snapshot Baseline, & 7 CSV Dinamis
```powershell
.\.venv\Scripts\python.exe jmeter\prepare_test_data.py --enable-slow-log --snapshot --generate
docker compose restart backend
```

#### 2. Pantau CPU & RAM *Live* (Buka di Terminal PowerShell Terpisah)
```powershell
docker stats tubes_sbd_mysql tubes_sbd_backend
```

#### 3. Jalankan Load Test & Stress Test Non-GUI
```powershell
cd jmeter

# Load Test (25 VU)
C:\tools\apache-jmeter-5.6.3\bin\jmeter.bat -n -t rencana.jmx -q profiles\load.properties -l results\load.jtl -e -o results\load_report -f

# Stress Test bertahap (10 -> 25 -> 50 -> 100 VU)
C:\tools\apache-jmeter-5.6.3\bin\jmeter.bat -n -t rencana.jmx -q profiles\stress10.properties -l results\stress10.jtl -e -o results\stress10_report -f
C:\tools\apache-jmeter-5.6.3\bin\jmeter.bat -n -t rencana.jmx -q profiles\stress25.properties -l results\stress25.jtl -e -o results\stress25_report -f
C:\tools\apache-jmeter-5.6.3\bin\jmeter.bat -n -t rencana.jmx -q profiles\stress50.properties -l results\stress50.jtl -e -o results\stress50_report -f
C:\tools\apache-jmeter-5.6.3\bin\jmeter.bat -n -t rencana.jmx -q profiles\stress100.properties -l results\stress100.jtl -e -o results\stress100_report -f

# Bersihkan slow_log & restore sebelum tahap jenuh 200 VU
docker exec -i tubes_sbd_mysql mysql -uroot -e "TRUNCATE TABLE mysql.slow_log;"
..\.venv\Scripts\python.exe prepare_test_data.py --restore

# Stress Test tahap jenuh (200 VU)
C:\tools\apache-jmeter-5.6.3\bin\jmeter.bat -n -t rencana.jmx -q profiles\stress200.properties -l results\stress200.jtl -e -o results\stress200_report -f

# (Alternatif via helper PowerShell: .\run_tests.ps1 -Profile load / stress10..stress200)
```

*(Opsional, saat `stress200` berjalan, cek metrik MySQL & Docker di terminal lain:)*
```powershell
docker exec -i tubes_sbd_mysql mysql -uroot --table IF_05_03 -e "SHOW GLOBAL STATUS WHERE Variable_name IN ('Threads_connected','Threads_running','Max_used_connections','Innodb_row_lock_waits','Slow_queries');"
docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.MemPerc}}" tubes_sbd_mysql tubes_sbd_backend
```

#### 4. Buka HTML Dashboard & Rekap Slow Query Log
```powershell
start results\stress200_report\index.html
docker exec -i tubes_sbd_mysql mysql -uroot --table IF_05_03 -e "SELECT COUNT(*) AS freq, MAX(query_time) AS max_time, LEFT(CONVERT(sql_text USING utf8mb4), 90) AS sql_ringkas FROM mysql.slow_log WHERE db = 'if_05_03' GROUP BY sql_ringkas ORDER BY freq DESC LIMIT 5;"
```

#### 5. Verifikasi Konsistensi Data *(Wajib Sebelum `--restore`)*
```powershell
cd ..

# 1. Cek 4 kueri konsistensi MySQL (sisa_kuota < 0 = 0, krs_baru, duplikat = 0, selisih = 0)
Get-Content jmeter\verify_consistency.sql -Raw | docker exec -i tubes_sbd_mysql mysql -uroot --table

# 2. Cocokkan jumlah HTTP 201 di log JMeter -> harus sama dengan krs_baru_hasil_tes
Import-Csv jmeter\results\stress200.jtl | Where-Object label -eq 'S4b POST /api/krs/ambil' | Group-Object responseCode | Select-Object Name,Count

# 3. Setelah dicocokkan, kembalikan database ke baseline 1.000.000 baris
.\.venv\Scripts\python.exe jmeter\prepare_test_data.py --restore
```

#### 6. Diagnosis `EXPLAIN ANALYZE`, Optimasi *Covering Index*, & Uji Ulang (`Before vs After`)
```powershell
# 1. Cek EXPLAIN ANALYZE kueri S3 sebelum indeks (~2.487 ms, temporary table)
docker exec -i tubes_sbd_mysql mysql -uroot IF_05_03 -e "EXPLAIN ANALYZE SELECT t.kode_mk, m.nama_mk, t.total FROM (SELECT kode_mk, COUNT(*) AS total FROM krs WHERE semester = 1 GROUP BY kode_mk ORDER BY total DESC LIMIT 10) t JOIN mata_kuliah m ON m.kode_mk = t.kode_mk ORDER BY t.total DESC;"

# 2. Terapkan covering index idx_krs_sem_mk & perbarui statistik tabel
Get-Content database\optimasi_tahap4.sql -Raw | docker exec -i tubes_sbd_mysql mysql -uroot

# 3. Cek ulang EXPLAIN ANALYZE sesudah indeks (~177 ms, Covering index lookup + Stream results)
docker exec -i tubes_sbd_mysql mysql -uroot IF_05_03 -e "EXPLAIN ANALYZE SELECT t.kode_mk, m.nama_mk, t.total FROM (SELECT kode_mk, COUNT(*) AS total FROM krs WHERE semester = 1 GROUP BY kode_mk ORDER BY total DESC LIMIT 10) t JOIN mata_kuliah m ON m.kode_mk = t.kode_mk ORDER BY t.total DESC;"

# 4. Ulangi uji tahap jenuh 200 VU sesudah indeks & bandingkan dashboard sebelum vs sesudah
cd jmeter
C:\tools\apache-jmeter-5.6.3\bin\jmeter.bat -n -t rencana.jmx -q profiles\stress200.properties -l results\stress_after.jtl -e -o results\stress_after_report -f
start results\stress200_report\index.html ; start results\stress_after_report\index.html
```

#### 7. Restore Bersih & Verifikasi Akhir
```powershell
cd ..
.\.venv\Scripts\python.exe jmeter\prepare_test_data.py --restore
docker exec -i tubes_sbd_mysql mysql -uroot --table IF_05_03 -e "SELECT COUNT(*) AS total_krs FROM krs; SHOW INDEX FROM krs WHERE Key_name='idx_krs_sem_mk';"
```

### Ringkasan Hasil (Durasi 2 Menit/Tahap, Kriteria Lulus: `p95 < 2.000 ms` & `Error < 1%`)

| Tahap | VU | Sampel | Throughput | Med | p95 Total | p95 S3 (`top-mk`) | p99 Total | Error % | Status / Konsistensi |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :--- |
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

Penguatan keamanan pada `IF_05_03` diterapkan pada dua lapisan, yaitu **lapisan basis data MySQL 8.0.30 (`InnoDB`)** dan **lapisan aplikasi backend (FastAPI)**:

### Komponen

- `database/keamanan_tahap6.sql` — Skrip pembuatan 3 role (`role_admin_db`, `role_dosen`, `role_mahasiswa`), user database (`admin_akademik` termasuk `WITH GRANT OPTION`, `dosen_db`, `mhs_db`), akun khusus aplikasi berprinsip *least privilege* (`siakad_app`), `VIEW` `v_mhs_publik`, serta *trigger* audit `krs` ke tabel `audit_log`.

### Mekanisme Keamanan yang Diterapkan

- **RBAC & Pembatasan Kolom (`VIEW`):** Pemisahan hak akses 3 role beserta izin tingkat kolom (`UPDATE (nilai)` pada `krs`, `UPDATE (no_hp)` pada `mhs`), 1 izin `WITH GRANT OPTION` pada `audit_log` untuk `admin_akademik`, serta `v_mhs_publik` yang menyembunyikan kolom `no_hp`.
- **Akun Khusus Aplikasi (`siakad_app` — Least Privilege):** Koneksi *connection pool* backend terhubung ke `IF_05_03` menggunakan `siakad_app` (bukan `root`), dengan kredensial dimuat dari `.env` (`APP_DB_USER`, `APP_DB_PASSWORD`) dan hanya diberi hak DML minimal per tabel (tanpa hak DDL `DROP`/`ALTER`).
- **Enkripsi Data Sensitif (`mhs.no_hp`):** Disimpan bertipe `VARBINARY(255)` menggunakan `AES_ENCRYPT` dan didekripsi via `AES_DECRYPT` dengan kunci `AES_SECRET_KEY` dari `.env`.
- **Hashing Kata Sandi (`bcrypt`) & Manajemen Rahasia:** Password pada tabel `users` di-hash dengan `bcrypt` (`$2b$10$...`) dan diverifikasi via `bcrypt.checkpw`. Seluruh rahasia (`AES_SECRET_KEY`, `JWT_SECRET`, kredensial DB) disimpan di `.env` yang diabaikan `.gitignore` (repo hanya menyimpan `.env.example`).
- **Validasi Input & Pencegahan SQL Injection:** Validasi payload menggunakan model Pydantic dan seluruh query fitur utama memakai query berparameter (`%s`), sedangkan endpoint demo `/api/demo/aman` memakai *prepared statement* (`cursor(prepared=True)`). Endpoint `/api/demo/rentan` dan `/api/demo/aman` hanya aktif jika `ENABLE_SQLI_DEMO=true` (hanya lokal).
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
| **SQL Injection & Validasi** | `/api/demo/rentan` vs `/api/demo/aman`, Pydantic | Payload `' OR '1'='1' #` dan `' UNION SELECT ... FROM users #` berhasil mengekstrak data pada endpoint rentan, namun gagal (*Tidak ada data*) pada *prepared statement*; endpoint demo tertutup (`404`) saat `ENABLE_SQLI_DEMO=false`. |
| **Audit Trail** | `audit_log` & Trigger `krs` | Setiap operasi `INSERT`, `UPDATE`, dan `DELETE` pada `krs` otomatis tercatat lengkap dengan payload `JSON_OBJECT`. |
