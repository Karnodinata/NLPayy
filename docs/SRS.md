# Software Requirements Specification (SRS)
## Rekayasa Sistem Web Komparasi Algoritma NLP Klasifikasi Intensi Komentar Kebijakan dan Politik YouTube untuk Analisis Opini PT Ivonesia Solusi Data

- **Dokumen**: Software Requirements Specification (SRS)
- **Standar Format**: IEEE Std 830-1998
- **Mitra Industri**: PT Ivonesia Solusi Data (Ivosights) — Tim Cakradata
- **Metodologi**: CRISP-DM (*Cross-Industry Standard Process for Data Mining*)
- **Pola Arsitektur**: *Decoupled / API-First Web Architecture*
  - **Backend AI Engine**: Python 3.11 + FastAPI + Uvicorn
  - **Frontend Web App**: HTML5, Tailwind CSS, JavaScript (served via FastAPI)
  - **Data Storage**: File-Based Storage (`CSV`, `JSON`) + Artefak Model (`.joblib`, PyTorch/HuggingFace)
- **Versi**: 3.0.0 (Selaras Proposal Resmi TA & Implementasi Aktual)
- **Status**: Active Development (Infrastruktur Lokal)

---

## 1. Pendahuluan (Introduction)

### 1.1 Tujuan
Dokumen SRS ini mendefinisikan spesifikasi kebutuhan fungsional dan non-fungsional perangkat lunak **NLPayy**, yaitu sistem web komparasi 4 paradigma algoritma NLP untuk mengklasifikasikan intensi (`complaint`, `praise`, `question`, `suggestion`) dan mendeteksi sarkasme pada komentar kebijakan pemerintah dan isu politik di YouTube berbahasa Indonesia, dengan memanfaatkan lingkungan kerja **PT Ivonesia Solusi Data (Ivosights)** sebagai sarana studi observasi ilmiah mandiri.

### 1.2 Ruang Lingkup Produk
1. **Backend REST API (Python FastAPI)**:
   - Ekstraksi komentar publik YouTube (`POST /api/scrape`).
   - Prapemrosesan teks & normalisasi slang Indonesia.
   - Inferensi satuan (`POST /api/classify`) dan massal/batch multi-model (`POST /api/analyze`) untuk 4 algoritma:
     1. *Custom Rule-Augmented Lexicon*
     2. *Complement Naive Bayes* (TF-IDF N-gram 1–3 + 11 fitur sinyal struktural)
     3. *Support Vector Machine* (`LinearSVC` + Platt Scaling / `CalibratedClassifierCV`)
     4. *IndoBERT Transformer* (`indobenchmark/indobert-base-p1` *fine-tuned*)
   - Penyajian metrik evaluasi Gold Standard 2.000 data (`GET /api/benchmark`): Accuracy, Precision, Recall, Macro F1-Score, Cohen's Kappa, Latency (ms/teks), dan konsumsi memori RAM/VRAM (MB).
   - Manajemen umpan balik koreksi label *Human-in-the-Loop* (`/api/feedback`, `/api/admin/feedback-*`), manajemen kamus dinamis (`/api/admin/lexicon/*`), dan pelatihan ulang asinkron (`/api/admin/retrain`).
2. **Frontend Web Application (HTML/CSS/JavaScript)**:
   - **Auth Gateway (`login.html`)**: Pemilihan akses peran (*Guest* vs *Admin*).
   - **Page 1 (`ingestion.html`)**: Ingesti via URL YouTube / unggah CSV, unduh Gold Standard CSV (2.000 baris), dan konfigurasi model.
   - **Page 2 (`analytics.html`)**: Diagram donat distribusi intensi, kartu KPI, matriks komparasi 4 model dari `/api/benchmark` (termasuk Cohen's Kappa, Latency, RAM), tabel keluhan prioritas + evidence/badge sarkasme, modal koreksi HITL, dan cetak laporan PDF format A4 (`window.print()`).
   - **Panel Admin (`admin.html`)**: Verifikasi koreksi HITL, CRUD kamus leksikon/slang, dan pemicu *background retraining* NB & SVM.

### 1.3 Definisi & Akronim
- **CRISP-DM**: *Cross-Industry Standard Process for Data Mining*.
- **REST API / FastAPI**: Layanan antarmuka HTTP/JSON berbasis Python untuk inferensi dan evaluasi model.
- **Cohen's Kappa ($\kappa$)**: Metrik reliabilitas kesepakatan klasifikasi yang memperhitungkan kemungkinan kesepakatan secara kebetulan (*chance agreement*).
- **HITL**: *Human-in-the-Loop*, alur verifikasi koreksi manusia atas prediksi model.
- **RAM / RSS**: *Resident Set Size*, konsumsi memori utama proses lokal saat memuat dan menjalankan inferensi model (diukur dalam MB via `psutil`).

---

## 2. Deskripsi Umum (Overall Description)

### 2.1 Arsitektur Sistem

```mermaid
graph TD
    subgraph Client_Browser["Antarmuka Web (HTML / Tailwind CSS / JavaScript)"]
        UI_Login["login.html<br>Auth Gateway (Guest vs Admin)"]
        UI_Page1["ingestion.html<br>YouTube URL Scrape / Upload CSV & Model Config"]
        UI_Page2["analytics.html<br>Donut Chart, Matriks Gold 4 Model, Tabel HITL, Cetak PDF"]
        UI_Admin["admin.html<br>Kamus Leksikon Dinamis, Verifikasi HITL, Background Retrain"]
    end

    subgraph Backend_FastAPI["Backend AI Engine (Python 3.11 + FastAPI)"]
        Router["FastAPI Routers<br>(classify, scrape, feedback, lexicon, retrain)"]
        ScrapeSvc["YouTube Scrape Service<br>(youtube-comment-downloader)"]
        ModelSvc["Model Orchestration Service"]
        RetrainSvc["Background Retrain Thread<br>(NB & SVM)"]

        subgraph Engines["4 Paradigma Algoritma NLP"]
            M1["1. Custom Lexicon + Valence & Sarcasm"]
            M2["2. Complement Naive Bayes (TF-IDF + 11 Sinyal)"]
            M3["3. LinearSVC Calibrated (Platt Scaling)"]
            M4["4. IndoBERT-base-p1 (PyTorch GPU/CPU)"]
        end
    end

    subgraph File_Storage["Penyimpanan Berkas Lokal (Dataset/ & Model/)"]
        F_Gold[("gold_standard_testset.csv (2.000)<br>gold_benchmark_results.json")]
        F_Corpus[("dataset_general_corpus.csv")]
        F_HITL[("feedback_dataset.csv<br>lexicon_dictionary.json")]
        F_Bin[("model_naive_bayes.joblib<br>model_svm.joblib<br>indobert_general_final/")]
    end

    UI_Login --> UI_Page1
    UI_Page1 <-->|HTTP / JSON| Router
    UI_Page2 <-->|HTTP / JSON| Router
    UI_Admin <-->|HTTP / JSON| Router

    Router --> ScrapeSvc
    Router --> ModelSvc
    Router --> RetrainSvc
    ModelSvc --> M1 & M2 & M3 & M4
    ModelSvc --> F_Gold
    M2 & M3 & M4 --> F_Bin
    Router <--> F_HITL
    RetrainSvc --> F_Corpus
    RetrainSvc --> F_Bin
```

### 2.2 Lingkungan Operasi (Infrastruktur Lokal)
- **Sistem Operasi**: Windows 11 (pengembangan utama) / Linux / macOS.
- **Runtime & Pustaka Python**: Python 3.11, FastAPI, Uvicorn, Scikit-Learn, PyTorch (CUDA/CPU), Hugging Face Transformers, Pandas, NumPy, SciPy, Joblib, Psutil, `youtube-comment-downloader`.
- **Browser**: Chromium/Chrome, Edge, atau Firefox modern untuk rendering UI dan *Print-to-PDF* A4.
- **Penyimpanan**: Sistem berkas lokal berformat `CSV`, `JSON`, `.joblib`, dan direktori model PyTorch (`safetensors`/bin).

---

## 3. Kebutuhan Fungsional (Functional Requirements)

### 3.1 Akses & Ingesti Data
| Kode | Nama Kebutuhan | Deskripsi Fungsional |
| :--- | :--- | :--- |
| **FR-00** | **Pemilihan Peran Akses** | Menyediakan halaman gerbang (`login.html`) untuk memilih sesi *Guest* (Analis) atau *Admin* (Knowledge Engineer) yang disimpan di `sessionStorage` pada lingkungan pengembangan lokal. |
| **FR-01** | **Ekstraksi Komentar YouTube** | Menerima URL video/shorts YouTube publik pada Page 1 dan memanggil `POST /api/scrape` untuk menarik komentar asli beserta opsi jumlah (`limit`) dan urutan (`top`/`newest`). |
| **FR-02** | **Unggah & Unduh Batch CSV** | Menerima unggahan berkas `.csv` pada Page 1, mendeteksi kolom teks komentar otomatis, memfilter noise (`< 10` karakter) dan membatasi panjang (`<= 500` karakter), serta menyediakan unduhan dataset acuan Gold Standard (`GET /api/dataset/download`). |
| **FR-03** | **Konfigurasi Mode Model** | Menyediakan pemilihan 1 algoritma (*Single Model*) atau lebih dari 1 hingga keempat algoritma sekaligus (*Benchmark Mode*). |

### 3.2 Prapemrosesan & 4 Mesin Klasifikasi NLP
| Kode | Nama Kebutuhan | Deskripsi Fungsional |
| :--- | :--- | :--- |
| **FR-04** | **Text Preprocessing & Normalisasi Slang** | Membersihkan mention, URL, hashtag, *case folding*, reduksi karakter elongasi, dan normalisasi bahasa gaul memakai `SLANG_MAP`. |
| **FR-05** | **Custom Lexicon Classifier** | Menghitung skor 4 intensi dengan *valence shifters* (negasi jendela 3 token, booster/diminisher), pemisahan klausa kontras (`tapi`, `padahal` bobot $1.8\times$), serta deteksi pertanyaan retoris & sarkasme. |
| **FR-06** | **Complement Naive Bayes** | Klasifikasi probabilistik menggunakan `ComplementNB`/`MultinomialNB` dengan TF-IDF N-gram (1–3), 11 fitur sinyal struktural, dan kalibrasi temperatur. |
| **FR-07** | **Support Vector Machine (SVM)** | Klasifikasi margin hiperbidang menggunakan `LinearSVC` yang dikalibrasi probabilitasnya via `CalibratedClassifierCV` (Platt Sigmoid Scaling). |
| **FR-08** | **IndoBERT Transformer** | Inferensi *deep learning* berbasis `indobenchmark/indobert-base-p1` *fine-tuned* dengan dukungan batch inference pada GPU CUDA atau fallback CPU. |
| **FR-09** | **Deteksi Sarkasme Kontekstual** | Mendeteksi ketidaksesuaian semantik (*semantic incongruity*) antara pujian semu dan topik krisis/keluhan publik serta menandai indikator `is_sarcasm`. |

### 3.3 Evaluasi, Visualisasi Dashboard & HITL
| Kode | Nama Kebutuhan | Deskripsi Fungsional |
| :--- | :--- | :--- |
| **FR-10** | **Visualisasi Distribusi 4 Intensi** | Menampilkan kartu KPI dan diagram donat SVG pada `analytics.html` untuk persentase & jumlah `complaint`, `praise`, `question`, dan `suggestion`. |
| **FR-11** | **Tabel Keluhan Prioritas & Filter** | Menyediakan filter kategori (default `COMPLAINT`), pencarian kata kunci/username, slider ambang confidence, pagination, evidence token, dan lencana `SARKASME`. |
| **FR-12** | **Matriks Komparasi Gold Standard (2.000 Data)** | Menyajikan perbandingan empiris 4 model dari `GET /api/benchmark` (`gold_benchmark_results.json`) meliputi **Accuracy, Precision, Recall, Macro F1-Score, Cohen's Kappa ($\kappa$), Latency (ms/teks), dan konsumsi RAM (MB)**. |
| **FR-13** | **Cetak / Export Laporan PDF (A4)** | Menyusun dokumen laporan resmi siap cetak (Matriks Evaluasi 4 Model + Lampiran Komentar) melalui dialog cetak browser (`window.print()`). |
| **FR-14** | **Human-in-the-Loop Feedback** | Memungkinkan pengguna mengoreksi label prediksi dari tabel `analytics.html` dan menyimpannya ke `Dataset/feedback_dataset.csv` via `POST /api/feedback`. |
| **FR-15** | **Manajemen Kamus Dinamis** | Menyediakan CRUD pemetaan slang dan bobot sentimen (`Dataset/lexicon_dictionary.json`) di Panel Admin (`admin.html`). |
| **FR-16** | **Verifikasi Feedback & Background Retraining** | Memungkinkan Admin menyetujui/menolak koreksi HITL (`POST /api/admin/feedback-verify`) serta memicu pelatihan ulang asinkron NB & SVM (`POST /api/admin/retrain`) dengan polling progres (`GET /api/admin/retrain-status`). |

---

## 4. Kebutuhan Non-Fungsional (Non-Functional Requirements)

### 4.1 Kinerja & Pengukuran Efisiensi Lokal
- **NFR-01 (Profil Latency)**: Sistem wajib mencatat dan menampilkan rata-rata *inference latency* (ms/teks) tiap model saat evaluasi benchmark lokal.
- **NFR-02 (Profil Memori RAM)**: Evaluasi benchmark wajib mencatat delta & puncak konsumsi RAM proses (`psutil` RSS dalam MB, serta puncak VRAM GPU untuk IndoBERT) secara terisolasi per model agar selisih kebutuhan sumber daya tercatat objektif.
- **NFR-03 (Non-Blocking Retraining)**: Proses pelatihan ulang NB & SVM dijalankan pada thread latar belakang agar endpoint status dan UI tetap responsif.

### 4.2 Reliabilitas, Evaluasi & Keterbacaan
- **NFR-04 (Reliabilitas Evaluasi)**: Evaluasi komparasi wajib dilakukan pada dataset acuan Gold Standard minimal **2.000 data** (`Dataset/gold_standard_testset.csv`) menggunakan metrik `Accuracy`, `Precision`, `Recall`, `Macro F1-Score`, dan `Cohen's Kappa`.
- **NFR-05 (Penanganan Input Tidak Valid)**: Teks kosong, URL YouTube tidak valid, atau intent di luar 4 kelas wajib mengembalikan status validasi (`400`/`422`) tanpa menyebabkan *crash* server (`500`).
- **NFR-06 (Transparansi & Explainability)**: Hasil prediksi menyediakan probabilitas per kelas, skor keyakinan, catatan sarkasme, serta *evidence tokens* (untuk Lexicon).

### 4.3 Pengujian & Tahap Keamanan
- **NFR-07 (API & Black-Box Testing)**: Seluruh endpoint utama (`GET /api/health`, `GET /api/benchmark`, `POST /api/classify`, `POST /api/analyze`, `POST /api/feedback`, `/api/admin/*`) dapat diuji otomatis (Pytest/TestClient/Postman) serta diverifikasi dengan skenario *black-box testing* antarmuka web.
- **NFR-08 (Keamanan Tahap Pengembangan vs Produksi)**: Sanitasi output HTML (`escapeHtml`) diterapkan pada tampilan komentar pengguna di tabel analisis untuk mencegah kerusakan DOM/XSS. Pengerasan keamanan tingkat produksi (autentikasi token backend, hashing kredensial, pembatasan CORS, dan pembatasan ukuran payload) dicatat sebagai prasyarat sebelum deployment eksternal.

---

## 5. Spesifikasi Endpoint REST API & Skema Berkas

### 5.1 Daftar Endpoint Utama FastAPI
| Method | Endpoint | Fungsi |
| :---: | :--- | :--- |
| `GET` | `/api/health` | Status server & deteksi akselerator GPU/CPU |
| `GET` | `/api/benchmark` | Matriks benchmark empiris 4 model pada Gold Standard (2.000 data) |
| `GET` | `/api/dataset/download` | Unduh `gold_standard_testset_2000.csv` |
| `POST` | `/api/scrape` | Ekstraksi komentar publik dari URL video YouTube |
| `POST` | `/api/classify` | Inferensi 1 teks (single model atau `model="all"`) |
| `POST` | `/api/analyze` | Inferensi batch dari CSV atau URL YouTube untuk 1–4 model |
| `POST` | `/api/feedback` | Simpan koreksi HITL pengguna ke `feedback_dataset.csv` |
| `GET/POST` | `/api/admin/feedback-queue`, `/feedback-verify`, `/feedback-verify-batch` | Daftar & verifikasi antrean HITL |
| `GET/POST/DELETE` | `/api/admin/lexicon`, `/slang`, `/sentiment` | CRUD kamus leksikon dinamis (`lexicon_dictionary.json`) |
| `POST/GET` | `/api/admin/retrain`, `/api/admin/retrain-status` | Pemicu & polling pelatihan ulang NB & SVM |

### 5.2 Skema Berkas Penyimpanan Data
1. **`Dataset/gold_standard_testset.csv`**: Dataset acuan benchmark terkurasi (**2.000 baris**) dengan kolom `video_id`, `video_url`, `comment_id`, `username`, `likes`, `timestamp`, `topic`, `komentar_raw`, `komentar_bersih`, `kategori_komentar`.
2. **`Dataset/gold_benchmark_results.json`**: Hasil evaluasi empiris terstruktur 4 model (Accuracy, Precision, Recall, Macro F1, Weighted F1, Cohen's Kappa, Latency ms, RAM MB, Peak RAM, VRAM, Confusion Matrix).
3. **`Dataset/dataset_general_corpus.csv`**: Korpus pelatihan model ML (`komentar_raw`, `komentar_bersih`, `kategori_komentar`).
4. **`Dataset/feedback_dataset.csv`**: Log koreksi HITL (`id`, `timestamp`, `comment_id`, `raw_text`, `previous_intent`, `corrected_intent`, `notes`, `status`).
5. **`Dataset/lexicon_dictionary.json`**: Kamus slang & bobot sentimen dinamis (`slang_map`, `sentiment_weights`).
