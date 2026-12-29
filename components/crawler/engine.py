"""
YouTubeCrawlerComponent — Komponen Crawler Publik Independen.
Tugas tunggal: menarik komentar riil dari URL YouTube menjadi payload JSON terstruktur
tanpa menyentuh UI, basis data, maupun model NLP.
"""

import sys
from pathlib import Path
from typing import Any, Dict

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from backend.services.scrape_service import (
    extract_youtube_video_id,
    scrape_youtube_comments,
)


class YouTubeCrawlerComponent:
    """Wrapper komponen crawler mandiri yang bisa dipanggil lewat CLI, worker, atau SDK."""

    @staticmethod
    def parse_video_id(url: str):
        return extract_youtube_video_id(url)

    @staticmethod
    def crawl(
        video_url: str,
        max_comments: int = 100,
        sort_by: str = "top",
    ) -> Dict[str, Any]:
        return scrape_youtube_comments(
            video_url=video_url,
            max_comments=max_comments,
            sort_by=sort_by,
        )
