# NLPayy

**Multi-Model Indonesian NLP Intent & Sarcasm Comparison Platform**

*Rekayasa Sistem Web Komparasi Algoritma NLP Klasifikasi Intensi Komentar Kebijakan dan Politik YouTube untuk Analisis Opini PT Ivonesia Solusi Data*

---

## Overview

**NLPayy** is a decoupled, REST API-first web application built using the **CRISP-DM** methodology to ingest, preprocess, classify, and benchmark Indonesian YouTube comments on public policy and political discourse across **four distinct NLP paradigms** (with a domain-agnostic architecture capable of generalizing across broader Indonesian social media topics). Developed as an independent academic study utilizing **PT Ivonesia Solusi Data (Ivosights)** as an empirical observation environment, the platform evaluates each model on both classification quality (**Accuracy, Precision, Recall, Macro F1-Score, and Cohen's Kappa**) and local computational efficiency (**Inference Latency** and **RAM/VRAM consumption**).

### Core Capabilities

- **Live YouTube Comment Ingestion & Batch CSV Upload**: Extracts public YouTube comments without login walls via `youtube-comment-downloader`, or ingests local CSV datasets with automated noise filtering (`< 10` characters) and length normalization (`<= 500` characters).
- **Multi-Paradigm NLP Inference (4 Engines)**:
  1. **Custom Rule-Augmented Lexicon**: Weighted Indonesian lexicon with valence shifters (3-token negation window, boosters/diminishers), contrastive clause weighting, rhetorical attack rules, and contextual sarcasm inversion.
  2. **Complement Naive Bayes**: TF-IDF N-grams (1-3, up to 25,000 features) fused with 11 handcrafted structural/sarcasm signal features and temperature probability calibration.
  3. **Support Vector Machine (`LinearSVC`)**: High-dimensional sparse margin classifier with Sigmoid Platt Scaling (`CalibratedClassifierCV`).
  4. **IndoBERT Transformer**: Fine-tuned `indobenchmark/indobert-base-p1` sequence classifier with CUDA GPU acceleration and CPU fallback.
- **Gold Standard Evaluation Suite (`N = 2,000`)**: Isolated per-model benchmarking capturing Accuracy, Macro Precision/Recall/F1, Cohen's Kappa, average inference latency (`ms/text`), and isolated memory footprint (`RAM` / `VRAM` in `MB`).
- **Interactive Analytics, Reporting & Human-in-the-Loop (HITL)**: Intent distribution donut chart, priority complaint filtering with evidence tokens and sarcasm badges, printable A4 report export, label correction queue, dynamic lexicon management, and asynchronous background retraining for Naive Bayes and SVM.

---

## Intent Taxonomy

| Category | Scope & Definition | Representative Example |
| :--- | :--- | :--- |
| `complaint` | Criticism, policy grievances, dissatisfaction, profanity, and contextual sarcasm/irony. | *"Keren banget harga beras melambung tinggi, makasih ya pak bikin rakyat puasa tiap hari!"* |
| `praise` | Genuine appreciation, support, positive feedback, and constructive encouragement. | *"Kebijakan subsidi tepat sasaran ini patut diapresiasi, sangat membantu masyarakat kecil."* |
| `question` | Factual inquiries regarding regulations, schedules, procedures, or technical details. | *"Kapan aturan baru efisiensi anggaran ini mulai berlaku secara resmi di daerah?"* |
| `suggestion` | Constructive recommendations, improvement proposals, and actionable feedback. | *"Sebaiknya pemerintah melakukan audit transparansi anggaran sebelum menaikkan pajak."* |

---

## System Architecture

```mermaid
graph TD
    subgraph Client["Web Interface (HTML5 / Tailwind CSS / JavaScript)"]
        Login["login.html<br>Role Gateway (Guest / Admin)"]
        Ingest["ingestion.html<br>YouTube URL Scrape, CSV Upload & Model Config"]
        Analytics["analytics.html<br>Intent Charts, Gold Benchmark Matrix, HITL & PDF Print"]
        Admin["admin.html<br>Dynamic Lexicon CRUD, HITL Verification & Retrain"]
    end

    subgraph API["Backend AI Engine (Python 3.11 + FastAPI)"]
        Routers["REST API Routers<br>/api/scrape, /api/classify, /api/analyze, /api/benchmark, /api/feedback, /api/admin/*"]
        Preproc["Text Preprocessing & Slang Normalization"]
        Models["Multi-Model Inference Orchestrator<br>Lexicon | ComplementNB | LinearSVC | IndoBERT"]
        Worker["Background Retraining Worker (NB & SVM)"]
    end

    subgraph Storage["Local Structured Storage (CSV / JSON / Model Artifacts)"]
        Gold[("Dataset/gold_standard_testset.csv (2,000)<br>Dataset/gold_benchmark_results.json")]
        Corpus[("Dataset/dataset_general_corpus.csv")]
        HITL[("Dataset/feedback_dataset.csv<br>Dataset/lexicon_dictionary.json")]
        Artifacts[("NaiveBayes/model_naive_bayes.joblib<br>SVM/model_svm.joblib<br>IndoBERT/indobert_general_final/")]
    end

    Login --> Ingest
    Ingest <-->|HTTP / JSON| Routers
    Analytics <-->|HTTP / JSON| Routers
    Admin <-->|HTTP / JSON| Routers

    Routers --> Preproc --> Models
    Routers --> Worker
    Models --> Gold
    Models --> Artifacts
    Routers <--> HITL
    Worker --> Corpus
    Worker --> Artifacts
```

---

## Gold Standard Benchmark Results (`N = 2,000`)

Measured in isolated per-model processes against [`Dataset/gold_standard_testset.csv`](Dataset/gold_standard_testset.csv) (2,000 curated organic Indonesian YouTube comments) on **NVIDIA GeForce RTX 2050 / Windows 11**. Full machine-readable output (including per-class F1 and confusion matrices) is stored in [`Dataset/gold_benchmark_results.json`](Dataset/gold_benchmark_results.json) and served dynamically via `GET /api/benchmark`.

| Algorithm | Accuracy | Macro Precision | Macro Recall | Macro F1 | Cohen's Kappa | Avg Latency | RAM Delta (+) | Peak RAM / VRAM |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Custom Lexicon** | 55.05% | 56.70% | 55.32% | 54.19% | 0.4005 | 0.25 ms | 0.6 MB | 157.0 MB / 0.0 MB |
| **Complement Naive Bayes** | **68.30%** | **68.64%** | **68.57%** | **67.66%** | **0.5777** | 4.31 ms | 24.3 MB | 180.6 MB / 0.0 MB |
| **SVM (LinearSVC)** | 62.00% | 64.01% | 61.92% | 61.80% | 0.4922 | 4.08 ms | 30.6 MB | 186.9 MB / 0.0 MB |
| **IndoBERT (Fine-Tuned)** | 67.45% | 68.10% | 67.49% | 67.22% | 0.5656 | 19.39 ms | 630.4 MB | 786.7 MB / 616.9 MB |

**Key Trade-Off Observation:**
Complement Naive Bayes (`68.30%`, `Kappa = 0.5777`, `4.31 ms`) and IndoBERT (`67.45%`, `Kappa = 0.5656`, `19.39 ms`) achieve the highest classification scores on the strict unseen organic YouTube benchmark, while IndoBERT requires `~630 MB` additional host RAM and `~617 MB` GPU VRAM compared to the Custom Lexicon baseline (`0.25 ms/text`, `0.6 MB` RAM delta).

---

## REST API Reference

| Method | Endpoint | Description |
| :---: | :--- | :--- |
| `GET` | `/api/health` | Backend readiness status and CUDA/CPU accelerator info |
| `GET` | `/api/benchmark` | Empirical Gold Standard (2,000 rows) metrics matrix for all 4 models |
| `GET` | `/api/dataset/download` | Download `gold_standard_testset_2000.csv` |
| `POST` | `/api/scrape` | Extract live public comments from a YouTube video/shorts URL |
| `POST` | `/api/classify` | Single-text inference (`lexicon`, `naive_bayes`, `svm`, `indobert`, or `all`) |
| `POST` | `/api/analyze` | Batch multi-model inference from CSV payload or YouTube URL |
| `POST` | `/api/feedback` | Submit a Human-in-the-Loop label correction |
| `GET` | `/api/admin/feedback-queue` | Retrieve HITL verification queue (`pending`, `approved`, `rejected`, `all`) |
| `POST` | `/api/admin/feedback-verify` | Approve or reject a single HITL feedback record |
| `POST` | `/api/admin/feedback-verify-batch` | Bulk approve or reject HITL feedback records |
| `GET` | `/api/admin/lexicon` | Retrieve dynamic slang map and sentiment weights |
| `POST` | `/api/admin/lexicon/slang` | Create or update a slang normalization rule |
| `POST` | `/api/admin/lexicon/sentiment` | Create or update a weighted sentiment keyword |
| `DELETE` | `/api/admin/lexicon/slang/{word}` | Delete a slang normalization entry |
| `DELETE` | `/api/admin/lexicon/sentiment/{kw}` | Delete a sentiment keyword entry |
| `POST` | `/api/admin/retrain` | Trigger asynchronous background retraining for Naive Bayes and SVM |
| `GET` | `/api/admin/retrain-status` | Poll background retraining progress and evaluation metrics |

Interactive OpenAPI documentation is available at `http://localhost:8000/docs` while running locally.

---

## Project Structure

```text
NLPayy/
├── run_server.py                        # FastAPI / Uvicorn local server launcher
├── run_app.bat                          # Windows quick-start launcher
├── requirements.txt                     # Python dependencies
├── login.html                           # Role gateway (Guest vs Admin)
├── ingestion.html                       # Page 1: YouTube scraper, CSV upload & model selection
├── analytics.html                       # Page 2: Intent charts, Gold benchmark matrix, HITL & PDF print
├── admin.html                           # Admin panel: Dynamic lexicon, HITL queue & background retrain
├── backend/
│   ├── config.py                        # Centralized dataset & model path configuration
│   ├── main.py                          # FastAPI application entrypoint & static page routes
│   ├── routers/
│   │   ├── classify.py                  # /api/classify, /api/analyze, /api/benchmark
│   │   ├── scrape.py                    # /api/scrape (YouTube)
│   │   ├── feedback.py                  # /api/feedback & /api/admin/feedback-*
│   │   ├── lexicon.py                   # /api/admin/lexicon/*
│   │   └── retrain.py                   # /api/admin/retrain & /retrain-status
│   └── services/
│       ├── model_service.py             # Unified 4-model inference & Gold benchmark loader
│       ├── scrape_service.py            # YouTube comment extraction service
│       ├── feedback_service.py          # HITL CSV persistence layer
│       ├── lexicon_service.py           # Dynamic lexicon JSON manager
│       └── retrain_service.py           # Asynchronous NB & SVM training worker
├── Lexicon/
│   ├── lexicon_classifier.py            # Rule-augmented lexicon engine
│   ├── lexicon_dictionary.py            # Indonesian slang map & weighted intent dictionaries
│   └── compare_algorithms.py            # CLI multi-model benchmark script (Gold Standard 2,000)
├── NaiveBayes/
│   ├── naive_bayes_classifier.py        # ComplementNB + TF-IDF + 11 structural features
│   └── model_naive_bayes.joblib         # Pretrained Naive Bayes artifact
├── SVM/
│   ├── svm_classifier.py                # Calibrated LinearSVC + TF-IDF + 11 structural features
│   └── model_svm.joblib                 # Pretrained SVM artifact
├── IndoBERT/
│   ├── indobert_classifier.py           # IndoBERT PyTorch inference engine (GPU/CPU)
│   ├── NLPayy_IndoBERT_Training.ipynb   # Google Colab fine-tuning notebook
│   └── indobert_general_final/          # Tokenizer & model config (weights gitignored >100 MB)
├── Dataset/
│   ├── gold_standard_testset.csv        # Curated 2,000-row Gold Standard benchmark set
│   ├── gold_benchmark_results.json      # Official benchmark metrics (Kappa, Latency, RAM)
│   ├── dataset_general_corpus.csv       # Multi-domain training corpus
│   ├── feedback_dataset.csv             # HITL correction log
│   ├── lexicon_dictionary.json          # Dynamic lexicon storage
│   └── sample_analysis_data.json        # Fallback sample data (120 organic YouTube comments)
└── docs/
    ├── PRD.md                           # Product Requirements Document (v3.0)
    ├── SRS.md                           # Software Requirements Specification — IEEE 830 (v3.0)
    └── USE_CASE.md                      # Use Case Specification & Diagrams (v3.0)
```

---

## Getting Started (Local Development)

### Prerequisites

- Python 3.11+
- Optional: NVIDIA GPU with CUDA support for accelerated IndoBERT inference

### Installation

```bash
git clone https://github.com/Karnodinata/NLPayy.git
cd NLPayy
pip install -r requirements.txt
```

> **Note on IndoBERT Model Weights:** Because `model.safetensors` (~475 MB) exceeds GitHub's 100 MB file limit, the fine-tuned IndoBERT binary weight file is excluded via `.gitignore`. To enable local IndoBERT inference after cloning, fine-tune and export weights via [`IndoBERT/NLPayy_IndoBERT_Training.ipynb`](IndoBERT/NLPayy_IndoBERT_Training.ipynb) and place `model.safetensors` inside `IndoBERT/indobert_general_final/`. Custom Lexicon, Naive Bayes, and SVM work out of the box.

### Running the Application

```bash
python run_server.py
```

Once running, open your browser:

- **Ingestion & Configuration:** `http://localhost:8000/ingestion.html`
- **Analytics & Gold Benchmark Dashboard:** `http://localhost:8000/analytics.html`
- **Admin Panel (HITL & Dynamic Lexicon):** `http://localhost:8000/admin.html`
- **Swagger / OpenAPI Docs:** `http://localhost:8000/docs`

### Running CLI Benchmarks

```bash
# Multi-model CLI evaluation on Gold Standard (2,000 comments)
python Lexicon/compare_algorithms.py

# Single-comment CLI tests
python Lexicon/lexicon_classifier.py --test "Jalanan rusak parah tapi tidak ada perbaikan"
python NaiveBayes/naive_bayes_classifier.py --test "Kebijakan subsidi ini sangat membantu masyarakat"
python SVM/svm_classifier.py --test "Kapan aturan efisiensi anggaran ini mulai berlaku?"
python IndoBERT/indobert_classifier.py --test "Sebaiknya dilakukan evaluasi menyeluruh terlebih dahulu"
```

---

## Specification Documentation

All engineering documents in [`docs/`](docs/) are aligned with the official thesis proposal and current implementation:

- [Product Requirements Document (PRD v3.0)](docs/PRD.md)
- [Software Requirements Specification (SRS v3.0 — IEEE Std 830)](docs/SRS.md)
- [Use Case Specification & Diagrams (v3.0)](docs/USE_CASE.md)

---

## Research Context & Status

- **Observation Partner:** PT Ivonesia Solusi Data (Ivosights) — independent academic study and empirical observation environment
- **Development Stage:** Active Local Development (pre-production; server-side authentication hardening and external deployment configuration are planned for post-development stages)
- **Methodology:** CRISP-DM (Business Understanding, Data Understanding, Data Preparation, Modeling, Evaluation, Deployment)
