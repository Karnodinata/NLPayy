"""
Automated API & Integration Test Suite for NLPayy (FastAPI TestClient).
Can be executed directly (`py -3.11 tests/test_api.py`) or via `pytest`.
"""

import sys
from pathlib import Path
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.main import app

client = TestClient(app)


def test_health_check():
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "online"
    assert "gpu_accelerator" in data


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
    res = client.post(
        "/api/classify",
        json={
            "text": "Keren banget harga beras melambung tinggi, makasih ya pak bikin rakyat puasa tiap hari!",
            "model": "all",
        },
    )
    assert res.status_code == 200
    data = res.json()["data"]
    assert data["consensus_category"] == "complaint"
    assert set(data["models"].keys()) == {"lexicon", "naive_bayes", "svm", "indobert"}


def test_classify_empty_validation():
    res = client.post("/api/classify", json={"text": "   ", "model": "lexicon"})
    assert res.status_code == 422


def test_analyze_csv_batch():
    csv_payload = (
        "komentar\n"
        "Kebijakan subsidi tepat sasaran ini patut diapresiasi, sangat membantu masyarakat kecil.\n"
        "Kapan aturan baru efisiensi anggaran ini mulai berlaku secara resmi di daerah?\n"
    )
    res = client.post(
        "/api/analyze",
        json={"models": ["lexicon", "naive_bayes", "svm"], "csv_data": csv_payload, "limit": 10},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["total_analyzed"] == 2
    assert set(body["results"][0]["predictions"].keys()) == {"lexicon", "naive_bayes", "svm"}


def test_html_pages_served():
    for path in ["/login.html", "/ingestion.html", "/analytics.html", "/admin.html"]:
        res = client.get(path)
        assert res.status_code == 200, f"Failed serving {path}"


if __name__ == "__main__":
    tests = [
        test_health_check,
        test_benchmark_endpoint,
        test_dataset_download,
        test_classify_single_and_all,
        test_classify_empty_validation,
        test_analyze_csv_batch,
        test_html_pages_served,
    ]
    for fn in tests:
        fn()
        print(f"[PASS] {fn.__name__}")
    print(f"\nAll {len(tests)}/{len(tests)} API tests passed.")
