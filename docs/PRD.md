# Product Requirements Document (PRD)
## NLPayy: Sistem Web Komparasi Algoritma NLP Klasifikasi Intensi Komentar YouTube

- **Judul Tugas Akhir**: *Rekayasa Sistem Web Komparasi Algoritma NLP Klasifikasi Intensi Komentar Kebijakan dan Politik YouTube untuk Analisis Opini PT Ivonesia Solusi Data*
- **Program Studi & Skema**: D4 Teknologi Rekayasa Perangkat Lunak (Politeknik Negeri Subang) — **Skema 2: AI/Data Mining**
- **Mitra Studi Observasi & Validasi R&D**: PT Ivonesia Solusi Data (Ivosights) — Jl. Tebet Raya No. 62, Tebet Timur, Jakarta Selatan 12820
- **Penanggung Jawab Mitra**: Hanif Hamzah (Manager Human Capital) & Tim Cakradata
- **Metodologi Pengembangan**: SDLC *Prototyping* dengan Sub-Proses CRISP-DM (*Cross-Industry Standard Process for Data Mining*)
- **Pola Arsitektur**: *Production-Ready Layered REST API Web Architecture*
  - **Backend AI Engine & Keamanan**: Python 3.11 + FastAPI + SQLAlchemy 2.x + JWT (`bcrypt` + HS256, 3-Role RBAC, Login Rate Limiter, Anti-XSS)
  - **Basis Data Relasional**: PostgreSQL Cloud (Supabase Session Pooler) + Fallback Otomatis SQLite Lokal (WAL mode)
  - **Antarmuka Web (Frontend)**: HTML5, Tailwind CSS, JavaScript Modular (`login.html`, `ingestion.html`, `analytics.html`, `admin.html`)
  - **DevOps & Pengujian**: Docker, GitHub Actions CI, Pytest (`17` tests, `81.30%` coverage), Locust Load Testing, ISO/IEC/IEEE 29119-3, & UAT/SUS
- **Versi**: 4.0.0 (Selaras Dokumen Usulan T-01 Revisi & Implementasi Produksi)

---

## 1. Executive Summary & Bukti Masalah Kuantitatif

