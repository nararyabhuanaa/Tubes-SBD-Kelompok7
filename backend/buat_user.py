import argparse
import os
import sys

import bcrypt
import mysql.connector
from dotenv import load_dotenv
from mysql.connector import IntegrityError

BCRYPT_MAKS_BYTE = 72
ROLE_BUTUH_REF = {"dosen": "NIDN", "mahasiswa": "NIM"}


def baca_argumen() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Membuat akun login SIAKAD & KRS.")
    parser.add_argument("username")
    parser.add_argument("password")
    parser.add_argument("role", choices=["admin", "dosen", "mahasiswa"])
    parser.add_argument("ref", nargs="?", help="NIDN (dosen) atau NIM (mahasiswa)")
    args = parser.parse_args()

    if len(args.password.encode()) > BCRYPT_MAKS_BYTE:
        parser.error(f"password maksimal {BCRYPT_MAKS_BYTE} byte")
    if args.role in ROLE_BUTUH_REF and not args.ref:
        parser.error(f"role {args.role} wajib menyertakan {ROLE_BUTUH_REF[args.role]}")
    if args.role == "mahasiswa" and not args.ref.isdigit():
        parser.error("NIM harus berupa angka")
    return args


def buka_koneksi():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=os.getenv("DB_NAME", "IF_05_03"),
    )


def main() -> int:
    load_dotenv()
    args = baca_argumen()

    nim = int(args.ref) if args.role == "mahasiswa" else None
    nidn = args.ref if args.role == "dosen" else None
    password_hash = bcrypt.hashpw(args.password.encode(), bcrypt.gensalt()).decode()

    conn = buka_koneksi()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users (username, password_hash, role, nim, nidn) "
            "VALUES (%s, %s, %s, %s, %s)",
            (args.username, password_hash, args.role, nim, nidn),
        )
        conn.commit()
    except IntegrityError as e:
        conn.rollback()
        print(f"Gagal: username sudah ada atau NIM/NIDN tidak terdaftar ({e.msg})", file=sys.stderr)
        return 1
    finally:
        conn.close()

    print(f"Akun dibuat: {args.username} ({args.role})")
    return 0


if __name__ == "__main__":
    sys.exit(main())