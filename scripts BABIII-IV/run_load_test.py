"""
Runner Otomatis Uji Beban & Konkurensi (Locust Headless Load Test) untuk NLPayy.
Menyalakan server FastAPI sementara di port terisolasi (8015), menjalankan simulasi
20 pengguna konkuren selama 15 detik, merekam metrik RPS & p95 latency ke
`Dataset/load_test_summary.json`, lalu mematikan server sementara dengan bersih.
"""

import csv
import json
import os
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent
OUT_JSON = ROOT / "Dataset" / "load_test_summary.json"
HOST_URL = "http://127.0.0.1:8015"


def wait_for_server(url: str, timeout_s: float = 35.0) -> bool:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            r = httpx.get(f"{url}/api/health", timeout=2.0)
            if r.status_code == 200:
                return True
        except Exception:
            pass
        time.sleep(0.5)
    return False


def main():
    env = dict(os.environ)
    # Gunakan SQLite lokal saat load test agar tidak membebani kuota pool koneksi cloud gratis secara berlebihan
    env["DATABASE_URL"] = ""

    server_proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "backend.main:app", "--host", "127.0.0.1", "--port", "8015", "--log-level", "warning"],
        cwd=str(ROOT),
        env=env,
    )

    try:
        print("[1/3] Menunggu kesiapan server FastAPI pada", HOST_URL)
        if not wait_for_server(HOST_URL):
            raise RuntimeError("Server FastAPI gagal menyala dalam batas waktu 35 detik.")

        with tempfile.TemporaryDirectory() as tmpdir:
            csv_prefix = os.path.join(tmpdir, "nlpayy_locust")
            print("[2/3] Menjalankan Locust headless (20 concurrent users, spawn rate 5/s, durasi 15s)...")
            locust_cmd = [
                sys.executable,
                "-m",
                "locust",
                "-f",
                str(ROOT / "tests" / "locustfile.py"),
                "--headless",
                "-u",
                "20",
                "-r",
                "5",
                "-t",
                "15s",
                "--host",
                HOST_URL,
                "--csv",
                csv_prefix,
            ]
            res = subprocess.run(locust_cmd, cwd=str(ROOT), capture_output=True, text=True)
            if res.returncode != 0:
                print(res.stdout)
                print(res.stderr)
                raise RuntimeError(f"Locust keluar dengan kode {res.returncode}")

            stats_csv = f"{csv_prefix}_stats.csv"
            endpoints = []
            aggregated = {}

            with open(stats_csv, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    item = {
                        "method": row.get("Type", ""),
                        "name": row.get("Name", ""),
                        "requests": int(float(row.get("Request Count") or 0)),
                        "failures": int(float(row.get("Failure Count") or 0)),
                        "median_ms": round(float(row.get("Median Response Time") or 0), 2),
                        "avg_ms": round(float(row.get("Average Response Time") or 0), 2),
                        "p95_ms": round(float(row.get("95%") or 0), 2),
                        "p99_ms": round(float(row.get("99%") or 0), 2),
                        "rps": round(float(row.get("Requests/s") or 0), 2),
                    }
                    if item["name"] == "Aggregated":
                        total_req = max(item["requests"], 1)
                        item["error_rate_pct"] = round((item["failures"] / total_req) * 100.0, 3)
                        aggregated = item
                    else:
                        endpoints.append(item)

            summary = {
                "executed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "tool": "Locust Headless Load Runner",
                "concurrent_users": 20,
                "spawn_rate_per_sec": 5,
                "duration_seconds": 15,
                "aggregated": aggregated,
                "endpoints": endpoints,
            }
            with open(OUT_JSON, "w", encoding="utf-8") as out_f:
                json.dump(summary, out_f, ensure_ascii=False, indent=2)

            print("[3/3] Hasil Uji Beban Locust:")
            print("  Total Requests :", aggregated.get("requests"))
            print("  Failures       :", aggregated.get("failures"), f"({aggregated.get('error_rate_pct')}%)")
            print("  Throughput RPS :", aggregated.get("rps"), "req/s")
            print("  Median / Avg   :", aggregated.get("median_ms"), "ms /", aggregated.get("avg_ms"), "ms")
            print("  p95 / p99      :", aggregated.get("p95_ms"), "ms /", aggregated.get("p99_ms"), "ms")
            print("  Tersimpan di   :", OUT_JSON)
    finally:
        server_proc.terminate()
        try:
            server_proc.wait(timeout=5)
        except Exception:
            server_proc.kill()


if __name__ == "__main__":
    main()
