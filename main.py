import os
from secrets import choice
from typing import Annotated
from keamanan import buat_token_anggota, hash_token

from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database import SessionLocal
from models import AnggotaDB, FilmDB, RoomDB, VotingDB
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(title="Nonton Apa?")
asal_frontend = os.getenv(
    "CORS_ORIGINS",
    "http://127.0.0.1:5500,http://localhost:5500",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        asal.strip()
        for asal in asal_frontend.split(",")
        if asal.strip()
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)

class UsulanFilmMasuk(BaseModel):
    model_config = ConfigDict(extra="forbid")

    judul: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1,
            max_length=150,
        ),
    ]

class UsulanFilmKeluar(BaseModel):
    id: int
    judul: str
    nama_pengusul: str


class RoomMasuk(BaseModel):
    nama_host: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)
    ]


class RoomKeluar(BaseModel):
    kode: str
    nama_host: str


class VotingMasuk(BaseModel):
    model_config = ConfigDict(extra="forbid")

    film_id: int = Field(gt=0)


class VotingKeluar(BaseModel):
    kode: str
    nama: str
    film_id: int


class HasilFilmKeluar(BaseModel):
    film_id: int
    judul: str
    jumlah_suara: int


class HasilVotingKeluar(BaseModel):
    kode: str
    jumlah_anggota: int
    total_suara: int
    hasil: list[HasilFilmKeluar]


class GabungMasuk(BaseModel):
    nama: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)
    ]


class GabungKeluar(BaseModel):
    kode: str
    nama: str
    jumlah_anggota: int

class RoomTokenKeluar(RoomKeluar):
    token_anggota: str = Field(repr=False)


class GabungTokenKeluar(GabungKeluar):
    token_anggota: str = Field(repr=False)

KARAKTER_KODE = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
def get_db():
    with SessionLocal() as db:
        yield db


DatabaseSession = Annotated[Session, Depends(get_db)]

skema_bearer = HTTPBearer(
    auto_error=False,
    scheme_name="TokenAnggota",
)


def anggota_dari_token(
    kode: str,
    db: DatabaseSession,
    kredensial: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(skema_bearer),
    ],
):
    if kredensial is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token anggota diperlukan",
            headers={"WWW-Authenticate": "Bearer"},
        )

    anggota = db.scalar(
        select(AnggotaDB).where(
            AnggotaDB.token_hash
            == hash_token(kredensial.credentials)
        )
    )

    if anggota is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token anggota tidak valid",
            headers={"WWW-Authenticate": "Bearer"},
        )

    kode = kode.strip().upper()

    if db.get(RoomDB, kode) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room tidak ditemukan",
        )

    if anggota.room_kode != kode:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Token bukan milik anggota room ini",
        )

    return anggota


AnggotaAktif = Annotated[
    AnggotaDB,
    Depends(anggota_dari_token),
]

@app.get("/kesehatan")
def cek_kesehatan():
    return {"status": "ok"}


@app.post(
    "/rooms",
    response_model=RoomTokenKeluar,
    status_code=status.HTTP_201_CREATED,
)
def buat_room(data: RoomMasuk, db: DatabaseSession):
    for _ in range(5):
        kode = "".join(choice(KARAKTER_KODE) for _ in range(6))
        token, token_hash = buat_token_anggota()

        try:
            with db.begin():
                room = RoomDB(
                    kode=kode,
                    nama_host=data.nama_host,
                )
                db.add(room)
                db.flush()

                host = AnggotaDB(
                    room_kode=kode,
                    nama=data.nama_host,
                    nama_kunci=data.nama_host.casefold(),
                    token_hash=token_hash,
                )
                db.add(host)

            return RoomTokenKeluar(
                kode=kode,
                nama_host=data.nama_host,
                token_anggota=token,
            )

        except IntegrityError as exc:
            if (
                exc.orig.sqlstate == "23505"
                and exc.orig.diag.constraint_name == "rooms_pkey"
            ):
                continue

            raise

    raise HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail="Belum berhasil membuat kode room unik, coba lagi",
    )

@app.post(
    "/rooms/{kode}/join",
    response_model=GabungTokenKeluar,
    status_code=status.HTTP_201_CREATED,
)
def gabung_room(
    kode: str,
    data: GabungMasuk,
    db: DatabaseSession,
):
    kode = kode.strip().upper()

    try:
        with db.begin():
            room = db.get(RoomDB, kode)
            if room is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Room tidak ditemukan",
                )

            token, token_hash = buat_token_anggota()

            anggota = AnggotaDB(
                room_kode=kode,
                nama=data.nama,
                nama_kunci=data.nama.casefold(),
                token_hash=token_hash,
            )
            db.add(anggota)
            db.flush()

            jumlah_anggota = db.scalar(
                select(func.count())
                .select_from(AnggotaDB)
                .where(AnggotaDB.room_kode == kode)
            )

            respons = GabungTokenKeluar(
                kode=kode,
                nama=data.nama,
                jumlah_anggota=jumlah_anggota,
                token_anggota=token,
            )

        return respons

    except IntegrityError as exc:
        if (
            exc.orig.sqlstate == "23505"
            and exc.orig.diag.constraint_name
            == "uq_anggota_nama_per_room"
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Nama sudah dipakai di room ini",
            ) from exc

        raise

