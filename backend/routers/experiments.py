"""
Router Experiment Registry & Analysis Session History (Skema 2: AI/Data Mining).
Menyajikan log eksperimen pelatihan/tuning, Confusion Matrix 4x4, metrik evaluasi,
serta riwayat sesi analisis komentar dari PostgreSQL/SQLite.
"""

import json
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.config import DATASET_DIR
from backend.database import get_db
from backend.models import AnalysisSession, CommentPrediction, ExperimentRun

router = APIRouter(prefix="/api", tags=["Experiment Registry & Sessions"])
STATS_RESULT_PATH = DATASET_DIR / "statistical_significance_results.json"


@router.get("/experiments")
def list_experiment_runs(
    model_key: Optional[str] = Query(default=None, description="Filter kode model: lexicon | naive_bayes | svm | indobert"),
    run_type: Optional[str] = Query(default=None, description="Filter tipe: baseline_gold | hyperparameter_tuning | ablation_study | hitl_retrain"),
    db: Session = Depends(get_db),
):
    """Mengambil seluruh daftar log eksperimen dari Experiment Registry."""
    query = db.query(ExperimentRun)
    if model_key:
        query = query.filter(ExperimentRun.model_key == model_key.lower().strip())
    if run_type:
        query = query.filter(ExperimentRun.run_type == run_type.lower().strip())

    runs = query.order_by(ExperimentRun.id.desc()).all()
    return {
        "status": "success",
        "count": len(runs),
        "experiments": [r.to_dict() for r in runs],
    }


@router.get("/experiments/{run_code}")
def get_experiment_detail(run_code: str, db: Session = Depends(get_db)):
    """Mengambil detail lengkap satu eksperimen termasuk Confusion Matrix 4x4 & hyperparameter."""
    exp = db.query(ExperimentRun).filter(ExperimentRun.run_code == run_code.strip()).first()
    if exp is None:
        raise HTTPException(status_code=404, detail=f"Eksperimen '{run_code}' tidak ditemukan.")
    return {
        "status": "success",
        "experiment": exp.to_dict(),
    }


@router.get("/statistical-tests")
def get_statistical_tests():
    """
    Mengembalikan hasil uji signifikansi statistik berpasangan McNemar's Test,
    Ablation Study, dan ringkasan Hyperparameter Tuning pada 2.000 Gold Standard Test Set.
    """
    if not STATS_RESULT_PATH.exists():
        return {
            "status": "pending",
            "message": "Hasil uji statistik belum dibuat. Jalankan scripts/run_scientific_experiments.py.",
            "data": {"mcnemar_pairwise_tests": [], "ablation_study": [], "hyperparameter_tuning": []},
        }
    with open(STATS_RESULT_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    return {
        "status": "success",
        "data": data,
    }


@router.get("/sessions")
def list_analysis_sessions(
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Mengambil daftar riwayat sesi analisis batch terbaru yang tersimpan di basis data."""
    sessions = (
        db.query(AnalysisSession)
        .order_by(AnalysisSession.id.desc())
        .limit(limit)
        .all()
    )
    return {
        "status": "success",
        "count": len(sessions),
        "sessions": [s.to_dict() for s in sessions],
    }


@router.get("/sessions/{session_uid}")
def get_analysis_session_detail(
    session_uid: str,
    sort_by: str = Query(default="default", description="'default' atau 'active_learning'"),
    db: Session = Depends(get_db),
):
    """Mengambil detail satu sesi analisis beserta hasil prediksi komentarnya."""
    sess = db.query(AnalysisSession).filter(AnalysisSession.session_uid == session_uid.strip()).first()
    if sess is None:
        raise HTTPException(status_code=404, detail=f"Sesi analisis '{session_uid}' tidak ditemukan.")

    preds = db.query(CommentPrediction).filter(CommentPrediction.session_id == sess.id).all()
    pred_list = [p.to_dict() for p in preds]
    if sort_by == "active_learning":
        pred_list.sort(
            key=lambda x: (x["disagreement_score"] * 0.6 + x["uncertainty_score"] * 0.4),
            reverse=True,
        )

    return {
        "status": "success",
        "session": sess.to_dict(),
        "predictions": pred_list,
    }
