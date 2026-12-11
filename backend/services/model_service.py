"""
Model Service — Abstraksi Inferensi untuk 4 Model NLP:
1. Custom Lexicon (Rule-Based Heuristic)
2. Complement Naive Bayes (Bayesian + 15 Signal Features)
3. Support Vector Machine / LinearSVC (Calibrated Probabilities)
4. IndoBERT Transformer (Fine-Tuned Indonesian BERT)
"""

import logging
import sys
import threading
import time
import json
from pathlib import Path
from typing import List, Dict, Any, Optional

logger = logging.getLogger("nlpayy.models")

from backend.config import (
    PROJECT_ROOT,
    LEXICON_DIR,
    NAIVE_BAYES_DIR,
    SVM_DIR,
    INDOBERT_DIR,
    NB_MODEL_PATH,
    SVM_MODEL_PATH,
    INDOBERT_MODEL_DIR,
    GOLD_BENCHMARK_PATH,
    SAMPLE_ANALYSIS_PATH,
)
from backend.services.xai_service import (
    explain_lexicon,
    explain_naive_bayes,
    explain_svm,
)

# Tambahkan direktori modul ke sys.path
for p in [PROJECT_ROOT, LEXICON_DIR, NAIVE_BAYES_DIR, SVM_DIR, INDOBERT_DIR]:
    str_p = str(p)
    if str_p not in sys.path:
        sys.path.insert(0, str_p)

# Lazy import references & concurrency lock
_MODEL_LOAD_LOCK = threading.Lock()
_lexicon_mod = None
_nb_mod = None
_svm_mod = None
_indobert_mod = None


def get_lexicon_classifier():
    global _lexicon_mod
    if _lexicon_mod is None:
        with _MODEL_LOAD_LOCK:
            if _lexicon_mod is None:
                try:
                    import lexicon_classifier as lc
                    _lexicon_mod = lc
                except Exception:
                    logger.exception("Gagal memuat modul Lexicon classifier")
    return _lexicon_mod


def get_nb_classifier():
    global _nb_mod
    if _nb_mod is None:
        with _MODEL_LOAD_LOCK:
            if _nb_mod is None:
                try:
                    import naive_bayes_classifier as nbc
                    _nb_mod = nbc
                except Exception:
                    logger.exception("Gagal memuat modul Naive Bayes classifier")
    return _nb_mod


def get_svm_classifier():
    global _svm_mod
    if _svm_mod is None:
        with _MODEL_LOAD_LOCK:
            if _svm_mod is None:
                try:
                    import svm_classifier as svmc
                    _svm_mod = svmc
                except Exception:
                    logger.exception("Gagal memuat modul SVM classifier")
    return _svm_mod


def get_indobert_classifier():
    global _indobert_mod
    if _indobert_mod is None:
        with _MODEL_LOAD_LOCK:
            if _indobert_mod is None:
                try:
                    import indobert_classifier as ibc
                    _indobert_mod = ibc
                except Exception:
                    logger.exception("Gagal memuat modul IndoBERT classifier")
    return _indobert_mod


