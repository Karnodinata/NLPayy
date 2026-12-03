"""
Launcher Skrip: Menjalankan Server FastAPI NLPayy
Jalankan file ini untuk mengaktifkan Backend AI Engine dan Web UI.

Akses:
- Aplikasi Web      : http://localhost:8000
- Dashboard Ingestion: http://localhost:8000/ingestion.html
- Dashboard Analytics: http://localhost:8000/analytics.html
- Panel Admin (HITL): http://localhost:8000/admin.html
- Dokumentasi Swagger: http://localhost:8000/docs
"""

import sys
import os
import uvicorn

if __name__ == "__main__":
    os.environ["PYTHONIOENCODING"] = "utf-8"
    print("=" * 70)
    print("         MENYALAKAN SERVER FASTAPI NLPayy (AI ENGINE)")
    print("=" * 70)
    print("  Web Application : http://localhost:8000")
    print("  API Docs/Swagger: http://localhost:8000/docs")
    print("  Tekan CTRL + C untuk mematikan server.")
    print("=" * 70 + "\n")
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)

