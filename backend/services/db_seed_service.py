"""
Layanan Inisialisasi & Seeding Idempoten Basis Data NLPayy.
Membuat 6 tabel relasional dan mengisi data awal (3 akun RBAC, kamus leksikon,
histori HITL, serta baseline Experiment Registry dari Gold Standard 2.000) bila masih kosong.
"""

import csv
import json
import logging
import os
from sqlalchemy.orm import Session

from backend.auth import hash_password
from backend.config import (
    DYNAMIC_LEXICON_PATH,
    FEEDBACK_DATASET_PATH,
    GOLD_BENCHMARK_PATH,
)
from backend.database import Base, SessionLocal, engine
from backend.models import ExperimentRun, HitlReview, LexiconTerm, User

logger = logging.getLogger("nlpayy.seed")

# Hyperparameter referensi baseline untuk keempat model pada Experiment Registry
BASELINE_HYPERPARAMS = {
    "lexicon": {
        "slang_normalization": True,
        "sarcasm_flip_rule": True,
        "negation_window": 2,
    },
    "naive_bayes": {
        "estimator": "ComplementNB",
        "alpha": 0.35,
        "word_ngram_range": [1, 3],
        "char_wb_ngram_range": [3, 5],
        "signal_features": 11,
    },
    "svm": {
        "estimator": "LinearSVC + CalibratedClassifierCV",
        "C": 0.5,
        "class_weight": "balanced",
        "calibration_cv": 3,
        "signal_scaler": "MinMaxScaler(0,1)",
    },
    "indobert": {
        "pretrained_checkpoint": "indobenchmark/indobert-base-p1",
        "max_length": 128,
        "learning_rate": 2e-5,
        "batch_size": 16,
        "epochs": 4,
        "warmup_steps": 100,
    },
}


def _seed_default_users(db: Session) -> None:
    """Memastikan minimal 3 akun default untuk peran admin, analyst, dan viewer tersedia."""
    default_accounts = [
        (
            os.getenv("NLPAYY_ADMIN_USER", "admin_nlpayy"),
            "Administrator NLPayy",
            os.getenv("NLPAYY_ADMIN_PASSWORD", "fastapi_nlp_research_2025"),
            "admin",
        ),
        (
            os.getenv("NLPAYY_ANALYST_USER", "analis_ivosights"),
            "Analis & Reviewer HITL",
            os.getenv("NLPAYY_ANALYST_PASSWORD", "analyst_nlpayy_2026"),
            "analyst",
        ),
        (
            os.getenv("NLPAYY_VIEWER_USER", "viewer_mitra"),
            "Viewer Observasi Mitra",
            os.getenv("NLPAYY_VIEWER_PASSWORD", "viewer_nlpayy_2026"),
            "viewer",
        ),
    ]

    added = 0
    for username, full_name, raw_pwd, role in default_accounts:
        exists = db.query(User).filter(User.username == username).first()
        if not exists:
            db.add(
                User(
                    username=username,
                    full_name=full_name,
                    password_hash=hash_password(raw_pwd),
                    role=role,
                    is_active=True,
                )
            )
            added += 1
    if added:
        db.commit()
        logger.info("Berhasil melakukan seed %d akun pengguna RBAC.", added)


def _seed_lexicon_terms(db: Session) -> None:
    """Menyinkronkan kamus awal dari Dataset/lexicon_dictionary.json ke tabel lexicon_terms."""
    if db.query(LexiconTerm).count() > 0 or not DYNAMIC_LEXICON_PATH.exists():
        return

    try:
        with open(DYNAMIC_LEXICON_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)

        rows = []
        for slang, formal in data.get("slang_map", {}).items():
            s_key = str(slang).lower().strip()
            if s_key:
                rows.append(
                    LexiconTerm(
                        term_type="slang",
                        term_key=s_key,
                        formal_target=str(formal).lower().strip(),
                        updated_by="system_seed",
                    )
                )

        for kw, meta in data.get("sentiment_weights", {}).items():
            k_key = str(kw).lower().strip()
            if k_key and isinstance(meta, dict):
                rows.append(
                    LexiconTerm(
                        term_type="sentiment",
                        term_key=k_key,
                        intent=str(meta.get("intent", "praise")).lower().strip(),
                        weight=float(meta.get("weight", 2.0)),
                        updated_by="system_seed",
                    )
                )

        if rows:
            db.bulk_save_objects(rows)
            db.commit()
            logger.info("Berhasil melakukan seed %d entri lexicon_terms.", len(rows))
    except Exception as exc:
        db.rollback()
        logger.warning("Gagal melakukan seed lexicon_terms: %s", exc)


