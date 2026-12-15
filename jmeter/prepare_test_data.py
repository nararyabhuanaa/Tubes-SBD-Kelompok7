"""Prepare dynamic JMeter CSV datasets and manage database test baselines."""
import argparse
import csv
import json
import os
import random
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv

JMETER_DIR = Path(__file__).resolve().parent
ROOT_DIR = JMETER_DIR.parent
DATA_DIR = JMETER_DIR / "data"
SNAPSHOT_FILE = DATA_DIR / "baseline_snapshot.json"

SEED = 20260503
DEFAULT_ADMIN_PW = "AdminIF0503!2026"
DEFAULT_DOSEN_PW = "DosenIF0503!2026"
DEFAULT_MHS_PW = "MhsIF0503!2026"


def get_conn():
    load_dotenv(ROOT_DIR / ".env")
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "IF_05_03"),
    )


def enable_slow_log(long_query_time: float = 0.5) -> None:
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("SET GLOBAL slow_query_log = 'ON'")
        cur.execute("SET GLOBAL long_query_time = %s", (long_query_time,))
        cur.execute("SET GLOBAL log_output = 'TABLE'")
        cur.execute("TRUNCATE TABLE mysql.slow_log")
        conn.commit()
        cur.execute(
            "SHOW VARIABLES WHERE Variable_name IN "
            "('slow_query_log', 'long_query_time', 'log_output', 'max_connections')"
        )
        print("=== KONFIGURASI MYSQL SLOW QUERY LOG ===")
        for name, val in cur.fetchall():
            print(f"  {name:<20}: {val}")
    finally:
        cur.close()
        conn.close()


def save_snapshot() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT MAX(id_krs) AS max_id_krs, COUNT(*) AS total_krs FROM krs")
        krs_info = cur.fetchone()
        cur.execute(
            "SELECT MIN(sisa_kuota) AS min_sisa, SUM(sisa_kuota) AS total_sisa "
            "FROM dosen_mata_kuliah"
        )
        dmk_info = cur.fetchone()
        snapshot = {
            "max_id_krs": int(krs_info["max_id_krs"] or 0),
            "total_krs": int(krs_info["total_krs"] or 0),
            "min_sisa_kuota": int(dmk_info["min_sisa"] or 0),
            "total_sisa_kuota": int(dmk_info["total_sisa"] or 0),
        }
        SNAPSHOT_FILE.write_text(json.dumps(snapshot, indent=2), encoding="utf-8")
        print(f"Snapshot baseline disimpan ke {SNAPSHOT_FILE}:")
        print(json.dumps(snapshot, indent=2))
    finally:
        cur.close()
        conn.close()


def restore_baseline() -> None:
    if not SNAPSHOT_FILE.exists():
        raise FileNotFoundError(
            f"Snapshot baseline belum ada ({SNAPSHOT_FILE}). Jalankan --snapshot terlebih dahulu."
        )
    snap = json.loads(SNAPSHOT_FILE.read_text(encoding="utf-8"))
    max_id_krs = int(snap["max_id_krs"])

    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(
            "SELECT id_dosen_mk, COUNT(*) AS cnt FROM krs "
            "WHERE id_krs > %s GROUP BY id_dosen_mk",
            (max_id_krs,),
        )
        affected = cur.fetchall()
        if not affected:
            print(f"Tidak ada transaksi KRS baru (id_krs > {max_id_krs}). Database sudah bersih.")
            return

        total_deleted = 0
        if not conn.in_transaction:
            conn.start_transaction()
        cur.execute("DELETE FROM krs WHERE id_krs > %s", (max_id_krs,))
        total_deleted = cur.rowcount

        for row in affected:
            cur.execute(
                "UPDATE dosen_mata_kuliah SET sisa_kuota = sisa_kuota + %s "
                "WHERE id_dosen_mk = %s",
                (int(row["cnt"]), int(row["id_dosen_mk"])),
            )
        conn.commit()
        print(
            f"Restore selesai: menghapus {total_deleted} baris krs uji (id_krs > {max_id_krs}) "
            f"dan mengembalikan sisa_kuota pada {len(affected)} kelas."
        )
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()


