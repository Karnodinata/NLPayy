"""
Layanan Explainable AI (XAI) Token-Level Attribution untuk 4 Paradigma NLP NLPayy:
1. Custom Lexicon       — Pencocokan frasa aturan leksikal, pembalik negasi, & pemicu sarkasme
2. Complement NB        — Kontribusi log-odds probabilistik fitur TF-IDF per kelas
3. SVM (LinearSVC)      — Kontribusi bobot margin hyperplane linear (rata-rata lipatan kalibrasi)
4. IndoBERT Transformer — Agregasi multi-head self-attention token [CLS] dari subword WordPiece
"""

import re
from typing import Any, Dict, List, Optional
import numpy as np

from backend.config import NB_MODEL_PATH, SVM_MODEL_PATH

_NB_XAI_CACHE: Dict[str, Any] = {}
_SVM_XAI_CACHE: Dict[str, Any] = {}


def _build_reverse_slang_lookup(raw_text: str) -> Dict[str, str]:
    """Memetakan bentuk kata baku hasil normalisasi kembali ke token slang asli di teks mentah."""
    rev: Dict[str, str] = {}
    try:
        from Lexicon.lexicon_dictionary import SLANG_MAP
    except Exception:
        SLANG_MAP = {}

    for raw_tok in re.findall(r"\b\w+\b", str(raw_text)):
        low = raw_tok.lower()
        if low in SLANG_MAP:
            formal = str(SLANG_MAP[low]).lower()
            for part in formal.split():
                rev.setdefault(part, raw_tok)
    return rev


