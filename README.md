# Sistem Informasi Akademik (`IF_05_03`) — Tugas Besar Sistem Basis Data

Repositori ini berisi implementasi aplikasi web sederhana beserta pengujian performa, pemulihan bencana, dan keamanan basis data pada **MySQL 8.x (InnoDB)** dengan skala data besar (**minimal 1.000.000 baris**), sebagai pengembangan dari studi kasus _Indexing Project_ (Group Assignment #1).

- **Mata Kuliah:** Sistem Basis Data
- **Kelas / Kelompok:** IF 05-03 / Kelompok 7
- **Dosen Pengampu:** Dr. Tanzilal Mustaqim, S.Kom., M.Kom (TZL)
- **Institusi:** Fakultas Informatika, Universitas Telkom (2026)

---

## Anggota Kelompok

| No  | Nama Lengkap                     | NIM            | Pembagian Tugas                      |
| :-: | :------------------------------- | :------------- | :----------------------------------- |
|  1  | I Gusti Ngurah Gede Nararya B. K | `108072500014` | _(Isi peran/bagian yang dikerjakan)_ |
|  2  | Achmad Farel Ramadhani           | `108072500071` | _(Isi peran/bagian yang dikerjakan)_ |
|  3  | Lalu Subaki Ahyar                | `108072500090` | _(Isi peran/bagian yang dikerjakan)_ |

---

## Gambaran Umum & Arsitektur Sistem

Aplikasi ini mengelola data akademik dasar meliputi data mahasiswa (`mhs`), mata kuliah (`mata_kuliah`), Kartu Rencana Studi (`krs` sebagai tabel transaksi utama berkapasitas $\ge 1.000.000$ baris), serta tabel transaksi dan pendukung keamanan lainnya.

### Teknologi yang Digunakan

- **DBMS:** MySQL 8.x (Engine: `InnoDB`, Binary Logging aktif)
- **Backend:** _(Sesuaikan, mis. Node.js + Express / Laravel / FastAPI)_
- **Frontend:** _(Sesuaikan, mis. React / Vue / HTML + Tailwind + JS)_
- **Data Generator:** Python + Faker (`id_ID`) + `LOAD DATA LOCAL INFILE`
- **Load & Stress Testing:** Apache JMeter
- **Containerization:** Docker & Docker Compose

---

## Panduan Setup & Menjalankan Data Generator (Tahap 2)

### 1. Konfigurasi File `.env`

Salin file contoh `.env.example` menjadi `.env` di root repositori:

```powershell
Copy-Item .env.example .env
```

Lalu sesuaikan nilainya di `.env`:

- `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` — kredensial koneksi MySQL (default: `127.0.0.1:3306`, database `IF_05_03`). Jika MySQL Laragon lokal sedang berjalan di port `3306`, ubah `DB_PORT=3307` agar tidak bentrok dengan container Docker.
- `AES_SECRET_KEY` — kunci rahasia (minimal 32 karakter) untuk enkripsi `mhs.no_hp` (`AES_ENCRYPT`). **Wajib identik** dengan kunci yang dipakai backend untuk `AES_DECRYPT`.
- `JWT_SECRET` — kunci rahasia autentikasi aplikasi web (Tahap 3).

> **Catatan:** File `.env` dan folder `database/seed/generated/` (berisi CSV hasil generator ~64 MB) sudah dimasukkan ke `.gitignore` dan tidak ikut di-commit ke Git.

### 2. Menjalankan MySQL via Docker Compose

Untuk memulai container MySQL 8.0.30 (`IF_05_03` otomatis diinisialisasi dari `database/schema.sql`, lengkap dengan `--local-infile=1` dan binary logging):

```powershell
docker compose up -d
```

Untuk mengulang dari kondisi bersih (menghapus volume database Docker dan membuat ulang skema dari awal):

```powershell
docker compose down -v
docker compose up -d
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

*(Pada Linux/macOS, aktifkan venv dengan `source .venv/bin/activate`.)*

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
