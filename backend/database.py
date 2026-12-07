"""
Lapisan Koneksi Basis Data Relasional NLPayy (SQLAlchemy ORM).
Mendukung PostgreSQL Cloud (Supabase Session Pooler) sebagai basis data utama,
dengan mekanisme fallback otomatis ke SQLite lokal (WAL mode) apabila koneksi offline.
"""

import logging
from typing import Generator, Dict, Any
from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import sessionmaker, declarative_base, Session

from backend.config import DATABASE_URL, SQLITE_FALLBACK_URL, DATASET_DIR

logger = logging.getLogger("nlpayy.database")

Base = declarative_base()

_ACTIVE_DIALECT = "sqlite"
_USING_FALLBACK = True
_CLOUD_CONFIGURED = bool(DATABASE_URL)


def _normalize_pg_url(raw_url: str) -> str:
    """Normalisasi skema URL PostgreSQL agar kompatibel dengan SQLAlchemy 2.x + psycopg2."""
    if raw_url.startswith("postgres://"):
        return raw_url.replace("postgres://", "postgresql+psycopg2://", 1)
    if raw_url.startswith("postgresql://"):
        return raw_url.replace("postgresql://", "postgresql+psycopg2://", 1)
    return raw_url


def _build_sqlite_engine():
    """Membangun engine SQLite lokal dengan WAL mode dan dukungan foreign key."""
    DATASET_DIR.mkdir(parents=True, exist_ok=True)
    eng = create_engine(
        SQLITE_FALLBACK_URL,
        connect_args={"check_same_thread": False, "timeout": 15},
        future=True,
    )

    @event.listens_for(eng, "connect")
    def _set_sqlite_pragma(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA journal_mode=WAL;")
        cursor.execute("PRAGMA foreign_keys=ON;")
        cursor.close()

    return eng


def create_resilient_engine():
    """
    Mencoba koneksi ke PostgreSQL (Supabase) jika DATABASE_URL tersedia;
    apabila kosong atau gagal terjangkau, otomatis beralih ke SQLite lokal tanpa crash.
    """
    global _ACTIVE_DIALECT, _USING_FALLBACK

    if DATABASE_URL:
        pg_url = _normalize_pg_url(DATABASE_URL)
        try:
            connect_args = {}
            if "postgresql" in pg_url:
                connect_args["connect_timeout"] = 5
            pg_engine = create_engine(
                pg_url,
                pool_pre_ping=True,
                pool_recycle=300,
                connect_args=connect_args,
                future=True,
            )
            with pg_engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            _ACTIVE_DIALECT = pg_engine.dialect.name
            _USING_FALLBACK = False
            logger.info("Terhubung ke basis data utama (%s).", _ACTIVE_DIALECT)
            return pg_engine
        except Exception as exc:
            logger.warning(
                "Koneksi DATABASE_URL gagal (%s). Beralih otomatis ke fallback SQLite lokal.",
                exc,
            )

    _ACTIVE_DIALECT = "sqlite"
    _USING_FALLBACK = True
    return _build_sqlite_engine()


engine = create_resilient_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)


def get_db() -> Generator[Session, None, None]:
    """Dependency generator sesi database untuk endpoint FastAPI."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_db_status() -> Dict[str, Any]:
    """Mengembalikan informasi telemetri koneksi basis data aktif untuk health check."""
    return {
        "dialect": _ACTIVE_DIALECT,
        "cloud_configured": _CLOUD_CONFIGURED,
        "using_local_fallback": _USING_FALLBACK,
        "status": "connected",
    }
