"""
Evaluasi Resmi & Sinkronisasi Benchmark Gold Standard 2.000 (Unseen Zero-Leakage).
Menghitung Accuracy, Macro Precision/Recall/F1, Weighted F1, Cohen's Kappa,
Average Confidence, Average Latency, Per-Class Metrics, dan Confusion Matrix 4x4
untuk keempat model produksi, lalu memperbarui `Dataset/gold_benchmark_results.json`
serta melakukan upsert `EXP-GOLD-001`..`EXP-GOLD-004` di Supabase `experiment_runs`.
"""

import json
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    cohen_kappa_score,
    confusion_matrix,
    f1_score,
    precision_recall_fscore_support,
)

ROOT = Path(__file__).resolve().parent.parent
for p in [ROOT, ROOT / "Lexicon", ROOT / "NaiveBayes", ROOT / "SVM", ROOT / "IndoBERT"]:
    sp = str(p)
    if sp not in sys.path:
        sys.path.insert(0, sp)

from backend.config import (
    CORPUS_DATASET_PATH,
    GOLD_BENCHMARK_PATH,
    GOLD_TESTSET_PATH,
    INDOBERT_MODEL_DIR,
    NB_MODEL_PATH,
    SVM_MODEL_PATH,
)
from backend.database import SessionLocal
from backend.models import ExperimentRun
from backend.services.db_seed_service import init_db_and_seed

import indobert_classifier as ibc
import lexicon_classifier as lc
import naive_bayes_classifier as nbc
import svm_classifier as svmc

LABELS = ["complaint", "praise", "question", "suggestion"]


