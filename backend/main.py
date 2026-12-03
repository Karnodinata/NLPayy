"""
NLPayy — FastAPI Backend AI Engine
Sistem Web Komparasi Algoritma NLP Klasifikasi Intensi & Sarkasme Komentar YouTube
(Tugas Akhir Berbasis Mitra Industri — PT Ivonesia Solusi Data / Ivosights).

Komponen Model yang Disediakan:
1. Custom Lexicon Classifier (Heuristik Berbasis Aturan)
2. Complement Naive Bayes (Bayesian + TF-IDF Trigram + 11 Fitur Sinyal)
3. Support Vector Machine / LinearSVC (Margin-Based + Kalibrasi Sigmoid)
4. IndoBERT Transformer (indobenchmark/indobert-base-p1 Fine-Tuned)
"""

import os
import sys
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse, FileResponse

from backend.config import PROJECT_ROOT, GOLD_TESTSET_PATH, APP_NAME, VERSION, HOST, PORT
from backend.routers import classify, feedback, retrain, lexicon, scrape

# Pastikan PROJECT_ROOT ada di sys.path
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Inisialisasi FastAPI
app = FastAPI(
    title=APP_NAME,
    version=VERSION,
    description="Backend AI Engine RESTful API untuk Komparasi Algoritma NLP Klasifikasi Intensi & Sarkasme Komentar YouTube (PT Ivonesia Solusi Data / Ivosights).",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS Middleware (mengizinkan akses dari browser dan aplikasi web frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrasi Router Endpoints
app.include_router(classify.router)
app.include_router(feedback.router)
app.include_router(retrain.router)
app.include_router(lexicon.router)
app.include_router(scrape.router)


@app.get("/", include_in_schema=False)
def root_redirect():
    """Redirect root ke halaman Ingestion."""
    return RedirectResponse(url="/ingestion.html")


# Route static untuk melayani halaman frontend HTML langsung dari backend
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
    """Debug panel — for development use only."""
    return FileResponse(PROJECT_ROOT / "debug.html", headers={"Cache-Control": "no-cache, no-store, must-revalidate"})


# Mount direktori Dataset untuk melayani sample_analysis_data.json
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
            headers={"Content-Disposition": 'attachment; filename="gold_standard_testset_2000.csv"'}
        )
    return RedirectResponse(url="/Dataset/gold_standard_testset.csv")


@app.get("/api/health")
def health_check():
    """Health check endpoint untuk memverifikasi kesiapan backend AI Engine."""
    import torch
    cuda_avail = torch.cuda.is_available()
    device_name = torch.cuda.get_device_name(0) if cuda_avail else "CPU"
    return {
        "status": "online",
        "app_name": APP_NAME,
        "version": VERSION,
        "gpu_accelerator": {
            "cuda_available": cuda_avail,
            "device": device_name
        },
        "endpoints": {
            "docs": "/docs",
            "classify": "/api/classify",
            "analyze": "/api/analyze",
            "benchmark": "/api/benchmark",
            "feedback": "/api/feedback",
            "admin_retrain": "/api/admin/retrain",
            "admin_lexicon": "/api/admin/lexicon"
        }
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

