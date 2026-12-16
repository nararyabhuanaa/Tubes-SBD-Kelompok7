# Dokumentasi Tahap 6: Implementasi & Pengujian Keamanan Database (`IF_05_03`)

## 1. Konsep CIA Triad
- **Confidentiality (Kerahasiaan):** Pembatasan akses kolom sensitif (`no_hp`) menggunakan `VIEW` (`v_mhs_publik`), pemisahan hak akses berbasis peran (RBAC), serta enkripsi data sensitif menggunakan `AES_ENCRYPT` (`VARBINARY(255)`).
- **Integrity (Integritas):** Pembatasan hak modifikasi data hanya pada kolom dan tabel yang relevan (dosen hanya dapat `UPDATE (nilai)` pada `krs`, mahasiswa hanya dapat `UPDATE (no_hp)` pada `mhs`), serta akun aplikasi `siakad_app` tanpa hak DDL (`DROP`/`ALTER`).
- **Availability (Ketersediaan):** Pencatatan riwayat perubahan data secara otomatis melalui *trigger* ke tabel `audit_log` untuk memudahkan penelusuran insiden (*audit trail*) dan pemulihan data.

## 2. Matriks Role-Based Access Control (RBAC)
| Role / User | `mhs` | `v_mhs_publik` | `dosen` | `mata_kuliah` | `dosen_mata_kuliah` | `krs` | `users` | `audit_log` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `role_admin_db` (`admin_akademik`) | CRUD | - | CRUD | CRUD | CRUD | CRUD | CRUD | SELECT |
| `role_dosen` (`dosen_db`) | - | SELECT | SELECT | SELECT | SELECT | SELECT, UPDATE(`nilai`) | - | - |
| `role_mahasiswa` (`mhs_db`) | UPDATE(`no_hp`) | SELECT | - | SELECT | - | SELECT, INSERT | - | - |
| `siakad_app` (Least Privilege) | CRUD | - | SELECT | CRUD | SELECT, UPDATE | SELECT, INSERT | SELECT | SELECT, INSERT |

## 3. Ringkasan Mekanisme Keamanan
- **Least Privilege (`siakad_app`):** Akun koneksi web hanya diberi hak DML spesifik per tabel dan tidak memiliki hak DDL (`DROP`, `ALTER`, `TRUNCATE`) maupun hak menghapus `audit_log`.
- **VIEW (`v_mhs_publik`):** Menyembunyikan kolom `no_hp` saat data mahasiswa diakses oleh `role_dosen` maupun `role_mahasiswa`.
- **Enkripsi (`AES_ENCRYPT` / `AES_DECRYPT`):** Melindungi kolom sensitif `no_hp` agar tersimpan dalam format terenkripsi heksadesimal dan hanya dapat didekripsi menggunakan kunci rahasia pada `.env`.
- **Audit Trail (`audit_log` & Trigger):** Trigger `trg_audit_krs_insert`, `trg_audit_krs_update`, dan `trg_audit_krs_delete` mencatat pelaku (`CURRENT_USER()`), jenis aksi, serta `detail_lama` dan `detail_baru` dalam format `JSON_OBJECT`.

## 4. Hasil Pengujian Keamanan Database
1. **Enkripsi Data Sensitif (`AES_ENCRYPT` / `AES_DECRYPT`):** Kolom `no_hp` pada tabel `mhs` terbukti tersimpan dalam format hex terenkripsi dan berhasil didekripsi kembali menggunakan kunci aplikasi.
2. **Least Privilege (`siakad_app`):** Pemeriksaan `SHOW GRANTS FOR 'siakad_app'@'%'` memverifikasi bahwa akun aplikasi hanya memiliki hak akses minimal sesuai kebutuhan backend tanpa akses `root`.
3. **VIEW & Pengujian RBAC Mahasiswa (`mhs_db`):** Berhasil membaca `v_mhs_publik` tanpa kolom `no_hp`, dan ditolak (`ERROR 1142`) saat mencoba membaca langsung kolom `no_hp` pada tabel `mhs` maupun menghapus `mata_kuliah`.
4. **Pengujian RBAC Dosen (`dosen_db`) & Pencabutan Hak (`REVOKE`):** Berhasil membaca tabel `krs`, ditolak (`ERROR 1142`) saat mencoba `DELETE` pada `krs`, dan pencabutan hak `REVOKE INSERT` pada `role_mahasiswa` langsung menghilangkan izin tersebut dari `mhs_db`.
5. **Trigger Audit Log (`audit_log`):** Perubahan kolom `nilai` pada tabel `krs` otomatis terekam ke `audit_log` beserta `detail_lama` dan `detail_baru` dalam format JSON yang valid.
