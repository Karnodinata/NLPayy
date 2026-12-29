"""
Service: YouTube Comment Scraping Engine (FR-01)
Modul ekstraksi komentar publik dari video YouTube berbahasa Indonesia (kebijakan pemerintah, politik, dan multi-domain).
Prinsip Integritas Data Akademik:
- 100% DATA ASLI (ZERO DUMMY DATA).
- Menghubungkan langsung ke endpoint publik YouTube tanpa perlu login / session ID.
- Menarik komentar publik riil secara instan dan stabil.
"""

import re
import time
import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger("nlpayy.scraper")


def extract_youtube_video_id(url: str) -> Optional[str]:
    """
    Ekstrak 11-karakter video ID dari beragam format URL YouTube:
    - https://www.youtube.com/watch?v=iOkbJtPkCB4
    - https://youtu.be/iOkbJtPkCB4
    - https://www.youtube.com/shorts/iOkbJtPkCB4
    - https://www.youtube.com/live/iOkbJtPkCB4
    - iOkbJtPkCB4 (bare ID)
    """
    if not url:
        return None
    
    clean_url = url.strip()
    
    # 1. Format /watch?v=ID
    match_watch = re.search(r"[?&]v=([A-Za-z0-9_-]{11})", clean_url)
    if match_watch:
        return match_watch.group(1)
        
    # 2. Format youtu.be/ID atau /shorts/ID atau /live/ID
    match_short = re.search(r"(?:youtu\.be/|/shorts/|/live/|/embed/)([A-Za-z0-9_-]{11})", clean_url)
    if match_short:
        return match_short.group(1)
        
    # 3. Bare 11-char ID
    if len(clean_url) == 11 and re.match(r"^[A-Za-z0-9_-]{11}$", clean_url):
        return clean_url
        
    return None


