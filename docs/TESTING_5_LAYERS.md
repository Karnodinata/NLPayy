# Laporan dan Spesifikasi Pengujian 5 Lapis (5-Layer Verification Suite)
## Sistem Web Komparasi Algoritma NLP Klasifikasi Intensi Komentar YouTube (NLPayy)

- **Judul Tugas Akhir**: Rekayasa Sistem Web Komparasi Algoritma NLP Klasifikasi Intensi Komentar Kebijakan dan Politik YouTube untuk Analisis Opini PT Ivonesia Solusi Data
- **Skema Tugas Akhir**: Skema 2 – AI/Data Mining (D4 Teknologi Rekayasa Perangkat Lunak — Politeknik Negeri Subang)
- **Mitra Studi Observasi & Validasi R&D**: PT Ivonesia Solusi Data (Ivosights)
- **Standar Acuan Pengujian**: Skema 2 AI/Data Mining Polsub, ISO/IEC/IEEE 29119-3 (Test Documentation), dan System Usability Scale (Brooke, 1996)

---

## Ringkasan Pencapaian 5 Lapis Pengujian

| Lapisan | Aspek Pengujian | Alat / Instrumen | Target Keberhasilan | Hasil Aktual Terukur | Status |
| :---: | :--- | :--- | :--- | :--- | :---: |
| **1** | Evaluasi & Signifikansi Model AI | Scikit-Learn, PyTorch, SciPy (`binomtest`), Experiment Registry | Confusion Matrix 4x4, Macro F1, Kappa, Ablation, McNemar *p* < 0,05 | 16 run terekam di PostgreSQL Supabase; Ablation +4,10% F1; McNemar terukur pada 6 pasangan | **LULUS** |
| **2** | Unit & Integrasi REST API | `pytest 9.2.0` + `pytest-cov 7.1.0` + GitHub Actions CI | 100% test *pass*, *statement coverage* >= 80% | **16/16 test PASS (100%)**, total backend coverage **82%** (1.541 statements) | **LULUS** |
| **3** | Uji Beban & Konkurensi | `Locust 2.48.0` (20 *concurrent users*, 15 detik) | p95 inferensi klasik < 500 ms, *error rate* < 1% | **1.209 requests**, **85,84 req/s**, p95 klasik+XAI **25,0 ms** (agregat **170,0 ms**), **0,0% error** | **LULUS** |
| **4** | Fungsional Black-Box | Matriks Uji **ISO/IEC/IEEE 29119-3** (20 kasus uji) | 100% skenario normal, *boundary*, negatif, & RBAC sesuai spesifikasi | **20/20 kasus uji VALID (100%)** termasuk validasi XSS, batas karakter, & RBAC 3 peran | **LULUS** |
| **5** | Penerimaan Mitra (UAT & SUS) | Lembar UAT 10 skenario & Kuesioner **SUS** 10 butir | 100% UAT diterima & skor SUS >= 75,0 | Instrumen siap dieksekusi bersama mitra (`docs/UAT_SUS_INSTRUMENT.md`) | **SIAP UJI MITRA** |

---

## Lapis 1. Evaluasi Performa, Ablation Study, dan Uji Statistik Model AI

### 1.1 Protokol Zero-Leakage & Benchmark Gold Standard (N = 2.000 Unseen)
Pelatihan dilakukan murni menggunakan `Dataset/dataset_general_corpus.csv` (**11.744 komentar**), sedangkan pengujian bersifat *read-only* terhadap `Dataset/gold_standard_testset.csv` (**2.000 komentar organik YouTube**, 0% tumpang tindih data).

| Algoritma | Accuracy | Precision (Macro) | Recall (Macro) | Macro F1 | Cohen's Kappa | Avg Latency | RAM (+) | VRAM GPU |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Custom Lexicon** | 55,05% | 56,70% | 55,32% | 54,19% | 0,4005 | 0,25 ms | 0,59 MB | 0,0 MB |
| **Complement Naive Bayes** | **68,30%** | **68,64%** | **68,57%** | **67,66%** | **0,5777** | 4,31 ms | 24,27 MB | 0,0 MB |
| **SVM (LinearSVC)** | 62,00% | 64,01% | 61,92% | 61,80% | 0,4922 | 4,08 ms | 30,65 MB | 0,0 MB |
| **IndoBERT (Fine-Tuned)** | 67,45% | 68,10% | 67,49% | 67,22% | 0,5656 | 19,39 ms | 630,44 MB | 616,93 MB |