@app.post(
    "/rooms/{kode}/films",
    response_model=UsulanFilmKeluar,
    status_code=status.HTTP_201_CREATED,
)
def usulkan_film(
    kode: str,
    data: UsulanFilmMasuk,
    db: DatabaseSession,
    anggota: AnggotaAktif,
):
    try:
        film = FilmDB(
            room_kode=anggota.room_kode,
            judul=data.judul,
            judul_kunci=data.judul.casefold(),
            pengusul_id=anggota.id,
        )
        db.add(film)
        db.flush()

        respons = UsulanFilmKeluar(
            id=film.id,
            judul=film.judul,
            nama_pengusul=anggota.nama,
        )

        db.commit()
        return respons

    except IntegrityError as exc:
        db.rollback()

        if (
            exc.orig.sqlstate == "23505"
            and exc.orig.diag.constraint_name
            == "uq_film_judul_per_room"
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Film ini sudah diusulkan di room ini",
            ) from exc

        raise


@app.get(
    "/rooms/{kode}/films",
    response_model=list[UsulanFilmKeluar],
)
def daftar_film(kode: str, db: DatabaseSession):
    kode = kode.strip().upper()

    with db.begin():
        room = db.get(RoomDB, kode)
        if room is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Room tidak ditemukan",
            )

        query = (
            select(FilmDB, AnggotaDB.nama)
            .join(
                AnggotaDB,
                FilmDB.pengusul_id == AnggotaDB.id,
            )
            .where(FilmDB.room_kode == kode)
            .order_by(FilmDB.id)
        )

        hasil = db.execute(query).all()

        return [
            UsulanFilmKeluar(
                id=film.id,
                judul=film.judul,
                nama_pengusul=nama_pengusul,
            )
            for film, nama_pengusul in hasil
        ]

@app.post(
    "/rooms/{kode}/votes",
    response_model=VotingKeluar,
    status_code=status.HTTP_201_CREATED,
)
@app.post(
    "/rooms/{kode}/votes",
    response_model=VotingKeluar,
    status_code=status.HTTP_201_CREATED,
)
def voting_film(
    kode: str,
    data: VotingMasuk,
    db: DatabaseSession,
    anggota: AnggotaAktif,
):
    kode = anggota.room_kode

    voting_lama = db.get(
        VotingDB,
        (kode, anggota.id),
    )
    if voting_lama is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Anggota sudah melakukan voting di room ini",
        )

    film = db.scalar(
        select(FilmDB).where(
            FilmDB.room_kode == kode,
            FilmDB.id == data.film_id,
        )
    )
    if film is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Film tidak ditemukan di room ini",
        )

    try:
        db.add(
            VotingDB(
                room_kode=kode,
                anggota_id=anggota.id,
                film_id=film.id,
            )
        )

        respons = VotingKeluar(
            kode=kode,
            nama=anggota.nama,
            film_id=film.id,
        )

        db.commit()
        return respons

    except IntegrityError as exc:
        db.rollback()

        if (
            exc.orig.sqlstate == "23505"
            and exc.orig.diag.constraint_name == "voting_pkey"
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Anggota sudah melakukan voting di room ini",
            ) from exc

        raise

@app.get(
    "/rooms/{kode}/results",
    response_model=HasilVotingKeluar,
)
def hasil_voting(kode: str, db: DatabaseSession):
    kode = kode.strip().upper()

    with db.begin():
        room = db.get(RoomDB, kode)
        if room is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Room tidak ditemukan",
            )

        jumlah_anggota = db.scalar(
            select(func.count())
            .select_from(AnggotaDB)
            .where(AnggotaDB.room_kode == kode)
        )

        hitung_suara = func.count(VotingDB.anggota_id)

        query = (
            select(
                FilmDB.id,
                FilmDB.judul,
                hitung_suara.label("jumlah_suara"),
            )
            .outerjoin(
                VotingDB,
                (VotingDB.room_kode == FilmDB.room_kode)
                & (VotingDB.film_id == FilmDB.id),
            )
            .where(FilmDB.room_kode == kode)
            .group_by(FilmDB.id, FilmDB.judul)
            .order_by(hitung_suara.desc(), FilmDB.id)
        )

        baris_hasil = db.execute(query).all()

        hasil = [
            HasilFilmKeluar(
                film_id=film_id,
                judul=judul,
                jumlah_suara=jumlah_suara,
            )
            for film_id, judul, jumlah_suara in baris_hasil
        ]

        return HasilVotingKeluar(
            kode=kode,
            jumlah_anggota=jumlah_anggota,
            total_suara=sum(
                film.jumlah_suara for film in hasil
            ),
            hasil=hasil,
        )