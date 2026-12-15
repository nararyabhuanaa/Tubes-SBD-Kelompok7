import argparse
import csv
import os
import random
import time
from pathlib import Path

import bcrypt
from dotenv import load_dotenv
from faker import Faker

SEED_DIR = Path(__file__).resolve().parent
ROOT_DIR = SEED_DIR.parent.parent
OUT_DIR = SEED_DIR / "generated"

SEED_VALUE = 20260503
MHS_COUNT = 50_000
MK_COUNT = 3_000
DOSEN_COUNT = 3_000
DMK_COUNT = 20_000
KRS_COUNT = 1_000_000
ADMIN_USERNAMES = ["admin", "admin1", "admin2"]
SEED_DOSEN_USERS = 100
SEED_MHS_USERS = 500
DEFAULT_ADMIN_PASSWORD = "AdminIF0503!2026"
DEFAULT_DOSEN_PASSWORD = "DosenIF0503!2026"
DEFAULT_MHS_PASSWORD = "MhsIF0503!2026"

ASAL_CHOICES = [
    "Bandung", "Jakarta", "Surabaya", "Bekasi", "Depok", "Bogor",
    "Yogyakarta", "Semarang", "Medan", "Makassar", "Denpasar", "Malang", "Palembang",
]
ASAL_WEIGHTS = [28, 18, 10, 8, 7, 6, 5, 4, 4, 3, 3, 2, 2]

SKS_CHOICES = [1, 2, 3, 4, 5, 6]
SKS_WEIGHTS = [5, 30, 45, 15, 3, 2]

PRODI_CHOICES = [
    "S1 Informatika",
    "S1 Rekayasa Perangkat Lunak",
    "S1 Teknologi Informasi",
    "S1 Sains Data",
    "S1 PJJ Informatika",
    "S2 Informatika",
    "S3 Informatika",
]
PRODI_WEIGHTS = [35, 20, 15, 12, 8, 6, 4]

TAHUN_AJARAN_CHOICES = ["2021/2022", "2022/2023", "2023/2024", "2024/2025", "2025/2026"]
TAHUN_AJARAN_WEIGHTS = [10, 15, 20, 25, 30]

SEMESTER_AJAR_CHOICES = ["Ganjil", "Genap"]
SEMESTER_AJAR_WEIGHTS = [52, 48]

SEMESTER_KRS_CHOICES = list(range(1, 15))
SEMESTER_KRS_WEIGHTS = [14, 14, 13, 13, 12, 11, 9, 6, 3, 2, 1.2, 0.8, 0.5, 0.5]

NILAI_CHOICES = ["A", "A-", "B+", "B", "B-", "C+", "C", "D", "E"]
NILAI_WEIGHTS = [22, 16, 18, 16, 10, 7, 6, 3, 2]

MK_PREFIX = ["IF", "SE", "DS", "IT", "CS", "AI"]
MK_TOPIK = [
    "Algoritma dan Pemrograman", "Struktur Data", "Sistem Basis Data", "Jaringan Komputer",
    "Sistem Operasi", "Rekayasa Perangkat Lunak", "Kecerdasan Buatan", "Pembelajaran Mesin",
    "Keamanan Informasi", "Komputasi Awan", "Pemrograman Web", "Pemrograman Mobile",
    "Arsitektur Komputer", "Interaksi Manusia dan Komputer", "Analisis Numerik",
    "Grafika Komputer", "Penambangan Data", "Sistem Terdistribusi", "Big Data Analytics",
    "Pengolahan Citra Digital", "Pemrosesan Bahasa Alami", "Teori Bahasa dan Automata",
    "Kriptografi Terapan", "Audit Sistem Informasi", "Manajemen Proyek TI",
    "DevOps dan Otomasi", "Internet of Things", "Blockchain dan Smart Contract",
    "Verifikasi Perangkat Lunak", "Visi Komputer",
]
MK_LEVEL = [
    "Dasar", "Lanjut", "Terapan", "Komputasional",
    "Enterprise", "Praktikum", "Kapita Selekta", "Riset",
]
GELAR_DEPAN = ["", "", "", "Dr. ", "Ir. ", "Prof. Dr. "]
GELAR_BELAKANG = ["S.Kom., M.Kom.", "S.T., M.T.", "S.Si., M.Cs.", "S.Kom., M.T.", "Ph.D."]


