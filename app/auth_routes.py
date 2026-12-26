"""Account creation, password authentication, and signed session token helpers."""

import base64
import hashlib
import hmac
import json
import logging
import re
import secrets
import time
from dataclasses import dataclass
from typing import Optional
from uuid import uuid4

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import models
from app.config import SESSION_SECRET, SESSION_TOKEN_TTL_HOURS
from app.database import get_db

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/auth", tags=["authentication"])
_EMAIL_PATTERN = re.compile(r"^[A-Z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?(?:\.[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?)+$", re.IGNORECASE)
_SCRYPT_N = 2**14
_SCRYPT_R = 8
_SCRYPT_P = 1
_SCRYPT_KEY_LENGTH = 32
_TOKEN_SECRET = SESSION_SECRET.encode("utf-8") if SESSION_SECRET else secrets.token_bytes(32)
if not SESSION_SECRET:
    logger.warning("SESSION_SECRET is not set; using an ephemeral secret that invalidates tokens on restart.")


@dataclass(frozen=True)
class SessionIdentity:
    owner_key: str
    user_id: Optional[int]
    is_demo: bool


class SignupPayload(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Name is required")
        return value

    @field_validator("email")
    @classmethod
    def clean_email(cls, value: str) -> str:
        value = value.strip().casefold()
        if not _EMAIL_PATTERN.fullmatch(value):
            raise ValueError("Enter a valid email address")
        return value


class LoginPayload(BaseModel):
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def clean_email(cls, value: str) -> str:
        value = value.strip().casefold()
        if not _EMAIL_PATTERN.fullmatch(value):
            raise ValueError("Enter a valid email address")
        return value


class AuthUserOut(BaseModel):
    id: int
    name: str
    email: str
    access_token: str
    token_type: str = "bearer"


class DemoSessionOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    is_demo: bool = True


def _b64encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64decode(text: str) -> bytes:
    padding = "=" * (-len(text) % 4)
    return base64.urlsafe_b64decode(text + padding)


def _create_token(owner_key: str, *, user_id: Optional[int], is_demo: bool) -> str:
    ttl_seconds = max(1, SESSION_TOKEN_TTL_HOURS) * 3600
    payload = {
        "sub": owner_key,
        "uid": user_id,
        "demo": is_demo,
        "exp": int(time.time()) + ttl_seconds,
    }
    encoded_payload = _b64encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signature = hmac.new(_TOKEN_SECRET, encoded_payload.encode("ascii"), hashlib.sha256).digest()
    return f"{encoded_payload}.{_b64encode(signature)}"


def _verify_token(token: str) -> SessionIdentity:
    parts = token.split(".")
    if len(parts) != 2:
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    encoded_payload, encoded_signature = parts
    expected_sig = hmac.new(_TOKEN_SECRET, encoded_payload.encode("ascii"), hashlib.sha256).digest()
    try:
        actual_sig = _b64decode(encoded_signature)
        if not hmac.compare_digest(actual_sig, expected_sig):
            raise HTTPException(status_code=401, detail="Invalid authentication token")
        payload = json.loads(_b64decode(encoded_payload).decode("utf-8"))
    except HTTPException:
        raise
    except (ValueError, TypeError, json.JSONDecodeError) as exc:
        raise HTTPException(status_code=401, detail="Invalid authentication token") from exc

    exp = payload.get("exp")
    owner_key = payload.get("sub")
    if not isinstance(exp, int) or exp < int(time.time()) or not isinstance(owner_key, str) or not owner_key:
        raise HTTPException(status_code=401, detail="Session expired. Please log in or start a new demo session.")
    user_id = payload.get("uid")
    if user_id is not None and not isinstance(user_id, int):
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    return SessionIdentity(owner_key=owner_key, user_id=user_id, is_demo=bool(payload.get("demo", False)))


def require_session(authorization: Optional[str] = Header(default=None)) -> SessionIdentity:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Authentication required")
    token = authorization[len("Bearer "):].strip()
    if not token:
        raise HTTPException(status_code=401, detail="Authentication required")
    return _verify_token(token)


def _hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=_SCRYPT_N,
        r=_SCRYPT_R,
        p=_SCRYPT_P,
        dklen=_SCRYPT_KEY_LENGTH,
    )
    return f"scrypt${_SCRYPT_N}${_SCRYPT_R}${_SCRYPT_P}${salt.hex()}${digest.hex()}"


def _verify_password(password: str, encoded: str) -> bool:
    try:
        algorithm, n, r, p, salt_hex, digest_hex = encoded.split("$", maxsplit=5)
        if algorithm != "scrypt":
            return False
        expected = bytes.fromhex(digest_hex)
        actual = hashlib.scrypt(
            password.encode("utf-8"),
            salt=bytes.fromhex(salt_hex),
            n=int(n),
            r=int(r),
            p=int(p),
            dklen=len(expected),
        )
    except (ValueError, TypeError, MemoryError):
        return False
    return hmac.compare_digest(actual, expected)


_DUMMY_PASSWORD_HASH = _hash_password("not-a-real-account-password")


@router.post("/signup", response_model=AuthUserOut, status_code=201)
def signup(payload: SignupPayload, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter_by(email=payload.email).first()
    if existing:
        raise HTTPException(status_code=409, detail="An account with this email already exists")

    user = models.User(name=payload.name, email=payload.email, password_hash=_hash_password(payload.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="An account with this email already exists") from exc
    db.refresh(user)
    token = _create_token(f"user:{user.id}", user_id=user.id, is_demo=False)
    return AuthUserOut(id=user.id, name=user.name, email=user.email, access_token=token)


@router.post("/login", response_model=AuthUserOut)
def login(payload: LoginPayload, db: Session = Depends(get_db)):
    user = db.query(models.User).filter_by(email=payload.email).first()
    stored_hash = user.password_hash if user else _DUMMY_PASSWORD_HASH
    password_matches = _verify_password(payload.password, stored_hash)
    if not user or not password_matches:
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    token = _create_token(f"user:{user.id}", user_id=user.id, is_demo=False)
    return AuthUserOut(id=user.id, name=user.name, email=user.email, access_token=token)


@router.post("/demo", response_model=DemoSessionOut)
def create_demo_session():
    demo_owner = f"demo:{uuid4().hex}"
    token = _create_token(demo_owner, user_id=None, is_demo=True)
    return DemoSessionOut(access_token=token)
