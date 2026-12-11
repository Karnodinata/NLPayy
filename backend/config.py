"""
NLPayy Backend Configuration
Pengaturan path berkas model, dataset, kamus leksikon, basis data, dan parameter keamanan.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Path Direktori Utama
BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BACKEND_DIR.parent

# Muat variabel lingkungan dari berkas .env jika tersedia
load_dotenv(PROJECT_ROOT / ".env")

# Path Folder Komponen NLP
DATASET_DIR = PROJECT_ROOT / "Dataset"
LEXICON_DIR = PROJECT_ROOT / "Lexicon"
NAIVE_BAYES_DIR = PROJECT_ROOT / "NaiveBayes"
SVM_DIR = PROJECT_ROOT / "SVM"
INDOBERT_DIR = PROJECT_ROOT / "IndoBERT"

# Path Berkas Data & Kamus
CORPUS_DATASET_PATH = DATASET_DIR / "dataset_general_corpus.csv"
CLEAN_DATASET_PATH = CORPUS_DATASET_PATH  # Alias kompatibilitas
GOLD_TESTSET_PATH = DATASET_DIR / "gold_standard_testset.csv"
GOLD_BENCHMARK_PATH = DATASET_DIR / "gold_benchmark_results.json"
SAMPLE_ANALYSIS_PATH = DATASET_DIR / "sample_analysis_data.json"
FEEDBACK_DATASET_PATH = DATASET_DIR / "feedback_dataset.csv"
DYNAMIC_LEXICON_PATH = DATASET_DIR / "lexicon_dictionary.json"
LOCAL_SQLITE_PATH = DATASET_DIR / "nlpayy_local.db"

# Path Berkas Model
NB_MODEL_PATH = NAIVE_BAYES_DIR / "model_naive_bayes.joblib"
SVM_MODEL_PATH = SVM_DIR / "model_svm.joblib"
INDOBERT_MODEL_DIR = INDOBERT_DIR / "indobert_general_final"
if not INDOBERT_MODEL_DIR.exists():
    INDOBERT_MODEL_DIR = INDOBERT_DIR / "indoBERT_general"

# Konfigurasi Basis Data (PostgreSQL Supabase dengan Fallback SQLite Lokal)
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
SQLITE_FALLBACK_URL = f"sqlite:///{LOCAL_SQLITE_PATH.as_posix()}"

# Server & Debug Settings
HOST = os.getenv("NLPAYY_HOST", "0.0.0.0")
PORT = int(os.getenv("NLPAYY_PORT", "8000"))
DEBUG = os.getenv("NLPAYY_DEBUG", "true").lower() == "true"
CORS_ORIGINS = [
    o.strip()
    for o in os.getenv("NLPAYY_CORS_ORIGINS", "http://localhost:8000,http://127.0.0.1:8000").split(",")
    if o.strip()
]

# Konfigurasi Keamanan JWT & RBAC
_RAW_JWT_SECRET = os.getenv("NLPAYY_JWT_SECRET", "").strip()
if not _RAW_JWT_SECRET:
    if not DEBUG:
        raise RuntimeError("NLPAYY_JWT_SECRET wajib diset di environment saat mode produksi (NLPAYY_DEBUG=false).")
    _RAW_JWT_SECRET = "nlpayy-dev-jwt-secret-key-2026-trpl-polsub-32bytes"

JWT_SECRET_KEY = _RAW_JWT_SECRET
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_HOURS = int(os.getenv("NLPAYY_JWT_EXPIRE_HOURS", "12"))

APP_NAME = "NLPayy - Multi-Model NLP Sentiment & Intent API"
VERSION = "2.1.0"
