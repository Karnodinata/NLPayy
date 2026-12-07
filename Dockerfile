# Production Container NLPayy (FastAPI + 4 NLP Engines + PostgreSQL Supabase / SQLite Fallback)
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    NLPAYY_HOST=0.0.0.0 \
    NLPAYY_PORT=8000

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --upgrade pip && \
    pip install torch --index-url https://download.pytorch.org/whl/cpu && \
    pip install -r requirements.txt

COPY . .

# Jalankan sebagai non-root user (kompatibel dengan Docker, Railway, Render, & Hugging Face Spaces)
RUN useradd -m -u 1000 nlpayy && chown -R nlpayy:nlpayy /app
USER nlpayy

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD curl -fsS http://127.0.0.1:${NLPAYY_PORT}/api/health || exit 1

CMD ["sh", "-c", "uvicorn backend.main:app --host 0.0.0.0 --port ${NLPAYY_PORT:-8000}"]