def build_model_entry(
    key: str,
    name: str,
    paradigm: str,
    y_true: List[str],
    y_pred: List[str],
    confs: List[float],
    avg_latency_ms: float,
    prev_entry: Dict[str, Any],
    device: str = "CPU",
) -> Dict[str, Any]:
    acc = accuracy_score(y_true, y_pred) * 100.0
    pm, rm, fm, _ = precision_recall_fscore_support(y_true, y_pred, labels=LABELS, average="macro", zero_division=0)
    wf1 = f1_score(y_true, y_pred, labels=LABELS, average="weighted", zero_division=0) * 100.0
    pc, rc, fc, _ = precision_recall_fscore_support(y_true, y_pred, labels=LABELS, average=None, zero_division=0)
    kappa = cohen_kappa_score(y_true, y_pred, labels=LABELS)
    cm = confusion_matrix(y_true, y_pred, labels=LABELS).tolist()

    return {
        "model": key,
        "name": name,
        "paradigm": paradigm,
        "accuracy": round(float(acc), 2),
        "precision_macro": round(float(pm * 100.0), 2),
        "recall_macro": round(float(rm * 100.0), 2),
        "macro_f1": round(float(fm * 100.0), 2),
        "weighted_f1": round(float(wf1), 2),
        "kappa": round(float(kappa), 4),
        "avg_confidence": round(float(np.mean(confs) * 100.0), 2),
        "avg_latency_ms": round(float(avg_latency_ms), 2),
        "latency_ms": round(float(avg_latency_ms), 2),
        "ram_mb": float(prev_entry.get("ram_mb", 0.0)),
        "peak_ram_mb": float(prev_entry.get("peak_ram_mb", 0.0)),
        "vram_peak_mb": float(prev_entry.get("vram_peak_mb", 0.0)),
        "device": device,
        "test_samples": len(y_true),
        "per_class_f1": {l: round(float(v * 100.0), 2) for l, v in zip(LABELS, fc)},
        "per_class_precision": {l: round(float(v * 100.0), 2) for l, v in zip(LABELS, pc)},
        "per_class_recall": {l: round(float(v * 100.0), 2) for l, v in zip(LABELS, rc)},
        "confusion_matrix": cm,
    }


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    init_db_and_seed()

    with open(GOLD_BENCHMARK_PATH, "r", encoding="utf-8") as f:
        prev_doc = json.load(f)
    prev_models = prev_doc.get("models", {})

    gold_df = pd.read_csv(GOLD_TESTSET_PATH)
    texts = gold_df["komentar_raw"].astype(str).tolist()
    y_true = gold_df["kategori_komentar"].astype(str).str.lower().str.strip().tolist()

    corpus_df = pd.read_csv(CORPUS_DATASET_PATH)
    train_size = len(corpus_df)
    print(f"[*] Evaluasi 4 model produksi pada {len(texts):,} unseen gold test set (corpus latih N={train_size:,})...")

    # 1. Custom Lexicon
    t0 = time.perf_counter()
    lex_res = [lc.score_comment_lexicon(t) for t in texts]
    lex_lat = ((time.perf_counter() - t0) * 1000.0) / len(texts)
    lex_entry = build_model_entry(
        "lexicon",
        "Custom Rule-Based Lexicon",
        "Heuristik Berbasis Aturan & Valensi Multi-Domain",
        y_true,
        [r["category"] for r in lex_res],
        [float(r["confidence"]) for r in lex_res],
        lex_lat,
        prev_models.get("lexicon", {}),
    )
    print(f"  [1/4] Lexicon     : Acc={lex_entry['accuracy']}% | MacroF1={lex_entry['macro_f1']}% | Kappa={lex_entry['kappa']} | Lat={lex_entry['latency_ms']} ms")

    # 2. Complement Naive Bayes
    nbc.load_model(str(NB_MODEL_PATH))
    t0 = time.perf_counter()
    nb_res = [nbc.predict_sentiment(t, model_path=str(NB_MODEL_PATH)) for t in texts]
    nb_lat = ((time.perf_counter() - t0) * 1000.0) / len(texts)
    nb_entry = build_model_entry(
        "naive_bayes",
        "Complement Naive Bayes",
        "Bayesian Probabilistik + Word/Char TF-IDF & 15 Sinyal",
        y_true,
        [r["category"] for r in nb_res],
        [float(r["confidence"]) for r in nb_res],
        nb_lat,
        prev_models.get("naive_bayes", {}),
    )
    print(f"  [2/4] Naive Bayes : Acc={nb_entry['accuracy']}% | MacroF1={nb_entry['macro_f1']}% | Kappa={nb_entry['kappa']} | Lat={nb_entry['latency_ms']} ms")

    # 3. SVM (LinearSVC Calibrated)
    svmc.load_model(str(SVM_MODEL_PATH))
    t0 = time.perf_counter()
    svm_res = [svmc.predict_sentiment_svm(t, model_path=str(SVM_MODEL_PATH)) for t in texts]
    svm_lat = ((time.perf_counter() - t0) * 1000.0) / len(texts)
    svm_entry = build_model_entry(
        "svm",
        "Support Vector Machine (LinearSVC)",
        "Margin-Based Hyperplane (L2-Balanced + Calibrated)",
        y_true,
        [r["category"] for r in svm_res],
        [float(r["confidence"]) for r in svm_res],
        svm_lat,
        prev_models.get("svm", {}),
    )
    print(f"  [3/4] SVM         : Acc={svm_entry['accuracy']}% | MacroF1={svm_entry['macro_f1']}% | Kappa={svm_entry['kappa']} | Lat={svm_entry['latency_ms']} ms")

    # 4. IndoBERT (Fine-Tuned Co-Trained)
    _, _, bert_dev = ibc.load_model(str(INDOBERT_MODEL_DIR))
    import torch
    dev_label = torch.cuda.get_device_name(0) if bert_dev.type == "cuda" else "CPU"
    # Warm-up 1 batch
    ibc.predict_batch_indobert(texts[:16], model_dir=str(INDOBERT_MODEL_DIR), batch_size=16, include_xai=False)
    t0 = time.perf_counter()
    bert_res = ibc.predict_batch_indobert(texts, model_dir=str(INDOBERT_MODEL_DIR), batch_size=32, include_xai=False)
    bert_lat = ((time.perf_counter() - t0) * 1000.0) / len(texts)
    bert_entry = build_model_entry(
        "indobert",
        "IndoBERT Transformer (Fine-Tuned)",
        "Deep Contextual Self-Attention (Co-Trained SOTA)",
        y_true,
        [r["category"] for r in bert_res],
        [float(r["confidence"]) for r in bert_res],
        bert_lat,
        prev_models.get("indobert", {}),
        device=dev_label,
    )
    print(f"  [4/4] IndoBERT    : Acc={bert_entry['accuracy']}% | MacroF1={bert_entry['macro_f1']}% | Kappa={bert_entry['kappa']} | Lat={bert_entry['latency_ms']} ms")

    new_doc = {
        "dataset_name": prev_doc.get("dataset_name", "gold_standard_testset.csv"),
        "dataset_test_size": len(texts),
        "evaluated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "evaluation_environment": prev_doc.get("evaluation_environment", dev_label),
        "labels": LABELS,
        "models": {
            "lexicon": lex_entry,
            "naive_bayes": nb_entry,
            "svm": svm_entry,
            "indobert": bert_entry,
        },
    }

    with open(GOLD_BENCHMARK_PATH, "w", encoding="utf-8") as f:
        json.dump(new_doc, f, ensure_ascii=False, indent=2)
    print(f"[✓] Updated {GOLD_BENCHMARK_PATH}")

    # Upsert EXP-GOLD-001..004 in Supabase PostgreSQL / DB
    hp_map = {
        "lexicon": {"slang_normalization": True, "rhetorical_disambiguation": True, "sarcasm_flip_rule": True, "negation_window": 3},
        "naive_bayes": {"estimator": "ComplementNB", "alpha": 0.30, "word_ngram_range": [1, 3], "char_wb_ngram_range": [3, 5], "signal_features": 15, "cotrained": True},
        "svm": {"estimator": "LinearSVC + CalibratedClassifierCV", "C": 0.25, "class_weight": "balanced", "l2_block_weights": [1.0, 0.65, 0.38], "signal_features": 15, "cotrained": True},
        "indobert": {"pretrained_checkpoint": "indobenchmark/indobert-base-p1", "max_length": 128, "learning_rate": 2.2e-5, "label_smoothing": 0.08, "cotrained_epochs": 1},
    }

    db = SessionLocal()
    try:
        entries = [
            ("EXP-GOLD-001", "lexicon", lex_entry),
            ("EXP-GOLD-002", "naive_bayes", nb_entry),
            ("EXP-GOLD-003", "svm", svm_entry),
            ("EXP-GOLD-004", "indobert", bert_entry),
        ]
        for run_code, mk, m in entries:
            per_class_bundle = {
                "labels": LABELS,
                "f1": m["per_class_f1"],
                "precision": m["per_class_precision"],
                "recall": m["per_class_recall"],
            }
            payload = {
                "model_key": mk,
                "model_name": m["name"],
                "paradigm": m["paradigm"],
                "run_type": "baseline_gold",
                "dataset_name": "Gold Standard Holdout Test Set (2.000 Unseen)",
                "train_size": train_size,
                "test_size": len(texts),
                "hyperparameters_json": json.dumps(hp_map[mk], ensure_ascii=False),
                "accuracy": m["accuracy"],
                "precision_macro": m["precision_macro"],
                "recall_macro": m["recall_macro"],
                "macro_f1": m["macro_f1"],
                "cohen_kappa": m["kappa"],
                "latency_ms": m["latency_ms"],
                "ram_mb": m["ram_mb"],
                "vram_mb": m["vram_peak_mb"],
                "device": m["device"],
                "confusion_matrix_json": json.dumps(m["confusion_matrix"]),
                "per_class_metrics_json": json.dumps(per_class_bundle, ensure_ascii=False),
                "notes": f"Evaluasi zero-leakage pasca upgrade Co-Training & 15 sinyal linguistik (N_train={train_size:,}, N_test=2,000).",
                "triggered_by": "gold_benchmark_upgrade",
            }
            existing = db.query(ExperimentRun).filter(ExperimentRun.run_code == run_code).first()
            if existing:
                for k_attr, v_attr in payload.items():
                    setattr(existing, k_attr, v_attr)
            else:
                db.add(ExperimentRun(run_code=run_code, **payload))
        db.commit()
        print("[✓] Upserted EXP-GOLD-001..004 in Experiment Registry (Supabase/DB)")
    finally:
        db.close()


if __name__ == "__main__":
    main()
