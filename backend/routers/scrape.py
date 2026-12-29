"""
Router: Social Media Ingestion / Scraping (FR-01)
Mengekstrak komentar publik langsung dari video YouTube (kebijakan publik, politik, dan multi-domain).
100% Data Riil: Cepat, stabil, dan bebas login wall.
"""

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from typing import Optional

from backend.auth import require_roles
from backend.models import User
from backend.services.scrape_service import scrape_youtube_comments

router = APIRouter(prefix="/api", tags=["Scraping Ingestion"])


class ScrapeRequest(BaseModel):
    video_url: Optional[str] = Field(default=None, description="URL video/shorts YouTube publik")
    post_url: Optional[str] = Field(default=None, description="Alias URL untuk kompatibilitas frontend")
    max_comments: Optional[int] = Field(default=100, ge=0, le=50000, description="Maksimum komentar yang diambil (0 = seluruh komentar tersedia, maks 50.000)")
    sort_by: Optional[str] = Field(default="top", description="Pilihan urutan komentar: 'top' (unggulan) atau 'newest' (terbaru)")


@router.post("/scrape")
def trigger_scrape(
    payload: ScrapeRequest,
    _user: User = Depends(require_roles("admin", "analyst")),
):
    """
    Ekstrak komentar publik dari video YouTube secara riil.
    Tanpa data dummy: Mengembalikan komentar asli dari penonton video YouTube publik.
    Mendukung opsi sort: Teratas ('top') vs Terbaru ('newest').
    """
    target_url = (payload.video_url or payload.post_url or "").strip()
    if not target_url:
        return {
            "status": "error",
            "error_type": "EMPTY_URL",
            "platform": "youtube",
            "message": "Harap masukkan URL video YouTube yang valid (format: https://www.youtube.com/watch?v=... atau https://youtu.be/...)",
            "total_extracted": 0,
            "comments": [],
            "items": []
        }

    scrape_limit = payload.max_comments if payload.max_comments is not None else 100
    sort_by_order = payload.sort_by or "top"
    result = scrape_youtube_comments(
        video_url=target_url,
        max_comments=scrape_limit,
        sort_by=sort_by_order
    )
    return result
