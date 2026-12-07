"""
Router: Human-in-the-Loop Feedback & Active Learning Queue (FR-15, FR-17).
Dilengkapi proteksi RBAC:
- Pengiriman koreksi & baca antrean: Analyst atau Admin.
- Verifikasi (approve/reject): khusus Admin.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from backend.auth import require_roles
from backend.models import User
from backend.services.feedback_service import (
    get_feedback_queue,
    save_user_feedback,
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
    prediction_id: Optional[int] = Field(default=None, description="ID relasi comment_predictions (opsional)")
    uncertainty_score: Optional[float] = Field(default=0.0, description="Skor ketidakpastian Active Learning")
    disagreement_score: Optional[float] = Field(default=0.0, description="Skor ketidaksepakatan antar-model")


class FeedbackVerifyRequest(BaseModel):
    feedback_id: str = Field(..., description="ID koreksi (contoh: FB-0001)")
    action: str = Field(..., description="'approved' | 'rejected'")


class FeedbackVerifyBatchRequest(BaseModel):
    feedback_ids: List[str] = Field(..., description="Daftar ID koreksi (contoh: ['FB-0001', 'FB-0002'])")
    action: str = Field(..., description="'approved' | 'rejected'")


@router.post("/feedback")
def submit_feedback(
    payload: FeedbackSubmitRequest,
    current_user: User = Depends(require_roles("admin", "analyst")),
):
    """Menyimpan koreksi label dari Analis/Admin ke tabel hitl_reviews & cadangan CSV."""
    valid_intents = ["complaint", "praise", "question", "suggestion"]
    if payload.corrected_intent.lower() not in valid_intents:
        raise HTTPException(
            status_code=422,
            detail=f"Intent tidak valid. Pilihan: {valid_intents}",
        )

    record = save_user_feedback(payload.model_dump(), submitted_by=current_user.username)
    return {
        "status": "success",
        "message": "Koreksi berhasil dicatat ke basis data HITL.",
        "record": record,
    }


@router.get("/admin/feedback-queue")
def list_feedback_queue(
    status: str = Query(default="pending", description="pending | approved | rejected | all"),
    sort_by: str = Query(default="priority", description="priority (Active Learning) | newest"),
    _user: User = Depends(require_roles("admin", "analyst")),
):
    """Mendapatkan daftar antrean koreksi HITL terurut berdasarkan prioritas Active Learning."""
    queue = get_feedback_queue(status_filter=status, sort_by=sort_by)
    return {
        "status": "success",
        "count": len(queue),
        "sort_by": sort_by,
        "queue": queue,
    }


@router.post("/admin/feedback-verify")
def verify_feedback_item(
    payload: FeedbackVerifyRequest,
    admin_user: User = Depends(require_roles("admin")),
):
    """Menyetujui ('approved') atau menolak ('rejected') entri koreksi HITL (khusus Admin)."""
    if payload.action.lower() not in ["approved", "rejected"]:
        raise HTTPException(status_code=422, detail="Aksi harus 'approved' atau 'rejected'")

    success = verify_feedback(payload.feedback_id, payload.action.lower(), reviewed_by=admin_user.username)
    if not success:
        raise HTTPException(status_code=404, detail="ID koreksi tidak ditemukan")

    return {
        "status": "success",
        "message": f"Koreksi {payload.feedback_id} telah diubah menjadi {payload.action}.",
    }


@router.post("/admin/feedback-verify-batch")
def verify_feedback_batch_items(
    payload: FeedbackVerifyBatchRequest,
    admin_user: User = Depends(require_roles("admin")),
):
    """Menyetujui atau menolak banyak entri koreksi sekaligus (khusus Admin)."""
    if payload.action.lower() not in ["approved", "rejected"]:
        raise HTTPException(status_code=422, detail="Aksi harus 'approved' atau 'rejected'")

    if not payload.feedback_ids:
        raise HTTPException(status_code=422, detail="Daftar feedback_ids tidak boleh kosong")

    count = verify_feedback_batch(
        payload.feedback_ids,
        payload.action.lower(),
        reviewed_by=admin_user.username,
    )
    return {
        "status": "success",
        "updated_count": count,
        "message": f"{count} entri koreksi berhasil diubah menjadi {payload.action}.",
    }
