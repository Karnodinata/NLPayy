"""
Automated API, Relational DB, JWT Auth, 3-Role RBAC, XAI & Scientific Registry Test Suite for NLPayy.
Can be executed via `pytest --cov=backend` or directly (`py -3.11 tests/test_api.py`).
"""

import os
import sys
from pathlib import Path
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.config import INDOBERT_MODEL_DIR
from backend.main import app

HAS_INDOBERT_WEIGHTS = INDOBERT_MODEL_DIR.exists() and (
    any(INDOBERT_MODEL_DIR.glob("*.safetensors")) or any(INDOBERT_MODEL_DIR.glob("*.bin"))
)

client = TestClient(app)


def _login_as(username: str, password: str) -> str:
    res = client.post("/api/auth/login", json={"username": username, "password": password})
    assert res.status_code == 200, f"Login gagal untuk {username}: {res.text}"
    return res.json()["access_token"]


def _admin_headers() -> dict:
    tok = _login_as(
        os.getenv("NLPAYY_ADMIN_USER", "admin_nlpayy"),
        os.getenv("NLPAYY_ADMIN_PASSWORD", "fastapi_nlp_research_2025"),
    )
    return {"Authorization": f"Bearer {tok}"}


def test_health_check():
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "online"
    assert "gpu_accelerator" in data
    assert data["database"]["status"] == "connected"
    assert data["database"]["dialect"] in ("postgresql", "sqlite")


def test_benchmark_endpoint():
    res = client.get("/api/benchmark")
    assert res.status_code == 200
    bm = res.json()["benchmark_matrix"]
    assert bm["dataset_test_size"] == 2000
    for key in ["lexicon", "naive_bayes", "svm", "indobert"]:
        m = bm["models"][key]
        for field in ["accuracy", "precision_macro", "recall_macro", "macro_f1", "kappa", "latency_ms", "ram_mb"]:
            assert field in m


def test_dataset_download():
    res = client.get("/api/dataset/download")
    assert res.status_code == 200
    assert "gold_standard_testset_2000.csv" in res.headers.get("content-disposition", "")
    assert len(res.content) > 100_000


def test_classify_single_and_all():
    sample = "Keren banget harga beras melambung tinggi, makasih ya pak bikin rakyat puasa tiap hari!"
    for m_key in ["lexicon", "naive_bayes", "svm"]:
        r_single = client.post("/api/classify", json={"text": sample, "model": m_key})
        assert r_single.status_code == 200
        assert r_single.json()["mode"] == "single_model"

    res = client.post("/api/classify", json={"text": sample, "model": "all"})
    assert res.status_code == 200
    data = res.json()["data"]
    assert data["consensus_category"] == "complaint"
    assert set(data["models"].keys()) == {"lexicon", "naive_bayes", "svm", "indobert"}


def test_classify_boundary_and_validation():
    # Empty -> 422
    assert client.post("/api/classify", json={"text": "   ", "model": "lexicon"}).status_code == 422

    # Noise (< 10 chars) -> warning noise
    short_res = client.post("/api/classify", json={"text": "ok bang", "model": "lexicon"})
    assert short_res.status_code == 200
    assert short_res.json()["is_noise"] is True

    # Long (> 500 chars) -> truncated cleanly without error
    long_txt = "Kebijakan ekonomi publik harus dievaluasi secara transparan demi masyarakat luas. " * 10
    long_res = client.post("/api/classify", json={"text": long_txt, "model": "naive_bayes"})
    assert long_res.status_code == 200
    assert long_res.json()["status"] == "success"


