# Software Requirements Specification (SRS)
## Rekayasa Sistem Web Komparasi Algoritma NLP Klasifikasi Intensi Komentar Kebijakan dan Politik YouTube untuk Analisis Opini PT Ivonesia Solusi Data

- **Dokumen**: Software Requirements Specification (SRS)
- **Standar Format**: IEEE Std 830-1998
- **Program Studi & Skema**: D4 Teknologi Rekayasa Perangkat Lunak (Politeknik Negeri Subang) — **Skema 2: AI/Data Mining**
- **Mitra Studi Observasi & Validasi R&D**: PT Ivonesia Solusi Data (Ivosights)
- **Metodologi**: SDLC *Prototyping* dengan Sub-Proses CRISP-DM (*Cross-Industry Standard Process for Data Mining*)
- **Arsitektur Sistem**:
  - **Backend**: Python 3.11 + FastAPI + SQLAlchemy 2.x + PyJWT + bcrypt
  - **Basis Data**: PostgreSQL Cloud (Supabase) dengan Fallback Otomatis SQLite Lokal (WAL mode)
  - **Frontend**: HTML5, Tailwind CSS, JavaScript Modular
  - **Container & CI**: Docker (`Dockerfile`, `docker-compose.yml`) & GitHub Actions CI
- **Versi**: 4.0.0

---

## 1. Pendahuluan

### 1.1 Tujuan
Dokumen ini mendefinisikan spesifikasi kebutuhan fungsional, non-fungsional, skema basis data relasional, dan antarmuka REST API perangkat lunak **NLPayy** untuk membandingkan empat paradigma algoritma NLP beserta atribusi **Explainable AI (XAI)** tingkat token dan **Active Learning Human-in-the-Loop (HITL)** pada komentar kebijakan pemerintah dan isu politik di YouTube berbahasa Indonesia.

### 1.2 Definisi & Akronim
- **RBAC**: *Role-Based Access Control* tiga tingkat (`viewer`, `analyst`, `admin`) berbasis token Bearer JWT HS256.
- **XAI**: *Explainable AI*, ekstraksi bobot kata/token pemicu prediksi pada masing-masing algoritma.
- **Active Learning**: Pengurutan antrean audit manusia berdasarkan skor ketidaksepakatan antar-model (*disagreement*) dan ketidakpastian margin probabilitas (*uncertainty*).
- **McNemar's Test**: Uji signifikansi statistik non-parametrik pada prediksi berpasangan (*paired nominal data*).

---

## 2. Arsitektur & Skema Basis Data Relasional (ERD)

```mermaid
erDiagram
    USERS {
        int id PK
        string username UK
        string full_name
        string password_hash
        string role
        boolean is_active
        datetime created_at
    }
    ANALYSIS_SESSIONS {
        int id PK
        string session_uid UK
        string source_type
        string source_ref
        text models_used_json
        string active_model
        int total_analyzed
        int skipped_noise_count
        string created_by
        datetime created_at
    }
    COMMENT_PREDICTIONS {
        int id PK
        int session_id FK
        string comment_code
        string username
        text raw_text
        string consensus_intent
        boolean is_sarcasm
        float uncertainty_score
        float disagreement_score
        text predictions_json
        text xai_tokens_json
        datetime created_at
    }
    HITL_REVIEWS {
        int id PK
        string feedback_code UK
        int prediction_id FK
        string comment_id
        text raw_text
        string previous_intent
        string corrected_intent
        float uncertainty_score
        float disagreement_score
        text notes
        string status
        string submitted_by
        string reviewed_by
        datetime created_at
        datetime reviewed_at
    }
    EXPERIMENT_RUNS {
        int id PK
        string run_code UK
        string model_key
        string model_name
        string run_type
        int train_size
        int test_size
        text hyperparameters_json
        float accuracy
        float macro_f1
        float cohen_kappa
        float latency_ms
        float ram_mb
        text confusion_matrix_json
        datetime created_at
    }
    LEXICON_TERMS {
        int id PK
        string term_type
        string term_key
        string formal_target
        string intent
        float weight
        string updated_by
        datetime updated_at
    }

    ANALYSIS_SESSIONS ||--o{ COMMENT_PREDICTIONS : contains
    COMMENT_PREDICTIONS ||--o{ HITL_REVIEWS : audited_by
```

---

## 3. Kebutuhan Fungsional (Functional Requirements)

