"""
Router: Background Model Retraining (FR-18 / NFR-06)
Memicu proses pelatihan ulang model Naive Bayes dan SVM di latar belakang secara asinkron.
"""

from fastapi import APIRouter
from backend.services.retrain_service import (
    trigger_background_retrain,
    get_retrain_status,
)

router = APIRouter(prefix="/api/admin", tags=["Background Retraining"])


@router.post("/retrain")
def trigger_retrain():
    """
    Memicu proses pelatihan ulang asinkron pada background thread tanpa memblokir antarmuka web.
    """
    started = trigger_background_retrain()
    if not started:
        return {
            "status": "already_running",
            "message": "Proses pelatihan ulang sedang berjalan di latar belakang.",
            "current_state": get_retrain_status()
        }

    return {
        "status": "started",
        "message": "Proses pelatihan ulang model (Naive Bayes & SVM) berhasil dipicu di latar belakang.",
        "current_state": get_retrain_status()
    }


@router.get("/retrain-status")
def check_retrain_status():
    """
    Polling status pelatihan ulang (progress 0-100%, deskripsi step, waktu mulai/selesai).
    """
    return {
        "status": "success",
        "state": get_retrain_status()
    }

