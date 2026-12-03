"""
Router: Dynamic Knowledge Base / Lexicon Management (FR-16)
Pengelolaan kosa kata gaul (slang normalization) dan bobot kata sentimen secara zero-downtime.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from backend.services.lexicon_service import (
    load_lexicon_data,
    add_or_update_slang,
    add_or_update_sentiment_weight,
    delete_slang_entry,
    delete_sentiment_weight,
)

router = APIRouter(prefix="/api/admin/lexicon", tags=["Dynamic Lexicon"])


class SlangEntryRequest(BaseModel):
    slang_word: str = Field(..., description="Kata tidak baku / gaul (contoh: 'tiker')")
    formal_word: str = Field(..., description="Kata baku target (contoh: 'tiket')")


class SentimentWeightRequest(BaseModel):
    keyword: str = Field(..., description="Kata kunci sentimen (contoh: 'ac mati')")
    intent: str = Field(..., description="'complaint' | 'praise' | 'question' | 'suggestion'")
    weight: float = Field(default=2.0, description="Bobot pengali skor (1.0 - 5.0)")


@router.get("")
def get_lexicon():
    """
    Mengambil seluruh daftar kamus dinamis (slang map dan sentiment weights).
    """
    return {
        "status": "success",
        "data": load_lexicon_data()
    }


@router.post("/slang")
def create_or_update_slang(payload: SlangEntryRequest):
    """
    Menambah atau memperbarui pemetaan kata gaul (slang map) tanpa mematikan server.
    """
    res = add_or_update_slang(payload.slang_word, payload.formal_word)
    return {
        "status": "success",
        "message": f"Slang '{payload.slang_word}' -> '{payload.formal_word}' berhasil disimpan.",
        "data": res
    }


@router.post("/sentiment")
def create_or_update_sentiment(payload: SentimentWeightRequest):
    """
    Menambah atau memperbarui bobot kata kunci sentimen/intent leksikon.
    """
    valid_intents = ["complaint", "praise", "question", "suggestion"]
    if payload.intent.lower() not in valid_intents:
        raise HTTPException(status_code=422, detail=f"Intent tidak valid. Pilihan: {valid_intents}")

    res = add_or_update_sentiment_weight(payload.keyword, payload.intent, payload.weight)
    return {
        "status": "success",
        "message": f"Kata kunci '{payload.keyword}' dengan bobot {payload.weight}x ({payload.intent}) berhasil disimpan.",
        "data": res
    }


@router.delete("/slang/{slang_word}")
def remove_slang(slang_word: str):
    """
    Menghapus entri kata gaul (slang) dari kamus.
    """
    res = delete_slang_entry(slang_word)
    return {
        "status": "success",
        "message": f"Slang '{slang_word}' berhasil dihapus dari kamus.",
        "data": res
    }


@router.delete("/sentiment/{keyword}")
def remove_sentiment(keyword: str):
    """
    Menghapus bobot kata sentimen dari kamus.
    """
    res = delete_sentiment_weight(keyword)
    return {
        "status": "success",
        "message": f"Kata kunci sentimen '{keyword}' berhasil dihapus dari kamus.",
        "data": res
    }

