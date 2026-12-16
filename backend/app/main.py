"""Backend SIAKAD & KRS (FastAPI + MySQL)."""
import os
import time
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path

import bcrypt
import jwt
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from mysql.connector import Error, IntegrityError, pooling
from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# Konfigurasi (seluruh rahasia dibaca dari environment / .env)
# ---------------------------------------------------------------------------
load_dotenv()

JWT_SECRET = os.environ["JWT_SECRET"]
JWT_ALGORITMA = "HS256"
JWT_MENIT = int(os.getenv("JWT_EXPIRE_MIN", "60"))
AES_KEY = os.environ.get("AES_SECRET_KEY") or os.environ["AES_KEY"]
DEMO_SQLI = os.getenv("ENABLE_SQLI_DEMO", "false").lower() == "true"

POOL_TUNGGU_MAKS = 50        # jumlah percobaan meminjam koneksi
POOL_TUNGGU_DETIK = 0.1      # jeda antar percobaan

app = FastAPI(title="SIAKAD & KRS")

# ---------------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------------
pool = pooling.MySQLConnectionPool(
    pool_name="tubes",
    pool_size=int(os.getenv("DB_POOL_SIZE", "20")),
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "3306")),
    user=os.getenv("APP_DB_USER") or os.environ["DB_USER"],
    password=os.getenv("APP_DB_PASSWORD", "") if os.getenv("APP_DB_USER") else os.environ["DB_PASSWORD"],
    database=os.getenv("DB_NAME", "IF_05_03"),
)


@contextmanager
def koneksi_db():
    """Meminjam koneksi dari pool dan menjamin koneksi dikembalikan."""
    koneksi = None
    for _ in range(POOL_TUNGGU_MAKS):
        try:
            koneksi = pool.get_connection()
            break
        except pooling.PoolError:
            time.sleep(POOL_TUNGGU_DETIK)
    if koneksi is None:
        raise HTTPException(503, "Pool koneksi penuh")
    try:
        yield koneksi
    finally:
        koneksi.close()


def ambil_data(sql: str, params=()) -> list[dict]:
    """Menjalankan SELECT dan mengembalikan baris sebagai list of dict."""
    with koneksi_db() as koneksi:
        cur = koneksi.cursor(dictionary=True)
        try:
            cur.execute(sql, params)
            return cur.fetchall()
        finally:
            cur.close()


def ubah_data(sql: str, params=()) -> int:
    """Menjalankan INSERT/UPDATE/DELETE dalam satu transaksi dan mengembalikan jumlah baris terdampak."""
    with koneksi_db() as koneksi:
        cur = koneksi.cursor()
        try:
            cur.execute(sql, params)
            affected = cur.rowcount
            koneksi.commit()
            return affected
        except IntegrityError:
            koneksi.rollback()
            raise HTTPException(409, "Data duplikat atau masih dipakai tabel lain")
        finally:
            cur.close()


def per_halaman(sql: str, params, halaman: int, ukuran: int) -> dict:
    """Paginasi LIMIT/OFFSET. Mengambil ukuran+1 baris untuk mendeteksi halaman berikutnya."""
    offset = (halaman - 1) * ukuran
    baris = ambil_data(f"{sql} LIMIT %s OFFSET %s", (*params, ukuran + 1, offset))
    return {"page": halaman, "has_next": len(baris) > ukuran, "data": baris[:ukuran]}


# ---------------------------------------------------------------------------
# Autentikasi & otorisasi
# ---------------------------------------------------------------------------
class FormLogin(BaseModel):
    username: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=1, max_length=72)  # batas input bcrypt


@app.post("/api/login")
def login(f: FormLogin):
    hasil = ambil_data(
        "SELECT password_hash, role, nim, nidn FROM users WHERE username = %s",
        (f.username,),
    )
    if not hasil or not bcrypt.checkpw(f.password.encode(), hasil[0]["password_hash"].encode()):
        raise HTTPException(401, "Username atau password salah")

    u = hasil[0]
    payload = {
        "username": f.username,
        "role": u["role"],
        "nim": u["nim"],
        "nidn": u["nidn"],
        "exp": datetime.now(timezone.utc) + timedelta(minutes=JWT_MENIT),
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITMA)
    return {"token": token, "role": u["role"], "username": f.username}