def _align_to_raw_tokens(
    candidates: List[tuple[str, float]],
    raw_text: str,
    method: str,
    top_k: int = 5,
) -> List[Dict[str, Any]]:
    """Menyelaraskan fitur kata/n-gram bersih kembali ke kata yang muncul di raw_text."""
    if not candidates:
        return []

    raw_lower = str(raw_text).lower()
    rev_slang = _build_reverse_slang_lookup(raw_text)
    word_scores: Dict[str, float] = {}
    display_map: Dict[str, str] = {}

    for feat, weight in candidates:
        if weight <= 0:
            continue
        parts = [p for p in feat.split() if len(p) >= 2]
        if not parts:
            continue

        # Jika seluruh n-gram muncul utuh di raw_text (maksimal 2 kata), pertahankan frasanya
        if len(parts) <= 2 and feat in raw_lower:
            key = feat.lower()
            word_scores[key] = max(word_scores.get(key, 0.0), float(weight))
            display_map.setdefault(key, feat)
            continue

        # Jika tidak utuh (atau hasil normalisasi slang), distribusikan ke token penyusunnya
        per_tok_w = float(weight) / max(1, len(parts))
        for p in parts:
            mapped_raw = rev_slang.get(p, p)
            key = mapped_raw.lower()
            if len(key) < 2:
                continue
            word_scores[key] = max(word_scores.get(key, 0.0), per_tok_w)
            display_map.setdefault(key, mapped_raw)

    if not word_scores:
        return []

    ranked = sorted(word_scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
    max_val = max(v for _, v in ranked) or 1e-6
    return [
        {
            "token": display_map.get(k, k),
            "score": round(max(0.20, min(1.0, val / max_val)), 3),
            "raw_weight": round(val, 4),
            "method": method,
        }
        for k, val in ranked
    ]


def explain_lexicon(
    raw_text: str,
    evidence: Any,
    is_sarcasm: bool = False,
    top_k: int = 5,
) -> List[Dict[str, Any]]:
    """Mengekstrak token pemicu keputusan dari jejak aturan Custom Lexicon."""
    ev_list: List[str] = []
    if isinstance(evidence, list):
        ev_list = [str(x) for x in evidence]
    elif isinstance(evidence, str) and evidence.strip():
        ev_list = [x.strip() for x in evidence.split(",") if x.strip()]

    candidates: List[tuple[str, float]] = []
    for item in ev_list:
        m_phrase = re.search(r"'([^']+)'", item)
        m_weight = re.search(r"([+-]?\d+\.\d+)", item)
        if m_phrase:
            phrase = m_phrase.group(1).strip().lower()
            w = abs(float(m_weight.group(1))) if m_weight else 1.5
            candidates.append((phrase, max(w, 0.5)))

    if is_sarcasm:
        for cue in re.findall(
            r"\b(keren|mantap|hebat|terima kasih|makasih|apresiasi|salut|mahal|naik|korupsi|rusak|susah|nganggur|banjir|puasa)\b",
            str(raw_text).lower(),
        ):
            candidates.append((cue, 2.5))

    if not candidates and "?" in str(raw_text):
        for q_tok in re.findall(r"\b(apa|kapan|gimana|bagaimana|kenapa|mengapa|berapa|dimana|siapa)\b", str(raw_text).lower()):
            candidates.append((q_tok, 1.8))

    method = "lexicon_sarcasm_rule" if is_sarcasm else "lexicon_rule_weight"
    return _align_to_raw_tokens(candidates, raw_text, method=method, top_k=top_k)


def _get_nb_xai_artifacts():
    """Memuat dan men-cache matriks log-odds fitur kata Complement Naive Bayes."""
    mtime = NB_MODEL_PATH.stat().st_mtime if NB_MODEL_PATH.exists() else 0
    if _NB_XAI_CACHE.get("mtime") == mtime and "delta_matrix" in _NB_XAI_CACHE:
        return _NB_XAI_CACHE

    import naive_bayes_classifier as nbc

    bundle = nbc.load_model(str(NB_MODEL_PATH))
    vec = bundle["vectorizer"]
    clf = bundle["classifier"]
    classes = list(bundle["classes"])
    vocab_names = vec.get_feature_names_out()
    n_word = len(vocab_names)

    # ComplementNB: prediksi memilih argmin feature_log_prob_ -> skor dukungan = mean_other - flp[c]
    flp = clf.feature_log_prob_[:, :n_word]
    n_cls = flp.shape[0]
    sum_all = flp.sum(axis=0, keepdims=True)
    mean_other = (sum_all - flp) / max(1, n_cls - 1)
    delta_matrix = mean_other - flp

    _NB_XAI_CACHE.clear()
    _NB_XAI_CACHE.update({
        "mtime": mtime,
        "vectorizer": vec,
        "classes": classes,
        "vocab_names": vocab_names,
        "delta_matrix": delta_matrix,
        "clean_fn": nbc.clean_text,
    })
    return _NB_XAI_CACHE


def explain_naive_bayes(
    raw_text: str,
    predicted_category: str,
    clean_text_val: Optional[str] = None,
    is_sarcasm: bool = False,
    sarcasm_note: str = "",
    top_k: int = 5,
) -> List[Dict[str, Any]]:
    """Menghitung atribusi token berbasis log-odds probabilistik Complement Naive Bayes."""
    if is_sarcasm:
        return explain_lexicon(raw_text, [f"sarcasm:'{sarcasm_note}' (+2.50)"], is_sarcasm=True, top_k=top_k)

    try:
        art = _get_nb_xai_artifacts()
        classes: List[str] = art["classes"]
        if predicted_category not in classes:
            return []
        c_idx = classes.index(predicted_category)
        cleaned = clean_text_val if clean_text_val is not None else art["clean_fn"](raw_text)
        if not cleaned:
            return []

        x_vec = art["vectorizer"].transform([cleaned])
        nz_indices = x_vec.indices
        nz_data = x_vec.data
        if len(nz_indices) == 0:
            return []

        deltas = art["delta_matrix"][c_idx, nz_indices]
        contribs = nz_data * deltas
        vocab = art["vocab_names"]

        pos_candidates = [
            (str(vocab[feat_i]), float(score))
            for feat_i, score in zip(nz_indices, contribs)
            if score > 0
        ]
        if not pos_candidates:
            pos_candidates = [
                (str(vocab[feat_i]), float(abs(score)))
                for feat_i, score in zip(nz_indices, contribs)
            ]
        return _align_to_raw_tokens(pos_candidates, raw_text, method="nb_complement_log_odds", top_k=top_k)
    except Exception:
        return []


def _get_svm_xai_artifacts():
    """Memuat dan men-cache rata-rata koefisien hyperplane LinearSVC terkalibrasi."""
    mtime = SVM_MODEL_PATH.stat().st_mtime if SVM_MODEL_PATH.exists() else 0
    if _SVM_XAI_CACHE.get("mtime") == mtime and "delta_coef" in _SVM_XAI_CACHE:
        return _SVM_XAI_CACHE

    import svm_classifier as svmc

    bundle = svmc.load_model(str(SVM_MODEL_PATH))
    vec = bundle["vectorizer"]
    clf = bundle["classifier"]
    classes = list(bundle["classes"])
    vocab_names = vec.get_feature_names_out()
    n_word = len(vocab_names)

    coefs = []
    if hasattr(clf, "calibrated_classifiers_"):
        for cal in clf.calibrated_classifiers_:
            est = getattr(cal, "estimator", None) or getattr(cal, "base_estimator", None)
            if est is not None and hasattr(est, "coef_"):
                coefs.append(est.coef_[:, :n_word])
    elif hasattr(clf, "coef_"):
        coefs.append(clf.coef_[:, :n_word])

    if not coefs:
        return {}

    avg_coef = np.mean(np.stack(coefs, axis=0), axis=0)
    n_cls = avg_coef.shape[0]
    sum_all = avg_coef.sum(axis=0, keepdims=True)
    mean_other = (sum_all - avg_coef) / max(1, n_cls - 1)
    delta_coef = avg_coef - mean_other

    _SVM_XAI_CACHE.clear()
    _SVM_XAI_CACHE.update({
        "mtime": mtime,
        "vectorizer": vec,
        "classes": classes,
        "vocab_names": vocab_names,
        "delta_coef": delta_coef,
        "clean_fn": svmc.clean_text,
    })
    return _SVM_XAI_CACHE


def explain_svm(
    raw_text: str,
    predicted_category: str,
    clean_text_val: Optional[str] = None,
    is_sarcasm: bool = False,
    sarcasm_note: str = "",
    top_k: int = 5,
) -> List[Dict[str, Any]]:
    """Menghitung atribusi token berbasis perkalian TF-IDF dan bobot hyperplane LinearSVC."""
    if is_sarcasm:
        return explain_lexicon(raw_text, [f"sarcasm:'{sarcasm_note}' (+2.50)"], is_sarcasm=True, top_k=top_k)

    try:
        art = _get_svm_xai_artifacts()
        if not art:
            return []
        classes: List[str] = art["classes"]
        if predicted_category not in classes:
            return []
        c_idx = classes.index(predicted_category)
        cleaned = clean_text_val if clean_text_val is not None else art["clean_fn"](raw_text)
        if not cleaned:
            return []

        x_vec = art["vectorizer"].transform([cleaned])
        nz_indices = x_vec.indices
        nz_data = x_vec.data
        if len(nz_indices) == 0:
            return []

        weights = art["delta_coef"][c_idx, nz_indices]
        contribs = nz_data * weights
        vocab = art["vocab_names"]

        pos_candidates = [
            (str(vocab[feat_i]), float(score))
            for feat_i, score in zip(nz_indices, contribs)
            if score > 0
        ]
        if not pos_candidates:
            pos_candidates = [
                (str(vocab[feat_i]), float(abs(score)))
                for feat_i, score in zip(nz_indices, contribs)
            ]
        return _align_to_raw_tokens(pos_candidates, raw_text, method="svm_linear_hyperplane", top_k=top_k)
    except Exception:
        return []
