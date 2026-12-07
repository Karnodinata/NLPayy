"""
Feedback Service (Human-in-the-Loop & Active Learning Queue).
Menyimpan koreksi label ke basis data relasional (tabel hitl_reviews) sebagai sumber utama,
menyinkronkan cadangan ke Dataset/feedback_dataset.csv, dan mendukung pengurutan Active Learning
berdasarkan skor ketidakpastian (uncertainty) serta ketidaksepakatan antar-model (disagreement).
"""

import csv
from datetime import datetime, timezone
from typing import Any, Dict, List

from backend.config import FEEDBACK_DATASET_PATH
from backend.database import SessionLocal
from backend.models import HitlReview

CSV_HEADERS = [
    "id",
    "timestamp",
    "comment_id",
    "raw_text",
    "previous_intent",
    "corrected_intent",
    "notes",
    "status",
]


def _sync_db_to_csv() -> None:
    """Menyinkronkan isi tabel hitl_reviews ke berkas CSV untuk kompatibilitas skrip offline."""
    db = SessionLocal()
    try:
        rows = db.query(HitlReview).order_by(HitlReview.id.asc()).all()
        FEEDBACK_DATASET_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(FEEDBACK_DATASET_PATH, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(CSV_HEADERS)
            for r in rows:
                ts = r.created_at.strftime("%Y-%m-%d %H:%M:%S") if r.created_at else ""
                writer.writerow([
                    r.feedback_code,
                    ts,
                    r.comment_id,
                    r.raw_text,
                    r.previous_intent,
                    r.corrected_intent,
                    r.notes or "",
                    r.status,
                ])
    finally:
        db.close()


def save_user_feedback(feedback_data: Dict[str, Any], submitted_by: str = "analyst") -> Dict[str, Any]:
    """Menyimpan koreksi label pengguna ke tabel hitl_reviews beserta skor Active Learning."""
    db = SessionLocal()
    try:
        last = db.query(HitlReview).order_by(HitlReview.id.desc()).first()
        next_num = (last.id + 1) if last else 1
        fb_code = f"FB-{next_num:04d}"
        while db.query(HitlReview).filter(HitlReview.feedback_code == fb_code).first() is not None:
            next_num += 1
            fb_code = f"FB-{next_num:04d}"

        entry = HitlReview(
            feedback_code=fb_code,
            prediction_id=feedback_data.get("prediction_id"),
            comment_id=str(feedback_data.get("comment_id") or "#UNKNOWN").strip(),
            raw_text=str(feedback_data.get("raw_text") or "").strip(),
            previous_intent=str(feedback_data.get("previous_intent") or "complaint").lower().strip(),
            corrected_intent=str(feedback_data.get("corrected_intent") or "complaint").lower().strip(),
            uncertainty_score=float(feedback_data.get("uncertainty_score") or 0.0),
            disagreement_score=float(feedback_data.get("disagreement_score") or 0.0),
            notes=str(feedback_data.get("notes") or "Koreksi pengguna via Dashboard Analytics").strip(),
            status="pending",
            submitted_by=submitted_by,
        )
        db.add(entry)
        db.commit()
        db.refresh(entry)
        result = entry.to_dict()
    finally:
        db.close()

    _sync_db_to_csv()
    return result


def get_feedback_queue(status_filter: str = "pending", sort_by: str = "priority") -> List[Dict[str, Any]]:
    """
    Mengambil daftar antrean feedback HITL dari basis data.
    sort_by='priority' mengurutkan berdasarkan skor Active Learning (ketidaksepakatan + ketidakpastian).
    """
    db = SessionLocal()
    try:
        query = db.query(HitlReview)
        if status_filter and status_filter != "all":
            query = query.filter(HitlReview.status == status_filter.lower())

        items = [r.to_dict() for r in query.order_by(HitlReview.id.desc()).all()]
        if sort_by == "priority":
            items.sort(
                key=lambda x: (
                    round(x.get("disagreement_score", 0.0) * 0.6 + x.get("uncertainty_score", 0.0) * 0.4, 4),
                    x.get("db_id", 0),
                ),
                reverse=True,
            )
        return items
    finally:
        db.close()


def verify_feedback(feedback_id: str, new_status: str, reviewed_by: str = "admin") -> bool:
    """Menyetujui ('approved') atau menolak ('rejected') satu entri koreksi HITL."""
    db = SessionLocal()
    found = False
    try:
        row = db.query(HitlReview).filter(HitlReview.feedback_code == feedback_id).first()
        if row is not None:
            row.status = new_status.lower()
            row.reviewed_by = reviewed_by
            row.reviewed_at = datetime.now(timezone.utc)
            db.commit()
            found = True
    finally:
        db.close()

    if found:
        _sync_db_to_csv()
    return found


def verify_feedback_batch(feedback_ids: List[str], new_status: str, reviewed_by: str = "admin") -> int:
    """Menyetujui atau menolak sejumlah entri koreksi HITL sekaligus (Bulk Action)."""
    if not feedback_ids:
        return 0

    db = SessionLocal()
    updated = 0
    try:
        now = datetime.now(timezone.utc)
        rows = db.query(HitlReview).filter(HitlReview.feedback_code.in_(feedback_ids)).all()
        for row in rows:
            row.status = new_status.lower()
            row.reviewed_by = reviewed_by
            row.reviewed_at = now
            updated += 1
        if updated > 0:
            db.commit()
    finally:
        db.close()

    if updated > 0:
        _sync_db_to_csv()
    return updated
