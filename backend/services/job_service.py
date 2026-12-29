"""
Background Job Service — Anti-Lost-Progress Worker Manager
Menjalankan tugas scraping YouTube dan batch analisis NLP di thread latar belakang
sehingga pengguna aman berpindah halaman atau memuat ulang browser tanpa membatalkan proses.
"""

import threading
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from fastapi import HTTPException

from backend.database import SessionLocal
from backend.services.scrape_service import scrape_youtube_comments

MAX_STORED_JOBS = 25

_JOBS: Dict[str, Dict[str, Any]] = {}
_JOBS_ORDER: List[str] = []
_JOBS_LOCK = threading.Lock()


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _format_http_detail(detail: Any) -> str:
    if isinstance(detail, dict):
        return str(detail.get("message") or detail.get("detail") or detail)
    if isinstance(detail, list):
        parts = []
        for item in detail:
            if isinstance(item, dict):
                parts.append(str(item.get("msg") or item.get("message") or item))
            else:
                parts.append(str(item))
        return "; ".join(parts)
    return str(detail)


def _prune_jobs_locked() -> None:
    """Batasi jumlah job di memori agar tidak membengkak akibat payload besar."""
    while len(_JOBS_ORDER) > MAX_STORED_JOBS:
        # Prioritaskan membuang job terlama yang sudah selesai/gagal
        drop_id = None
        for jid in _JOBS_ORDER:
            j = _JOBS.get(jid)
            if j and j.get("status") in ("completed", "failed"):
                drop_id = jid
                break
        if drop_id is None:
            drop_id = _JOBS_ORDER[0]
        _JOBS_ORDER.remove(drop_id)
        _JOBS.pop(drop_id, None)


def _snapshot_job(job: Dict[str, Any], include_result: bool = False) -> Dict[str, Any]:
    snap = {
        "job_id": job["job_id"],
        "job_type": job["job_type"],
        "status": job["status"],
        "created_by": job["created_by"],
        "created_at": job["created_at"],
        "updated_at": job["updated_at"],
        "finished_at": job["finished_at"],
        "progress_msg": job["progress_msg"],
        "meta": dict(job.get("meta") or {}),
        "error": job["error"],
    }
    if include_result:
        snap["result"] = job.get("result")
    return snap


def _update_job(job_id: str, **fields: Any) -> None:
    with _JOBS_LOCK:
        job = _JOBS.get(job_id)
        if not job:
            return
        meta_updates = fields.pop("meta_updates", None)
        for k, v in fields.items():
            job[k] = v
        if isinstance(meta_updates, dict):
            job.setdefault("meta", {}).update(meta_updates)
        job["updated_at"] = _utc_now_iso()


def _run_scrape_worker(job_id: str, video_url: str, max_comments: int, sort_by: str) -> None:
    try:
        res = scrape_youtube_comments(
            video_url=video_url,
            max_comments=max_comments,
            sort_by=sort_by,
        )
        now = _utc_now_iso()
        if res.get("status") == "error":
            err_msg = str(res.get("message") or "Gagal menarik komentar YouTube.")
            _update_job(
                job_id,
                status="failed",
                finished_at=now,
                progress_msg=err_msg,
                error=err_msg,
                result=res,
            )
            return

        total = int(res.get("total_extracted", len(res.get("items", []))))
        video_id = str(res.get("video_id") or "")
        msg = str(res.get("message") or f"Berhasil menarik {total} komentar YouTube.")
        _update_job(
            job_id,
            status="completed",
            finished_at=now,
            progress_msg=msg,
            error=None,
            result=res,
            meta_updates={
                "video_id": video_id,
                "total_extracted": total,
            },
        )
    except Exception as exc:
        err_msg = f"Terjadi kesalahan saat menarik komentar: {exc}"
        _update_job(
            job_id,
            status="failed",
            finished_at=_utc_now_iso(),
            progress_msg=err_msg,
            error=err_msg,
        )


