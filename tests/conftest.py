import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from database import url_database
from main import app, get_db


@pytest.fixture(scope="session")
def engine_test():
    url_test = url_database.set(database="nonton_apa_test")

    engine = create_engine(
        url_test,
        pool_pre_ping=True,
        connect_args={"connect_timeout": 5},
    )

    try:
        with engine.connect() as koneksi:
            nama_database = koneksi.execute(
                text("SELECT current_database()")
            ).scalar_one()

            if nama_database != "nonton_apa_test":
                raise RuntimeError(
                    "Pengujian harus memakai nonton_apa_test"
                )

        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def client(engine_test):
    with engine_test.connect() as koneksi:
        transaksi = koneksi.begin()

        def get_db_test():
            with Session(
                bind=koneksi,
                join_transaction_mode="create_savepoint",
            ) as db:
                yield db

        overrides_sebelumnya = app.dependency_overrides.copy()
        app.dependency_overrides[get_db] = get_db_test

        try:
            with TestClient(app) as test_client:
                yield test_client
        finally:
            app.dependency_overrides.clear()
            app.dependency_overrides.update(overrides_sebelumnya)

            if transaksi.is_active:
                transaksi.rollback()