def power_law_index(rng: random.Random, max_exclusive: int, exponent: float) -> int:
    return min(max_exclusive - 1, int((rng.random() ** exponent) * max_exclusive))


def hash_password_bcrypt(plain_password: str) -> str:
    return bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt(rounds=10)).decode("utf-8")


def generate_all_csv() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED_VALUE)
    fake = Faker("id_ID")
    Faker.seed(SEED_VALUE)

    t_start = time.perf_counter()
    print("=== [1/2] GENERATE DATA CSV (Python + Faker id_ID) ===")

    first_names_l = [fake.first_name_male()[:50] for _ in range(400)]
    first_names_p = [fake.first_name_female()[:50] for _ in range(400)]
    last_names = [fake.last_name()[:50] for _ in range(400)]

    t0 = time.perf_counter()
    asal_batch = rng.choices(ASAL_CHOICES, weights=ASAL_WEIGHTS, k=MHS_COUNT)
    with open(OUT_DIR / "mhs.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, quoting=csv.QUOTE_ALL, lineterminator="\n")
        writer.writerow(["nim", "nama_depan", "nama_belakang", "jenis_kelamin", "no_hp", "asal"])
        for i in range(1, MHS_COUNT + 1):
            nim = 108072000000 + i
            jk = "L" if rng.random() < 0.54 else "P"
            nd = (
                first_names_l[power_law_index(rng, len(first_names_l), 1.25)]
                if jk == "L"
                else first_names_p[power_law_index(rng, len(first_names_p), 1.25)]
            )
            nb = last_names[power_law_index(rng, len(last_names), 1.2)]
            no_hp = f"08{rng.randint(11, 98)}{rng.randint(0, 99_999_999):08d}"
            writer.writerow([nim, nd, nb, jk, no_hp, asal_batch[i - 1]])
    print(f"  - mhs.csv               : {MHS_COUNT:>10,} baris ({time.perf_counter() - t0:.2f} dtk)")

    t0 = time.perf_counter()
    kode_mk_list = []
    sks_batch = rng.choices(SKS_CHOICES, weights=SKS_WEIGHTS, k=MK_COUNT)
    with open(OUT_DIR / "mata_kuliah.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, quoting=csv.QUOTE_ALL, lineterminator="\n")
        writer.writerow(["kode_mk", "nama_mk", "sks"])
        for i in range(MK_COUNT):
            pref = MK_PREFIX[i % len(MK_PREFIX)]
            num = 1000 + (i // len(MK_PREFIX))
            kode = f"{pref}{num}"
            kode_mk_list.append(kode)
            topik = MK_TOPIK[i % len(MK_TOPIK)]
            lvl = MK_LEVEL[(i // len(MK_TOPIK)) % len(MK_LEVEL)]
            seri = (i // (len(MK_TOPIK) * len(MK_LEVEL))) + 1
            nama_mk = f"{topik} {lvl} {seri}"
            writer.writerow([kode, nama_mk, sks_batch[i]])
    print(f"  - mata_kuliah.csv       : {MK_COUNT:>10,} baris ({time.perf_counter() - t0:.2f} dtk)")

    t0 = time.perf_counter()
    nidn_list = []
    prodi_batch = rng.choices(PRODI_CHOICES, weights=PRODI_WEIGHTS, k=DOSEN_COUNT)
    with open(OUT_DIR / "dosen.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, quoting=csv.QUOTE_ALL, lineterminator="\n")
        writer.writerow(["nidn", "nama_dosen", "email", "prodi"])
        for i in range(DOSEN_COUNT):
            nidn = f"0401{i + 1:06d}"
            nidn_list.append(nidn)
            gd = rng.choice(GELAR_DEPAN)
            gb = rng.choice(GELAR_BELAKANG)
            nd = rng.choice(first_names_l if rng.random() < 0.58 else first_names_p)
            nb = rng.choice(last_names)
            nama_dosen = f"{gd}{nd} {nb}, {gb}"[:100]
            email = f"dosen.{i + 1:04d}@telkomuniversity.ac.id"
            writer.writerow([nidn, nama_dosen, email, prodi_batch[i]])
    print(f"  - dosen.csv             : {DOSEN_COUNT:>10,} baris ({time.perf_counter() - t0:.2f} dtk)")

    dmk_nidn = []
    dmk_kode_mk = []
    dmk_tahun = []
    dmk_sem = []
    dmk_enrolled = [0] * DMK_COUNT
    seen_dmk = set()

    while len(dmk_nidn) < DMK_COUNT:
        nidn = nidn_list[power_law_index(rng, DOSEN_COUNT, 1.4)]
        kode_mk = kode_mk_list[power_law_index(rng, MK_COUNT, 1.5)]
        tahun = rng.choices(TAHUN_AJARAN_CHOICES, weights=TAHUN_AJARAN_WEIGHTS, k=1)[0]
        sem = rng.choices(SEMESTER_AJAR_CHOICES, weights=SEMESTER_AJAR_WEIGHTS, k=1)[0]
        key = (nidn, kode_mk, tahun, sem)
        if key in seen_dmk:
            continue
        seen_dmk.add(key)
        dmk_nidn.append(nidn)
        dmk_kode_mk.append(kode_mk)
        dmk_tahun.append(tahun)
        dmk_sem.append(sem)

    t0 = time.perf_counter()
    per_mhs = []
    for i in range(MHS_COUNT):
        ratio = 1.0 - (i / MHS_COUNT)
        count = max(6, min(42, round(8 + ratio * 24 + (rng.random() - 0.5) * 10)))
        per_mhs.append(count)

    diff = KRS_COUNT - sum(per_mhs)
    idx = 0
    while diff != 0:
        if diff > 0 and per_mhs[idx] < 45:
            per_mhs[idx] += 1
            diff -= 1
        elif diff < 0 and per_mhs[idx] > 5:
            per_mhs[idx] -= 1
            diff += 1
        idx = (idx + 1) % MHS_COUNT

    sem_krs_all = rng.choices(SEMESTER_KRS_CHOICES, weights=SEMESTER_KRS_WEIGHTS, k=KRS_COUNT)
    nilai_all = rng.choices(NILAI_CHOICES, weights=NILAI_WEIGHTS, k=KRS_COUNT)
    dmk_tahun_awal = [int(t[:4]) for t in dmk_tahun]
    dmk_is_ganjil = [s == "Ganjil" for s in dmk_sem]
    dmk_is_active = [(dmk_tahun[i] == "2025/2026" and not dmk_is_ganjil[i]) for i in range(DMK_COUNT)]

    id_krs = 0
    with open(OUT_DIR / "krs.csv", "w", newline="", encoding="utf-8", buffering=1024 * 1024) as f:
        f.write("id_krs,nim,kode_mk,id_dosen_mk,semester,nilai,tanggal_ambil\n")
        lines_buf = []
        for m in range(MHS_COUNT):
            nim = 108072000001 + m
            take = per_mhs[m]
            taken_classes = set()

            for _ in range(take):
                while True:
                    dmk_idx = power_law_index(rng, DMK_COUNT, 1.75)
                    if dmk_idx not in taken_classes:
                        taken_classes.add(dmk_idx)
                        break

                dmk_enrolled[dmk_idx] += 1
                sem_val = sem_krs_all[id_krs]
                nilai_val = "" if (dmk_is_active[dmk_idx] and rng.random() < 0.75) else nilai_all[id_krs]
                id_krs += 1

                is_ganjil = dmk_is_ganjil[dmk_idx]
                year = dmk_tahun_awal[dmk_idx] if is_ganjil else dmk_tahun_awal[dmk_idx] + 1
                month = (8 if rng.random() < 0.7 else 9) if is_ganjil else (1 if rng.random() < 0.7 else 2)
                day = rng.randint(1, 28)
                hour = rng.randint(7, 20)
                minute = rng.randint(0, 59)
                sec = rng.randint(0, 59)

                lines_buf.append(
                    f'{id_krs},{nim},"{dmk_kode_mk[dmk_idx]}",{dmk_idx + 1},{sem_val},"{nilai_val}",'
                    f'"{year}-{month:02d}-{day:02d} {hour:02d}:{minute:02d}:{sec:02d}"\n'
                )

            if len(lines_buf) >= 20_000:
                f.writelines(lines_buf)
                lines_buf.clear()
        if lines_buf:
            f.writelines(lines_buf)
    print(f"  - krs.csv               : {id_krs:>10,} baris ({time.perf_counter() - t0:.2f} dtk)")

    t0 = time.perf_counter()
    with open(OUT_DIR / "dosen_mata_kuliah.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, quoting=csv.QUOTE_ALL, lineterminator="\n")
        writer.writerow(["id_dosen_mk", "nidn", "kode_mk", "tahun_ajaran", "semester_ajar", "kuota", "sisa_kuota"])
        for i in range(DMK_COUNT):
            enrolled = dmk_enrolled[i]
            r = rng.random()
            if r < 0.15:
                extra = 0
            elif r < 0.50:
                extra = rng.randint(1, 10)
            else:
                extra = rng.randint(15, 60)
            kuota = max(30 if enrolled == 0 else enrolled + extra, 1)
            sisa_kuota = kuota - enrolled
            writer.writerow([i + 1, dmk_nidn[i], dmk_kode_mk[i], dmk_tahun[i], dmk_sem[i], kuota, sisa_kuota])
    print(f"  - dosen_mata_kuliah.csv : {DMK_COUNT:>10,} baris ({time.perf_counter() - t0:.2f} dtk)")

    t0 = time.perf_counter()
    hash_admin = hash_password_bcrypt(DEFAULT_ADMIN_PASSWORD)
    hash_dosen = hash_password_bcrypt(DEFAULT_DOSEN_PASSWORD)
    hash_mhs = hash_password_bcrypt(DEFAULT_MHS_PASSWORD)

    with open(OUT_DIR / "users.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, quoting=csv.QUOTE_ALL, lineterminator="\n")
        writer.writerow(["username", "password_hash", "role", "nim", "nidn"])
        for uname in ADMIN_USERNAMES:
            writer.writerow([uname, hash_admin, "admin", "", ""])
        for i in range(SEED_DOSEN_USERS):
            writer.writerow([f"dosen{i + 1:03d}", hash_dosen, "dosen", "", nidn_list[i]])
        for i in range(1, SEED_MHS_USERS + 1):
            writer.writerow([f"mhs{i:03d}", hash_mhs, "mahasiswa", 108072000000 + i, ""])
    total_users = len(ADMIN_USERNAMES) + SEED_DOSEN_USERS + SEED_MHS_USERS
    print(f"  - users.csv             : {total_users:>10,} baris ({time.perf_counter() - t0:.2f} dtk)")
    print(f"Total waktu generate CSV  : {time.perf_counter() - t_start:.2f} detik\n")


def print_seed_credentials() -> None:
    print("Akun uji coba tabel users (hash bcrypt, rounds=10):")
    print(f"  - admin     : {', '.join(ADMIN_USERNAMES)} | password: {DEFAULT_ADMIN_PASSWORD}")
    print(f"  - dosen     : dosen001..dosen{SEED_DOSEN_USERS:03d} (nidn 0401000001..0401{SEED_DOSEN_USERS:06d}) | password: {DEFAULT_DOSEN_PASSWORD}")
    print(f"  - mahasiswa : mhs001..mhs{SEED_MHS_USERS:03d} (nim 108072000001..108072000{SEED_MHS_USERS:03d}) | password: {DEFAULT_MHS_PASSWORD}")


def load_to_mysql(reset: bool = False) -> None:
    import mysql.connector

    env_path = ROOT_DIR / ".env"
    load_dotenv(env_path)
    db_host = os.getenv("DB_HOST", "127.0.0.1")
    db_port = int(os.getenv("DB_PORT", "3306"))
    db_name = os.getenv("DB_NAME", "IF_05_03")
    db_user = os.getenv("DB_USER", "root")
    db_password = os.getenv("DB_PASSWORD", "")
    aes_key = os.getenv("AES_SECRET_KEY", "")

    if not aes_key or "CHANGE_ME" in aes_key:
        hint = " Salin .env.example menjadi .env terlebih dahulu." if not env_path.exists() else ""
        raise ValueError(f"AES_SECRET_KEY di file .env belum diisi dengan kunci yang valid.{hint}")

    required_csvs = [
        "mhs.csv",
        "mata_kuliah.csv",
        "dosen.csv",
        "dosen_mata_kuliah.csv",
        "krs.csv",
        "users.csv",
    ]
    missing_csvs = [name for name in required_csvs if not (OUT_DIR / name).is_file()]
    if missing_csvs:
        raise FileNotFoundError(
            f"File CSV belum ditemukan di {OUT_DIR}: {', '.join(missing_csvs)}. "
            "Jalankan skrip tanpa --load-only atau jalankan --generate-only terlebih dahulu."
        )

    def mysql_path(filename: str) -> str:
        return str((OUT_DIR / filename).resolve()).replace("\\", "/").replace("'", "\\'")

    print(f"=== [2/2] BULK LOAD KE MYSQL ({db_host}:{db_port}/{db_name}) ===")
    t_start = time.perf_counter()

    conn = mysql.connector.connect(
        host=db_host,
        port=db_port,
        user=db_user,
        password=db_password,
        database=db_name,
        allow_local_infile=True,
    )
    cursor = conn.cursor()
    try:
        cursor.execute("SHOW VARIABLES LIKE 'local_infile'")
        local_infile_row = cursor.fetchone()
        if not local_infile_row or str(local_infile_row[1]).upper() not in ("ON", "1"):
            raise RuntimeError(
                "Variabel server MySQL 'local_infile' bernilai OFF. "
                "Pastikan --local-infile=1 aktif di docker-compose.yml atau tambahkan local_infile=1 di my.ini (Laragon)."
            )

        target_tables = ["mhs", "mata_kuliah", "dosen", "dosen_mata_kuliah", "krs", "users"]
        existing_counts = {}
        for tbl in target_tables:
            cursor.execute(f"SELECT COUNT(*) FROM {tbl}")
            existing_counts[tbl] = cursor.fetchone()[0]

        non_empty = {tbl: cnt for tbl, cnt in existing_counts.items() if cnt > 0}
        if non_empty and not reset:
            summary = ", ".join(f"{tbl}={cnt:,}" for tbl, cnt in non_empty.items())
            raise RuntimeError(
                f"Database '{db_name}' sudah berisi data ({summary}). "
                "Bulk load dibatalkan untuk mencegah data dobel. "
                "Jalankan ulang dengan flag --reset untuk mengosongkan tabel (TRUNCATE) lalu mengisi ulang."
            )

        if reset:
            print("  - Mode --reset aktif: mengosongkan tabel seed (TRUNCATE)...")
            cursor.execute("SET foreign_key_checks = 0")
            for tbl in ["krs", "users", "dosen_mata_kuliah", "dosen", "mata_kuliah", "mhs"]:
                cursor.execute(f"TRUNCATE TABLE {tbl}")
            cursor.execute("SET foreign_key_checks = 1")

        cursor.execute("SET @aes_key = %s", (aes_key,))
        cursor.execute("SET autocommit = 0")
        cursor.execute("SET unique_checks = 0")
        cursor.execute("SET foreign_key_checks = 0")

        steps = [
            (
                "mhs",
                f"""
                LOAD DATA LOCAL INFILE '{mysql_path("mhs.csv")}'
                INTO TABLE mhs
                FIELDS TERMINATED BY ',' ENCLOSED BY '"'
                LINES TERMINATED BY '\\n'
                IGNORE 1 LINES
                (nim, nama_depan, nama_belakang, jenis_kelamin, @raw_no_hp, asal)
                SET no_hp = AES_ENCRYPT(@raw_no_hp, @aes_key)
                """,
            ),
            (
                "mata_kuliah",
                f"""
                LOAD DATA LOCAL INFILE '{mysql_path("mata_kuliah.csv")}'
                INTO TABLE mata_kuliah
                FIELDS TERMINATED BY ',' ENCLOSED BY '"'
                LINES TERMINATED BY '\\n'
                IGNORE 1 LINES
                (kode_mk, nama_mk, sks)
                """,
            ),
            (
                "dosen",
                f"""
                LOAD DATA LOCAL INFILE '{mysql_path("dosen.csv")}'
                INTO TABLE dosen
                FIELDS TERMINATED BY ',' ENCLOSED BY '"'
                LINES TERMINATED BY '\\n'
                IGNORE 1 LINES
                (nidn, nama_dosen, email, prodi)
                """,
            ),
            (
                "dosen_mata_kuliah",
                f"""
                LOAD DATA LOCAL INFILE '{mysql_path("dosen_mata_kuliah.csv")}'
                INTO TABLE dosen_mata_kuliah
                FIELDS TERMINATED BY ',' ENCLOSED BY '"'
                LINES TERMINATED BY '\\n'
                IGNORE 1 LINES
                (id_dosen_mk, nidn, kode_mk, tahun_ajaran, semester_ajar, kuota, sisa_kuota)
                """,
            ),
            (
                "krs",
                f"""
                LOAD DATA LOCAL INFILE '{mysql_path("krs.csv")}'
                INTO TABLE krs
                FIELDS TERMINATED BY ',' ENCLOSED BY '"'
                LINES TERMINATED BY '\\n'
                IGNORE 1 LINES
                (id_krs, nim, kode_mk, id_dosen_mk, semester, @raw_nilai, tanggal_ambil)
                SET nilai = NULLIF(@raw_nilai, '')
                """,
            ),
            (
                "users",
                f"""
                LOAD DATA LOCAL INFILE '{mysql_path("users.csv")}'
                INTO TABLE users
                FIELDS TERMINATED BY ',' ENCLOSED BY '"'
                LINES TERMINATED BY '\\n'
                IGNORE 1 LINES
                (username, password_hash, role, @raw_nim, @raw_nidn)
                SET nim = NULLIF(@raw_nim, ''),
                    nidn = NULLIF(@raw_nidn, '')
                """,
            ),
        ]

        for table_name, sql in steps:
            t0 = time.perf_counter()
            cursor.execute(sql)
            conn.commit()
            print(f"  - Load {table_name:<18}: {cursor.rowcount:>10,} baris ({time.perf_counter() - t0:.2f} dtk)")

        cursor.execute("SET foreign_key_checks = 1")
        cursor.execute("SET unique_checks = 1")
        cursor.execute("SET autocommit = 1")

        cursor.execute("ANALYZE TABLE mhs, mata_kuliah, dosen, dosen_mata_kuliah, krs, users, audit_log")
        cursor.fetchall()
        print(f"Total waktu bulk load MySQL: {time.perf_counter() - t_start:.2f} detik")
        print_seed_credentials()
    finally:
        cursor.close()
        conn.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Generator & Bulk Load Data Skala Besar IF_05_03")
    parser.add_argument("--generate-only", action="store_true", help="Generate CSV only")
    parser.add_argument("--load-only", action="store_true", help="Load existing CSV to MySQL only")
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Kosongkan (TRUNCATE) tabel seed terlebih dahulu sebelum bulk load ulang",
    )
    args = parser.parse_args()

    t_all = time.perf_counter()
    if not args.load_only:
        generate_all_csv()
    if not args.generate_only:
        load_to_mysql(reset=args.reset)
    else:
        print_seed_credentials()
    print(f"=== SELESAI TOTAL DALAM {time.perf_counter() - t_all:.2f} DETIK ===")


if __name__ == "__main__":
    main()
