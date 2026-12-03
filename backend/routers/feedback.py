"""
Router: Human-in-the-Loop Feedback (FR-15, FR-17)
Pencatatan koreksi label pengguna dan verifikasi admin.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

from backend.services.feedback_service import (
    save_user_feedback,
    get_feedback_queue,
    verify_feedback,
    verify_feedback_batch,
)

router = APIRouter(prefix="/api", tags=["Feedback HITL"])


class FeedbackSubmitRequest(BaseModel):
    comment_id: str = Field(..., description="ID baris komentar (contoh: #0891)")
    raw_text: str = Field(..., description="Teks komentar asli")
    previous_intent: str = Field(..., description="Intent prediksi model")
    corrected_intent: str = Field(..., description="Intent koreksi pengguna (complaint, praise, question, suggestion)")
    notes: Optional[str] = Field(default="", description="Alasan koreksi")


class FeedbackVerifyRequest(BaseModel):
    feedback_id: str = Field(..., description="ID koreksi (contoh: FB-0001)")
    action: str = Field(..., description="'approved' | 'rejected'")


class FeedbackVerifyBatchRequest(BaseModel):
    feedback_ids: list[str] = Field(..., description="Daftar ID koreksi (contoh: ['FB-0001', 'FB-0002'])")
    action: str = Field(..., description="'approved' | 'rejected'")


@router.post("/feedback")
def submit_feedback(payload: FeedbackSubmitRequest):
    """
    Menyimpan koreksi label dari pengguna di Page 2 ke feedback_dataset.csv.
    """
    valid_intents = ["complaint", "praise", "question", "suggestion"]
    if payload.corrected_intent.lower() not in valid_intents:
        raise HTTPException(
            status_code=422,
            detail=f"Intent tidak valid. Pilihan: {valid_intents}"
        )

    record = save_user_feedback(payload.dict())
    return {
        "status": "success",
        "message": "Koreksi berhasil dicatat ke feedback_dataset.csv",
        "record": record
    }


@router.get("/admin/feedback-queue")
def list_feedback_queue(status: str = "pending"):
    """
    Mendapatkan daftar antrean koreksi pengguna untuk ditinjau oleh Administrator (FR-17).
    """
    queue = get_feedback_queue(status_filter=status)
    return {
        "status": "success",
        "count": len(queue),
        "queue": queue
    }


@router.post("/admin/feedback-verify")
def verify_feedback_item(payload: FeedbackVerifyRequest):
    """
    Menyetujui ('approved') atau menolak ('rejected') entri koreksi pengguna.
    """
    if payload.action.lower() not in ["approved", "rejected"]:
        raise HTTPException(status_code=422, detail="Aksi harus 'approved' atau 'rejected'")

    success = verify_feedback(payload.feedback_id, payload.action.lower())
    if not success:
        raise HTTPException(status_code=404, detail="ID koreksi tidak ditemukan")

    return {
        "status": "success",
        "message": f"Koreksi {payload.feedback_id} telah diubah menjadi {payload.action}."
    }


@router.post("/admin/feedback-verify-batch")
def verify_feedback_batch_items(payload: FeedbackVerifyBatchRequest):
    """
    Menyetujui ('approved') atau menolak ('rejected') banyak entri koreksi sekaligus (Bulk Action).
    """
    if payload.action.lower() not in ["approved", "rejected"]:
        raise HTTPException(status_code=422, detail="Aksi harus 'approved' atau 'rejected'")

    if not payload.feedback_ids:
        raise HTTPException(status_code=422, detail="Daftar feedback_ids tidak boleh kosong")

    count = verify_feedback_batch(payload.feedback_ids, payload.action.lower())
    return {
        "status": "success",
        "updated_count": count,
        "message": f"{count} entri koreksi berhasil diubah menjadi {payload.action}."
    }


