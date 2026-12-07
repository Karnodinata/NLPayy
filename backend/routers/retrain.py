"""
Router: Background Model Retraining (FR-18 / NFR-06).
Memicu proses pelatihan ulang model Naive Bayes dan SVM di latar belakang secara asinkron
(dilindungi RBAC khusus Administrator) dan menyimpan hasilnya ke Experiment Registry.
"""

from fastapi import APIRouter, Depends

from backend.auth import require_roles
from backend.models import User
from backend.services.retrain_service import (
    get_retrain_status,
    trigger_background_retrain,
)

router = APIRouter(prefix="/api/admin", tags=["Background Retraining"])


@router.post("/retrain")
def trigger_retrain(admin_user: User = Depends(require_roles("admin"))):
    """Memicu proses pelatihan ulang asinkron pada background thread (khusus Admin)."""
    started = trigger_background_retrain(triggered_by=admin_user.username)
    if not started:
        return {
            "status": "already_running",
            "message": "Proses pelatihan ulang sedang berjalan di latar belakang.",
            "current_state": get_retrain_status(),
        }

    return {
        "status": "started",
        "message": "Proses pelatihan ulang model (Naive Bayes & SVM) berhasil dipicu di latar belakang.",
        "current_state": get_retrain_status(),
    }


@router.get("/retrain-status")
def check_retrain_status(_user: User = Depends(require_roles("admin", "analyst"))):
    """Polling status pelatihan ulang (progress 0-100%, deskripsi step, waktu mulai/selesai)."""
    return {
        "status": "success",
        "state": get_retrain_status(),
    }
