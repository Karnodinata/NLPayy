"""
Router: Dynamic Knowledge Base / Lexicon Management (FR-16).
Pembacaan kamus terbuka untuk tampilan analitik, sedangkan modifikasi (POST/DELETE)
dilindungi secara ketat hanya untuk peran Administrator (RBAC).
"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from backend.auth import require_roles
from backend.models import User
from backend.services.lexicon_service import (
    add_or_update_sentiment_weight,
    add_or_update_slang,
    delete_sentiment_weight,
    delete_slang_entry,
    load_lexicon_data,
)

router = APIRouter(prefix="/api/admin/lexicon", tags=["Dynamic Lexicon"])


class SlangEntryRequest(BaseModel):
    slang_word: str = Field(..., min_length=1, description="Kata tidak baku / gaul")
    formal_word: str = Field(..., min_length=1, description="Kata baku target")


class SentimentWeightRequest(BaseModel):
    keyword: str = Field(..., min_length=1, description="Kata kunci sentimen")
    intent: str = Field(..., description="'complaint' | 'praise' | 'question' | 'suggestion'")
    weight: float = Field(default=2.0, description="Bobot pengali skor")


@router.get("")
def get_lexicon():
    """Mengambil seluruh daftar kamus dinamis (slang map dan sentiment weights) dari basis data."""
    return {
        "status": "success",
        "data": load_lexicon_data(),
    }


@router.post("/slang")
def create_or_update_slang(
    payload: SlangEntryRequest,
    admin_user: User = Depends(require_roles("admin")),
):
    """Menambah atau memperbarui pemetaan kata gaul tanpa mematikan server (khusus Admin)."""
    res = add_or_update_slang(payload.slang_word, payload.formal_word, updated_by=admin_user.username)
    return {
        "status": "success",
        "message": f"Slang '{payload.slang_word}' -> '{payload.formal_word}' berhasil disimpan.",
        "data": res,
    }


@router.post("/sentiment")
def create_or_update_sentiment(
    payload: SentimentWeightRequest,
    admin_user: User = Depends(require_roles("admin")),
):
    """Menambah atau memperbarui bobot kata kunci sentimen/intent leksikon (khusus Admin)."""
    valid_intents = ["complaint", "praise", "question", "suggestion"]
    if payload.intent.lower() not in valid_intents:
        raise HTTPException(status_code=422, detail=f"Intent tidak valid. Pilihan: {valid_intents}")

    res = add_or_update_sentiment_weight(
        payload.keyword,
        payload.intent,
        payload.weight,
        updated_by=admin_user.username,
    )
    return {
        "status": "success",
        "message": f"Kata kunci '{payload.keyword}' dengan bobot {payload.weight}x ({payload.intent}) berhasil disimpan.",
        "data": res,
    }


@router.delete("/slang/{slang_word}")
def remove_slang(
    slang_word: str,
    _admin_user: User = Depends(require_roles("admin")),
):
    """Menghapus entri kata gaul (slang) dari kamus (khusus Admin)."""
    res = delete_slang_entry(slang_word)
    return {
        "status": "success",
        "message": f"Slang '{slang_word}' berhasil dihapus dari kamus.",
        "data": res,
    }


@router.delete("/sentiment/{keyword}")
def remove_sentiment(
    keyword: str,
    _admin_user: User = Depends(require_roles("admin")),
):
    """Menghapus bobot kata sentimen dari kamus (khusus Admin)."""
    res = delete_sentiment_weight(keyword)
    return {
        "status": "success",
        "message": f"Kata kunci sentimen '{keyword}' berhasil dihapus dari kamus.",
        "data": res,
    }
