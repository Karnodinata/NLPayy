"""
Router: Background Jobs (Anti-Lost-Progress Scraping & Multi-Model Analysis)
Menyediakan endpoint asinkron agar proses penarikan komentar YouTube dan klasifikasi
NLP tetap berjalan di server meskipun pengguna berpindah halaman atau memuat ulang tab.
"""

from fastapi import APIRouter, Depends, HTTPException, Query

from backend.auth import get_current_user, require_roles
from backend.models import User
from backend.routers.classify import AnalyzeJobRequest, MAX_CSV_BYTES
from backend.routers.scrape import ScrapeRequest
from backend.services.job_service import (
    get_job,
    list_recent_jobs,
    start_analyze_job,
    start_scrape_job,
)

router = APIRouter(prefix="/api/jobs", tags=["Background Jobs"])


@router.post("/scrape")
def enqueue_scrape_job(
    payload: ScrapeRequest,
    current_user: User = Depends(require_roles("admin", "analyst")),
):
    """Mulai penarikan komentar YouTube di latar belakang dan kembalikan job_id untuk polling."""
    target_url = (payload.video_url or payload.post_url or "").strip()
    if not target_url:
        raise HTTPException(
            status_code=422,
            detail="Harap masukkan URL video YouTube yang valid (format: https://www.youtube.com/watch?v=... atau https://youtu.be/...)",
        )

    scrape_limit = payload.max_comments if payload.max_comments is not None else 100
    sort_by_order = payload.sort_by or "top"
    job = start_scrape_job(
        video_url=target_url,
        max_comments=scrape_limit,
        sort_by=sort_by_order,
        created_by=current_user.username,
    )
    return {
        "status": "queued",
        "job_id": job["job_id"],
        "job": job,
    }


@router.post("/analyze")
def enqueue_analyze_job(
    payload: AnalyzeJobRequest,
    current_user: User = Depends(require_roles("admin", "analyst")),
):
    """Mulai batch analisis NLP di latar belakang dan kembalikan job_id untuk polling."""
    if payload.csv_data and len(payload.csv_data.encode("utf-8")) > MAX_CSV_BYTES:
        raise HTTPException(
            status_code=413,
            detail="Ukuran berkas CSV melebihi batas maksimal 5 MB.",
        )

    has_csv = bool(payload.csv_data and len(payload.csv_data.strip()) > 5)
    has_scraped = bool(payload.scraped_items and len(payload.scraped_items) > 0)
    has_url = bool((payload.video_url or payload.post_url or "").strip())
    if not (has_csv or has_scraped or has_url):
        raise HTTPException(
            status_code=400,
            detail="Tidak ada data komentar yang dapat dianalisis. Harap unggah file CSV atau berikan tautan video YouTube yang valid.",
        )

    job = start_analyze_job(payload=payload, created_by=current_user.username)
    return {
        "status": "queued",
        "job_id": job["job_id"],
        "job": job,
    }


@router.get("")
def get_recent_jobs(
    limit: int = Query(default=10, ge=1, le=50),
    _user: User = Depends(get_current_user),
):
    """Daftar ringkas background job terbaru (untuk indikator status di seluruh halaman)."""
    jobs = list_recent_jobs(limit=limit)
    return {
        "status": "success",
        "count": len(jobs),
        "jobs": jobs,
    }


@router.get("/{job_id}")
def get_job_detail(
    job_id: str,
    include_result: bool = Query(default=True),
    _user: User = Depends(get_current_user),
):
    """Ambil status dan hasil dari satu background job berdasarkan job_id."""
    job = get_job(job_id=job_id, include_result=include_result)
    if not job:
        raise HTTPException(
            status_code=404,
            detail=f"Background job '{job_id}' tidak ditemukan atau sudah kedaluwarsa.",
        )
    return {
        "status": "success",
        "job": job,
    }