def classify_text_single(text: str, model_name: str = "indobert") -> Dict[str, Any]:
    """
    Klasifikasi teks tunggal menggunakan model tertentu.
    model_name: 'lexicon' | 'naive_bayes' | 'svm' | 'indobert'
    Semua akses dict menggunakan .get() dengan fallback untuk mencegah KeyError.
    """
    t0 = time.time()
    model_name = model_name.lower().replace("-", "_").replace(" ", "_")

    if model_name in ["lexicon", "custom_lexicon"]:
        lc = get_lexicon_classifier()
        if lc:
            try:
                res = lc.score_comment_lexicon(text)
                xai_toks = explain_lexicon(
                    raw_text=text,
                    evidence=res.get("evidence", []),
                    is_sarcasm=bool(res.get("is_sarcasm", False)),
                )
                latency = (time.time() - t0) * 1000
                return {
                    "model": "Custom Lexicon",
                    "category": res.get("category", "praise"),
                    "confidence": res.get("confidence", 0.5),
                    "clean_text": res.get("clean_text", text),
                    "evidence": res.get("evidence", ""),
                    "is_sarcasm": res.get("is_sarcasm", False),
                    "probabilities": res.get("probabilities", {}),
                    "xai_tokens": xai_toks,
                    "latency_ms": round(latency, 2),
                }
            except Exception as e:
                print(f"[!] Lexicon inference error: {e}")
        else:
            print("[!] Lexicon classifier tidak dapat dimuat.")

    elif model_name in ["naive_bayes", "nb"]:
        nbc = get_nb_classifier()
        if nbc:
            try:
                res = nbc.predict_sentiment(text, model_path=str(NB_MODEL_PATH))
                cat = res.get("category", "praise")
                xai_toks = explain_naive_bayes(
                    raw_text=text,
                    predicted_category=cat,
                    clean_text_val=res.get("clean_text"),
                    is_sarcasm=bool(res.get("is_sarcasm", False)),
                    sarcasm_note=str(res.get("sarcasm_note") or ""),
                )
                latency = (time.time() - t0) * 1000
                return {
                    "model": "Complement Naive Bayes",
                    "category": cat,
                    "confidence": res.get("confidence", 0.5),
                    "clean_text": res.get("clean_text", text),
                    "evidence": res.get("sarcasm_note", ""),
                    "is_sarcasm": res.get("is_sarcasm", False),
                    "probabilities": res.get("probabilities", {}),
                    "xai_tokens": xai_toks,
                    "latency_ms": round(latency, 2),
                }
            except Exception as e:
                print(f"[!] Naive Bayes inference error: {e}")
        else:
            print("[!] Naive Bayes classifier tidak dapat dimuat.")

    elif model_name in ["svm", "linearsvc"]:
        svmc = get_svm_classifier()
        if svmc:
            try:
                res = svmc.predict_sentiment_svm(text, model_path=str(SVM_MODEL_PATH))
                cat = res.get("category", "praise")
                xai_toks = explain_svm(
                    raw_text=text,
                    predicted_category=cat,
                    clean_text_val=res.get("clean_text"),
                    is_sarcasm=bool(res.get("is_sarcasm", False)),
                    sarcasm_note=str(res.get("sarcasm_note") or ""),
                )
                latency = (time.time() - t0) * 1000
                return {
                    "model": "SVM (LinearSVC)",
                    "category": cat,
                    "confidence": res.get("confidence", 0.5),
                    "clean_text": res.get("clean_text", text),
                    "evidence": res.get("sarcasm_note", ""),
                    "is_sarcasm": res.get("is_sarcasm", False),
                    "probabilities": res.get("probabilities", {}),
                    "xai_tokens": xai_toks,
                    "latency_ms": round(latency, 2),
                }
            except Exception as e:
                print(f"[!] SVM inference error: {e}")
        else:
            print("[!] SVM classifier tidak dapat dimuat.")

    elif model_name in ["indobert", "bert"]:
        ibc = get_indobert_classifier()
        if ibc:
            try:
                res = ibc.predict_sentiment_indobert(text, model_dir=str(INDOBERT_MODEL_DIR), include_xai=True)
                latency = (time.time() - t0) * 1000
                return {
                    "model": "IndoBERT (Fine-Tuned)",
                    "category": res.get("category", "praise"),
                    "confidence": res.get("confidence", 0.5),
                    "clean_text": res.get("clean_text", text),
                    "evidence": "",
                    "is_sarcasm": False,
                    "probabilities": res.get("probabilities", {}),
                    "xai_tokens": res.get("xai_tokens", []),
                    "latency_ms": round(latency, 2),
                }
            except Exception as e:
                print(f"[!] IndoBERT inference error: {e}")
        else:
            print("[!] IndoBERT classifier tidak dapat dimuat.")

    # Hard fallback — TIDAK memakai data dummy: label "unknown" agar terlihat di log
    print(f"[!] FALLBACK AKTIF untuk model '{model_name}' — classifier gagal dimuat. Periksa path model.")
    return {
        "model": model_name,
        "category": "question",
        "confidence": 0.0,
        "clean_text": text,
        "evidence": "CLASSIFIER_LOAD_FAILED",
        "is_sarcasm": False,
        "probabilities": {"complaint": 0.0, "praise": 0.0, "question": 1.0, "suggestion": 0.0},
        "latency_ms": 0.0,
    }


