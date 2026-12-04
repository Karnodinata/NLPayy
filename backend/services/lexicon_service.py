"""
Dynamic Lexicon & Slang Service (FR-16)
Menyimpan dan mengelola kamus leksikon dinamis (slang map dan bobot intent)
dalam format JSON tanpa perlu mematikan / me-restart server (zero-downtime).
"""

import os
import json
from typing import Dict, Any, List
from backend.config import DYNAMIC_LEXICON_PATH

# Default seed slang dictionary
DEFAULT_SLANG_ENTRIES = {
    "gk": "tidak", "ga": "tidak", "gak": "tidak", "ngga": "tidak", "nggak": "tidak",
    "tdk": "tidak", "g": "tidak", "kaga": "tidak", "kagak": "tidak", "ndak": "tidak",
    "yg": "yang", "dgn": "dengan", "dg": "dengan", "sdh": "sudah", "udh": "sudah",
    "blm": "belum", "bgt": "banget", "bener": "benar", "dr": "dari", "utk": "untuk",
    "aja": "saja", "tp": "tapi", "sy": "saya", "aku": "saya", "gw": "saya", "lu": "kamu",
    "knp": "kenapa", "gmn": "gimana", "kpn": "kapan", "tlg": "tolong", "pls": "tolong",
    "bln": "bulan", "thn": "tahun", "tgl": "tanggal", "pemda": "pemerintah daerah",
    "pemerintah": "pemerintah", "kebijakan": "kebijakan"
}

DEFAULT_SENTIMENT_WEIGHTS = {
    "mantap": {"intent": "praise", "weight": 2.0},
    "apresiasi": {"intent": "praise", "weight": 2.2},
    "tepat sasaran": {"intent": "praise", "weight": 2.5},
    "korupsi": {"intent": "complaint", "weight": 2.8},
    "kecewa": {"intent": "complaint", "weight": 2.4},
    "susah": {"intent": "complaint", "weight": 2.0},
    "kapan berlaku": {"intent": "question", "weight": 2.5},
    "bagaimana cara": {"intent": "question", "weight": 2.2},
    "sebaiknya evaluasi": {"intent": "suggestion", "weight": 2.5},
    "tolong perbaiki": {"intent": "suggestion", "weight": 2.6},
}


def load_lexicon_data() -> Dict[str, Any]:
    if not os.path.exists(DYNAMIC_LEXICON_PATH):
        save_lexicon_data({
            "slang_map": DEFAULT_SLANG_ENTRIES,
            "sentiment_weights": DEFAULT_SENTIMENT_WEIGHTS
        })

    with open(DYNAMIC_LEXICON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_lexicon_data(data: Dict[str, Any]):
    with open(DYNAMIC_LEXICON_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def add_or_update_slang(slang_word: str, formal_word: str) -> Dict[str, Any]:
    data = load_lexicon_data()
    slang_clean = slang_word.lower().strip()
    target_clean = formal_word.lower().strip()
    data["slang_map"][slang_clean] = target_clean
    save_lexicon_data(data)

    # Sinkronisasi ke runtime module jika tersedia
    try:
        from Lexicon.lexicon_dictionary import SLANG_MAP
        SLANG_MAP[slang_clean] = target_clean
    except Exception:
        pass

    return {"slang": slang_clean, "target": target_clean, "total_slang": len(data["slang_map"])}


def add_or_update_sentiment_weight(keyword: str, intent: str, weight: float) -> Dict[str, Any]:
    data = load_lexicon_data()
    kw_clean = keyword.lower().strip()
    data["sentiment_weights"][kw_clean] = {
        "intent": intent.lower().strip(),
        "weight": round(float(weight), 2)
    }
    save_lexicon_data(data)
    try:
        from Lexicon.lexicon_classifier import reload_dynamic_lexicon
        reload_dynamic_lexicon()
    except Exception:
        pass
    return {"keyword": kw_clean, "intent": intent, "weight": weight, "total_sentiment": len(data["sentiment_weights"])}


def delete_slang_entry(slang_word: str) -> Dict[str, Any]:
    data = load_lexicon_data()
    slang_clean = slang_word.lower().strip()
    if slang_clean in data.get("slang_map", {}):
        del data["slang_map"][slang_clean]
        save_lexicon_data(data)

    try:
        from Lexicon.lexicon_dictionary import SLANG_MAP
        if slang_clean in SLANG_MAP:
            del SLANG_MAP[slang_clean]
    except Exception:
        pass

    return {"slang": slang_clean, "deleted": True, "total_slang": len(data.get("slang_map", {}))}


def delete_sentiment_weight(keyword: str) -> Dict[str, Any]:
    data = load_lexicon_data()
    kw_clean = keyword.lower().strip()
    if kw_clean in data.get("sentiment_weights", {}):
        del data["sentiment_weights"][kw_clean]
        save_lexicon_data(data)
    try:
        from Lexicon.lexicon_classifier import reload_dynamic_lexicon
        reload_dynamic_lexicon()
    except Exception:
        pass
    return {"keyword": kw_clean, "deleted": True, "total_sentiment": len(data.get("sentiment_weights", {}))}