def user_login(authorization: str = Header(None)) -> dict:
    """Dependency: membaca token Bearer dan mengembalikan payload user."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Belum login")
    try:
        return jwt.decode(authorization[7:], JWT_SECRET, algorithms=[JWT_ALGORITMA])
    except jwt.PyJWTError:
        raise HTTPException(401, "Token tidak valid atau kedaluwarsa")


def harus_role(user: dict, *role_boleh: str) -> None:
    if user["role"] not in role_boleh:
        raise HTTPException(403, "Role kamu tidak boleh mengakses ini")


# ---------------------------------------------------------------------------
# CRUD Mahasiswa (admin)
# ---------------------------------------------------------------------------
class FormMhs(BaseModel):
    nim: int = Field(gt=0)
    nama_depan: str = Field(min_length=1, max_length=50)
    nama_belakang: str = Field(min_length=1, max_length=50)
    jenis_kelamin: str = Field(pattern="^[LP]$")
    no_hp: str = Field(pattern=r"^\+?\d{8,15}$")
    asal: str = Field(min_length=1, max_length=50)


@app.get("/api/mhs")
def daftar_mhs(
    q: str = Query("", max_length=50),
    asal: str = Query("", max_length=50),
    page: int = Query(1, ge=1, le=5000),
    size: int = Query(20, ge=1, le=100),
    user=Depends(user_login),
):
    harus_role(user, "admin")
    sql = (
        "SELECT nim, nama_depan, nama_belakang, jenis_kelamin, "
        "CAST(AES_DECRYPT(no_hp, %s) AS CHAR) AS no_hp, asal FROM mhs WHERE 1=1"
    )
    params = [AES_KEY]
    if q:
        sql += " AND nama_depan LIKE %s"
        params.append(f"{q}%")
    if asal:
        sql += " AND asal = %s"
        params.append(asal)
    return per_halaman(f"{sql} ORDER BY nim", params, page, size)


@app.post("/api/mhs", status_code=201)
def tambah_mhs(f: FormMhs, user=Depends(user_login)):
    harus_role(user, "admin")
    ubah_data(
        "INSERT INTO mhs (nim, nama_depan, nama_belakang, jenis_kelamin, no_hp, asal) "
        "VALUES (%s, %s, %s, %s, AES_ENCRYPT(%s, %s), %s)",
        (f.nim, f.nama_depan, f.nama_belakang, f.jenis_kelamin, f.no_hp, AES_KEY, f.asal),
    )
    return {"pesan": "Mahasiswa ditambahkan"}


@app.put("/api/mhs/{nim}")
def ubah_mhs(nim: int, f: FormMhs, user=Depends(user_login)):
    harus_role(user, "admin")
    affected = ubah_data(
        "UPDATE mhs SET nama_depan=%s, nama_belakang=%s, jenis_kelamin=%s, "
        "no_hp=AES_ENCRYPT(%s, %s), asal=%s WHERE nim=%s",
        (f.nama_depan, f.nama_belakang, f.jenis_kelamin, f.no_hp, AES_KEY, f.asal, nim),
    )
    if affected == 0 and not ambil_data("SELECT 1 FROM mhs WHERE nim = %s", (nim,)):
        raise HTTPException(404, "Mahasiswa tidak ditemukan")
    return {"pesan": "Mahasiswa diubah"}


@app.delete("/api/mhs/{nim}")
def hapus_mhs(nim: int, user=Depends(user_login)):
    harus_role(user, "admin")
    if ubah_data("DELETE FROM mhs WHERE nim = %s", (nim,)) == 0:
        raise HTTPException(404, "Mahasiswa tidak ditemukan")
    return {"pesan": "Mahasiswa dihapus"}


# ---------------------------------------------------------------------------
# CRUD Mata Kuliah (baca: semua role, ubah: admin)
# ---------------------------------------------------------------------------
class FormMK(BaseModel):
    kode_mk: str = Field(min_length=1, max_length=10)
    nama_mk: str = Field(min_length=1, max_length=100)
    sks: int = Field(ge=1, le=6)


@app.get("/api/mata-kuliah")
def daftar_mk(
    q: str = Query("", max_length=100),
    page: int = Query(1, ge=1, le=5000),
    size: int = Query(20, ge=1, le=100),
    user=Depends(user_login),
):
    sql, params = "SELECT kode_mk, nama_mk, sks FROM mata_kuliah WHERE 1=1", []
    if q:
        sql += " AND nama_mk LIKE %s"
        params.append(f"{q}%")
    return per_halaman(f"{sql} ORDER BY kode_mk", params, page, size)


@app.post("/api/mata-kuliah", status_code=201)
def tambah_mk(f: FormMK, user=Depends(user_login)):
    harus_role(user, "admin")
    ubah_data(
        "INSERT INTO mata_kuliah (kode_mk, nama_mk, sks) VALUES (%s, %s, %s)",
        (f.kode_mk, f.nama_mk, f.sks),
    )
    return {"pesan": "Mata kuliah ditambahkan"}


@app.put("/api/mata-kuliah/{kode}")
def ubah_mk(kode: str, f: FormMK, user=Depends(user_login)):
    harus_role(user, "admin")
    affected = ubah_data(
        "UPDATE mata_kuliah SET nama_mk=%s, sks=%s WHERE kode_mk=%s",
        (f.nama_mk, f.sks, kode),
    )
    if affected == 0 and not ambil_data("SELECT 1 FROM mata_kuliah WHERE kode_mk = %s", (kode,)):
        raise HTTPException(404, "Mata kuliah tidak ditemukan")
    return {"pesan": "Mata kuliah diubah"}


@app.delete("/api/mata-kuliah/{kode}")
def hapus_mk(kode: str, user=Depends(user_login)):
    harus_role(user, "admin")
    if ubah_data("DELETE FROM mata_kuliah WHERE kode_mk = %s", (kode,)) == 0:
        raise HTTPException(404, "Mata kuliah tidak ditemukan")
    return {"pesan": "Mata kuliah dihapus"}


# ---------------------------------------------------------------------------
# Kelas, KRS, transaksi, laporan
# ---------------------------------------------------------------------------
@app.get("/api/kelas")
def daftar_kelas(
    tahun_ajaran: str = Query("", max_length=15),
    semester_ajar: str = Query("", pattern="^(Ganjil|Genap)?$"),
    page: int = Query(1, ge=1, le=5000),
    size: int = Query(20, ge=1, le=100),
    user=Depends(user_login),
):
    sql = (
        "SELECT d.id_dosen_mk, d.kode_mk, m.nama_mk, m.sks, o.nama_dosen, d.tahun_ajaran, "
        "d.semester_ajar, d.kuota, d.sisa_kuota FROM dosen_mata_kuliah d "
        "JOIN mata_kuliah m ON m.kode_mk = d.kode_mk "
        "JOIN dosen o ON o.nidn = d.nidn WHERE 1=1"
    )
    params = []
    if tahun_ajaran:
        sql += " AND d.tahun_ajaran = %s"
        params.append(tahun_ajaran)
    if semester_ajar:
        sql += " AND d.semester_ajar = %s"
        params.append(semester_ajar)
    return per_halaman(f"{sql} ORDER BY d.id_dosen_mk", params, page, size)


@app.get("/api/krs")
def daftar_krs(
    semester: int = Query(None, ge=1, le=14),
    kode_mk: str = Query("", max_length=10),
    nim: int = Query(None, gt=0),
    page: int = Query(1, ge=1, le=5000),
    size: int = Query(20, ge=1, le=100),
    user=Depends(user_login),
):
    sql = (
        "SELECT id_krs, nim, kode_mk, id_dosen_mk, semester, nilai, tanggal_ambil "
        "FROM krs WHERE 1=1"
    )
    params = []
    if user["role"] == "mahasiswa":
        nim = user["nim"]
    elif user["role"] == "dosen":
        sql += " AND id_dosen_mk IN (SELECT id_dosen_mk FROM dosen_mata_kuliah WHERE nidn = %s)"
        params.append(user["nidn"])
    if semester:
        sql += " AND semester = %s"
        params.append(semester)
    if kode_mk:
        sql += " AND kode_mk = %s"
        params.append(kode_mk)
    if nim:
        sql += " AND nim = %s"
        params.append(nim)
    return per_halaman(f"{sql} ORDER BY id_krs DESC", params, page, size)


class FormAmbil(BaseModel):
    id_dosen_mk: int = Field(gt=0)
    semester: int = Field(ge=1, le=14)


@app.post("/api/krs/ambil", status_code=201)
def ambil_krs(f: FormAmbil, user=Depends(user_login)):
    """Mengambil KRS secara atomik: kurangi kuota kelas dan tambah baris KRS dalam satu transaksi."""
    harus_role(user, "mahasiswa")
    if not user["nim"]:
        raise HTTPException(400, "Akun ini tidak terhubung ke data mahasiswa")

    with koneksi_db() as koneksi:
        cur = koneksi.cursor()
        try:
            koneksi.start_transaction()

            # Kondisi sisa_kuota > 0 membuat pengurangan atomik dan mencegah kuota negatif.
            cur.execute(
                "UPDATE dosen_mata_kuliah SET sisa_kuota = sisa_kuota - 1 "
                "WHERE id_dosen_mk = %s AND sisa_kuota > 0",
                (f.id_dosen_mk,),
            )
            if cur.rowcount == 0:
                koneksi.rollback()
                raise HTTPException(409, "Kelas tidak ditemukan atau kuota sudah penuh")

            # kode_mk diambil dari data kelas, bukan dari input pengguna.
            cur.execute(
                "INSERT INTO krs (nim, kode_mk, id_dosen_mk, semester) "
                "SELECT %s, kode_mk, id_dosen_mk, %s FROM dosen_mata_kuliah WHERE id_dosen_mk = %s",
                (user["nim"], f.semester, f.id_dosen_mk),
            )
            koneksi.commit()
            return {"pesan": "KRS berhasil diambil", "id_krs": cur.lastrowid}
        except IntegrityError:
            koneksi.rollback()
            raise HTTPException(409, "Kelas ini sudah pernah kamu ambil")
        except HTTPException:
            raise
        except Exception:
            koneksi.rollback()
            raise
        finally:
            cur.close()


@app.get("/api/laporan/top-mk")
def laporan_top_mk(semester: int = Query(None, ge=1, le=14), user=Depends(user_login)):
    """10 mata kuliah dengan jumlah KRS terbanyak (opsional per semester)."""
    harus_role(user, "admin", "dosen")
    where, params = ("WHERE semester = %s", [semester]) if semester else ("", [])
    return ambil_data(
        "SELECT t.kode_mk, m.nama_mk, t.total FROM "
        f"(SELECT kode_mk, COUNT(*) AS total FROM krs {where} GROUP BY kode_mk "
        "ORDER BY total DESC LIMIT 10) t "
        "JOIN mata_kuliah m ON m.kode_mk = t.kode_mk ORDER BY t.total DESC",
        params,
    )


# ---------------------------------------------------------------------------
# Demo SQL Injection (hanya lokal; aktif jika ENABLE_SQLI_DEMO=true)
# ---------------------------------------------------------------------------
def _pastikan_demo_aktif() -> None:
    if not DEMO_SQLI:
        raise HTTPException(404, "Demo dimatikan")


@app.get("/api/demo/rentan")
def demo_rentan(nama: str = Query("", max_length=300), user=Depends(user_login)):
    """SENGAJA RENTAN: input pengguna digabung langsung ke string SQL."""
    _pastikan_demo_aktif()
    harus_role(user, "admin")
    sql = f"SELECT nim, nama_depan, nama_belakang, asal FROM mhs WHERE nama_depan LIKE '{nama}%'"
    try:
        return {"sql": sql, "data": ambil_data(sql)[:50]}
    except Error as e:
        raise HTTPException(400, f"MySQL error: {e}")


@app.get("/api/demo/aman")
def demo_aman(nama: str = Query("", max_length=300), user=Depends(user_login)):
    """AMAN: prepared statement, input dikirim sebagai data terpisah."""
    _pastikan_demo_aktif()
    harus_role(user, "admin")
    with koneksi_db() as koneksi:
        cur = koneksi.cursor(prepared=True)
        try:
            cur.execute(
                "SELECT nim, nama_depan, nama_belakang, asal FROM mhs "
                "WHERE nama_depan LIKE %s LIMIT 50",
                (f"{nama}%",),
            )
            kolom = cur.column_names
            data = [
                dict(zip(kolom, [v.decode() if isinstance(v, (bytes, bytearray)) else v for v in baris]))
                for baris in cur.fetchall()
            ]
        finally:
            cur.close()
    return {"sql": "SELECT ... WHERE nama_depan LIKE ?  (nilai dikirim terpisah)", "data": data}


# ---------------------------------------------------------------------------
# Frontend statis (dipasang terakhir agar tidak menimpa route /api)
# ---------------------------------------------------------------------------
FRONTEND = Path(__file__).resolve().parents[2] / "frontend"
if FRONTEND.exists():
    app.mount("/", StaticFiles(directory=FRONTEND, html=True), name="frontend")