def test_analyze_csv_cached_and_error_paths():
    csv_payload = (
        "username,komentar\n"
        "@warga1,Kebijakan subsidi tepat sasaran ini patut diapresiasi sangat membantu masyarakat kecil.\n"
        "@warga2,Kapan aturan baru efisiensi anggaran ini mulai berlaku secara resmi di daerah?\n"
        "@noise,ok\n"
    )
    res = client.post(
        "/api/analyze",
        json={"models": ["lexicon", "naive_bayes", "svm"], "csv_data": csv_payload, "limit": 10},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["total_analyzed"] == 2
    assert body["skipped_noise_count"] == 1
    assert "session_uid" in body

    # Mode live_cached (scraped_items)
    cached_res = client.post(
        "/api/analyze",
        json={
            "models": ["lexicon", "naive_bayes"],
            "video_url": "https://youtu.be/XVKUXi--rG8",
            "scraped_items": [
                {"username": "@netizen_a", "raw_text": "Sebaiknya pemerintah memperjelas sosialisasi aturan pajak baru ini."}
            ],
            "limit": 5,
        },
    )
    assert cached_res.status_code == 200
    assert cached_res.json()["scrape_meta"]["mode"] == "live_cached"

    # Negative paths: no input & all-noise input
    assert client.post("/api/analyze", json={"models": ["lexicon"]}).status_code == 400
    assert client.post("/api/analyze", json={"models": ["lexicon"], "csv_data": "komentar\nabc\nxyz\n"}).status_code == 400

    # Session list & detail + 404 check
    list_res = client.get("/api/sessions?limit=5")
    assert list_res.status_code == 200
    assert list_res.json()["count"] >= 1

    sess_res = client.get(f"/api/sessions/{body['session_uid']}?sort_by=active_learning")
    assert sess_res.status_code == 200
    assert len(sess_res.json()["predictions"]) == 2
    assert client.get("/api/sessions/SES-NOTFOUND999").status_code == 404


def test_scrape_validation_paths():
    # Tanpa token -> 401
    assert client.post("/api/scrape", json={"video_url": "https://youtu.be/XVKUXi--rG8"}).status_code == 401

    # Viewer -> 403
    viewer_tok = _login_as(
        os.getenv("NLPAYY_VIEWER_USER", "viewer_mitra"),
        os.getenv("NLPAYY_VIEWER_PASSWORD", "viewer_nlpayy_2026"),
    )
    assert client.post(
        "/api/scrape",
        json={"video_url": "https://youtu.be/XVKUXi--rG8"},
        headers={"Authorization": f"Bearer {viewer_tok}"},
    ).status_code == 403

    # Analyst / Admin -> lolos RBAC, cek batas max_comments & validasi URL
    analyst_tok = _login_as(
        os.getenv("NLPAYY_ANALYST_USER", "analis_ivosights"),
        os.getenv("NLPAYY_ANALYST_PASSWORD", "analyst_nlpayy_2026"),
    )
    analyst_hdr = {"Authorization": f"Bearer {analyst_tok}"}

    assert client.post(
        "/api/scrape",
        json={"video_url": "https://youtu.be/XVKUXi--rG8", "max_comments": 99999},
        headers=analyst_hdr,
    ).status_code == 422

    empty_res = client.post("/api/scrape", json={"video_url": "   "}, headers=analyst_hdr)
    assert empty_res.status_code == 200
    assert empty_res.json()["error_type"] == "EMPTY_URL"

    invalid_res = client.post(
        "/api/scrape",
        json={"video_url": "https://example.com/not-youtube"},
        headers=analyst_hdr,
    )
    assert invalid_res.status_code == 200
    assert invalid_res.json()["status"] == "error"


def test_html_pages_and_root_redirect():
    root_res = client.get("/", follow_redirects=False)
    assert root_res.status_code in (302, 307)
    for path in ["/login.html", "/ingestion.html", "/analytics.html", "/admin.html", "/debug.html"]:
        res = client.get(path)
        assert res.status_code == 200, f"Failed serving {path}"


def test_jwt_login_and_token_security():
    # Wrong password -> 401
    assert client.post("/api/auth/login", json={"username": "admin_nlpayy", "password": "wrong_password_123"}).status_code == 401

    # Tampered JWT -> 401
    assert client.get("/api/auth/me", headers={"Authorization": "Bearer tampered.jwt.token"}).status_code == 401

    accounts = [
        (os.getenv("NLPAYY_ADMIN_USER", "admin_nlpayy"), os.getenv("NLPAYY_ADMIN_PASSWORD", "fastapi_nlp_research_2025"), "admin"),
        (os.getenv("NLPAYY_ANALYST_USER", "analis_ivosights"), os.getenv("NLPAYY_ANALYST_PASSWORD", "analyst_nlpayy_2026"), "analyst"),
        (os.getenv("NLPAYY_VIEWER_USER", "viewer_mitra"), os.getenv("NLPAYY_VIEWER_PASSWORD", "viewer_nlpayy_2026"), "viewer"),
    ]
    for uname, pwd, expected_role in accounts:
        token = _login_as(uname, pwd)
        me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert me.status_code == 200
        assert me.json()["user"]["role"] == expected_role


def test_rbac_protection_hitl_lexicon_and_user_admin():
    admin_hdr = _admin_headers()
    analyst_token = _login_as(
        os.getenv("NLPAYY_ANALYST_USER", "analis_ivosights"),
        os.getenv("NLPAYY_ANALYST_PASSWORD", "analyst_nlpayy_2026"),
    )
    analyst_hdr = {"Authorization": f"Bearer {analyst_token}"}
    viewer_token = _login_as(
        os.getenv("NLPAYY_VIEWER_USER", "viewer_mitra"),
        os.getenv("NLPAYY_VIEWER_PASSWORD", "viewer_nlpayy_2026"),
    )
    viewer_hdr = {"Authorization": f"Bearer {viewer_token}"}

    # 1. Tanpa token -> 401
    assert client.post("/api/admin/retrain").status_code == 401
    assert client.get("/api/admin/users").status_code == 401
    assert client.post("/api/admin/lexicon/slang", json={"slang_word": "xtest", "formal_word": "uji"}).status_code == 401

    # 2. Viewer -> 403 pada mutasi HITL
    fb_payload = {
        "comment_id": "#9001",
        "raw_text": "Hebat sekali kebijakannya bikin antrean mengular berjam-jam!",
        "previous_intent": "praise",
        "corrected_intent": "complaint",
        "uncertainty_score": 0.72,
        "disagreement_score": 0.50,
        "notes": "Sarkasme terdeteksi oleh analis",
    }
    assert client.post("/api/feedback", json=fb_payload, headers=viewer_hdr).status_code == 403

    # 3. Analyst -> Invalid intent 422, valid submit 200, read queue 200, admin endpoints 403
    bad_fb = dict(fb_payload, corrected_intent="invalid_label")
    assert client.post("/api/feedback", json=bad_fb, headers=analyst_hdr).status_code == 422

    res_fb1 = client.post("/api/feedback", json=fb_payload, headers=analyst_hdr)
    res_fb2 = client.post("/api/feedback", json=fb_payload, headers=analyst_hdr)
    assert res_fb1.status_code == 200 and res_fb2.status_code == 200
    fb_id1 = res_fb1.json()["record"]["id"]
    fb_id2 = res_fb2.json()["record"]["id"]

    q_res = client.get("/api/admin/feedback-queue?status=pending&sort_by=priority", headers=analyst_hdr)
    assert q_res.status_code == 200 and q_res.json()["count"] >= 2

    assert client.get("/api/admin/retrain-status", headers=analyst_hdr).status_code == 200
    assert client.post("/api/admin/lexicon/slang", json={"slang_word": "xtest", "formal_word": "uji"}, headers=analyst_hdr).status_code == 403
    assert client.post("/api/admin/feedback-verify", json={"feedback_id": fb_id1, "action": "approved"}, headers=analyst_hdr).status_code == 403

    # 4. Admin -> Single & Batch verify HITL + validation errors
    assert client.post("/api/admin/feedback-verify", json={"feedback_id": fb_id1, "action": "bad"}, headers=admin_hdr).status_code == 422
    assert client.post("/api/admin/feedback-verify", json={"feedback_id": "FB-999999", "action": "rejected"}, headers=admin_hdr).status_code == 404
    assert client.post("/api/admin/feedback-verify", json={"feedback_id": fb_id1, "action": "rejected"}, headers=admin_hdr).status_code == 200
    assert client.post("/api/admin/feedback-verify-batch", json={"feedback_ids": [fb_id2], "action": "rejected"}, headers=admin_hdr).status_code == 200

    # 5. Admin -> Lexicon Slang & Sentiment CRUD
    assert client.get("/api/admin/lexicon").status_code == 200
    assert client.post("/api/admin/lexicon/slang", json={"slang_word": "zzslangtest", "formal_word": "uji_formal"}, headers=admin_hdr).status_code == 200
    assert client.delete("/api/admin/lexicon/slang/zzslangtest", headers=admin_hdr).status_code == 200

    assert client.post("/api/admin/lexicon/sentiment", json={"keyword": "zzsenttest", "intent": "bad_intent", "weight": 2.0}, headers=admin_hdr).status_code == 422
    assert client.post("/api/admin/lexicon/sentiment", json={"keyword": "zzsenttest", "intent": "praise", "weight": 2.5}, headers=admin_hdr).status_code == 200
    assert client.delete("/api/admin/lexicon/sentiment/zzsenttest", headers=admin_hdr).status_code == 200

    # 6. Admin -> User management (create/update + invalid role 422)
    assert client.post(
        "/api/admin/users",
        json={"username": "bad_role_usr", "full_name": "Invalid", "password": "password123", "role": "superroot"},
        headers=admin_hdr,
    ).status_code == 422

    u_res = client.post(
        "/api/admin/users",
        json={"username": "qa_reviewer_mitra", "full_name": "QA Reviewer Mitra", "password": "qa_password_2026", "role": "viewer"},
        headers=admin_hdr,
    )
    assert u_res.status_code in (200, 201)
    assert client.get("/api/admin/users", headers=admin_hdr).json()["count"] >= 4


def test_experiment_registry_and_confusion_matrix():
    res = client.get("/api/experiments")
    assert res.status_code == 200
    body = res.json()
    assert body["count"] >= 4

    model_keys = {e["model_key"] for e in body["experiments"]}
    assert {"lexicon", "naive_bayes", "svm", "indobert"}.issubset(model_keys)

    first_code = body["experiments"][0]["run_code"]
    detail = client.get(f"/api/experiments/{first_code}")
    assert detail.status_code == 200
    cm = detail.json()["experiment"]["confusion_matrix"]
    assert len(cm) == 4 and all(len(r) == 4 for r in cm)
    assert sum(sum(r) for r in cm) == 2000

    assert client.get("/api/experiments/EXP-NOT-EXIST-999").status_code == 404


def test_xai_tokens_across_models():
    res = client.post(
        "/api/classify",
        json={
            "text": "Sebaiknya pemerintah segera evaluasi kebijakan subsidi agar lebih tepat sasaran bagi rakyat kecil.",
            "model": "all",
        },
    )
    assert res.status_code == 200
    models_out = res.json()["data"]["models"]
    target_models = ["lexicon", "naive_bayes", "svm", "indobert"] if HAS_INDOBERT_WEIGHTS else ["lexicon", "naive_bayes", "svm"]
    for m_key in target_models:
        xai_list = models_out[m_key].get("xai_tokens", [])
        assert isinstance(xai_list, list) and len(xai_list) >= 1, f"XAI kosong untuk {m_key}"
        first_tok = xai_list[0]
        assert "token" in first_tok and "score" in first_tok and "method" in first_tok
        assert 0.15 <= float(first_tok["score"]) <= 1.0


def test_statistical_tests_and_ablation_registry():
    stat_res = client.get("/api/statistical-tests")
    assert stat_res.status_code == 200
    s_body = stat_res.json()
    assert s_body["status"] in ("success", "pending")
    if s_body["status"] == "success":
        assert len(s_body["data"]["mcnemar_pairwise_tests"]) == 6
        assert len(s_body["data"]["ablation_study"]) == 4


def test_unit_sqlite_seed_and_fallback_engine():
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from backend.database import Base, _build_sqlite_engine, _normalize_pg_url
    from backend.models import ExperimentRun, HitlReview, LexiconTerm, User
    from backend.services.db_seed_service import (
        _seed_baseline_experiments,
        _seed_default_users,
        _seed_hitl_reviews,
        _seed_lexicon_terms,
    )

    assert _normalize_pg_url("postgres://u:p@h:5432/d").startswith("postgresql+psycopg2://")
    assert _normalize_pg_url("postgresql://u:p@h:5432/d").startswith("postgresql+psycopg2://")
    local_eng = _build_sqlite_engine()
    assert local_eng.dialect.name == "sqlite"

    mem_engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(bind=mem_engine)
    MemSession = sessionmaker(bind=mem_engine, future=True)
    db = MemSession()
    try:
        _seed_default_users(db)
        _seed_lexicon_terms(db)
        _seed_hitl_reviews(db)
        _seed_baseline_experiments(db)
        assert db.query(User).count() == 3
        assert db.query(LexiconTerm).count() > 10
        assert db.query(ExperimentRun).count() == 4
        assert db.query(HitlReview).count() >= 0
    finally:
        db.close()


def test_unit_scrape_service_parser_and_mocked_downloader(monkeypatch):
    import youtube_comment_downloader
    from backend.services.scrape_service import extract_youtube_video_id, scrape_youtube_comments

    assert extract_youtube_video_id("") is None
    assert extract_youtube_video_id("https://www.youtube.com/watch?v=iOkbJtPkCB4") == "iOkbJtPkCB4"
    assert extract_youtube_video_id("https://youtu.be/XVKUXi--rG8") == "XVKUXi--rG8"
    assert extract_youtube_video_id("https://www.youtube.com/shorts/1t3t7VK9UV4") == "1t3t7VK9UV4"
    assert extract_youtube_video_id("UOTT4xudY70") == "UOTT4xudY70"

    class FakeDownloader:
        def get_comments_from_url(self, *_args, **_kwargs):
            yield {"cid": "c1", "text": "pendek", "author": "@skip"}
            yield {
                "cid": "c2",
                "text": "Komentar publik kebijakan ekonomi yang cukup panjang untuk lolos filter.",
                "author": "@warga_valid",
                "time": "1 hari lalu",
                "votes": 12,
            }

    monkeypatch.setattr(youtube_comment_downloader, "YoutubeCommentDownloader", FakeDownloader)
    ok_res = scrape_youtube_comments("https://youtu.be/XVKUXi--rG8", max_comments=5, sort_by="newest")
    assert ok_res["status"] == "success"
    assert ok_res["total_extracted"] == 1
    assert ok_res["items"][0]["username"] == "@warga_valid"


def test_unit_retrain_status_helpers():
    from backend.services.retrain_service import _set_status, get_retrain_status

    _set_status(0, "IDLE", "Siap diuji")
    st = get_retrain_status()
    assert st["status"] == "IDLE"
    assert st["progress"] == 0


def test_security_hardening_and_rate_limiting():
    from backend.routers.auth import _reset_login_rate_limiter

    # 1. Folder /Dataset/ tidak terekspos publik via HTTP
    assert client.get("/Dataset/nlpayy_local.db").status_code == 404

    # 2. HTTP security headers hadir di setiap respons
    health_res = client.get("/api/health")
    assert health_res.status_code == 200
    assert health_res.headers.get("x-content-type-options") == "nosniff"
    assert health_res.headers.get("x-frame-options") == "DENY"
    assert "strict-origin" in (health_res.headers.get("referrer-policy") or "")

    # 3. Batas limit (422) & ukuran CSV maksimal 5 MB (413) pada /api/analyze
    assert client.post(
        "/api/analyze",
        json={"models": ["lexicon"], "csv_data": "komentar\nKomentar panjang yang valid untuk pengujian\n", "limit": 99999},
    ).status_code == 422

    oversized_csv = "komentar\n" + ("a" * (5 * 1024 * 1024 + 1024))
    assert client.post(
        "/api/analyze",
        json={"models": ["lexicon"], "csv_data": oversized_csv, "limit": 10},
    ).status_code == 413

    # 4. Brute-force rate limiter login (429 setelah 10 gagal berturut-turut)
    _reset_login_rate_limiter()
    try:
        for _ in range(10):
            r = client.post("/api/auth/login", json={"username": "admin_nlpayy", "password": "wrong_password"})
            assert r.status_code == 401
        blocked = client.post("/api/auth/login", json={"username": "admin_nlpayy", "password": "wrong_password"})
        assert blocked.status_code == 429
    finally:
        _reset_login_rate_limiter()


def test_background_jobs_rbac_and_validation():
    analyst_token = _login_as(
        os.getenv("NLPAYY_ANALYST_USER", "analis_ivosights"),
        os.getenv("NLPAYY_ANALYST_PASSWORD", "analyst_nlpayy_2026"),
    )
    analyst_hdr = {"Authorization": f"Bearer {analyst_token}"}
    viewer_token = _login_as(
        os.getenv("NLPAYY_VIEWER_USER", "viewer_mitra"),
        os.getenv("NLPAYY_VIEWER_PASSWORD", "viewer_nlpayy_2026"),
    )
    viewer_hdr = {"Authorization": f"Bearer {viewer_token}"}

    # 1. Tanpa token -> 401
    assert client.post("/api/jobs/scrape", json={"video_url": "https://youtu.be/XVKUXi--rG8"}).status_code == 401
    assert client.post("/api/jobs/analyze", json={"models": ["lexicon"], "csv_data": "komentar\nKomentar valid panjang"}).status_code == 401
    assert client.get("/api/jobs").status_code == 401

    # 2. Viewer -> 403 untuk enqueue, 200 untuk read list
    assert client.post("/api/jobs/scrape", json={"video_url": "https://youtu.be/XVKUXi--rG8"}, headers=viewer_hdr).status_code == 403
    assert client.post("/api/jobs/analyze", json={"models": ["lexicon"], "csv_data": "komentar\nKomentar valid panjang"}, headers=viewer_hdr).status_code == 403
    assert client.get("/api/jobs", headers=viewer_hdr).status_code == 200

    # 3. Validasi input pada enqueue scrape & analyze
    assert client.post("/api/jobs/scrape", json={"video_url": "   "}, headers=analyst_hdr).status_code == 422
    assert client.post("/api/jobs/analyze", json={"models": ["lexicon"]}, headers=analyst_hdr).status_code == 400
    oversized_csv = "komentar\n" + ("x" * (5 * 1024 * 1024 + 512))
    assert client.post("/api/jobs/analyze", json={"models": ["lexicon"], "csv_data": oversized_csv}, headers=analyst_hdr).status_code == 413

    # 4. Job tidak ditemukan -> 404
    assert client.get("/api/jobs/JOB-NOT-FOUND-999", headers=analyst_hdr).status_code == 404


def test_background_scrape_and_analyze_jobs_end_to_end(monkeypatch):
    import time
    from backend.services import job_service

    analyst_token = _login_as(
        os.getenv("NLPAYY_ANALYST_USER", "analis_ivosights"),
        os.getenv("NLPAYY_ANALYST_PASSWORD", "analyst_nlpayy_2026"),
    )
    analyst_hdr = {"Authorization": f"Bearer {analyst_token}"}

    # 1. Mock scrape sukses & jalankan background scrape job
    def _fake_scrape_ok(video_url, max_comments=100, sort_by="top"):
        return {
            "status": "success",
            "platform": "youtube",
            "video_id": "XVKUXi--rG8",
            "total_extracted": 2,
            "message": "Berhasil menarik 2 komentar uji.",
            "comments": [
                "Pelayanan sistem publik ini sangat membantu dan responsif sekali.",
                "Sebaiknya pemerintah mempercepat proses digitalisasi antrean.",
            ],
            "items": [
                {"username": "@warga_1", "raw_text": "Pelayanan sistem publik ini sangat membantu dan responsif sekali."},
                {"username": "@warga_2", "raw_text": "Sebaiknya pemerintah mempercepat proses digitalisasi antrean."},
            ],
        }

    monkeypatch.setattr(job_service, "scrape_youtube_comments", _fake_scrape_ok)
    q_scrape = client.post(
        "/api/jobs/scrape",
        json={"video_url": "https://youtu.be/XVKUXi--rG8", "max_comments": 0, "sort_by": "top"},
        headers=analyst_hdr,
    )
    assert q_scrape.status_code == 200
    scrape_job_id = q_scrape.json()["job_id"]

    scrape_job = None
    for _ in range(50):
        poll = client.get(f"/api/jobs/{scrape_job_id}", headers=analyst_hdr)
        assert poll.status_code == 200
        scrape_job = poll.json()["job"]
        if scrape_job["status"] in ("completed", "failed"):
            break
        time.sleep(0.05)

    assert scrape_job is not None and scrape_job["status"] == "completed"
    assert scrape_job["meta"]["total_extracted"] == 2
    assert scrape_job["meta"]["video_id"] == "XVKUXi--rG8"
    assert len(scrape_job["result"]["items"]) == 2

    # 2. Mock scrape gagal -> status failed dengan pesan error
    monkeypatch.setattr(
        job_service,
        "scrape_youtube_comments",
        lambda **_kw: {"status": "error", "message": "Video tidak tersedia untuk pengujian."},
    )
    q_fail = client.post(
        "/api/jobs/scrape",
        json={"video_url": "https://youtu.be/INVALIDVID1"},
        headers=analyst_hdr,
    )
    assert q_fail.status_code == 200
    fail_job_id = q_fail.json()["job_id"]
    fail_job = None
    for _ in range(50):
        poll = client.get(f"/api/jobs/{fail_job_id}", headers=analyst_hdr)
        fail_job = poll.json()["job"]
        if fail_job["status"] in ("completed", "failed"):
            break
        time.sleep(0.05)
    assert fail_job is not None and fail_job["status"] == "failed"
    assert "tidak tersedia" in (fail_job["error"] or "")

    # 3. Jalankan background analyze job via CSV dan verifikasi tersimpan di /api/sessions/{session_uid}
    csv_payload = (
        "komentar_raw,username\n"
        "ok,@noise_pendek\n"
        "Kebijakan kenaikan tarif ini sangat memberatkan masyarakat kecil setiap hari!,@warga_protes\n"
        "Sebaiknya pemerintah segera membuat jalur pengaduan transparan secara daring.,@warga_saran\n"
    )
    q_analyze = client.post(
        "/api/jobs/analyze",
        json={"models": ["lexicon", "naive_bayes"], "csv_data": csv_payload, "limit": 10},
        headers=analyst_hdr,
    )
    assert q_analyze.status_code == 200
    analyze_job_id = q_analyze.json()["job_id"]

    analyze_job = None
    for _ in range(100):
        poll = client.get(f"/api/jobs/{analyze_job_id}", headers=analyst_hdr)
        assert poll.status_code == 200
        analyze_job = poll.json()["job"]
        if analyze_job["status"] in ("completed", "failed"):
            break
        time.sleep(0.1)

    assert analyze_job is not None and analyze_job["status"] == "completed"
    session_uid = analyze_job["meta"]["session_uid"]
    assert session_uid and session_uid.startswith("SES-")
    assert analyze_job["meta"]["total_analyzed"] == 2

    # Pastikan sesi bisa langsung diambil ulang oleh analytics.html lewat /api/sessions/{session_uid}
    sess_res = client.get(f"/api/sessions/{session_uid}", headers=analyst_hdr)
    assert sess_res.status_code == 200
    sess_body = sess_res.json()
    assert sess_body["session"]["session_uid"] == session_uid
    assert len(sess_body["predictions"]) == 2

    # Pastikan GET /api/jobs mengembalikan ringkasan tanpa result blob
    list_res = client.get("/api/jobs?limit=10", headers=analyst_hdr)
    assert list_res.status_code == 200
    listed_ids = {j["job_id"] for j in list_res.json()["jobs"]}
    assert {scrape_job_id, analyze_job_id}.issubset(listed_ids)
    assert all("result" not in j for j in list_res.json()["jobs"])


if __name__ == "__main__":
    import pytest

    raise SystemExit(pytest.main([__file__, "-v"]))
