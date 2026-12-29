"""
Router: Klasifikasi Teks & Live Benchmark (FR-03, FR-05 s/d FR-08, FR-13)
Menyediakan endpoint RESTful untuk inferensi single teks, live benchmark 4 model, dan batch CSV analysis.
"""

import io
import csv
import json
import uuid
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any

from backend.auth import get_optional_user
from backend.database import get_db
from backend.models import AnalysisSession, CommentPrediction, User
from backend.services.model_service import (
    classify_text_single,
    classify_text_live_benchmark,
    classify_batch_texts,
    get_static_benchmark_matrix,
)
from backend.services.scrape_service import scrape_youtube_comments

router = APIRouter(prefix="/api", tags=["Classification & Benchmark"])

MIN_CHAR_LIMIT = 10
MAX_CHAR_LIMIT = 500
MAX_CSV_BYTES = 5 * 1024 * 1024


class ClassifyRequest(BaseModel):
    text: str = Field(..., description="Teks komentar media sosial", min_length=1)
    model: str = Field(
        default="all",
        description="Pilihan model: 'lexicon' | 'naive_bayes' | 'svm' | 'indobert' | 'all' (Live Benchmark)"
    )


class AnalyzeJobRequest(BaseModel):
    models: List[str] = Field(default=["indobert"], description="Daftar model yang diaktifkan")
    video_url: Optional[str] = Field(default=None, description="URL video/shorts YouTube")
    post_url: Optional[str] = Field(default=None, description="Alias URL YouTube untuk kompatibilitas frontend")
    csv_data: Optional[str] = Field(default=None, description="String CSV teks komentar mentah")
    scraped_items: Optional[List[Dict[str, Any]]] = Field(default=None, description="Hasil komentar yang sudah ditarik via /api/scrape agar tidak double-scraping")
    limit: Optional[int] = Field(default=100, ge=0, le=50000, description="Jumlah maksimal komentar yang diproses (0 = seluruh komentar tersedia, maks 50.000)")
    sort_by: Optional[str] = Field(default="top", description="Urutan scraping komentar: 'top' (unggulan) atau 'newest' (terbaru)")


@router.post("/classify")
def classify_text(payload: ClassifyRequest):
    """
    Endpoint inferensi teks tunggal (atau Live Benchmark jika model='all').
    """
    raw_text = payload.text.strip()
    if not raw_text:
        raise HTTPException(status_code=422, detail="Teks komentar tidak boleh kosong.")

    # Deteksi noise untuk teks di bawah batas minimal 10 karakter
    if len(raw_text) < MIN_CHAR_LIMIT:
        return {
            "status": "warning",
            "is_noise": True,
            "message": f"Teks komentar terlalu pendek (< {MIN_CHAR_LIMIT} karakter). Dikategorikan sebagai noise/spam.",
            "data": {
                "consensus_category": "noise",
                "raw_text": raw_text,
                "confidence": 0.0,
                "models": {}
            }
        }

    # Batasi maksimal 500 karakter
    if len(raw_text) > MAX_CHAR_LIMIT:
        raw_text = raw_text[:MAX_CHAR_LIMIT]

    if payload.model.lower() == "all":
        return {
            "status": "success",
            "mode": "live_benchmark",
            "data": classify_text_live_benchmark(raw_text),
        }
    else:
        result = classify_text_single(raw_text, payload.model)
        return {
            "status": "success",
            "mode": "single_model",
            "data": result,
        }


