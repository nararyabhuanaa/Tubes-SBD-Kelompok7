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
- **Data Generator:** _(Sesuaikan, mis. Python + Faker / SQL Recursive CTE)_
- **Load & Stress Testing:** Apache JMeter
- **Containerization:** Docker & Docker Compose

---