def _seed_hitl_reviews(db: Session) -> None:
    """Memigrasikan data histori Dataset/feedback_dataset.csv ke tabel hitl_reviews."""
    if db.query(HitlReview).count() > 0 or not FEEDBACK_DATASET_PATH.exists():
        return

    try:
        with open(FEEDBACK_DATASET_PATH, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            added = 0
            for idx, row in enumerate(reader, start=1):
                fb_code = (row.get("id") or f"FB-{idx:04d}").strip()
                raw_text = (row.get("raw_text") or "").strip()
                if not raw_text:
                    continue
                db.add(
                    HitlReview(
                        feedback_code=fb_code,
                        comment_id=(row.get("comment_id") or "#CSV").strip(),
                        raw_text=raw_text,
                        previous_intent=(row.get("previous_intent") or "complaint").lower().strip(),
                        corrected_intent=(row.get("corrected_intent") or "complaint").lower().strip(),
                        notes=(row.get("notes") or "").strip(),
                        status=(row.get("status") or "pending").lower().strip(),
                        submitted_by="csv_import",
                    )
                )
                added += 1
            if added:
                db.commit()
                logger.info("Berhasil memigrasikan %d histori HITL dari CSV.", added)
    except Exception as exc:
        db.rollback()
        logger.warning("Gagal melakukan seed hitl_reviews: %s", exc)


def _seed_baseline_experiments(db: Session) -> None:
    """Memuat hasil evaluasi Gold Standard 2.000 ke dalam Experiment Registry."""
    if db.query(ExperimentRun).count() > 0 or not GOLD_BENCHMARK_PATH.exists():
        return

    try:
        with open(GOLD_BENCHMARK_PATH, "r", encoding="utf-8") as f:
            bench = json.load(f)

        models_map = bench.get("models", {})
        dataset_name = bench.get("dataset_name", "Gold Standard Holdout Test Set (Unseen)")
        test_size = int(bench.get("dataset_test_size", 2000))

        order = ["lexicon", "naive_bayes", "svm", "indobert"]
        added = 0
        for idx, m_key in enumerate(order, start=1):
            m = models_map.get(m_key)
            if not isinstance(m, dict):
                continue

            per_class_bundle = {
                "labels": bench.get("labels", ["complaint", "praise", "question", "suggestion"]),
                "f1": m.get("per_class_f1", {}),
                "precision": m.get("per_class_precision", {}),
                "recall": m.get("per_class_recall", {}),
            }

            db.add(
                ExperimentRun(
                    run_code=f"EXP-GOLD-{idx:03d}",
                    model_key=m_key,
                    model_name=m.get("name", m_key),
                    paradigm=m.get("paradigm", ""),
                    run_type="baseline_gold",
                    dataset_name=dataset_name,
                    train_size=11744,
                    test_size=test_size,
                    hyperparameters_json=json.dumps(BASELINE_HYPERPARAMS.get(m_key, {}), ensure_ascii=False),
                    accuracy=float(m.get("accuracy", 0.0)),
                    precision_macro=float(m.get("precision_macro", 0.0)),
                    recall_macro=float(m.get("recall_macro", 0.0)),
                    macro_f1=float(m.get("macro_f1", 0.0)),
                    cohen_kappa=float(m.get("kappa", 0.0)),
                    latency_ms=float(m.get("latency_ms", m.get("avg_latency_ms", 0.0))),
                    ram_mb=float(m.get("ram_mb", 0.0)),
                    vram_mb=float(m.get("vram_peak_mb", 0.0)),
                    device=str(m.get("device", "CPU")),
                    confusion_matrix_json=json.dumps(m.get("confusion_matrix", [])),
                    per_class_metrics_json=json.dumps(per_class_bundle, ensure_ascii=False),
                    notes="Evaluasi baseline zero-leakage pada 2.000 komentar organik YouTube (7 topik seimbang).",
                    triggered_by="system_seed",
                )
            )
            added += 1

        if added:
            db.commit()
            logger.info("Berhasil melakukan seed %d baseline experiment_runs.", added)
    except Exception as exc:
        db.rollback()
        logger.warning("Gagal melakukan seed experiment_runs: %s", exc)


_DB_INITIALIZED = False


def init_db_and_seed() -> None:
    """Membuat tabel skema relasional bila belum ada dan menjalankan seed idempoten."""
    global _DB_INITIALIZED
    Base.metadata.create_all(bind=engine)
    if _DB_INITIALIZED:
        return
    db = SessionLocal()
    try:
        _seed_default_users(db)
        _seed_lexicon_terms(db)
        _seed_hitl_reviews(db)
        _seed_baseline_experiments(db)
        _DB_INITIALIZED = True
    finally:
        db.close()