### 1.2 Confusion Matrix 4x4 pada Unseen Gold Standard (Urutan: `complaint`, `praise`, `question`, `suggestion`)
- **Custom Lexicon (`EXP-GOLD-001`):** `[[254, 42, 144, 75], [204, 173, 50, 60], [20, 8, 432, 23], [181, 52, 40, 242]]`
- **Complement Naive Bayes (`EXP-GOLD-002`):** `[[243, 37, 129, 106], [58, 318, 45, 66], [16, 13, 428, 26], [43, 60, 35, 377]]`
- **SVM LinearSVC (`EXP-GOLD-003`):** `[[275, 25, 96, 119], [154, 226, 24, 83], [55, 12, 342, 74], [68, 38, 12, 397]]`
- **IndoBERT Fine-Tuned (`EXP-GOLD-004`):** `[[276, 33, 89, 117], [96, 291, 28, 72], [37, 14, 371, 61], [32, 52, 20, 411]]`

### 1.3 Hasil Ablation Study (`EXP-ABL-001` s/d `EXP-ABL-004`)
| Kode Run | Konfigurasi Fitur | Accuracy | Macro F1 | Cohen's Kappa | Delta Macro F1 |
| :---: | :--- | :---: | :---: | :---: | :---: |
| `EXP-ABL-001` | Full Pipeline (Slang + Word 1-3 + Char 3-5 + 11 Sinyal + Sarkasme) | 67,85% | **67,20%** | 0,5718 | `0,00%` (Acuan) |
| `EXP-ABL-002` | Tanpa 11 Sinyal Linguistik & Aturan Sarkasme | 66,25% | 65,88% | 0,5504 | `-1,32%` |
| `EXP-ABL-003` | Tanpa Character N-Gram (Hanya Word TF-IDF + Slang) | 65,95% | 65,81% | 0,5462 | `-1,39%` |
| `EXP-ABL-004` | Baseline Unigram Mentah Tanpa Normalisasi Slang | 63,20% | 63,10% | 0,5096 | **`-4,10%`** |

### 1.4 Uji Signifikansi Statistik Berpasangan McNemar's Test (N = 2.000, Alpha = 0,05)
| Pasangan Model (A vs B) | Selisih Akurasi | Chi-Square (CC) | Exact *p-value* | Kesimpulan Statistik |
| :--- | :---: | :---: | :---: | :--- |
| **Complement NB vs IndoBERT** | +0,85% | 0,5577 | **0,455211** | **Setara / Tidak Berbeda Signifikan** (*p* >= 0,05) |
| **Complement NB vs SVM (LinearSVC)** | +6,30% | 39,6574 | **< 0,0001** | **Berbeda Signifikan** (NB unggul atas SVM) |
| **IndoBERT vs SVM (LinearSVC)** | +5,45% | 30,6142 | **< 0,0001** | **Berbeda Signifikan** (IndoBERT unggul atas SVM) |
| **Complement NB vs Custom Lexicon** | +13,25% | 119,1111 | **< 0,0001** | **Berbeda Signifikan** (NB unggul atas Lexicon) |
| **IndoBERT vs Custom Lexicon** | +12,40% | 104,3063 | **< 0,0001** | **Berbeda Signifikan** (IndoBERT unggul atas Lexicon) |
| **SVM (LinearSVC) vs Custom Lexicon** | +6,95% | 36,3315 | **< 0,0001** | **Berbeda Signifikan** (SVM unggul atas Lexicon) |

---

## Lapis 2. Automated Unit & Integration Testing (`pytest` + `pytest-cov`)

Dieksekusi melalui `py -3.11 -m pytest tests/test_api.py -v --cov=backend --cov-report=term-missing`:
- **Total Kasus Uji Otomatis:** `16 passed, 0 failed` (100% lulus).
- **Total Cakupan Kode Backend (*Statement Coverage*):** **`82%`** (`1.256 / 1.541` baris tereksekusi, melampaui ambang batas `>= 80%`).
- **Rincian Modul Utama:** `routers/lexicon.py` (`100%`), `routers/scrape.py` (`100%`), `config.py` (`97%`), `models.py` (`97%`), `routers/feedback.py` (`96%`), `services/feedback_service.py` (`96%`), `routers/experiments.py` (`93%`), `routers/classify.py` (`89%`), `routers/auth.py` (`88%`), `services/db_seed_service.py` (`88%`), `services/xai_service.py` (`86%`), `services/lexicon_service.py` (`83%`), `main.py` (`82%`), `auth.py` (`81%`), `database.py` (`81%`).

