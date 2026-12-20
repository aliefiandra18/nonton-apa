import os
from getpass import getpass
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import inspect, text
from sqlalchemy.engine import make_url


def main():
    lokasi_proyek = Path(__file__).resolve().parent
    os.chdir(lokasi_proyek)

    nilai = getpass("Tempel DATABASE_URL Neon lalu Enter: ").strip()

    try:
        target = make_url(nilai).set(
            drivername="postgresql+psycopg"
        )
    except Exception:
        raise SystemExit(
            "URL belum valid. Salin URL koneksi PostgreSQL saja."
        ) from None

    if (
        not target.host
        or not target.host.endswith(".neon.tech")
        or not target.database
    ):
        raise SystemExit(
            "Dibatalkan: gunakan URL database Neon yang lengkap."
        )

    if target.query.get("sslmode") not in {
        "require",
        "verify-ca",
        "verify-full",
    }:
        raise SystemExit(
            "Dibatalkan: sertakan parameter SSL dari URL Neon."
        )

    os.environ["DATABASE_URL"] = nilai

    # Dibaca setelah DATABASE_URL diatur.
    from database import engine, url_database

    if url_database != target:
        raise SystemExit(
            "Dibatalkan: database.py belum memakai DATABASE_URL Neon."
        )

    try:
        print(f"Host tujuan: {target.host}")

        with engine.connect() as koneksi:
            nama_database = koneksi.execute(
                text("SELECT current_database()")
            ).scalar_one()

            print(f"Database tujuan: {nama_database}")

        konfigurasi = Config(
            str(lokasi_proyek / "alembic.ini")
        )

        command.upgrade(konfigurasi, "head")
        command.current(konfigurasi)

        tabel = inspect(engine).get_table_names()
        print("Tabel tersedia:", ", ".join(sorted(tabel)))

        wajib = {
            "alembic_version",
            "rooms",
            "anggota",
            "film",
            "voting",
        }

        if not wajib.issubset(tabel):
            raise SystemExit(
                "Pemeriksaan belum berhasil: ada tabel yang belum ditemukan."
            )

        print("Migrasi Neon berhasil.")

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()