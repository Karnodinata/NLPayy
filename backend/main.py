"""
NLPayy — FastAPI Backend AI Engine
Sistem Web Komparasi Algoritma NLP Klasifikasi Intensi & Sarkasme Komentar YouTube
(Skema 2: AI/Data Mining — PT Ivonesia Solusi Data / Ivosights).

Komponen Model & Arsitektur:
1. Custom Lexicon Classifier (Heuristik Berbasis Aturan)
2. Complement Naive Bayes (Bayesian + TF-IDF Trigram + 11 Fitur Sinyal)
3. Support Vector Machine / LinearSVC (Margin-Based + Kalibrasi Sigmoid)
4. IndoBERT Transformer (indobenchmark/indobert-base-p1 Fine-Tuned)
5. PostgreSQL (Supabase) / SQLite ORM + JWT & 3-Role RBAC + Experiment Registry
"""

import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from backend.config import APP_NAME, GOLD_TESTSET_PATH, PORT, PROJECT_ROOT, VERSION
from backend.database import get_db_status
from backend.routers import auth, classify, experiments, feedback, lexicon, retrain, scrape
from backend.services.db_seed_service import init_db_and_seed

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Pastikan skema tabel & seed tersedia baik saat dijalankan via uvicorn maupun TestClient
init_db_and_seed()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Inisialisasi skema basis data relasional & seed data awal saat aplikasi menyala."""
    init_db_and_seed()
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
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrasi seluruh router API
app.include_router(auth.router)
app.include_router(classify.router)
app.include_router(experiments.router)
app.include_router(feedback.router)
app.include_router(retrain.router)
app.include_router(lexicon.router)
app.include_router(scrape.router)


@app.get("/", include_in_schema=False)
def root_redirect():
    """Redirect root ke halaman Ingestion."""
    return RedirectResponse(url="/ingestion.html")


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


@app.get("/debug.html", include_in_schema=False)
def serve_debug():
    """Debug panel — khusus pengembangan."""
    return FileResponse(PROJECT_ROOT / "debug.html", headers={"Cache-Control": "no-cache, no-store, must-revalidate"})


dataset_dir = PROJECT_ROOT / "Dataset"
if dataset_dir.exists():
    app.mount("/Dataset", StaticFiles(directory=str(dataset_dir)), name="dataset")


@app.get("/api/dataset/download", include_in_schema=False)
def download_dataset():
    """Endpoint resmi pengunduhan dataset acuan Gold Standard (2.000 komentar YouTube terkurasi)."""
    if GOLD_TESTSET_PATH.exists():
        return FileResponse(
            path=str(GOLD_TESTSET_PATH),
            media_type="text/csv",
            filename="gold_standard_testset_2000.csv",
            headers={"Content-Disposition": 'attachment; filename="gold_standard_testset_2000.csv"'},
        )
    return RedirectResponse(url="/Dataset/gold_standard_testset.csv")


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