def generate_csvs() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED)

    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT username, role, nim, nidn FROM users ORDER BY id_user")
        users = cur.fetchall()

        login_rows = []
        admin_rows = []
        admin_dosen_rows = []
        mhs_rows = []

        for u in users:
            role = u["role"]
            if role == "admin":
                pw = DEFAULT_ADMIN_PW
                admin_rows.append((u["username"], pw))
                admin_dosen_rows.append((u["username"], pw))
            elif role == "dosen":
                pw = DEFAULT_DOSEN_PW
                admin_dosen_rows.append((u["username"], pw))
            else:
                pw = DEFAULT_MHS_PW
                mhs_rows.append((u["username"], pw, u["nim"]))
            login_rows.append((u["username"], pw, role))

        rng.shuffle(login_rows)

        with open(DATA_DIR / "users_login.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["username", "password", "role"])
            w.writerows(login_rows)

        with open(DATA_DIR / "users_admin.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["username", "password"])
            w.writerows(admin_rows)

        with open(DATA_DIR / "users_admin_dosen.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["username", "password"])
            w.writerows(admin_dosen_rows)

        with open(DATA_DIR / "users_mhs.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["username", "password", "nim"])
            w.writerows(mhs_rows)

        cur.execute(
            "SELECT kode_mk FROM krs GROUP BY kode_mk ORDER BY COUNT(*) DESC LIMIT 120"
        )
        top_mk = [r["kode_mk"] for r in cur.fetchall()]
        semesters = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

        krs_queries = []
        for i in range(1000):
            sem = rng.choice(semesters)
            kode_mk = rng.choice(top_mk) if (i % 5 < 3) else ""
            page = rng.randint(1, 5)
            krs_queries.append((sem, kode_mk, page))

        with open(DATA_DIR / "krs_queries.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["semester", "kode_mk", "page"])
            w.writerows(krs_queries)

        laporan_rows = [(s,) for s in range(1, 15)] * 20
        rng.shuffle(laporan_rows)
        with open(DATA_DIR / "laporan_queries.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["semester"])
            w.writerows(laporan_rows)

        cur.execute(
            """
            SELECT d.id_dosen_mk, d.kode_mk, d.kuota, d.sisa_kuota
            FROM dosen_mata_kuliah d
            WHERE d.sisa_kuota >= 15
              AND d.id_dosen_mk NOT IN (
                  SELECT DISTINCT k.id_dosen_mk
                  FROM krs k
                  WHERE k.nim BETWEEN 108072000001 AND 108072000500
              )
            ORDER BY d.id_dosen_mk DESC
            LIMIT 600
            """
        )
        kelas_list = cur.fetchall()
        kelas_rows = []
        for k in kelas_list:
            kelas_rows.append((k["id_dosen_mk"], rng.randint(1, 8)))
        rng.shuffle(kelas_rows)

        with open(DATA_DIR / "kelas_target.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["id_dosen_mk", "semester"])
            w.writerows(kelas_rows)

        cur.execute(
            """
            SELECT d.id_dosen_mk, d.kode_mk, d.kuota, d.sisa_kuota
            FROM dosen_mata_kuliah d
            WHERE d.sisa_kuota BETWEEN 10 AND 20
              AND d.id_dosen_mk NOT IN (
                  SELECT DISTINCT k.id_dosen_mk
                  FROM krs k
                  WHERE k.nim BETWEEN 108072000001 AND 108072000150
              )
            ORDER BY ABS(d.sisa_kuota - 15), d.id_dosen_mk DESC
            LIMIT 1
            """
        )
        hotspot = cur.fetchone()
        if not hotspot:
            raise RuntimeError("Tidak ditemukan kelas hotspot dengan sisa_kuota 10..20.")

        with open(DATA_DIR / "kelas_hotspot.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["id_dosen_mk", "semester", "kode_mk", "kuota_awal", "sisa_kuota_awal"])
            w.writerow([
                hotspot["id_dosen_mk"],
                5,
                hotspot["kode_mk"],
                hotspot["kuota"],
                hotspot["sisa_kuota"],
            ])

        print("=== DATA CSV DINAMIS JMETER BERHASIL DIBUAT ===")
        print(f"  - users_login.csv       : {len(login_rows):>5} baris")
        print(f"  - users_admin.csv       : {len(admin_rows):>5} baris")
        print(f"  - users_admin_dosen.csv : {len(admin_dosen_rows):>5} baris")
        print(f"  - users_mhs.csv         : {len(mhs_rows):>5} baris")
        print(f"  - krs_queries.csv       : {len(krs_queries):>5} baris")
        print(f"  - laporan_queries.csv   : {len(laporan_rows):>5} baris")
        print(f"  - kelas_target.csv      : {len(kelas_rows):>5} baris")
        print(
            f"  - kelas_hotspot.csv     : id_dosen_mk={hotspot['id_dosen_mk']} "
            f"({hotspot['kode_mk']}), kuota={hotspot['kuota']}, sisa_kuota={hotspot['sisa_kuota']}"
        )
    finally:
        cur.close()
        conn.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Persiapan data uji JMeter Tahap 4")
    parser.add_argument("--generate", action="store_true", help="Generate file CSV di jmeter/data/")
    parser.add_argument("--snapshot", action="store_true", help="Simpan snapshot baseline DB")
    parser.add_argument("--restore", action="store_true", help="Bersihkan transaksi KRS uji")
    parser.add_argument(
        "--enable-slow-log",
        action="store_true",
        help="Aktifkan slow_query_log=ON (TABLE) dan bersihkan slow_log lama",
    )
    parser.add_argument("--long-query-time", type=float, default=0.5)
    args = parser.parse_args()

    if not any([args.generate, args.snapshot, args.restore, args.enable_slow_log]):
        parser.print_help()
        return

    if args.enable_slow_log:
        enable_slow_log(args.long_query_time)
    if args.snapshot:
        save_snapshot()
    if args.generate:
        generate_csvs()
    if args.restore:
        restore_baseline()


if __name__ == "__main__":
    main()
