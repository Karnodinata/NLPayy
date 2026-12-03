# Product Requirements Document (PRD)
## NLPayy: Sistem Web Komparasi Algoritma NLP Klasifikasi Intensi Komentar YouTube

- **Judul Tugas Akhir**: *Rekayasa Sistem Web Komparasi Algoritma NLP Klasifikasi Intensi Komentar Kebijakan dan Politik YouTube untuk Analisis Opini PT Ivonesia Solusi Data*
- **Skema**: Tugas Akhir Berbasis Mitra Industri (S1 Teknik Informatika)
- **Mitra Industri**: PT Ivonesia Solusi Data (Ivosights) — Jl. Tebet Raya No. 62, Tebet Timur, Jakarta Selatan 12820
- **Penanggung Jawab Mitra**: Hanif Hamzah (Manager Human Capital) & Tim Cakradata (validasi data primer)
- **Metodologi Pengembangan**: CRISP-DM (*Cross-Industry Standard Process for Data Mining*)
- **Pola Arsitektur**: *Decoupled / API-First Web Architecture*
  - **Backend AI Engine & REST API**: Python 3.11 + FastAPI + Uvicorn (Scikit-Learn, PyTorch, Transformers, Psutil, `youtube-comment-downloader`)
  - **Antarmuka Web (Frontend)**: HTML5, Tailwind CSS, JavaScript (Vanilla Modular Pages)
  - **Penyimpanan Data**: Berbasis Berkas Terstruktur (`CSV` & `JSON`) + Artefak Model (`.joblib` & PyTorch Weights)
- **Versi**: 3.0.0 (Diselaraskan dengan Proposal Resmi TA & Implementasi Aktual)
- **Status**: Active Development (Infrastruktur Lokal — Tahap Pengembangan)

---

## 1. Executive Summary & Latar Belakang Masalah

### 1.1 Bukti Masalah di Lingkungan Mitra (PT Ivonesia Solusi Data / Ivosights)
PT Ivonesia Solusi Data (Ivosights) bergerak di bidang analitik data, *social listening*, dan pemantauan media digital. Penelitian tugas akhir ini memanfaatkan lingkungan kerja mitra sebagai sarana studi observasi ilmiah secara objektif dan mandiri. Berdasarkan observasi selama aktivitas magang, analisis percakapan publik pada kolom komentar kebijakan pemerintah dan isu politik di YouTube memiliki kompleksitas linguistik tinggi:
1. **Bahasa Tidak Baku (*Slang*) & Singkatan Ekstrem**: Pergeseran istilah gaul, elongasi huruf (*parahhhh*), dan singkatan percakapan internet Indonesia.
2. **Variasi Dimensi Intensi Opini**: Pemetaan sentimen polaritas standar saja tidak cukup; dibutuhkan pemetaan intensi ke dalam 4 kelas (`complaint`, `praise`, `question`, `suggestion`).
3. **Ekspresi Sarkasme & Ironi Kontekstual**: Pujian semu yang disandingkan dengan kritik kebijakan/krisis publik sehingga kerap mengaburkan polaritas sentimen sebenarnya.
4. **Kebutuhan Evaluasi *Trade-Off* Lintas Paradigma di Infrastruktur Lokal**: Dibutuhkan komparasi objektif antara pendekatan berbasis aturan (*Lexicon-Based*), *machine learning* klasik (*Naive Bayes*, *SVM*), dan *deep learning* (*IndoBERT*) dari sisi akurasi, reliabilitas kesepakatan (*Cohen's Kappa*), waktu inferensi (*latency*), serta efisiensi konsumsi memori (*RAM*).

### 1.2 Visi & Solusi Produk
NLPayy merekayasa sistem aplikasi web berbasis metodologi **CRISP-DM** dengan arsitektur **REST API (FastAPI)** dan antarmuka web modern yang terdiri atas **4 tampilan terpadu**:
- **Auth Gateway (`login.html`)**: Pemilihan peran akses (*Guest/Analis* vs *Admin/Knowledge Engineer*) untuk memisahkan alur kerja analisis dan panel audit data.
- **Page 1 — Data Ingestion & Algorithm Config (`ingestion.html`)**: Penarikan komentar YouTube publik secara langsung (*live scraping* via URL) atau unggah berkas CSV (termasuk unduh dataset acuan Gold Standard 2.000 data), disertai pemilihan model tunggal atau mode komparasi 4 model.
- **Page 2 — Analytics Dashboard & Report (`analytics.html`)**: Visualisasi distribusi 4 intensi (diagram donat & kartu KPI), matriks komparasi 4 model berbasis Gold Standard 2.000 data (Accuracy, Macro F1, Cohen's Kappa, Latency, RAM), tabel keluhan prioritas & indikator sarkasme, koreksi *Human-in-the-Loop (HITL)*, serta cetak laporan A4 (*Export PDF*).
- **Panel Admin HITL & Knowledge Base (`admin.html`)**: Manajemen kamus leksikon dinamis (`slang_map` dan bobot sentimen), verifikasi koreksi label pengguna (`feedback_dataset.csv`), serta pemicu pelatihan ulang (*background retraining*) model Naive Bayes dan SVM.

---

## 2. Kategori Klasifikasi (4 Intensi + Indikator Sarkasme)

| Kategori | Definisi & Cakupan | Contoh Komentar YouTube |
| :--- | :--- | :--- |
| **`complaint`** | Keluhan, kritik kebijakan, protes publik, ketidakpuasan, makian, serta sarkasme/ironi. | *"Keren banget harga beras melambung tinggi, makasih ya pak bikin rakyat puasa tiap hari!"* |
| **`praise`** | Pujian tulus, apresiasi kinerja/program, dukungan positif, dan harapan baik. | *"Kebijakan subsidi tepat sasaran ini patut diapresiasi, sangat membantu masyarakat kecil."* |
| **`question`** | Pertanyaan informasi faktual (aturan, jadwal berlaku, prosedur, data teknis). | *"Kapan aturan baru efisiensi anggaran ini mulai berlaku secara resmi di daerah?"* |
| **`suggestion`** | Saran, usulan konstruktif, rekomendasi perbaikan kebijakan/layanan. | *"Sebaiknya pemerintah melakukan audit transparansi anggaran sebelum menaikkan pajak."* |

---

## 3. Alur Proses CRISP-DM & Arsitektur Sistem

```mermaid
graph TD
    subgraph User_Layer["Pengguna / Peneliti (Web Browser)"]
        P0["Auth Gateway (login.html)<br>Guest vs Admin"]
        P1["Page 1: Data Ingestion (ingestion.html)<br>YouTube URL Scrape / Upload CSV + Pilih Model"]
        P2["Page 2: Analytics & Benchmark (analytics.html)<br>Distribusi Intensi, Matriks 4 Model, HITL, Export PDF"]
        PAdmin["Panel Admin (admin.html)<br>Kamus Dinamis, Verifikasi HITL, Background Retrain"]
    end

    subgraph Backend_FastAPI["REST API Service (Python 3.11 + FastAPI)"]
        API_Scrape["POST /api/scrape<br>YouTube Live Comment Extractor"]
        API_Infer["POST /api/classify & /api/analyze<br>Preprocessing + Multi-Model Inference"]
        API_Bench["GET /api/benchmark<br>Metrik Gold Standard (Kappa, Latency, RAM)"]
        API_HITL["POST /api/feedback & /api/admin/feedback-*<br>Human-in-the-Loop Audit"]
        API_Lex["GET/POST/DELETE /api/admin/lexicon/*<br>Dynamic Knowledge Base"]
        API_Retrain["POST /api/admin/retrain<br>Background Training NB & SVM"]
    end

    subgraph Storage["Penyimpanan Berkas (CSV / JSON / Model)"]
        F_Gold[("gold_standard_testset.csv (2.000)<br>gold_benchmark_results.json")]
        F_Corpus[("dataset_general_corpus.csv<br>(Korpus Pelatihan)")]
        F_FB[("feedback_dataset.csv<br>lexicon_dictionary.json")]
        F_Model[("model_naive_bayes.joblib<br>model_svm.joblib<br>indobert_general_final/")]
    end

    P0 --> P1
    P1 -->|HTTP/JSON| API_Scrape
    P1 -->|HTTP/JSON| API_Infer
    P2 -->|HTTP/JSON| API_Bench
    P2 -->|HTTP/JSON| API_HITL
    PAdmin -->|HTTP/JSON| API_HITL
    PAdmin -->|HTTP/JSON| API_Lex
    PAdmin -->|HTTP/JSON| API_Retrain

    API_Bench --> F_Gold
    API_Infer --> F_Model
    API_HITL --> F_FB
    API_Lex --> F_FB
    API_Retrain --> F_Corpus
    API_Retrain --> F_Model
```

---

## 4. Peran Pengguna (2 Roles)

1. **User / Analis Publik (Guest)**:
   - Melakukan ekstraksi komentar publik YouTube via URL atau mengunggah file CSV.
   - Menjalankan inferensi satuan/batch pada 1 model atau komparasi 4 model.
   - Melihat visualisasi distribusi intensi, tabel komentar prioritas, matriks benchmark Gold Standard, mengekspor laporan PDF (format A4 cetak), dan mengirim koreksi label (*HITL Feedback*).
2. **Admin / Knowledge Engineer & Peneliti**:
   - Memiliki seluruh hak akses User.
   - Mengelola kamus slang & bobot sentimen dinamis (`lexicon_dictionary.json`).
   - Memverifikasi (*approve/reject*) antrean koreksi HITL (`feedback_dataset.csv`).
   - Memicu *background retraining* model Naive Bayes & SVM.

---

## 5. Ruang Lingkup Fitur (MoSCoW)

### 5.1 Must-Have (P0 — Wajib Sesuai Proposal TA)
1. **Ingesti Data YouTube & CSV**: Ekstraksi komentar YouTube publik tanpa login wall (`youtube-comment-downloader`) + unggah batch CSV.
2. **Pipeline Preprocessing NLP**: Pembersihan mention/URL/hashtag, *case folding*, reduksi elongasi karakter, dan normalisasi bahasa gaul (`SLANG_MAP`).
3. **4 Model Algoritma NLP Lintas Paradigma**:
   - *Custom Rule-Augmented Lexicon* (negasi, booster/diminisher, klausa kontras, inversi sarkasme).
   - *Complement Naive Bayes* (TF-IDF N-gram 1–3 + 11 fitur sinyal struktural + deteksi sarkasme).
   - *Support Vector Machine* (`LinearSVC` + kalibrasi probabilitas `CalibratedClassifierCV`).
   - *IndoBERT Transformer* (`indobenchmark/indobert-base-p1` *fine-tuned*).
4. **Evaluasi Komprehensif pada Gold Standard (2.000 Data)**: Pengukuran `Accuracy`, `Precision`, `Recall`, `Macro F1-Score`, **`Cohen's Kappa (κ)`**, **`Inference Latency (ms/teks)`**, dan **konsumsi `RAM (MB)`** (+ VRAM GPU).
5. **REST API FastAPI & Dashboard Web Komparasi**: Integrasi end-to-end antara endpoint FastAPI dan halaman web (`ingestion.html`, `analytics.html`) termasuk cetak laporan PDF A4.
6. **Mekanisme Human-in-the-Loop (HITL)**: Form koreksi label di Page 2 dan verifikasi koreksi di Panel Admin.

### 5.2 Should-Have (P1 — Nilai Tambah & Penguatan Tahap Lanjut)
1. **Dynamic Lexicon Management**: CRUD kamus slang dan bobot sentimen di `admin.html`.
2. **Asynchronous Background Retraining**: Pelatihan ulang NB & SVM dengan korpus gabungan + koreksi HITL terverifikasi.
3. **Automated API Testing (`Pytest`) & Black-Box Test Suite**: Pengujian sistematis seluruh endpoint dan skenario antarmuka sesuai rencana pengujian proposal.

### 5.3 Could-Have / Tahap Pra-Produksi (P2 — Di Luar Fokus Dev Lokal Saat Ini)
1. **Hardening Keamanan Produksi**: Autentikasi backend berbasis JWT/session + hashing password, pembatasan CORS, proteksi payload & sanitasi ekspor penuh (diterapkan sebelum deployment publik).
2. **Pengayaan Data Primer Cakradata**: Integrasi sampel & validasi anotasi isu politik dari tim Cakradata PT Ivonesia Solusi Data untuk fine-tuning lanjutan guna meningkatkan akurasi domain spesifik kebijakan & politik.

---

## 6. Baseline Evaluasi Empiris Aktual (Gold Standard 2.000 Komentar YouTube)

Evaluasi terisolasi per model terhadap `Dataset/gold_standard_testset.csv` (2.000 komentar organik terkurasi) yang tersimpan di `Dataset/gold_benchmark_results.json` dan disajikan melalui `GET /api/benchmark`:

| Algoritma | Accuracy | Precision (Macro) | Recall (Macro) | Macro F1 | Cohen's Kappa (κ) | Avg Latency | RAM Delta (+) | Peak RAM / VRAM |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Custom Lexicon** | 52,75% | 56,00% | 53,59% | 48,57% | 0,3731 | 0,25 ms | 0,2 MB | 156,7 MB / 0 MB |
| **Complement Naive Bayes** | 46,40% | 45,45% | 47,56% | 37,87% | 0,2910 | 1,91 ms | 6,4 MB | 162,6 MB / 0 MB |
| **SVM (LinearSVC)** | 46,60% | 48,28% | 47,54% | 41,56% | 0,2922 | 2,94 ms | 10,5 MB | 166,8 MB / 0 MB |
| **IndoBERT (Fine-Tuned)** | **57,20%** | **60,47%** | **57,30%** | **55,37%** | **0,4286** | 18,96 ms | 955,1 MB | 1.111,4 MB / 616,9 MB |

> **Catatan Akademis:** Hasil baseline ini secara jelas memperlihatkan *trade-off* antara akurasi/reliabilitas kesepakatan dan efisiensi sumber daya lokal (IndoBERT unggul di Accuracy, Macro F1, dan Cohen's Kappa namun membutuhkan ~955 MB RAM tambahan, ~617 MB VRAM, dan latensi ~76× lebih tinggi dibanding Lexicon). Peningkatan performa lebih lanjut ditargetkan melalui integrasi data primer & validasi anotasi domain kebijakan/politik dari tim Cakradata PT Ivonesia Solusi Data.

---

## 7. Jadwal Pelaksanaan (16 Minggu — CRISP-DM)

| Tahap | Kegiatan Utama | Minggu |
| :---: | :--- | :---: |
| 1 | **Business & Data Understanding** — Koordinasi mitra (Ivosights / Cakradata) & pengumpulan komentar YouTube | 1–2 |
| 2 | **Data Preparation** — Cleaning, normalisasi slang, pelabelan 4 intensi + sarkasme (Gold Standard 2.000 data) | 3–5 |
| 3 | **Modeling** — Implementasi Lexicon-Based, Naive Bayes, SVM, dan fine-tuning IndoBERT | 6–8 |
| 4 | **Evaluation** — Pengukuran Accuracy, Precision, Recall, Macro F1, Cohen's Kappa, Latency, dan RAM lokal | 9–10 |
| 5 | **Deployment (Integrasi Lokal)** — Pembangunan REST API FastAPI & integrasi antarmuka web komparasi | 10–12 |
| 6 | **Pengujian & Pelaporan TA** — Black-box testing, API testing (Pytest/Postman), dan penyusunan laporan TA | 13–16 |