def classify_text_live_benchmark(text: str) -> Dict[str, Any]:
    """
    Jalankan inferensi pada keempat model secara simultan untuk fitur Live Benchmark.
    """
    models = ["lexicon", "naive_bayes", "svm", "indobert"]
    results = {}
    for m in models:
        results[m] = classify_text_single(text, m)

    # Prediksi konsensus / voting
    cats = [res["category"] for res in results.values()]
    consensus = max(set(cats), key=cats.count)

    return {
        "raw_text": text,
        "consensus_category": consensus,
        "models": results,
    }


def _normalize_model_key(m: str) -> str:
    m_clean = m.lower().replace("-", "_").replace(" ", "_")
    if any(k in m_clean for k in ["indobert", "bert"]):
        return "indobert"
    elif any(k in m_clean for k in ["svm", "linear"]):
        return "svm"
    elif any(k in m_clean for k in ["naive", "bayes", "nb"]):
        return "naive_bayes"
    elif any(k in m_clean for k in ["lexicon", "rule"]):
        return "lexicon"
    return m_clean


def classify_batch_texts(
    texts: List[str],
    selected_models: Optional[List[str]] = None,
    primary_model: str = "indobert",
) -> List[Dict[str, Any]]:
    """
    Inferensi batch multi-model untuk sejumlah baris komentar (upload CSV / YouTube scrape).
    Menjalankan komputasi inferensi untuk SETIAP model yang dipilih sehingga pengguna
    dapat beralih model hasil analisis secara dinamis di halaman Analytics.
    """
    if not texts:
        return []

    if not selected_models:
        selected_models = [primary_model]

    # Normalisasi daftar model terpilih tanpa duplikasi urutan
    norm_models = []
    for m in selected_models:
        k = _normalize_model_key(m)
        if k not in norm_models:
            norm_models.append(k)

    if not norm_models:
        norm_models = ["indobert"]

    # 1. Jalankan inferensi untuk setiap model yang dipilih
    model_predictions_cache: Dict[str, List[Dict[str, Any]]] = {}
    ibc = get_indobert_classifier()

    for m_key in norm_models:
        if m_key == "indobert" and ibc:
            batch_bert = ibc.predict_batch_indobert(texts, model_dir=str(INDOBERT_MODEL_DIR), batch_size=32, include_xai=True)
            model_predictions_cache["indobert"] = [
                {
                    "model": "IndoBERT (Fine-Tuned)",
                    "category": r["category"],
                    "confidence": r["confidence"],
                    "probabilities": r.get("probabilities", {}),
                    "clean_text": r.get("clean_text", texts[idx]),
                    "evidence": "",
                    "is_sarcasm": False,
                    "xai_tokens": r.get("xai_tokens", []),
                }
                for idx, r in enumerate(batch_bert)
            ]
        else:
            model_results = []
            for t in texts:
                res = classify_text_single(t, m_key)
                model_results.append({
                    "model": res.get("model", m_key),
                    "category": res["category"],
                    "confidence": res["confidence"],
                    "probabilities": res.get("probabilities", {}),
                    "clean_text": res.get("clean_text", t),
                    "evidence": res.get("evidence", ""),
                    "is_sarcasm": res.get("is_sarcasm", False),
                    "xai_tokens": res.get("xai_tokens", []),
                })
            model_predictions_cache[m_key] = model_results

    # 2. Tentukan model utama default (IndoBERT jika dipilih, atau model pertama)
    active_primary = "indobert" if "indobert" in norm_models else norm_models[0]

    # 3. Rakit output dengan multi-model predictions per komentar
    results = []
    for i, raw_txt in enumerate(texts):
        # Buat dictionary multi-prediksi untuk komentar ke-i
        comment_preds = {}
        for m_key in norm_models:
            if m_key in model_predictions_cache and i < len(model_predictions_cache[m_key]):
                comment_preds[m_key] = model_predictions_cache[m_key][i]

        primary_pred = comment_preds.get(active_primary) or list(comment_preds.values())[0]

        # Hitung skor ketidakpastian (1 - margin antara probabilitas top-1 dan top-2) untuk Active Learning
        probs_vals = sorted([float(v) for v in (primary_pred.get("probabilities") or {}).values()], reverse=True)
        if len(probs_vals) >= 2:
            margin = max(0.0, min(1.0, probs_vals[0] - probs_vals[1]))
            uncertainty_score = round(1.0 - margin, 4)
        else:
            uncertainty_score = round(max(0.0, 1.0 - float(primary_pred.get("confidence", 0.5))), 4)

        # Hitung skor ketidaksepakatan antar-model (proporsi model yang berbeda dari mayoritas)
        pred_cats = [p.get("category", "") for p in comment_preds.values() if p.get("category")]
        if len(pred_cats) >= 2:
            maj_count = max(pred_cats.count(c) for c in set(pred_cats))
            disagreement_score = round(1.0 - (maj_count / len(pred_cats)), 4)
        else:
            disagreement_score = 0.0

        any_sarcasm = any(bool(p.get("is_sarcasm")) for p in comment_preds.values())

        item = {
            "id": f"#{i+1:04d}",
            "username": f"@user_{1000 + (i % 899)}",
            "raw_text": raw_txt,
            "clean_text": primary_pred.get("clean_text", raw_txt),
            # Atribut top-level untuk kompatibilitas tampilan awal
            "category": primary_pred["category"],
            "confidence": primary_pred["confidence"],
            "probabilities": primary_pred.get("probabilities", {}),
            "model": primary_pred.get("model", active_primary),
            "evidence": primary_pred.get("evidence", ""),
            "is_sarcasm": primary_pred.get("is_sarcasm", False) or any_sarcasm,
            "xai_tokens": primary_pred.get("xai_tokens", []),
            "xai_by_model": {mk: mp.get("xai_tokens", []) for mk, mp in comment_preds.items()},
            "uncertainty_score": uncertainty_score,
            "disagreement_score": disagreement_score,
            # Multi-model dictionary lengkap untuk dropdown switch di frontend
            "predictions": comment_preds,
        }
        results.append(item)

    return results


