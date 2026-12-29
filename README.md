# NLPayy

**Multi-Model Indonesian NLP Intent, Sarcasm & Explainable AI Comparison Platform**

*Rekayasa Sistem Web Komparasi Algoritma NLP Klasifikasi Intensi Komentar Kebijakan dan Politik YouTube untuk Analisis Opini PT Ivonesia Solusi Data*

---

## Overview

**NLPayy** is a production-ready, REST API-first full-stack web application engineered under **SDLC Prototyping** with **CRISP-DM** embedded as the dedicated NLP data and modeling sub-process (**Skema 2: AI/Data Mining — D4 Teknologi Rekayasa Perangkat Lunak, Politeknik Negeri Subang**) to ingest, preprocess, classify, explain, and statistically benchmark Indonesian YouTube comments across **four distinct NLP paradigms**. While the underlying NLP engine and 29,225-row zero-leakage corpus generalize across 7 Indonesian social media domains, the formal academic case study focuses on **public policy and political discourse on YouTube**, utilizing **PT Ivonesia Solusi Data (Ivosights)** as an independent R&D benchmarking and empirical observation environment.

### Key Engineering & Research Highlights

- **4 NLP Paradigms + Token-Level Explainable AI (XAI)**:
  1. **Custom Rule-Augmented Lexicon**: Multi-domain Indonesian lexicon with 3-token negation windows, rhetorical complaint disambiguation, contrastive clause weighting, sarcasm inversion, and rule-weight XAI attribution.
  2. **Complement Naive Bayes**: Word (1-3) + Char-WB (3-5) TF-IDF fused with 15 multi-domain structural/sarcasm signals (`MinMaxScaler`) and Bayesian log-odds XAI token attribution.
  3. **Support Vector Machine (`LinearSVC`)**: L2-balanced margin classifier calibrated via 3-fold Platt Sigmoid Scaling (`CalibratedClassifierCV`) with averaged linear hyperplane XAI attribution.
  4. **IndoBERT Transformer**: Co-Trained fine-tuned `indobenchmark/indobert-base-p1` on CUDA GPU / CPU with WordPiece-aggregated multi-head `[CLS]` self-attention XAI attribution.
- **PostgreSQL Cloud (Supabase) + Automatic Local SQLite Fallback**: 6 relational tables (`users`, `analysis_sessions`, `comment_predictions`, `hitl_reviews`, `experiment_runs`, `lexicon_terms`) managed via SQLAlchemy 2.x ORM.
- **JWT Authentication (`bcrypt` + HS256) & 3-Role RBAC**: Server-enforced authorization separating `Viewer` (read-only), `Analyst` (ingestion, analysis, HITL submission, export), and `Admin` (HITL approval, dynamic lexicon CRUD, user management, background retraining).
- **Active Learning Human-in-the-Loop (HITL)**: Automatically ranks ambiguous comments using inter-model disagreement and top-1/top-2 probability margin uncertainty scores.
- **Experiment Registry & Statistical Rigor**: Persists every baseline, Hyperparameter Tuning, Ablation Study, and HITL retraining run with its 4x4 Confusion Matrix, paired with exact binomial **McNemar's Statistical Significance Tests** on a zero-leakage **2,000-comment Unseen Gold Standard Test Set**.
- **Multi-Format Reporting, Hardening & DevOps Ready**: A4 PDF, UTF-8 BOM CSV, and Excel (`.xls`) exports; async background job queue (`/api/jobs/*`) & multi-content session history (`/api/sessions/*`); login brute-force rate limiting, strict frontend XSS escaping & JWT auth-guards; decoupled headless NLP components (`components/`); containerized via `Dockerfile` & `docker-compose.yml`; verified by **GitHub Actions CI**, **Pytest (`25` tests, `81%+` backend coverage with `>= 80%` gate)**, **Locust Load Testing (`85.84 RPS`, `0%` error)**, and **ISO/IEC/IEEE 29119-3** Black-Box test matrices.

---

## System Architecture & Relational Schema

