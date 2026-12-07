# NLPayy

**Multi-Model Indonesian NLP Intent, Sarcasm & Explainable AI Comparison Platform**

*Rekayasa Sistem Web Komparasi Algoritma NLP Klasifikasi Intensi Komentar Kebijakan dan Politik YouTube untuk Analisis Opini PT Ivonesia Solusi Data*

---

## Overview

**NLPayy** is a production-ready, REST API-first full-stack web application engineered under the **CRISP-DM** methodology (**Skema 2: AI/Data Mining — D4 Teknologi Rekayasa Perangkat Lunak, Politeknik Negeri Subang**) to ingest, preprocess, classify, explain, and statistically benchmark Indonesian YouTube comments across **four distinct NLP paradigms**. While the underlying NLP engine and 11,744-row curated training corpus generalize across 7 Indonesian social media domains, the formal academic case study focuses on **public policy and political discourse on YouTube**, utilizing **PT Ivonesia Solusi Data (Ivosights)** as an independent R&D benchmarking and empirical observation environment.

### Key Engineering & Research Highlights

- **4 NLP Paradigms + Token-Level Explainable AI (XAI)**:
  1. **Custom Rule-Augmented Lexicon**: Weighted Indonesian lexicon with 3-token negation windows, boosters/diminishers, contrastive clause weighting, sarcasm inversion, and rule-weight XAI attribution.
  2. **Complement Naive Bayes**: Word (1-3) + Char-WB (3-5) TF-IDF fused with 11 structural/sarcasm signals (`MinMaxScaler`) and Bayesian log-odds XAI token attribution.
  3. **Support Vector Machine (`LinearSVC`)**: Balanced margin classifier calibrated via 3-fold Platt Sigmoid Scaling (`CalibratedClassifierCV`) with averaged linear hyperplane XAI attribution.
  4. **IndoBERT Transformer**: Fine-tuned `indobenchmark/indobert-base-p1` on CUDA GPU / CPU with WordPiece-aggregated multi-head `[CLS]` self-attention XAI attribution.
- **PostgreSQL Cloud (Supabase) + Automatic Local SQLite Fallback**: 6 relational tables (`users`, `analysis_sessions`, `comment_predictions`, `hitl_reviews`, `experiment_runs`, `lexicon_terms`) managed via SQLAlchemy 2.x ORM.
- **JWT Authentication (`bcrypt` + HS256) & 3-Role RBAC**: Server-enforced authorization separating `Viewer` (read-only), `Analyst` (ingestion, analysis, HITL submission, export), and `Admin` (HITL approval, dynamic lexicon CRUD, user management, background retraining).
- **Active Learning Human-in-the-Loop (HITL)**: Automatically ranks ambiguous comments using inter-model disagreement and top-1/top-2 probability margin uncertainty scores.
- **Experiment Registry & Statistical Rigor**: Persists every baseline, Hyperparameter Tuning, Ablation Study, and HITL retraining run with its 4x4 Confusion Matrix, paired with exact binomial **McNemar's Statistical Significance Tests** on a zero-leakage **2,000-comment Unseen Gold Standard Test Set**.
- **Multi-Format Reporting & DevOps Ready**: A4 PDF, UTF-8 BOM CSV, and Excel (`.xls`) exports; containerized via `Dockerfile` & `docker-compose.yml`; verified by **GitHub Actions CI**, **Pytest (`82%` backend coverage)**, **Locust Load Testing (`85.84 RPS`, `0%` error)**, and **ISO/IEC/IEEE 29119-3** Black-Box test matrices.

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

Zero-leakage evaluation trained strictly on `Dataset/dataset_general_corpus.csv` (**11,744 rows**) and tested on `Dataset/gold_standard_testset.csv` (**2,000 unseen organic YouTube comments**):

| Algorithm | Accuracy | Macro Precision | Macro Recall | Macro F1 | Cohen's Kappa | Avg Latency | RAM (+) | GPU VRAM |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Custom Lexicon** | 55.05% | 56.70% | 55.32% | 54.19% | 0.4005 | 0.25 ms | 0.6 MB | 0.0 MB |
| **Complement Naive Bayes** | **68.30%** | **68.64%** | **68.57%** | **67.66%** | **0.5777** | 4.31 ms | 24.3 MB | 0.0 MB |
| **SVM (LinearSVC)** | 62.00% | 64.01% | 61.92% | 61.80% | 0.4922 | 4.08 ms | 30.6 MB | 0.0 MB |
| **IndoBERT (Fine-Tuned)** | 67.45% | 68.10% | 67.49% | 67.22% | 0.5656 | 19.39 ms | 630.4 MB | 616.9 MB |

### Key Statistical & Ablation Findings
- **McNemar's Test (`NB vs IndoBERT`)**: $\chi^2 = 0.5577, p = 0.4552$ (*no statistically significant accuracy difference* at $\alpha = 0.05$), while Complement Naive Bayes runs **4.5x faster** and consumes **26x less RAM**. All other 5 pairwise comparisons are statistically significant at $p < 0.0001$.
- **Ablation Study (`EXP-ABL-001..004`)**: Removing the 11 linguistic/sarcasm signals drops Macro F1 by `-1.32%`; removing character n-grams drops `-1.39%`; removing Indonesian slang normalization (raw unigram baseline) drops **`-4.10%`** (`67.20%` down to `63.10%`).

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
| `POST` | `/api/scrape` | Public | Extract live public comments from YouTube URL (with 3x retry) |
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

> **Note on IndoBERT Weights:** Because `model.safetensors` (~475 MB) exceeds GitHub's 100 MB file limit, it is excluded via `.gitignore`. Place the fine-tuned weights from [`IndoBERT/NLPayy_IndoBERT_Training.ipynb`](IndoBERT/NLPayy_IndoBERT_Training.ipynb) inside `IndoBERT/indobert_general_final/`. Custom Lexicon, Complement Naive Bayes, and SVM work out of the box.

### 2. Docker Containerization

```bash
docker compose up --build -d
```

### 3. Automated Testing & Scientific Benchmarks

```bash
# Run 16 automated API, ORM, JWT, RBAC & XAI tests with coverage report (82% coverage)
pytest tests/test_api.py -v --cov=backend --cov-report=term-missing

# Run headless Locust concurrency load test (20 concurrent users)
python scripts/run_load_test.py

# Re-run Hyperparameter Tuning, Ablation Study & McNemar's Test
python scripts/run_scientific_experiments.py
```

---

## Documentation Index

- [Usulan Judul T-01 Revisi (Word .docx)](docs/PENGAJUAN_JUDUL_T01_KARNODINATA_REVISI.docx)
- [Product Requirements Document (PRD v4.0)](docs/PRD.md)
- [Software Requirements Specification (SRS v4.0 — IEEE Std 830)](docs/SRS.md)
- [Use Case Specification & Diagrams (v4.0)](docs/USE_CASE.md)
- [5-Layer Verification & ISO/IEC/IEEE 29119-3 Test Report](docs/TESTING_5_LAYERS.md)
- [Mitra UAT & System Usability Scale (SUS) Instrument](docs/UAT_SUS_INSTRUMENT.md)
