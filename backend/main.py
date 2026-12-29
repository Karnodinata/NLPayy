"""
NLPayy — FastAPI Backend AI Engine
Sistem Web Komparasi Algoritma NLP Klasifikasi Intensi & Sarkasme Komentar YouTube
(Skema 2: AI/Data Mining — PT Ivonesia Solusi Data / Ivosights).

Komponen Model & Arsitektur:
1. Custom Lexicon Classifier (Heuristik Berbasis Aturan)
2. Complement Naive Bayes (Bayesian + TF-IDF Trigram + 15 Fitur Sinyal)
3. Support Vector Machine / LinearSVC (Margin-Based + Kalibrasi Sigmoid)
4. IndoBERT Transformer (indobenchmark/indobert-base-p1 Fine-Tuned)
5. PostgreSQL (Supabase) / SQLite ORM + JWT & 3-Role RBAC + Experiment Registry
"""

import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse

from backend.config import APP_NAME, CORS_ORIGINS, DEBUG, GOLD_TESTSET_PATH, PORT, PROJECT_ROOT, VERSION
from backend.database import get_db_status
from backend.routers import auth, classify, experiments, feedback, jobs, lexicon, retrain, scrape
from backend.services.db_seed_service import init_db_and_seed

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

_DB_INITIALIZED = False


def _ensure_db_initialized() -> None:
    """Inisialisasi tabel & seed sekali saja agar startup tidak berulang."""
    global _DB_INITIALIZED
    if not _DB_INITIALIZED:
        init_db_and_seed()
        _DB_INITIALIZED = True


# Pastikan skema tabel & seed tersedia baik saat dijalankan via uvicorn maupun TestClient
_ensure_db_initialized()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Inisialisasi skema basis data relasional & seed data awal saat aplikasi menyala."""
    _ensure_db_initialized()
    yield


app = FastAPI(
    title=APP_NAME,
    version=VERSION,
    description="Backend AI Engine RESTful API untuk Komparasi Algoritma NLP Klasifikasi Intensi & Sarkasme Komentar YouTube (PT Ivonesia Solusi Data / Ivosights).",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=("*" not in CORS_ORIGINS),
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    """Tambahkan header keamanan standar HTTP di setiap respons API/UI."""
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=()")
    return response

# Registrasi seluruh router API
app.include_router(auth.router)
app.include_router(classify.router)
app.include_router(experiments.router)
app.include_router(feedback.router)
app.include_router(retrain.router)
app.include_router(lexicon.router)
app.include_router(scrape.router)
app.include_router(jobs.router)


@app.get("/", include_in_schema=False)
def root_redirect():
    """Redirect root ke halaman gerbang Login."""
    return RedirectResponse(url="/login.html")


@app.get("/login.html", include_in_schema=False)
def serve_login():
    return FileResponse(PROJECT_ROOT / "login.html", headers={"Cache-Control": "no-cache, no-store, must-revalidate"})


@app.get("/ingestion.html", include_in_schema=False)
def serve_ingestion():
    return FileResponse(PROJECT_ROOT / "ingestion.html", headers={"Cache-Control": "no-cache, no-store, must-revalidate"})


@app.get("/analytics.html", include_in_schema=False)
def serve_analytics():
    return FileResponse(PROJECT_ROOT / "analytics.html", headers={"Cache-Control": "no-cache, no-store, must-revalidate"})


@app.get("/admin.html", include_in_schema=False)
def serve_admin():
    return FileResponse(PROJECT_ROOT / "admin.html", headers={"Cache-Control": "no-cache, no-store, must-revalidate"})


@app.get("/click-fx.js", include_in_schema=False)
def serve_click_fx():
    return FileResponse(
        PROJECT_ROOT / "click-fx.js",
        media_type="application/javascript",
        headers={"Cache-Control": "no-cache, no-store, must-revalidate"},
    )


@app.get("/debug.html", include_in_schema=False)
def serve_debug():
    """Debug panel — khusus pengembangan."""
    if not DEBUG:
        raise HTTPException(status_code=404, detail="Halaman debug tidak tersedia pada mode produksi.")
    return FileResponse(PROJECT_ROOT / "debug.html", headers={"Cache-Control": "no-cache, no-store, must-revalidate"})


@app.get("/api/dataset/download", include_in_schema=False)
def download_dataset():
    """Endpoint resmi pengunduhan dataset acuan Gold Standard (2.000 komentar YouTube terkurasi)."""
    if not GOLD_TESTSET_PATH.exists():
        raise HTTPException(status_code=404, detail="Dataset Gold Standard tidak ditemukan.")
    return FileResponse(
        path=str(GOLD_TESTSET_PATH),
        media_type="text/csv",
        filename="gold_standard_testset_2000.csv",
        headers={"Content-Disposition": 'attachment; filename="gold_standard_testset_2000.csv"'},
    )


@app.get("/api/health")
def health_check():
    """Health check endpoint untuk memverifikasi kesiapan backend AI Engine & basis data."""
    import torch

    cuda_avail = torch.cuda.is_available()
    device_name = torch.cuda.get_device_name(0) if cuda_avail else "CPU"
    return {
        "status": "online",
        "app_name": APP_NAME,
        "version": VERSION,
        "database": get_db_status(),
        "gpu_accelerator": {
            "cuda_available": cuda_avail,
            "device": device_name,
        },
        "endpoints": {
            "docs": "/docs",
            "auth_login": "/api/auth/login",
            "auth_me": "/api/auth/me",
            "classify": "/api/classify",
            "analyze": "/api/analyze",
            "benchmark": "/api/benchmark",
            "experiments": "/api/experiments",
            "sessions": "/api/sessions",
            "jobs": "/api/jobs",
            "jobs_scrape": "/api/jobs/scrape",
            "jobs_analyze": "/api/jobs/analyze",
            "feedback": "/api/feedback",
            "admin_retrain": "/api/admin/retrain",
            "admin_lexicon": "/api/admin/lexicon",
            "admin_users": "/api/admin/users",
        },
    }


if __name__ == "__main__":
    import uvicorn

    print(f"\n{'='*70}")
    print(f"      MEMULAI FASTAPI AI ENGINE: {APP_NAME}")
    print(f"{'='*70}")
    print(f"  URL Aplikasi Web : http://localhost:{PORT}")
    print(f"  Dokumentasi API  : http://localhost:{PORT}/docs")
    print(f"{'='*70}\n")
    uvicorn.run("backend.main:app", host="127.0.0.1", port=PORT, reload=True)