### 1.1 Temuan Pra-Observasi di Lingkungan Mitra (PT Ivonesia Solusi Data / Ivosights)
Penelitian ini memanfaatkan lingkungan kerja PT Ivonesia Solusi Data secara objektif sebagai mitra studi komparasi dan validasi R&D independen. Berdasarkan pra-pengujian empiris pada **2.000 sampel komentar organik YouTube** (termasuk sub-domain kebijakan pemerintah dan isu politik), ditemukan tiga permasalahan kuantitatif utama:
1. **Tingginya Kompleksitas Bahasa Non-Baku & Sarkasme**: Sebanyak **84,20%** (1.684/2.000) komentar mengandung kosakata informal/slang, **18,65%** menggunakan tanda baca ekspresif atau kapitalisasi non-baku, dan **7,90%** mengandung indikasi sarkasme/satire. Pada sub-domain kebijakan dan politik, panjang rata-rata mencapai **18,66 kata/komentar** dan didominasi keluhan (**53,15%**).
2. **Tingginya Error Metode Baseline**: Pendekatan *Custom Lexicon-Based* pada 2.000 *unseen holdout test set* hanya mencapai akurasi **61,75%** (tingkat kesalahan **38,25%**, Cohen's Kappa **0,4897**), dengan performa terendah pada keluhan implisit (F1 **50,77%**) dan pujian sarkastik (F1 **58,00%**).
3. **Trade-Off Akurasi vs Biaya Komputasi & Transparansi**: *IndoBERT* meningkatkan akurasi menjadi **71,15%** (Macro F1 **70,83%**, Kappa **0,6151**), namun menyita **630,44 MB** RAM (+**616,93 MB** VRAM) dan latensi **19,98 ms/teks**—sekitar 26 kali lebih berat dibandingkan *Complement Naive Bayes* (akurasi **71,35%**, Macro F1 **71,23%**, Kappa **0,6180**, RAM **24,27 MB**, latensi **5,10 ms/teks**).

### 1.2 Visi & Solusi Produk
NLPayy menyediakan platform web komparasi multi-model NLP terintegrasi yang menggabungkan:
- **Gerbang Autentikasi JWT & 3-Role RBAC (`login.html`)**: Pemisahan hak akses server-side antara *Viewer* (read-only), *Analyst* (ingesti, analisis, koreksi HITL, ekspor), dan *Admin* (verifikasi HITL, kamus leksikon, user management, retraining).
- **Akuisisi Data & Konfigurasi Model (`ingestion.html`)**: Penarikan komentar YouTube publik (dengan *retry* otomatis & *caching* anti double-scrape) atau unggah CSV massal untuk 1 hingga 4 model sekaligus.
- **Dashboard Analitik, XAI & Active Learning (`analytics.html`)**: Pengalih model dinamis, **Explainable AI (XAI)** tingkat token pada keempat paradigma NLP, tombol **Active Learning** untuk mengurutkan komentar paling ambigu/beda pendapat antar-model, koreksi HITL ke PostgreSQL Supabase, serta ekspor laporan **PDF A4, CSV UTF-8, dan Excel (`.xls`)**.
- **Panel Admin, Retraining Forge & Experiment Registry (`admin.html`)**: CRUD kamus leksikon *zero-downtime*, persetujuan antrean HITL, pelatihan ulang asinkron NB & SVM, serta **Experiment Registry** interaktif yang menyajikan heatmap **Confusion Matrix 4x4**, **Ablation Study**, dan **McNemar's Test**.

---

## 2. Taksonomi Klasifikasi (4 Intensi + Indikator Sarkasme)

| Kategori | Definisi & Cakupan | Contoh Komentar YouTube |
| :--- | :--- | :--- |
| **`complaint`** | Keluhan, kritik kebijakan, protes publik, ketidakpuasan, serta sarkasme/ironi kontekstual. | *"Keren banget harga beras melambung tinggi, makasih ya pak bikin rakyat puasa tiap hari!"* |
| **`praise`** | Pujian tulus, apresiasi kinerja/program, dukungan positif, dan harapan konstruktif. | *"Kebijakan subsidi tepat sasaran ini patut diapresiasi, sangat membantu masyarakat kecil."* |
| **`question`** | Pertanyaan informasi faktual (aturan, jadwal berlaku, prosedur, atau klarifikasi teknis). | *"Kapan aturan baru efisiensi anggaran ini mulai berlaku secara resmi di daerah?"* |
| **`suggestion`** | Saran, usulan konstruktif, dan rekomendasi perbaikan kebijakan/layanan publik. | *"Sebaiknya pemerintah melakukan audit transparansi anggaran sebelum menaikkan pajak."* |

---

## 3. Peran Pengguna (3-Role RBAC Berbasis JWT)

| Peran (Role) | Akun Default | Hak Akses & Wewenang |
| :--- | :--- | :--- |
| **1. Viewer** | `viewer_mitra` | Akses baca (*read-only*) ke matriks benchmark Gold Standard, Experiment Registry, hasil McNemar/Ablation, serta uji klasifikasi eksplorasi tanpa hak mutasi data HITL atau Admin. |
| **2. Analyst / Reviewer** | `analis_ivosights` | Seluruh akses Viewer + ekstraksi URL YouTube, unggah CSV batch, audit Active Learning, pengiriman koreksi label HITL (`POST /api/feedback`), dan ekspor laporan PDF/CSV/Excel. |
| **3. Administrator** | `admin_nlpayy` | Seluruh akses Analyst + persetujuan/penolakan antrean HITL, CRUD kamus slang & bobot sentimen dinamis, manajemen akun pengguna RBAC, dan pemicu *background retraining*. |

---

## 4. Evaluasi Empiris & Statistik pada Gold Standard (`N = 2.000` Unseen)

Dilatih pada korpus Co-Training steril `Dataset/dataset_general_corpus.csv` (**29.225 baris**, 0% kebocoran) dan diuji secara *zero-leakage* pada `Dataset/gold_standard_testset.csv` (**2.000 baris**):

| Algoritma | Accuracy | Precision (Macro) | Recall (Macro) | Macro F1 | Cohen's Kappa | Avg Latency | RAM Delta (+) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Custom Lexicon** | 61,75% | 62,48% | 61,89% | 61,80% | 0,4897 | 0,28 ms | 0,59 MB |
| **Complement Naive Bayes** | **71,35%** | 71,45% | **71,49%** | **71,23%** | **0,6180** | 5,10 ms | 24,27 MB |
| **SVM (LinearSVC)** | 70,75% | 70,81% | 70,84% | 70,57% | 0,6098 | 3,86 ms | 30,65 MB |
| **IndoBERT (Fine-Tuned)** | 71,15% | **71,71%** | 71,22% | 70,83% | 0,6151 | 19,98 ms | 630,44 MB (+616,93 MB VRAM) |

- **Temuan McNemar's Test**: Ketiga model ML/DL (`NB 71,35%`, `IndoBERT 71,15%`, `SVM 70,75%`) menembus `Kappa >= 0,60` (*Substantial Agreement*) dan unggul signifikan atas `Custom Lexicon` ($p < 0,0001$). Perbandingan `Complement NB vs IndoBERT` menghasilkan $\chi^2 = 0,0328$ dan $p = 0,8562$ (setara secara statistik), namun `Complement NB` berjalan **3,9x lebih cepat** dengan RAM **26x lebih hemat** tanpa VRAM GPU.
- **Temuan Ablation Study**: Penambahan normalisasi slang, char n-gram (3–5), dan 15 sinyal linguistik/sarkasme menaikkan Macro F1 sebesar **`+5,68%`** dibanding baseline unigram mentah (`65,74%` menjadi `71,42%`).

---

## 5. Jaminan Kualitas 5 Lapis (5-Layer Verification)

1. **Lapis 1 — Evaluasi Model AI**: Confusion Matrix 4x4, metrik klasifikasi, Hyperparameter Tuning (8 run), Ablation Study (4 run), dan McNemar's Test (6 pasangan) tercatat di PostgreSQL Supabase.
2. **Lapis 2 — Unit & Integration API Testing**: `17/17` kasus uji `pytest` lulus dengan **81,30% backend code coverage** (gerbang CI `--cov-fail-under=80`).
3. **Lapis 3 — Load & Concurrency Testing**: Uji beban `Locust` (20 *concurrent users*) mencatat throughput **85,84 req/s**, p95 inferensi klasik+XAI **25,0 ms**, dan **0,0% error rate**.
4. **Lapis 4 — Black-Box Functional Testing**: `20/20` kasus uji berstandar **ISO/IEC/IEEE 29119-3** tervalidasi (`docs/TESTING_5_LAYERS.md`).
5. **Lapis 5 — Mitra UAT & SUS**: Instrumen 10 skenario UAT dan 10 butir kuesioner SUS (target skor `>= 75,0`) siap diujikan bersama mitra (`docs/UAT_SUS_INSTRUMENT.md`).