def _run_analyze_worker(job_id: str, payload: Any, created_by: str) -> None:
    # Import lokal untuk mencegah circular import antara router classify dan job_service
    from backend.routers.classify import execute_analyze_pipeline

    db = SessionLocal()
    try:
        res = execute_analyze_pipeline(payload=payload, actor_username=created_by, db=db)
        total = int(res.get("total_analyzed", 0))
        session_uid = str(res.get("session_uid") or "")
        active_model = str(res.get("active_model") or "")
        models_used = list(res.get("models_used") or [])
        _update_job(
            job_id,
            status="completed",
            finished_at=_utc_now_iso(),
            progress_msg=f"Analisis selesai: {total} komentar tersimpan pada sesi {session_uid}.",
            error=None,
            result=res,
            meta_updates={
                "session_uid": session_uid,
                "total_analyzed": total,
                "active_model": active_model,
                "models": models_used,
            },
        )
    except HTTPException as http_exc:
        err_msg = _format_http_detail(http_exc.detail)
        _update_job(
            job_id,
            status="failed",
            finished_at=_utc_now_iso(),
            progress_msg=err_msg,
            error=err_msg,
        )
    except Exception as exc:
        err_msg = f"Gagal menjalankan pipeline analisis NLP: {exc}"
        _update_job(
            job_id,
            status="failed",
            finished_at=_utc_now_iso(),
            progress_msg=err_msg,
            error=err_msg,
        )
    finally:
        db.close()


def start_scrape_job(
    video_url: str,
    max_comments: int,
    sort_by: str,
    created_by: str,
) -> Dict[str, Any]:
    """Daftarkan & jalankan job scraping YouTube di background thread."""
    job_id = f"JOB-SCRAPE-{uuid.uuid4().hex[:8].upper()}"
    now = _utc_now_iso()
    limit_label = "seluruh komentar tersedia" if max_comments == 0 else f"maks {max_comments} komentar"
    job = {
        "job_id": job_id,
        "job_type": "scrape",
        "status": "running",
        "created_by": created_by,
        "created_at": now,
        "updated_at": now,
        "finished_at": None,
        "progress_msg": f"Menarik komentar YouTube ({limit_label}) di latar belakang...",
        "meta": {
            "video_url": video_url,
            "max_comments": max_comments,
            "sort_by": sort_by,
            "video_id": "",
            "total_extracted": 0,
        },
        "error": None,
        "result": None,
    }
    with _JOBS_LOCK:
        _JOBS[job_id] = job
        _JOBS_ORDER.append(job_id)
        _prune_jobs_locked()
        snap = _snapshot_job(job, include_result=False)

    worker = threading.Thread(
        target=_run_scrape_worker,
        args=(job_id, video_url, max_comments, sort_by),
        daemon=True,
        name=f"nlpayy-{job_id}",
    )
    worker.start()
    return snap


def start_analyze_job(payload: Any, created_by: str) -> Dict[str, Any]:
    """Daftarkan & jalankan job inferensi multi-model NLP di background thread."""
    job_id = f"JOB-ANALYZE-{uuid.uuid4().hex[:8].upper()}"
    now = _utc_now_iso()
    models = list(payload.models or ["indobert"])
    source_label = "Batch CSV"
    target_url = (payload.video_url or payload.post_url or "").strip()
    if payload.csv_data and len(payload.csv_data.strip()) > 5:
        source_label = "Batch CSV"
    elif target_url:
        source_label = target_url
    elif payload.scraped_items:
        source_label = f"YouTube ({len(payload.scraped_items)} komentar)"

    job = {
        "job_id": job_id,
        "job_type": "analyze",
        "status": "running",
        "created_by": created_by,
        "created_at": now,
        "updated_at": now,
        "finished_at": None,
        "progress_msg": f"Menjalankan klasifikasi NLP ({', '.join(models)}) di latar belakang...",
        "meta": {
            "models": models,
            "source": source_label,
            "limit": payload.limit,
            "session_uid": None,
            "total_analyzed": 0,
            "active_model": None,
        },
        "error": None,
        "result": None,
    }
    with _JOBS_LOCK:
        _JOBS[job_id] = job
        _JOBS_ORDER.append(job_id)
        _prune_jobs_locked()
        snap = _snapshot_job(job, include_result=False)

    worker = threading.Thread(
        target=_run_analyze_worker,
        args=(job_id, payload, created_by),
        daemon=True,
        name=f"nlpayy-{job_id}",
    )
    worker.start()
    return snap


def get_job(job_id: str, include_result: bool = True) -> Optional[Dict[str, Any]]:
    """Ambil status (dan opsional result lengkap) untuk satu background job."""
    with _JOBS_LOCK:
        job = _JOBS.get(job_id)
        if not job:
            return None
        return _snapshot_job(job, include_result=include_result)


def list_recent_jobs(limit: int = 10) -> List[Dict[str, Any]]:
    """Kembalikan daftar ringkas job terbaru (tanpa blob result besar)."""
    with _JOBS_LOCK:
        recent_ids = list(reversed(_JOBS_ORDER))[:limit]
        return [_snapshot_job(_JOBS[jid], include_result=False) for jid in recent_ids if jid in _JOBS]