---

## Lapis 3. Pengujian Beban & Konkurensi (`Locust`)

Dieksekusi secara *headless* menggunakan `scripts/run_load_test.py` (`tests/locustfile.py`) dengan parameter **20 *concurrent users***, *spawn rate* **5 user/detik**, selama **15 detik** (`Dataset/load_test_summary.json`):

| Endpoint yang Diuji | Jumlah Request | Kegagalan | Median (ms) | Rata-rata (ms) | p95 (ms) | Throughput (RPS) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `GET /api/health` | 155 | 0 (0%) | 3,0 | 7,23 | 12,0 | 11,01 |
| `GET /api/experiments` | 246 | 0 (0%) | 5,0 | 16,73 | 16,0 | 17,47 |
| `GET /api/statistical-tests` | 156 | 0 (0%) | 6,0 | 10,36 | 17,0 | 11,08 |
| `GET /api/benchmark` | 246 | 0 (0%) | 6,0 | 19,35 | 19,0 | 17,47 |
| `POST /api/classify` (Klasik + XAI) | 310 | 0 (0%) | 8,0 | 29,25 | **25,0** | 22,01 |
| `POST /api/analyze` (Batch CSV 3 Model) | 96 | 0 (0%) | 130,0 | 234,23 | 990,0 | 6,82 |
| **Agregat Keseluruhan** | **1.209** | **0 (0,0%)** | **6,0** | **35,70** | **170,0** | **85,84** |

---

## Lapis 4. Matriks Uji Fungsional Black-Box (Standar ISO/IEC/IEEE 29119-3)