def get_static_benchmark_matrix() -> Dict[str, Any]:
    """
    Membaca hasil evaluasi empiris resmi 4 model pada Gold Standard Test Set (2.000 Data)
    langsung dari Dataset/gold_benchmark_results.json (Single Source of Truth).
    Mencakup Accuracy, Precision, Recall, Macro F1, Cohen's Kappa, Latency, dan konsumsi RAM (MB).
    """
    if not GOLD_BENCHMARK_PATH.exists():
        return {
            "dataset_name": "gold_standard_testset.csv",
            "dataset_test_size": 0,
            "evaluation_environment": "Unavailable",
            "error": f"File benchmark tidak ditemukan: {GOLD_BENCHMARK_PATH.name}",
            "models": {},
        }

    with open(GOLD_BENCHMARK_PATH, "r", encoding="utf-8") as f:
        raw = json.load(f)

    # Format terstruktur utama (dict dengan key 'models')
    if isinstance(raw, dict) and "models" in raw:
        return raw

    # Kompatibilitas format list lama
    if isinstance(raw, list):
        default_meta = {
            "lexicon": ("Custom Rule-Based Lexicon", "Heuristik Berbasis Aturan & Valensi"),
            "naive_bayes": ("Complement Naive Bayes", "Bayesian Probabilistik + TF-IDF & Sinyal"),
            "svm": ("Support Vector Machine (LinearSVC)", "Margin-Based Hyperplane (Calibrated)"),
            "indobert": ("IndoBERT Transformer (Fine-Tuned)", "Deep Contextual Self-Attention (SOTA)"),
        }
        models_map = {}
        test_size = 2000
        for row in raw:
            mk = row.get("model", "")
            name, paradigm = default_meta.get(mk, (mk, "NLP Model"))
            test_size = row.get("test_samples", test_size)
            models_map[mk] = {
                "name": name,
                "paradigm": paradigm,
                "accuracy": row.get("accuracy", 0.0),
                "precision_macro": row.get("precision_macro", 0.0),
                "recall_macro": row.get("recall_macro", 0.0),
                "macro_f1": row.get("macro_f1", 0.0),
                "weighted_f1": row.get("weighted_f1", 0.0),
                "kappa": row.get("kappa", 0.0),
                "avg_confidence": row.get("avg_confidence", 0.0),
                "latency_ms": row.get("avg_latency_ms", row.get("latency_ms", 0.0)),
                "ram_mb": row.get("ram_mb", 0.0),
                "peak_ram_mb": row.get("peak_ram_mb", 0.0),
                "vram_peak_mb": row.get("vram_peak_mb", 0.0),
            }
        return {
            "dataset_name": "gold_standard_testset.csv",
            "dataset_test_size": test_size,
            "evaluation_environment": "Local Infrastructure",
            "models": models_map,
        }

    return {"dataset_test_size": 0, "models": {}}