def scrape_youtube_comments(
    video_url: str,
    max_comments: int = 100,
    sort_by: str = "top"
) -> Dict[str, Any]:
    """
    Menjalankan ekstraksi komentar publik dari video YouTube berbahasa Indonesia.
    100% Data Riil: Bebas login wall dan stabil.
    Dukungan Sort Order:
    - 'top' / 'popular' : Komentar unggulan/teratas dengan reaksi dan interaksi tertinggi (default).
    - 'newest' / 'recent': Komentar terbaru secara kronologis.
    """
    video_id = extract_youtube_video_id(video_url)
    if not video_id:
        return {
            "status": "error",
            "error_type": "INVALID_URL",
            "platform": "youtube",
            "message": "Format URL YouTube tidak valid. Harap gunakan format https://www.youtube.com/watch?v=... atau https://youtu.be/...",
            "total_extracted": 0,
            "comments": [],
            "items": []
        }

    canonical_url = f"https://www.youtube.com/watch?v={video_id}"
    logger.info(f"[Scraper] Menarik komentar YouTube untuk Video ID: {video_id} (Sort: {sort_by}, Target: {max_comments} komentar)...")

    try:
        from youtube_comment_downloader import YoutubeCommentDownloader, SORT_BY_POPULAR, SORT_BY_RECENT

        # Tentukan sort_by mode: 0 = popular (teratas), 1 = recent (terbaru)
        if str(sort_by).lower() in ["newest", "recent", "1", "terbaru"]:
            sort_mode = SORT_BY_RECENT
            sort_label = "Terbaru (Newest)"
        else:
            sort_mode = SORT_BY_POPULAR
            sort_label = "Teratas (Top/Unggulan)"

        live_items = []
        if max_comments is not None and int(max_comments) <= 0:
            safety_limit = 50000
        else:
            safety_limit = min(max(int(max_comments or 100), 1), 50000)
        last_error = None

        # Retry otomatis hingga 3x untuk mengantisipasi throttle / halaman HTML kosong sementara dari YouTube
        for attempt in range(1, 4):
            live_items = []
            count = 0
            try:
                downloader = YoutubeCommentDownloader()
                raw_generator = downloader.get_comments_from_url(
                    canonical_url,
                    sort_by=sort_mode,
                    sleep=0.2,
                )

                for c in raw_generator:
                    text = (c.get("text") or "").strip()
                    # Filter noise awal: skip komentar < 10 karakter
                    if len(text) < 10:
                        continue

                    # Batasi maksimal 500 karakter per komentar
                    if len(text) > 500:
                        text = text[:500]

                    live_items.append({
                        "comment_id": c.get("cid") or f"YT-{video_id}-{count+1:04d}",
                        "raw_text": text,
                        "username": c.get("author") or f"@user_{count+1}",
                        "timestamp": c.get("time") or str(datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
                        "likes": c.get("votes") or 0,
                        "source": "youtube_live",
                        "channel": c.get("channel") or "YouTube"
                    })
                    count += 1
                    if count >= safety_limit:
                        break

                # Berhasil menarik data (atau video memang tidak punya komentar tanpa exception)
                last_error = None
                break

            except (json.JSONDecodeError, ValueError, Exception) as exc:
                last_error = exc
                # Jika sudah sempat menarik komentar sebelum halaman lanjutan kena throttle, pertahankan hasilnya!
                if len(live_items) > 0:
                    logger.warning(
                        f"[Scraper] Paginasi YouTube terhenti pada attempt {attempt} ({type(exc).__name__}), "
                        f"mempertahankan {len(live_items)} komentar yang sudah berhasil ditarik."
                    )
                    last_error = None
                    break

                logger.warning(
                    f"[Scraper] Attempt {attempt}/3 gagal untuk [{video_id}]: {type(exc).__name__}: {exc}"
                )
                if attempt < 3:
                    time.sleep(1.5 * attempt)

        if last_error is not None and not live_items:
            if isinstance(last_error, json.JSONDecodeError) or "Expecting value" in str(last_error):
                friendly_msg = (
                    f"YouTube sementara membatasi/mengembalikan respons kosong untuk video [{video_id}] "
                    "(kemungkinan rate-limit sementara, video privat/dibatasi usia, atau live chat). "
                    "Silakan tunggu 5-10 detik lalu coba lagi, atau pastikan video publik dan kolom komentar aktif."
                )
            else:
                friendly_msg = f"Gagal mengekstrak komentar dari YouTube: {str(last_error)}"
            return {
                "status": "error",
                "error_type": type(last_error).__name__,
                "platform": "youtube",
                "video_id": video_id,
                "total_extracted": 0,
                "comments": [],
                "items": [],
                "message": friendly_msg
            }

        if not live_items:
            return {
                "status": "error",
                "error_type": "NO_COMMENTS_FOUND",
                "platform": "youtube",
                "video_id": video_id,
                "sort_order": sort_label,
                "total_extracted": 0,
                "comments": [],
                "items": [],
                "message": f"Tidak ada komentar publik yang ditemukan pada video YouTube [{video_id}]. Pastikan kolom komentar diaktifkan oleh pengunggah."
            }

        return {
            "status": "success",
            "mode": "live",
            "platform": "youtube",
            "channel": live_items[0].get("channel") if live_items else "YouTube",
            "source": canonical_url,
            "video_id": video_id,
            "sort_order": sort_label,
            "total_extracted": len(live_items),
            "comments": [item["raw_text"] for item in live_items],
            "items": live_items,
            "message": f"Berhasil menarik {len(live_items)} komentar publik ({sort_label}) dari video YouTube [{video_id}]."
        }

    except Exception as e:
        logger.error(f"[Scraper] Gagal mengekstrak komentar YouTube: {e}")
        return {
            "status": "error",
            "error_type": type(e).__name__,
            "platform": "youtube",
            "video_id": video_id,
            "total_extracted": 0,
            "comments": [],
            "items": [],
            "message": f"Gagal mengekstrak komentar dari YouTube: {str(e)}"
        }
