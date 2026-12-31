import os
import secrets

from argon2 import PasswordHasher
from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

password_hasher = PasswordHasher()

admin_key_header = APIKeyHeader(name="X-Admin-Key", auto_error=False)


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def require_admin(key: str | None = Security(admin_key_header)) -> None:
    """Only let requests with the ADMIN_API_KEY through. Without one set, nobody gets in."""
    expected = os.getenv("ADMIN_API_KEY")
    if not expected or not key or not secrets.compare_digest(key.encode(), expected.encode()):
        raise HTTPException(status_code=401, detail="Missing or invalid admin key")
