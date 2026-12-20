from hashlib import sha256
from secrets import token_urlsafe


def hash_token(token: str) -> str:
    return sha256(token.encode("utf-8")).hexdigest()


def buat_token_anggota() -> tuple[str, str]:
    token = token_urlsafe(32)
    return token, hash_token(token)