def execute_analyze_pipeline(
    payload: AnalyzeJobRequest,
    actor_username: str,
    db: Session,
) -> Dict[str, Any]:
    """
    Inti pipeline analisis batch NLP: menerima CSV / scraped_items / URL YouTube,
    melakukan filter noise (<10 karakter) & truncating (500 karakter), menjalankan
    inferensi multi-model, lalu menyimpan sesi & prediksi ke PostgreSQL/SQLite.
    Dapat dipanggil langsung dari POST /api/analyze maupun dari background job thread.
    """
    raw_texts = []
    raw_usernames = []

    # 1. Jika ada CSV data yang di-upload
    if payload.csv_data and len(payload.csv_data.strip()) > 5:
        if len(payload.csv_data.encode("utf-8")) > MAX_CSV_BYTES:
            raise HTTPException(
                status_code=413,
                detail="Ukuran berkas CSV melebihi batas maksimal 5 MB.",
            )
        f = io.StringIO(payload.csv_data.strip())
        reader = csv.reader(f)
        rows = list(reader)

        if rows:
            header = [h.lower().strip() for h in rows[0]]
            
            # Cari indeks kolom komentar yang cocok
            comment_col_idx = 0
            user_col_idx = None

            possible_comment_names = ["komentar_raw", "komentar", "komentar_bersih", "comment", "text", "full_text", "isi"]
            possible_user_names = ["username", "user", "author", "pengguna"]

            for idx, h in enumerate(header):
                if any(p in h for p in possible_comment_names):
                    comment_col_idx = idx
                    break
            
            for idx, h in enumerate(header):
                if any(u in h for u in possible_user_names):
                    user_col_idx = idx
                    break

            start_idx = 1 if len(rows) > 1 else 0
            for r in rows[start_idx:]:
                if not r:
                    continue
                if comment_col_idx < len(r):
                    txt = r[comment_col_idx].strip()
                    if txt:
                        raw_texts.append(txt)
                        uname = r[user_col_idx].strip() if (user_col_idx is not None and user_col_idx < len(r)) else f"@user_{len(raw_texts)}"
                        raw_usernames.append(uname)
                if payload.limit and payload.limit > 0 and len(raw_texts) >= payload.limit * 2:
                    # Ambil sedikit lebih banyak untuk mengantisipasi yang di-skip karena < 10 char
                    break

    # 1b. Jika ada hasil komentar yang sudah ditarik via /api/scrape (hindari double-scraping & throttle YouTube)
    scrape_meta = None
    if not raw_texts and payload.scraped_items:
        for idx, it in enumerate(payload.scraped_items):
            if isinstance(it, dict):
                txt = str(it.get("raw_text") or it.get("text") or "").strip()
                uname = str(it.get("username") or it.get("author") or f"@user_{idx+1}").strip()
            else:
                txt = str(it).strip()
                uname = f"@user_{idx+1}"
            if txt:
                raw_texts.append(txt)
                raw_usernames.append(uname)
        if raw_texts:
            target_url = (payload.video_url or payload.post_url or "").strip()
            scrape_meta = {
                "mode": "live_cached",
                "platform": "youtube",
                "source": target_url,
                "comments_count_total": len(raw_texts),
                "message": f"Menggunakan {len(raw_texts)} komentar asli hasil penarikan sebelumnya."
            }

    # 2. Jika tidak ada CSV maupun scraped_items, jalankan ekstraksi komentar riil dari video YouTube
    if not raw_texts:
        target_url = (payload.video_url or payload.post_url or "").strip()
        if target_url and len(target_url) > 5:
            scrape_res = scrape_youtube_comments(
                video_url=target_url,
                max_comments=payload.limit,
                sort_by=payload.sort_by or "top"
            )
            if scrape_res.get("status") == "error":
                raise HTTPException(
                    status_code=400,
                    detail={
                        "error_type": scrape_res.get("error_type", "SCRAPE_FAILED"),
                        "message": scrape_res.get("message")
                    }
                )

            raw_texts = scrape_res.get("comments", [])
            items = scrape_res.get("items", [])
            raw_usernames = [it.get("username", f"@user_{idx+1}") for idx, it in enumerate(items)]
            scrape_meta = {
                "mode": "live",
                "platform": "youtube",
                "source": target_url,
                "video_id": scrape_res.get("video_id", ""),
                "comments_count_total": len(raw_texts),
                "message": scrape_res.get("message", "")
            }

    # Jika sama sekali tidak ada input teks
    if not raw_texts:
        raise HTTPException(
            status_code=400,
            detail="Tidak ada data komentar yang dapat dianalisis. Harap unggah file CSV atau berikan tautan video YouTube yang valid."
        )

    # 3. FILTERING PANJANG KOMENTAR:
    # - Minimal < 10 karakter: Auto-skip / Noise
    # - Maksimal > 500 karakter: Truncate ke 500 karakter
    filtered_texts = []
    filtered_usernames = []
    skipped_noise_count = 0

    # Jika limit <= 0 (Seluruh Komentar), gunakan batas aman 50.000 bukan fallback ke 100
    if payload.limit is not None and payload.limit <= 0:
        target_limit = 50000
    else:
        target_limit = payload.limit or 100

    for txt, uname in zip(raw_texts, raw_usernames):
        clean_t = txt.strip()
        # Filter batas bawah (< 10 karakter auto skip)
        if len(clean_t) < MIN_CHAR_LIMIT:
            skipped_noise_count += 1
            continue
        
        # Filter batas atas (maksimal 500 karakter)
        if len(clean_t) > MAX_CHAR_LIMIT:
            clean_t = clean_t[:MAX_CHAR_LIMIT]

        filtered_texts.append(clean_t)
        filtered_usernames.append(uname)

        if len(filtered_texts) >= target_limit:
            break

    if not filtered_texts:
        raise HTTPException(
            status_code=400,
            detail=f"Semua komentar yang masuk terdeteksi sebagai noise/spam (< {MIN_CHAR_LIMIT} karakter). Harap gunakan dataset dengan komentar yang lebih substansial."
        )

    # 4. Jalankan inferensi batch pada teks yang telah difilter
    predictions = classify_batch_texts(
        texts=filtered_texts,
        selected_models=payload.models,
        primary_model=payload.models[0] if payload.models else "indobert"
    )

    # Tambahkan username dan metadata ke hasil
    for i, item in enumerate(predictions):
        if i < len(filtered_usernames):
            item["username"] = filtered_usernames[i]

    active_primary = "indobert" if payload.models and any("indobert" in m.lower() for m in payload.models) else (payload.models[0] if payload.models else "indobert")

    # 5. Simpan sesi analisis dan hasil prediksi komentar ke basis data relasional (PostgreSQL/SQLite)
    session_uid = f"SES-{uuid.uuid4().hex[:10].upper()}"
    source_type = "csv_upload"
    source_ref = "batch_csv"
    if scrape_meta:
        source_type = "youtube_cached" if scrape_meta.get("mode") == "live_cached" else "youtube_live"
        source_ref = str(scrape_meta.get("source") or "")[:500]

    try:
        db_sess = AnalysisSession(
            session_uid=session_uid,
            source_type=source_type,
            source_ref=source_ref,
            models_used_json=json.dumps(payload.models or [active_primary]),
            active_model=active_primary,
            total_analyzed=len(predictions),
            skipped_noise_count=skipped_noise_count,
            created_by=actor_username,
        )
        db.add(db_sess)
        db.flush()

        for item in predictions:
            db_pred = CommentPrediction(
                session_id=db_sess.id,
                comment_code=str(item.get("id", "#0000")),
                username=str(item.get("username", "@anon"))[:120],
                raw_text=str(item.get("raw_text", "")),
                consensus_intent=str(item.get("category", "complaint")),
                is_sarcasm=bool(item.get("is_sarcasm", False)),
                uncertainty_score=float(item.get("uncertainty_score", 0.0)),
                disagreement_score=float(item.get("disagreement_score", 0.0)),
                predictions_json=json.dumps(item.get("predictions", {}), ensure_ascii=False),
                xai_tokens_json=json.dumps(item.get("xai_by_model") or item.get("xai_tokens", []), ensure_ascii=False),
            )
            db.add(db_pred)
            db.flush()
            item["prediction_id"] = db_pred.id

        db.commit()
    except Exception as exc:
        db.rollback()
        print(f"[!] Peringatan penyimpanan sesi DB: {exc}")

    response_payload = {
        "status": "success",
        "session_uid": session_uid,
        "total_analyzed": len(predictions),
        "skipped_noise_count": skipped_noise_count,
        "char_limits": {
            "min_chars": MIN_CHAR_LIMIT,
            "max_chars": MAX_CHAR_LIMIT
        },
        "models_used": payload.models,
        "active_model": active_primary,
        "results": predictions,
    }
    if scrape_meta:
        response_payload["scrape_meta"] = scrape_meta

    return response_payload


@router.post("/analyze")
def analyze_pipeline(
    payload: AnalyzeJobRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    """
    Endpoint utama untuk Page 1 Ingestion:
    Menerima data CSV atau URL, menjalankan batch inference, memfilter komentar pendek (< 10 karakter)
    sebagai noise, membatasi panjang komentar maksimal 500 karakter, dan mengembalikan array
    komentar terprediksi untuk dirender di Page 2 Analytics.
    """
    actor_username = current_user.username if current_user else "guest"
    return execute_analyze_pipeline(payload=payload, actor_username=actor_username, db=db)


@router.get("/benchmark")
def get_benchmark():
    """
    Mengambil matriks evaluasi ilmiah komparasi 4 model pada Gold Standard Test Set (2.000 Data).
    """
    return {
        "status": "success",
        "benchmark_matrix": get_static_benchmark_matrix()
    }