| Kode | Nama Kebutuhan | Spesifikasi Teknis |
| :--- | :--- | :--- |
| **FR-00** | **Autentikasi JWT & 3-Role RBAC** | Memvalidasi kredensial menggunakan `bcrypt` terhadap tabel `users`, menerbitkan token JWT HS256 (`POST /api/auth/login`), dan menegakkan hak akses `viewer`, `analyst`, serta `admin`. |
| **FR-01** | **Ekstraksi Komentar YouTube** | Menarik komentar publik via `POST /api/scrape` dengan retry otomatis 3x dan mekanisme `live_cached` agar tidak terjadi *double-scraping*. |
| **FR-02** | **Unggah Batch CSV & Filter Noise** | Mendeteksi kolom teks komentar otomatis, menyaring komentar `< 10` karakter sebagai noise, dan memotong komentar `> 500` karakter. |
| **FR-03** | **Inferensi 4 Paradigma NLP** | Menjalankan klasifikasi 4 kelas intensi (`complaint, praise, question, suggestion`) + deteksi sarkasme pada *Custom Lexicon*, *Complement NB*, *LinearSVC*, dan *IndoBERT*. |
| **FR-04** | **Explainable AI (XAI) Tingkat Token** | Menghasilkan skor atribusi kata (`xai_tokens`) spesifik paradigma (bobot aturan leksikon, log-odds NB, koefisien hyperplane SVM, dan agregasi `[CLS]` self-attention WordPiece IndoBERT) serta menyorotnya di UI. |
| **FR-05** | **Persistensi Sesi & Active Learning** | Menyimpan setiap sesi analisis ke `analysis_sessions` dan `comment_predictions` beserta `uncertainty_score` dan `disagreement_score` untuk pengurutan prioritas Active Learning. |
| **FR-06** | **Koreksi & Verifikasi HITL** | Mengizinkan `Analyst`/`Admin` mengirim koreksi (`POST /api/feedback`) ke `hitl_reviews` dan mengizinkan `Admin` menyetujui/menolak secara tunggal atau massal. |
| **FR-07** | **Kamus Leksikon Dinamis** | Menyediakan CRUD pemetaan kata slang dan bobot sentimen pada tabel `lexicon_terms` yang tersinkron langsung ke runtime tanpa *restart* server. |
| **FR-08** | **Retraining & Experiment Registry** | Menjalankan pelatihan ulang asinkron NB & SVM pada korpus + HITL `approved`, mengevaluasi pada 2.000 unseen gold test set, dan menyimpan Confusion Matrix 4x4 ke `experiment_runs`. |
| **FR-09** | **Uji Statistik & Ablation API** | Menyajikan hasil McNemar's Test berpasangan, Ablation Study, dan Hyperparameter Tuning melalui `GET /api/statistical-tests` serta visualisasi di `admin.html`. |
| **FR-10** | **Ekspor Laporan Multi-Format** | Mendukung ekspor hasil analisis dan matriks evaluasi ke format **PDF A4**, **CSV UTF-8 BOM**, dan **Excel (`.xls`)**. |

---

## 4. Kebutuhan Non-Fungsional (Non-Functional Requirements)

- **NFR-01 (Kinerja & Konkurensi)**: Endpoint inferensi model klasik + XAI wajib memiliki *p95 latency* `< 500 ms` pada beban 20 pengguna konkuren dengan *error rate* `< 1%` (terverifikasi aktual: **p95 = 25,0 ms**, **error = 0,0%**, throughput **85,84 RPS**).
- **NFR-02 (Ketahanan Basis Data / Resiliensi Offline)**: Sistem wajib otomatis beralih (*auto-fallback*) ke SQLite lokal (WAL mode) tanpa *crash* apabila koneksi internet ke PostgreSQL Supabase terputus.
- **NFR-03 (Integritas Evaluasi Zero-Leakage)**: Dataset `gold_standard_testset.csv` (2.000 baris) dilarang masuk ke proses pelatihan atau tuning mana pun (0% kebocoran data).
- **NFR-04 (Keamanan Aplikasi)**: Kata sandi wajib di-hash dengan `bcrypt` (12 rounds), endpoint mutasi wajib memvalidasi tanda tangan JWT, dan seluruh rendering teks komentar di DOM wajib di-escape (`escapeHtml`) untuk mencegah XSS.
- **NFR-05 (Cakupan Pengujian Otomatis)**: Suite pengujian otomatis `pytest` wajib mempertahankan *statement coverage* backend minimal **80%** (terverifikasi aktual: **82%**) dan berjalan otomatis pada GitHub Actions CI.
