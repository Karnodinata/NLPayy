"""
NLPayy Backend Configuration
Pengaturan path berkas model, dataset, kamus leksikon, dan parameter sistem.
"""

import os
from pathlib import Path

# Path Direktori Utama
BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BACKEND_DIR.parent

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

# Path Berkas Model
NB_MODEL_PATH = NAIVE_BAYES_DIR / "model_naive_bayes.joblib"
SVM_MODEL_PATH = SVM_DIR / "model_svm.joblib"
INDOBERT_MODEL_DIR = INDOBERT_DIR / "indobert_general_final"
if not INDOBERT_MODEL_DIR.exists():
    INDOBERT_MODEL_DIR = INDOBERT_DIR / "indoBERT_general"

# Server Settings
HOST = "0.0.0.0"
PORT = 8000
DEBUG = True
APP_NAME = "NLPayy - Multi-Model NLP Sentiment & Intent API"
VERSION = "2.0.0"

