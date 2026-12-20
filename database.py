import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import DeclarativeBase, sessionmaker


LOKASI_ENV = Path(__file__).resolve().parent / ".env"
load_dotenv(LOKASI_ENV)

database_url = os.getenv("DATABASE_URL", "").strip()

if database_url:
    url_database = make_url(database_url).set(
        drivername="postgresql+psycopg"
    )
else:
    url_database = URL.create(
        drivername="postgresql+psycopg",
        username=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        host=os.environ["POSTGRES_HOST"],
        port=int(os.environ["POSTGRES_PORT"]),
        database=os.environ["POSTGRES_DB"],
    )

engine = create_engine(
    url_database,
    pool_pre_ping=True,
    connect_args={"connect_timeout": 10},
)

SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass