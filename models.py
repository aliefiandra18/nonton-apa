from sqlalchemy import (
    ForeignKey,
    ForeignKeyConstraint,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class RoomDB(Base):
    __tablename__ = "rooms"

    kode: Mapped[str] = mapped_column(String(6), primary_key=True)
    nama_host: Mapped[str] = mapped_column(String(50))


class AnggotaDB(Base):
    __tablename__ = "anggota"

    id: Mapped[int] = mapped_column(primary_key=True)
    room_kode: Mapped[str] = mapped_column(
        String(6),
        ForeignKey("rooms.kode"),
    )
    nama: Mapped[str] = mapped_column(String(50))
    nama_kunci: Mapped[str] = mapped_column(Text)

    token_hash: Mapped[str | None] = mapped_column(
        String(64),
        nullable=True,
    )

    __table_args__ = (
        UniqueConstraint(
            "room_kode",
            "nama_kunci",
            name="uq_anggota_nama_per_room",
        ),
        UniqueConstraint(
            "room_kode",
            "id",
            name="uq_anggota_room_id",
        ),
        UniqueConstraint(
            "token_hash",
            name="uq_anggota_token_hash",
        ),
    )


class FilmDB(Base):
    __tablename__ = "film"

    id: Mapped[int] = mapped_column(primary_key=True)
    room_kode: Mapped[str] = mapped_column(
        String(6),
        ForeignKey("rooms.kode"),
    )
    judul: Mapped[str] = mapped_column(String(150))
    judul_kunci: Mapped[str] = mapped_column(Text)
    pengusul_id: Mapped[int] = mapped_column()

    __table_args__ = (
        UniqueConstraint(
            "room_kode",
            "judul_kunci",
            name="uq_film_judul_per_room",
        ),
        UniqueConstraint(
            "room_kode",
            "id",
            name="uq_film_room_id",
        ),
        ForeignKeyConstraint(
            ["room_kode", "pengusul_id"],
            ["anggota.room_kode", "anggota.id"],
            name="fk_film_pengusul_satu_room",
        ),
    )


class VotingDB(Base):
    __tablename__ = "voting"

    room_kode: Mapped[str] = mapped_column(
        String(6),
        primary_key=True,
    )
    anggota_id: Mapped[int] = mapped_column(primary_key=True)
    film_id: Mapped[int] = mapped_column()

    __table_args__ = (
        ForeignKeyConstraint(
            ["room_kode", "anggota_id"],
            ["anggota.room_kode", "anggota.id"],
            name="fk_voting_anggota_satu_room",
        ),
        ForeignKeyConstraint(
            ["room_kode", "film_id"],
            ["film.room_kode", "film.id"],
            name="fk_voting_film_satu_room",
        ),
    )