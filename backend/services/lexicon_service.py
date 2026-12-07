"""
Dynamic Lexicon & Slang Service (FR-16).
Mengelola kamus leksikon dinamis (slang map dan bobot intent) melalui tabel relasional
`lexicon_terms` (PostgreSQL/SQLite) dan menyinkronkannya ke Dataset/lexicon_dictionary.json
serta memori runtime secara zero-downtime.
"""

import json
import os
from datetime import datetime, timezone
from typing import Any, Dict

from backend.config import DYNAMIC_LEXICON_PATH
from backend.database import SessionLocal
from backend.models import LexiconTerm

DEFAULT_SLANG_ENTRIES = {
    "gk": "tidak", "ga": "tidak", "gak": "tidak", "ngga": "tidak", "nggak": "tidak",
    "tdk": "tidak", "g": "tidak", "kaga": "tidak", "kagak": "tidak", "ndak": "tidak",
    "yg": "yang", "dgn": "dengan", "dg": "dengan", "sdh": "sudah", "udh": "sudah",
    "blm": "belum", "bgt": "banget", "bener": "benar", "dr": "dari", "utk": "untuk",
    "aja": "saja", "tp": "tapi", "sy": "saya", "aku": "saya", "gw": "saya", "lu": "kamu",
    "knp": "kenapa", "gmn": "gimana", "kpn": "kapan", "tlg": "tolong", "pls": "tolong",
    "bln": "bulan", "thn": "tahun", "tgl": "tanggal", "pemda": "pemerintah daerah",
    "pemerintah": "pemerintah", "kebijakan": "kebijakan",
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


def save_lexicon_data(data: Dict[str, Any]) -> None:
    """Menyimpan representasi JSON kamus leksikon ke disk untuk modul classifier offline."""
    DYNAMIC_LEXICON_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(DYNAMIC_LEXICON_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_lexicon_data() -> Dict[str, Any]:
    """Membaca kamus dari tabel lexicon_terms; fallback ke berkas JSON jika tabel masih kosong."""
    db = SessionLocal()
    try:
        rows = db.query(LexiconTerm).order_by(LexiconTerm.term_key.asc()).all()
        if rows:
            slang_map: Dict[str, str] = {}
            sentiment_weights: Dict[str, Dict[str, Any]] = {}
            for r in rows:
                if r.term_type == "slang" and r.formal_target is not None:
                    slang_map[r.term_key] = r.formal_target
                elif r.term_type == "sentiment":
                    sentiment_weights[r.term_key] = {
                        "intent": r.intent or "praise",
                        "weight": round(float(r.weight if r.weight is not None else 2.0), 2),
                    }
            return {"slang_map": slang_map, "sentiment_weights": sentiment_weights}
    finally:
        db.close()

    if not os.path.exists(DYNAMIC_LEXICON_PATH):
        save_lexicon_data({
            "slang_map": DEFAULT_SLANG_ENTRIES,
            "sentiment_weights": DEFAULT_SENTIMENT_WEIGHTS,
        })

    with open(DYNAMIC_LEXICON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def add_or_update_slang(slang_word: str, formal_word: str, updated_by: str = "admin") -> Dict[str, Any]:
    """Menambah atau memperbarui entri kata slang pada DB dan JSON secara sinkron."""
    slang_clean = slang_word.lower().strip()
    target_clean = formal_word.lower().strip()

    db = SessionLocal()
    try:
        existing = (
            db.query(LexiconTerm)
            .filter(LexiconTerm.term_type == "slang", LexiconTerm.term_key == slang_clean)
            .first()
        )
        if existing:
            existing.formal_target = target_clean
            existing.updated_by = updated_by
            existing.updated_at = datetime.now(timezone.utc)
        else:
            db.add(
                LexiconTerm(
                    term_type="slang",
                    term_key=slang_clean,
                    formal_target=target_clean,
                    updated_by=updated_by,
                )
            )
        db.commit()
    finally:
        db.close()

    data = load_lexicon_data()
    data["slang_map"][slang_clean] = target_clean
    save_lexicon_data(data)

    try:
        from Lexicon.lexicon_dictionary import SLANG_MAP
        SLANG_MAP[slang_clean] = target_clean
    except Exception:
        pass

    return {"slang": slang_clean, "target": target_clean, "total_slang": len(data["slang_map"])}


def add_or_update_sentiment_weight(
    keyword: str,
    intent: str,
    weight: float,
    updated_by: str = "admin",
) -> Dict[str, Any]:
    """Menambah atau memperbarui bobot kata sentimen/intensi pada DB dan JSON."""
    kw_clean = keyword.lower().strip()
    intent_clean = intent.lower().strip()
    w_val = round(float(weight), 2)

    db = SessionLocal()
    try:
        existing = (
            db.query(LexiconTerm)
            .filter(LexiconTerm.term_type == "sentiment", LexiconTerm.term_key == kw_clean)
            .first()
        )
        if existing:
            existing.intent = intent_clean
            existing.weight = w_val
            existing.updated_by = updated_by
            existing.updated_at = datetime.now(timezone.utc)
        else:
            db.add(
                LexiconTerm(
                    term_type="sentiment",
                    term_key=kw_clean,
                    intent=intent_clean,
                    weight=w_val,
                    updated_by=updated_by,
                )
            )
        db.commit()
    finally:
        db.close()

    data = load_lexicon_data()
    data["sentiment_weights"][kw_clean] = {"intent": intent_clean, "weight": w_val}
    save_lexicon_data(data)

    try:
        from Lexicon.lexicon_classifier import reload_dynamic_lexicon
        reload_dynamic_lexicon()
    except Exception:
        pass

    return {
        "keyword": kw_clean,
        "intent": intent_clean,
        "weight": w_val,
        "total_sentiment": len(data["sentiment_weights"]),
    }


def delete_slang_entry(slang_word: str) -> Dict[str, Any]:
    """Menghapus entri kata slang dari DB, JSON, dan memori runtime."""
    slang_clean = slang_word.lower().strip()
    db = SessionLocal()
    try:
        db.query(LexiconTerm).filter(
            LexiconTerm.term_type == "slang",
            LexiconTerm.term_key == slang_clean,
        ).delete()
        db.commit()
    finally:
        db.close()

    data = load_lexicon_data()
    data.get("slang_map", {}).pop(slang_clean, None)
    save_lexicon_data(data)

    try:
        from Lexicon.lexicon_dictionary import SLANG_MAP
        SLANG_MAP.pop(slang_clean, None)
    except Exception:
        pass

    return {"slang": slang_clean, "deleted": True, "total_slang": len(data.get("slang_map", {}))}


def delete_sentiment_weight(keyword: str) -> Dict[str, Any]:
    """Menghapus bobot kata sentimen dari DB, JSON, dan memori runtime."""
    kw_clean = keyword.lower().strip()
    db = SessionLocal()
    try:
        db.query(LexiconTerm).filter(
            LexiconTerm.term_type == "sentiment",
            LexiconTerm.term_key == kw_clean,
        ).delete()
        db.commit()
    finally:
        db.close()

    data = load_lexicon_data()
    data.get("sentiment_weights", {}).pop(kw_clean, None)
    save_lexicon_data(data)

    try:
        from Lexicon.lexicon_classifier import reload_dynamic_lexicon
        reload_dynamic_lexicon()
    except Exception:
        pass

    return {
        "keyword": kw_clean,
        "deleted": True,
        "total_sentiment": len(data.get("sentiment_weights", {})),
    }