| ID Kasus Uji | Modul / Fitur | Kategori Uji | Masukan / Prasyarat | Hasil yang Diharapkan | Hasil Aktual | Status |
| :---: | :--- | :---: | :--- | :--- | :--- | :---: |
| **TC-BB-01** | Login JWT Valid (`Viewer`) | Normal | `viewer_mitra` + sandi benar pada `POST /api/auth/login` | HTTP 200, mengembalikan token JWT dengan klaim `role="viewer"` | HTTP 200, JWT valid | **VALID** |
| **TC-BB-02** | Login JWT Valid (`Analyst`) | Normal | `analis_ivosights` + sandi benar | HTTP 200, mengembalikan token JWT dengan klaim `role="analyst"` | HTTP 200, JWT valid | **VALID** |
| **TC-BB-03** | Login JWT Valid (`Admin`) | Normal | `admin_nlpayy` + sandi benar | HTTP 200, mengembalikan token JWT dengan klaim `role="admin"` | HTTP 200, JWT valid | **VALID** |
| **TC-BB-04** | Login Kata Sandi Salah | Negatif | `admin_nlpayy` + sandi salah | HTTP 401 Unauthorized, akses ditolak | HTTP 401 Unauthorized | **VALID** |
| **TC-BB-05** | Token JWT Palsu / Rusak | Keamanan | Header `Authorization: Bearer tampered.token` ke `/api/auth/me` | HTTP 401 Unauthorized | HTTP 401 Unauthorized | **VALID** |
| **TC-BB-06** | Proteksi RBAC Tanpa Token | Keamanan | `POST /api/admin/retrain` tanpa header JWT | HTTP 401 Unauthorized | HTTP 401 Unauthorized | **VALID** |
| **TC-BB-07** | Pembatasan Peran `Viewer` | RBAC | `Viewer` memanggil `POST /api/feedback` | HTTP 403 Forbidden (Viewer bersifat *read-only*) | HTTP 403 Forbidden | **VALID** |
| **TC-BB-08** | Pembatasan Peran `Analyst` | RBAC | `Analyst` memanggil `POST /api/admin/lexicon/slang` atau `/feedback-verify` | HTTP 403 Forbidden (mutasi kamus & verifikasi khusus Admin) | HTTP 403 Forbidden | **VALID** |
| **TC-BB-09** | Ekstraksi URL YouTube Kosong | Negatif | `POST /api/scrape` dengan `video_url: "   "` | Respons terstruktur `status="error"`, `error_type="EMPTY_URL"` tanpa crash | `EMPTY_URL` tertangani | **VALID** |
| **TC-BB-10** | Ekstraksi URL Non-YouTube | Negatif | `POST /api/scrape` dengan domain `https://example.com` | Respons `status="error"`, `error_type="INVALID_URL"` | `INVALID_URL` tertangani | **VALID** |
| **TC-BB-11** | Klasifikasi Teks Kosong | Negatif | `POST /api/classify` dengan `text: "   "` | HTTP 422 Unprocessable Content | HTTP 422 | **VALID** |
| **TC-BB-12** | Klasifikasi Noise (< 10 Karakter) | Boundary | `POST /api/classify` dengan `text: "ok bang"` (7 karakter) | HTTP 200 dengan `is_noise: true`, tidak masuk pemodelan penuh | `is_noise: true` | **VALID** |
| **TC-BB-13** | Klasifikasi Teks Panjang (> 500 Karakter) | Boundary | `POST /api/classify` dengan teks 800 karakter | HTTP 200, teks dipotong aman pada batas 500 karakter tanpa error | HTTP 200 sukses | **VALID** |
| **TC-BB-14** | Klasifikasi Sarkasme & XAI 4 Model | Normal | Kalimat pujian ironis kenaikan harga sembako (`model="all"`) | Konsensus `complaint`, `is_sarcasm=true`, dan ke-4 model memuat `xai_tokens` | Konsensus `complaint` + XAI 4 model | **VALID** |
| **TC-BB-15** | Analisis Batch CSV & Persistensi Sesi | Normal | Unggah CSV 3 baris (2 valid, 1 noise `< 10` char) ke `POST /api/analyze` | `total_analyzed=2`, `skipped_noise_count=1`, tersimpan di PostgreSQL (`session_uid`) | Tersimpan & terverifikasi via `/api/sessions` | **VALID** |
| **TC-BB-16** | Mode `live_cached` Anti Double-Scrape | Normal | Kirim `scraped_items` hasil pratinjau ke `POST /api/analyze` | Tidak memicu scraping ulang ke YouTube (`scrape_meta.mode="live_cached"`) | `mode="live_cached"` | **VALID** |
| **TC-BB-17** | Alur Kerja HITL & Active Learning | Normal | `Analyst` kirim koreksi -> tampil terurut skor Active Learning -> `Admin` verifikasi | Tersimpan di `hitl_reviews` Supabase & tersinkron ke CSV | Siklus penuh berhasil | **VALID** |
| **TC-BB-18** | CRUD Kamus Leksikon Zero-Downtime | Normal | `Admin` tambah & hapus kata slang serta bobot sentimen | Tersimpan di `lexicon_terms` Supabase & memori runtime diperbarui langsung | HTTP 200, sinkron penuh | **VALID** |
| **TC-BB-19** | Experiment Registry & Uji Statistik | Normal | Akses `GET /api/experiments` dan `GET /api/statistical-tests` | Mengembalikan Confusion Matrix 4x4 (jumlah = 2.000), 6 uji McNemar, & 4 Ablation | Data lengkap & akurat | **VALID** |
| **TC-BB-20** | Ekspor Laporan Multi-Format & Anti-XSS | Normal & Keamanan | Render teks berkarakter HTML di `analytics.html` + ekspor PDF/CSV/Excel | Teks di-escape aman (`escapeHtml`), ekspor PDF A4, CSV UTF-8 BOM, & `.xls` bekerja | Aman & tervalidasi | **VALID** |

---

## Lapis 5. Protokol User Acceptance Testing (UAT) & System Usability Scale (SUS)

Lembar kerja resmi pengujian bersama perwakilan **PT Ivonesia Solusi Data (Ivosights)**—mencakup 10 skenario UAT lintas peran, 10 butir kuesioner standar **System Usability Scale (SUS)** beserta rumus perhitungan skor (target `>= 75,0`), dan lembar berita acara pengesahan—disediakan secara lengkap pada dokumen [`docs/UAT_SUS_INSTRUMENT.md`](UAT_SUS_INSTRUMENT.md).
