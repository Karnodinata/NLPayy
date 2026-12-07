"""
Skema Model Relasional NLPayy (6 Tabel Utama):
1. users                — Akun pengguna & kontrol akses 3 peran RBAC (admin, analyst, viewer)
2. analysis_sessions    — Riwayat sesi ekstraksi/unggah komentar & konfigurasi analisis
3. comment_predictions  — Hasil klasifikasi multi-model, skor ketidakpastian, & token XAI
4. hitl_reviews         — Antrean & histori verifikasi koreksi label Human-in-the-Loop
5. experiment_runs      — Experiment Registry (hyperparameter, metrik, Confusion Matrix)
6. lexicon_terms        — Kamus normalisasi slang & bobot kata sentimen dinamis
"""

import json
from datetime import datetime, timezone
from typing import Any, Dict
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from backend.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _loads_safe(raw: str | None, default: Any) -> Any:
    if not raw:
        return default
    try:
        return json.loads(raw)
    except Exception:
        return default


class User(Base):
    """Tabel pengguna untuk autentikasi JWT dan otorisasi RBAC 3 peran."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(64), unique=True, nullable=False, index=True)
    full_name = Column(String(120), nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(24), nullable=False, default="viewer", index=True)  # admin | analyst | viewer
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "username": self.username,
            "full_name": self.full_name,
            "role": self.role,
            "is_active": self.is_active,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S") if self.created_at else None,
        }


class AnalysisSession(Base):
    """Tabel riwayat sesi analisis batch (YouTube URL scraping maupun unggah CSV)."""

    __tablename__ = "analysis_sessions"

    id = Column(Integer, primary_key=True, index=True)
    session_uid = Column(String(40), unique=True, nullable=False, index=True)
    source_type = Column(String(32), nullable=False, default="csv_upload")
    source_ref = Column(String(512), nullable=True)
    models_used_json = Column(Text, nullable=False, default="[]")
    active_model = Column(String(32), nullable=False, default="indobert")
    total_analyzed = Column(Integer, nullable=False, default=0)
    skipped_noise_count = Column(Integer, nullable=False, default=0)
    created_by = Column(String(64), nullable=False, default="guest")
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)

    predictions = relationship(
        "CommentPrediction",
        back_populates="session",
        cascade="all, delete-orphan",
    )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "session_uid": self.session_uid,
            "source_type": self.source_type,
            "source_ref": self.source_ref or "-",
            "models_used": _loads_safe(self.models_used_json, []),
            "active_model": self.active_model,
            "total_analyzed": self.total_analyzed,
            "skipped_noise_count": self.skipped_noise_count,
            "created_by": self.created_by,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S") if self.created_at else None,
        }


class CommentPrediction(Base):
    """Tabel hasil prediksi per komentar beserta skor ketidakpastian (Active Learning) & XAI."""

    __tablename__ = "comment_predictions"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("analysis_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    comment_code = Column(String(32), nullable=False)
    username = Column(String(120), nullable=False, default="@anon")
    raw_text = Column(Text, nullable=False)
    consensus_intent = Column(String(32), nullable=False, index=True)
    is_sarcasm = Column(Boolean, nullable=False, default=False)
    uncertainty_score = Column(Float, nullable=False, default=0.0, index=True)
    disagreement_score = Column(Float, nullable=False, default=0.0, index=True)
    predictions_json = Column(Text, nullable=False, default="{}")
    xai_tokens_json = Column(Text, nullable=False, default="{}")
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)

    session = relationship("AnalysisSession", back_populates="predictions")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "session_id": self.session_id,
            "comment_code": self.comment_code,
            "username": self.username,
            "raw_text": self.raw_text,
            "consensus_intent": self.consensus_intent,
            "is_sarcasm": self.is_sarcasm,
            "uncertainty_score": round(float(self.uncertainty_score or 0.0), 4),
            "disagreement_score": round(float(self.disagreement_score or 0.0), 4),
            "predictions": _loads_safe(self.predictions_json, {}),
            "xai_tokens": _loads_safe(self.xai_tokens_json, {}),
        }


class HitlReview(Base):
    """Tabel antrean koreksi dan verifikasi Human-in-the-Loop (HITL) dengan dukungan Active Learning."""

    __tablename__ = "hitl_reviews"

    id = Column(Integer, primary_key=True, index=True)
    feedback_code = Column(String(32), unique=True, nullable=False, index=True)
    prediction_id = Column(Integer, ForeignKey("comment_predictions.id", ondelete="SET NULL"), nullable=True)
    comment_id = Column(String(64), nullable=False, default="#UNKNOWN")
    raw_text = Column(Text, nullable=False)
    previous_intent = Column(String(32), nullable=False)
    corrected_intent = Column(String(32), nullable=False)
    uncertainty_score = Column(Float, nullable=False, default=0.0, index=True)
    disagreement_score = Column(Float, nullable=False, default=0.0, index=True)
    notes = Column(Text, nullable=True, default="")
    status = Column(String(24), nullable=False, default="pending", index=True)  # pending | approved | rejected
    submitted_by = Column(String(64), nullable=False, default="analyst")
    reviewed_by = Column(String(64), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.feedback_code,
            "db_id": self.id,
            "timestamp": self.created_at.strftime("%Y-%m-%d %H:%M:%S") if self.created_at else "",
            "comment_id": self.comment_id,
            "raw_text": self.raw_text,
            "previous_intent": self.previous_intent,
            "corrected_intent": self.corrected_intent,
            "uncertainty_score": round(float(self.uncertainty_score or 0.0), 4),
            "disagreement_score": round(float(self.disagreement_score or 0.0), 4),
            "notes": self.notes or "",
            "status": self.status,
            "submitted_by": self.submitted_by,
            "reviewed_by": self.reviewed_by,
            "reviewed_at": self.reviewed_at.strftime("%Y-%m-%d %H:%M:%S") if self.reviewed_at else None,
        }


class ExperimentRun(Base):
    """Tabel Experiment Registry untuk menyimpan log pelatihan, tuning, ablation, & Confusion Matrix."""

    __tablename__ = "experiment_runs"

    id = Column(Integer, primary_key=True, index=True)
    run_code = Column(String(40), unique=True, nullable=False, index=True)
    model_key = Column(String(32), nullable=False, index=True)
    model_name = Column(String(120), nullable=False)
    paradigm = Column(String(160), nullable=True)
    run_type = Column(String(40), nullable=False, default="baseline_gold", index=True)
    dataset_name = Column(String(160), nullable=False, default="gold_standard_testset_2000")
    train_size = Column(Integer, nullable=False, default=11744)
    test_size = Column(Integer, nullable=False, default=2000)
    hyperparameters_json = Column(Text, nullable=False, default="{}")
    accuracy = Column(Float, nullable=False, default=0.0)
    precision_macro = Column(Float, nullable=False, default=0.0)
    recall_macro = Column(Float, nullable=False, default=0.0)
    macro_f1 = Column(Float, nullable=False, default=0.0)
    cohen_kappa = Column(Float, nullable=False, default=0.0)
    latency_ms = Column(Float, nullable=False, default=0.0)
    ram_mb = Column(Float, nullable=False, default=0.0)
    vram_mb = Column(Float, nullable=False, default=0.0)
    device = Column(String(64), nullable=False, default="CPU")
    confusion_matrix_json = Column(Text, nullable=False, default="[]")
    per_class_metrics_json = Column(Text, nullable=False, default="{}")
    notes = Column(Text, nullable=True, default="")
    triggered_by = Column(String(64), nullable=False, default="system_seed")
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "run_code": self.run_code,
            "model_key": self.model_key,
            "model_name": self.model_name,
            "paradigm": self.paradigm or "",
            "run_type": self.run_type,
            "dataset_name": self.dataset_name,
            "train_size": self.train_size,
            "test_size": self.test_size,
            "hyperparameters": _loads_safe(self.hyperparameters_json, {}),
            "accuracy": round(float(self.accuracy or 0.0), 2),
            "precision_macro": round(float(self.precision_macro or 0.0), 2),
            "recall_macro": round(float(self.recall_macro or 0.0), 2),
            "macro_f1": round(float(self.macro_f1 or 0.0), 2),
            "cohen_kappa": round(float(self.cohen_kappa or 0.0), 4),
            "latency_ms": round(float(self.latency_ms or 0.0), 2),
            "ram_mb": round(float(self.ram_mb or 0.0), 2),
            "vram_mb": round(float(self.vram_mb or 0.0), 2),
            "device": self.device,
            "confusion_matrix": _loads_safe(self.confusion_matrix_json, []),
            "per_class_metrics": _loads_safe(self.per_class_metrics_json, {}),
            "notes": self.notes or "",
            "triggered_by": self.triggered_by,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S") if self.created_at else None,
        }


class LexiconTerm(Base):
    """Tabel kamus leksikon dinamis (pemetaan kata slang dan bobot sentimen/intensi)."""

    __tablename__ = "lexicon_terms"
    __table_args__ = (
        UniqueConstraint("term_type", "term_key", name="uq_lexicon_type_key"),
    )

    id = Column(Integer, primary_key=True, index=True)
    term_type = Column(String(24), nullable=False, index=True)  # slang | sentiment
    term_key = Column(String(120), nullable=False, index=True)
    formal_target = Column(String(160), nullable=True)
    intent = Column(String(32), nullable=True)
    weight = Column(Float, nullable=True)
    updated_by = Column(String(64), nullable=False, default="system")
    updated_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow, onupdate=_utcnow)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "term_type": self.term_type,
            "term_key": self.term_key,
            "formal_target": self.formal_target,
            "intent": self.intent,
            "weight": self.weight,
            "updated_by": self.updated_by,
            "updated_at": self.updated_at.strftime("%Y-%m-%d %H:%M:%S") if self.updated_at else None,
        }
