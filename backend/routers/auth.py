"""
Router Autentikasi JWT & Manajemen Pengguna 3-Role RBAC (Admin, Analyst, Viewer).
"""

import threading
import time
from collections import deque
from typing import Deque, Dict
from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.auth import (
    VALID_ROLES,
    create_access_token,
    get_current_user,
    hash_password,
    require_roles,
    verify_password,
)
from backend.database import get_db
from backend.models import User

router = APIRouter(prefix="/api", tags=["Authentication & RBAC"])

_LOGIN_RATE_LIMIT = 10
_LOGIN_WINDOW_SEC = 60.0
_LOGIN_FAILURES: Dict[str, Deque[float]] = {}
_LOGIN_LOCK = threading.Lock()


def _reset_login_rate_limiter() -> None:
    """Reset counter kegagalan login (digunakan oleh skenario uji)."""
    with _LOGIN_LOCK:
        _LOGIN_FAILURES.clear()


def _get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for", "").strip()
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def _prune_and_check_rate_limit(client_ip: str, now: float) -> None:
    with _LOGIN_LOCK:
        q = _LOGIN_FAILURES.setdefault(client_ip, deque())
        cutoff = now - _LOGIN_WINDOW_SEC
        while q and q[0] < cutoff:
            q.popleft()
        if len(q) >= _LOGIN_RATE_LIMIT:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Terlalu banyak percobaan login gagal. Coba lagi dalam 1 menit.",
            )


def _record_login_failure(client_ip: str, now: float) -> None:
    with _LOGIN_LOCK:
        q = _LOGIN_FAILURES.setdefault(client_ip, deque())
        cutoff = now - _LOGIN_WINDOW_SEC
        while q and q[0] < cutoff:
            q.popleft()
        q.append(now)


def _clear_login_failures(client_ip: str) -> None:
    with _LOGIN_LOCK:
        _LOGIN_FAILURES.pop(client_ip, None)


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=2, max_length=64, description="Username akun pengguna")
    password: str = Field(..., min_length=3, max_length=128, description="Kata sandi pengguna")


class CreateUserRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=64, pattern=r"^[a-zA-Z0-9_.-]+$")
    full_name: str = Field(..., min_length=2, max_length=120)
    password: str = Field(..., min_length=6, max_length=128)
    role: str = Field(default="viewer", description="Pilihan peran: 'admin' | 'analyst' | 'viewer'")


@router.post("/auth/login")
def login_for_access_token(
    payload: LoginRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    """Memvalidasi kredensial bcrypt terhadap tabel users dan menerbitkan token Bearer JWT."""
    client_ip = _get_client_ip(request)
    now = time.monotonic()
    _prune_and_check_rate_limit(client_ip, now)

    uname = payload.username.strip()
    user = db.query(User).filter(User.username == uname).first()
    if user is None or not verify_password(payload.password, user.password_hash):
        _record_login_failure(client_ip, now)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Username atau kata sandi tidak valid.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akun pengguna ini sedang dinonaktifkan oleh Administrator.",
        )

    _clear_login_failures(client_ip)
    token = create_access_token(user)
    return {
        "status": "success",
        "access_token": token,
        "token_type": "bearer",
        "user": user.to_dict(),
    }


@router.get("/auth/me")
def get_my_profile(current_user: User = Depends(get_current_user)):
    """Mengembalikan profil dan peran RBAC pengguna berdasarkan token JWT aktif."""
    return {
        "status": "success",
        "user": current_user.to_dict(),
    }


@router.get("/admin/users")
def list_users(
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    """Melihat seluruh daftar akun pengguna RBAC (khusus Administrator)."""
    users = db.query(User).order_by(User.id.asc()).all()
    return {
        "status": "success",
        "count": len(users),
        "users": [u.to_dict() for u in users],
    }


@router.post("/admin/users", status_code=status.HTTP_201_CREATED)
def create_or_update_user(
    payload: CreateUserRequest,
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    """Membuat akun pengguna baru atau memperbarui peran pengguna (khusus Administrator)."""
    role_clean = payload.role.lower().strip()
    if role_clean not in VALID_ROLES:
        raise HTTPException(
            status_code=422,
            detail=f"Role tidak valid. Pilihan: {sorted(VALID_ROLES)}",
        )

    uname = payload.username.strip()
    existing = db.query(User).filter(User.username == uname).first()
    if existing:
        existing.full_name = payload.full_name.strip()
        existing.role = role_clean
        existing.password_hash = hash_password(payload.password)
        existing.is_active = True
        db.commit()
        db.refresh(existing)
        return {
            "status": "success",
            "message": f"Akun '{uname}' berhasil diperbarui ke role '{role_clean}'.",
            "user": existing.to_dict(),
        }

    new_user = User(
        username=uname,
        full_name=payload.full_name.strip(),
        password_hash=hash_password(payload.password),
        role=role_clean,
        is_active=True,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {
        "status": "success",
        "message": f"Akun baru '{uname}' dengan role '{role_clean}' berhasil dibuat.",
        "user": new_user.to_dict(),
    }