```mermaid
flowchart LR
    subgraph UI["Web Frontend (HTML5 / Tailwind CSS / Vanilla JS)"]
        L["login.html<br/>JWT 3-Role RBAC"]
        I["ingestion.html<br/>YouTube Scrape & CSV"]
        A["analytics.html<br/>XAI Highlight, Active Learning, PDF/CSV/XLS"]
        M["admin.html<br/>Lexicon CRUD, HITL Review, Experiment Registry"]
    end

    subgraph API["FastAPI Backend (Python 3.11 + SQLAlchemy 2.x)"]
        AUTH["JWT & RBAC Guard<br/>(bcrypt + HS256)"]
        ORCH["Inference + XAI Service<br/>Lexicon | ComplementNB | LinearSVC | IndoBERT"]
        EXP["Scientific & Retrain Engine<br/>Confusion Matrix, Tuning, Ablation, McNemar"]
    end

    subgraph DB["PostgreSQL (Supabase Cloud) / SQLite WAL Fallback"]
        T1[("users<br/>analysis_sessions<br/>comment_predictions")]
        T2[("hitl_reviews<br/>experiment_runs<br/>lexicon_terms")]
    end

    UI <-->|REST JSON + Bearer JWT| AUTH
    AUTH --> ORCH & EXP
    ORCH <--> T1 & T2
    EXP <--> T2
```

---

## Gold Standard Benchmark & Scientific Evaluation (`N = 2,000` Unseen)

Zero-leakage evaluation trained strictly on `Dataset/dataset_general_corpus.csv` (**29,225 Co-Trained rows, 0 overlap**) and tested on `Dataset/gold_standard_testset.csv` (**2,000 unseen organic YouTube comments**):

| Algorithm | Accuracy | Macro Precision | Macro Recall | Macro F1 | Cohen's Kappa | Avg Latency | RAM (+) | GPU VRAM |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Custom Lexicon** | 61.75% | 62.48% | 61.89% | 61.80% | 0.4897 | 0.28 ms | 0.6 MB | 0.0 MB |
| **Complement Naive Bayes** | **71.35%** | 71.45% | **71.49%** | **71.23%** | **0.6180** | 5.10 ms | 24.3 MB | 0.0 MB |
| **SVM (LinearSVC)** | 70.75% | 70.81% | 70.84% | 70.57% | 0.6098 | 3.86 ms | 30.6 MB | 0.0 MB |
| **IndoBERT (Fine-Tuned)** | 71.15% | **71.71%** | 71.22% | 70.83% | 0.6151 | 19.98 ms | 630.4 MB | 616.9 MB |

### Key Statistical & Ablation Findings
- **McNemar's Test**: All three ML/DL models (**Complement Naive Bayes** `71.35%`, **IndoBERT** `71.15%`, and **SVM LinearSVC** `70.75%`) clear `Kappa >= 0.60` (Substantial Agreement) and significantly outperform **Custom Lexicon** (`61.75%`, $p < 0.0001$). Crucially, **Complement Naive Bayes** and **IndoBERT** are statistically equivalent ($\chi^2 = 0.0328, p = 0.8562$), yet Complement Naive Bayes achieves this at **3.9x faster inference** and **26x lower RAM** with **zero GPU VRAM**.
- **Ablation Study (`EXP-ABL-001..004`)**: Removing the 15 linguistic/sarcasm signals drops Macro F1 by `-1.32%`; removing character n-grams drops `-1.68%`; removing Indonesian slang normalization (raw unigram baseline) drops **`-5.68%`** (`71.42%` down to `65.74%`).

---

## REST API Reference

| Method | Endpoint | Access Role | Description |
| :---: | :--- | :---: | :--- |
| `POST` | `/api/auth/login` | Public | Authenticate via `bcrypt` and issue signed HS256 JWT |
| `GET` | `/api/auth/me` | Authenticated | Inspect active user profile and RBAC role |
| `GET` | `/api/health` | Public | Server readiness, GPU/CUDA status, and active DB dialect |
| `GET` | `/api/benchmark` | Public | Gold Standard (2,000 unseen) metrics matrix |
| `GET` | `/api/experiments` | Public | List Experiment Registry runs (filterable by `model_key` & `run_type`) |
| `GET` | `/api/experiments/{code}` | Public | Fetch run detail including 4x4 Confusion Matrix & hyperparameters |
| `GET` | `/api/statistical-tests` | Public | Pairwise McNemar's Test, Ablation Study, and Tuning results |
| `GET` | `/api/sessions` | Public | Recent persisted batch analysis sessions |
| `POST` | `/api/scrape` | `analyst`, `admin` | Extract live public comments from YouTube URL (with 3x retry, max 500) |
| `POST` | `/api/classify` | Public | Single-text inference + token-level XAI attribution |
| `POST` | `/api/analyze` | Public | Batch multi-model inference + XAI + DB session persistence |
| `POST` | `/api/feedback` | `analyst`, `admin` | Submit HITL label correction with Active Learning scores |
| `GET` | `/api/admin/feedback-queue` | `analyst`, `admin` | List HITL queue sorted by Active Learning priority |
| `POST` | `/api/admin/feedback-verify` | `admin` | Approve or reject single/batch HITL corrections |
| `GET/POST/DELETE` | `/api/admin/lexicon/*` | `admin` (write) | Zero-downtime slang & sentiment weight CRUD |
| `POST` | `/api/admin/retrain` | `admin` | Asynchronous NB & SVM retraining + Experiment Registry logging |
| `GET/POST` | `/api/admin/users` | `admin` | List, create, or update RBAC user accounts |

---

## Getting Started

### 1. Local Setup (Python 3.11+)

```bash
git clone https://github.com/Karnodinata/NLPayy.git
cd NLPayy
pip install -r requirements.txt
cp .env.example .env   # Optional: set DATABASE_URL for Supabase PostgreSQL (falls back to local SQLite)
python run_server.py
```

Open `http://localhost:8000/login.html` (or `/ingestion.html`, `/analytics.html`, `/admin.html`, `/docs`).

### 1b. Standalone / Headless NLP Core Endpoint (Tanpa UI, Login, DB, & Crawler)

Untuk integrasi atau pengujian langsung ke mesin NLP (mis. ditembak dari ekosistem **Ripple10**), jalankan hanya service NLP headless pada port `8001` (lihat panduan lengkap di [`components/README.md`](components/README.md)):

```bash
uvicorn components.nlp_core.service:app --host 0.0.0.0 --port 8001
# atau via Docker Compose:
docker compose --profile headless up --build -d nlpayy-nlp-core
```

Endpoint siap tembak (`http://localhost:8001/docs`):
- `POST /v1/predict` — terima teks atau payload JSON dinamis
- `POST /v1/predict/{model}` — langsung per model (`lexicon`, `naive_bayes`, `svm`, `indobert`, `all`)
- `POST /v1/predict/batch` & `POST /v1/predict/{model}/batch` — batch multi-komentar
- CLI & NATS/Protobuf Bridge tersedia di `components/nlp_core/cli.py`, `components/crawler/cli.py`, `components/retrainer/cli.py`, dan `components/bridge/nats_adapter.py`.

> **Note on IndoBERT Weights:** Because `model.safetensors` (~475 MB) exceeds GitHub's 100 MB file limit, it is excluded via `.gitignore`. Place the fine-tuned weights from [`IndoBERT/NLPayy_IndoBERT_Training.ipynb`](IndoBERT/NLPayy_IndoBERT_Training.ipynb) inside `IndoBERT/indobert_general_final/`. Custom Lexicon, Complement Naive Bayes, and SVM work out of the box.

### 2. Docker Containerization

```bash
docker compose up --build -d
```

### 3. Automated Testing & Scientific Benchmarks

```bash
# Run all automated API, ORM, JWT, RBAC, XAI & Headless Component tests with coverage report (>= 80% coverage)
pytest tests/ -v --cov=backend --cov-report=term-missing

# Run headless Locust concurrency load test (20 concurrent users)
python -m locust -f tests/locustfile.py --headless -u 20 -r 5 -t 15s --host http://127.0.0.1:8000
```

---

## Documentation Index

- [Usulan Judul T-01 Revisi (Word .docx)](docs/PENGAJUAN_JUDUL_T01_KARNODINATA_REVISI.docx)
- [Product Requirements Document (PRD v4.0)](docs/PRD.md)
- [Software Requirements Specification (SRS v4.0 — IEEE Std 830)](docs/SRS.md)
- [Use Case Specification & Diagrams (v4.0)](docs/USE_CASE.md)
- [5-Layer Verification & ISO/IEC/IEEE 29119-3 Test Report](docs/TESTING_5_LAYERS.md)
- [Mitra UAT & System Usability Scale (SUS) Instrument](docs/UAT_SUS_INSTRUMENT.md)
