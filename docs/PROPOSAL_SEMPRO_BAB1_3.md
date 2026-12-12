# PROPOSAL TUGAS AKHIR (SEMINAR PROPOSAL — BAB I s.d. BAB III)

**Judul Tugas Akhir:**
Rekayasa Sistem Web Komparasi Algoritma NLP Klasifikasi Intensi Komentar Kebijakan dan Politik YouTube untuk Analisis Opini PT Ivonesia Solusi Data

**Skema Tugas Akhir:** Skema 2 — AI / Data Mining
**Program Studi:** D4 Teknologi Rekayasa Perangkat Lunak — Jurusan Teknologi Informasi dan Komputer, Politeknik Negeri Subang
**Mitra Studi Observasi & Validasi R&D:** PT Ivonesia Solusi Data (Ivosights), Jl. Tebet Raya No. 62, Tebet Timur, Jakarta Selatan 12820

---

## BAB I — PENDAHULUAN

### 1.1 Latar Belakang
Kolom komentar pada video berita bertema kebijakan pemerintah dan isu politik di YouTube memuat ribuan opini publik setiap harinya. Dalam praktik pemantauan percakapan media sosial (*social listening*) di PT Ivonesia Solusi Data (Ivosights), pengelompokan komentar sebatas sentimen positif dan negatif sering kali masih terlalu umum bagi tim analis. Suatu komentar bernada kritis bisa saja berupa keluhan mendesak, usulan perbaikan kebijakan, atau pertanyaan informasi. Oleh karena itu, diperlukan klasifikasi berbasis **empat kelas intensi** (*intent*), yakni keluhan (`complaint`), pujian (`praise`), pertanyaan (`question`), dan saran (`suggestion`), lengkap dengan penanda indikasi sarkasme.

Berdasarkan **observasi dan uji pendahuluan (*pilot test*) mandiri** yang penulis lakukan terhadap **2.000 sampel komentar organik YouTube** (*unseen holdout test set*, bukan pengujian sistem internal mitra), ditemukan tiga permasalahan teknis yang terukur:
1. **Dominasi bahasa non-baku dan sarkasme:** Sebanyak **84,20%** (1.684 dari 2.000 komentar) memakai kata gaul atau singkatan media sosial, **18,65%** memakai tanda baca berulang atau huruf kapital ekspresif, dan **7,90%** mengandung sarkasme (kalimat berbalut pujian seperti *"mantap"* atau *"terima kasih"* yang dipakai untuk menyindir masalah). Khusus topik kebijakan dan politik, komentarnya lebih panjang (rata-rata 18,66 kata) dan didominasi kelas keluhan (**53,15%**).
2. **Tingginya kesalahan metode kamus dasar (*baseline*):** Ketika dievaluasi pada 2.000 data uji terpisah (*zero-leakage*, 0% tumpang tindih dengan 29.225 korpus latih), pendekatan kamus kata (*Custom Lexicon*) hanya mencapai akurasi **61,75%** (tingkat kesalahan 38,25%) dan *Cohen's Kappa* **0,4897**, karena kesulitan menangkap keluhan implisit dan pujian sarkastik.
3. **Efisiensi biaya infrastruktur (*trade-off* akurasi vs RAM/VRAM skala tinggi):** Pada skala pemrosesan enterprise, pemakaian GPU ber-VRAM berdampak langsung pada biaya server cloud. Hasil uji awal memperlihatkan *IndoBERT* membutuhkan RAM **630,44 MB**, VRAM **616,93 MB**, dan latensi **19,98 ms/teks** (akurasi **71,15%**), sedangkan *Complement Naive Bayes* menyamai ketepatannya secara statistik (**71,35%**, *McNemar p* = 0,8562) hanya dengan RAM **24,27 MB**, **0 MB VRAM**, dan latensi **5,10 ms/teks**.

Untuk menjawab masalah tersebut sekaligus memenuhi standar rekayasa perangkat lunak D4 TRPL, dikembangkan sistem aplikasi web **NLPayy** mengikuti metodologi **SDLC *Prototyping*** yang memadukan **CRISP-DM** sebagai sub-proses pengolahan data teks, pelatihan empat algoritma NLP (*Custom Lexicon*, *Complement Naive Bayes*, *LinearSVC*, *IndoBERT*), penjelas kata pemicu **Explainable AI (XAI)**, koreksi manusia **Human-in-the-Loop (HITL)** berbasis *Active Learning*, serta pencatatan **Experiment Registry** di basis data PostgreSQL.

### 1.2 Rumusan Masalah
1. Bagaimana merekayasa aplikasi web komparasi algoritma NLP berbasis **SDLC *Prototyping*** (FastAPI, PostgreSQL, dan autentikasi JWT 3 peran) yang menyediakan fitur penjelas kata (*Explainable AI*), koreksi manusia (*Active Learning HITL*), dan pencatat eksperimen (*Experiment Registry*)?
2. Bagaimana hasil perbandingan performa klasifikasi, sumbangan tiap komponen fitur (*Ablation Study*), dan uji signifikansi statistik (*McNemar's Test*) antara *Custom Lexicon*, *Complement Naive Bayes*, *SVM*, dan *IndoBERT* dalam sub-proses **CRISP-DM**?
3. Bagaimana perbandingan biaya komputasi (latensi inferensi, RAM/VRAM, ketahanan beban API) keempat algoritma serta tingkat keberterimaan aplikasinya menurut perwakilan mitra PT Ivonesia Solusi Data?

### 1.3 Batasan Masalah (Ruang Lingkup & Hal di Luar Cakupan)
1. **Platform & Bahasa:** Korpus penelitian terbatas pada komentar teks YouTube berbahasa Indonesia (**29.225 komentar latih** dan **2.000 komentar uji murni** *zero-leakage*, 0% tumpang tindih); penelitian **tidak** mengambil data dari X/TikTok/Instagram serta **tidak** memproses audio, video, gambar, maupun bahasa asing.
2. **Algoritma & Kelas:** Klasifikasi dibatasi pada empat algoritma (*Custom Lexicon*, *Complement Naive Bayes*, *LinearSVC*, *IndoBERT-base-p1*) untuk empat kelas intensi (`complaint`, `praise`, `question`, `suggestion`), penanda sarkasme, atribusi XAI tingkat kata, dan alur koreksi manual **Human-in-the-Loop (HITL)** berbasis *Active Learning*; penelitian **tidak** melatih LLM miliaran parameter dan **tidak** melakukan *aspect-based sentiment*.
3. **Integrasi & Retraining:** Sistem dibangun sebagai prototipe web mandiri (FastAPI, PostgreSQL Supabase + cadangan SQLite, 3-Role RBAC); **tidak** diintegrasikan langsung ke basis data/API produksi internal PT Ivonesia Solusi Data, dan *retraining* otomatis dari panel Admin dibatasi pada model klasik NB & SVM (**tidak** melakukan *re-fine-tuning* IndoBERT langsung dari web).

### 1.4 Tujuan Penelitian
1. Membangun aplikasi web komparasi NLP utuh dengan **SDLC *Prototyping*** (autentikasi JWT 3 peran, basis data relasional 6 tabel, XAI tingkat token, antrean HITL, Experiment Registry, serta ekspor PDF, CSV, dan Excel).
2. Mengukur perbedaan akurasi dan membuktikan signifikansi statistiknya lewat sub-proses **CRISP-DM** (*Ablation Study* dan *McNemar's Test*), sekaligus memetakan perbandingan kecepatan dan pemakaian memori.
3. Memvalidasi kelayakan perangkat lunak secara komprehensif melalui pengujian 5 lapis hingga uji penerimaan dan kemudahan pakai (UAT dan *System Usability Scale*) bersama tim PT Ivonesia Solusi Data.

### 1.5 Manfaat Penelitian
- **Bagi Mitra (PT Ivonesia Solusi Data):** Menjadi bahan referensi riset dan kajian pembanding (*R&D benchmark*) terkait efisiensi biaya infrastruktur model AI (akurasi versus latensi, RAM, dan VRAM), serta contoh alur transparansi XAI dan kurasi berjenjang HITL untuk riset analisis opini publik.
- **Bagi Akademik:** Menjadi acuan rekayasa sistem cerdas berbasis **Prototyping Model (SDLC)** terintegrasi **CRISP-DM** yang menjaga evaluasi *zero-leakage*, uji ablasi, dan pembuktian statistik non-parametrik.

---

## BAB II — TINJAUAN PUSTAKA

### 2.1 Penelitian Terdahulu

| No | Peneliti (Tahun) | Fokus & Dataset | Metode Utama | Hasil Utama | Celah yang Diisi |
| :---: | :--- | :--- | :--- | :--- | :--- |
| [1] | Saleh & Hidayat (2026) | Opini publik kebijakan fiskal di media sosial (3 kelas sentimen) | TF-IDF dan Naive Bayes (split 70:30) | Sentimen negatif 74,53%; akurasi Naive Bayes 93,01% | Baru menguji satu algoritma klasik; belum memetakan 4 intensi, sarkasme, maupun XAI/HITL. |
| [2] | Winata et al. (2023) | Dataset sentimen NusaX bahasa Indonesia & daerah (1.000 sampel) | NB, SVM, LogReg dibanding IndoBERT & XLM-R | IndoBERT-base meraih F1 90,0% (di atas SVM 78,7% & NB 73,1%) | Domain ulasan umum skala kecil; belum membandingkan metode kamus dan biaya RAM/VRAM. |
| [3] | Koto et al. (2021) | Model bahasa Twitter Indonesia (IndoBERTweet, 26 juta tweet) | Pelatihan lanjut kosakata media sosial vs IndoBERT | Rata-rata F1 86,5% pada 7 tugas teks media sosial | Berfokus pada pre-training; belum mengukur efisiensi terhadap model klasik dalam API produksi. |
| [4] | Cahyawijaya et al. (2023) | Benchmark NusaCrowd (137 dataset NLP Indonesia) | Uji *zero-shot* pada LLM multibahasa (BLOOMZ, XLM-R) | LLM miliaran parameter berat dijalankan di perangkat lokal | Belum mengkaji aplikasi web operasional yang menggabungkan XAI dan koreksi HITL. |
| [5] | Wilie et al. (2020) | Tolok ukur IndoNLU (12.760 ulasan SmSA & 4.403 tweet emosi) | IndoBERT & IndoBERT-lite dibanding fastText & mBERT | IndoBERT-large meraih F1 92,72% pada sentimen umum | Belum menguji 4 intensi komentar YouTube kebijakan dan uji penerimaan mitra industri. |

### 2.2 Landasan Teori

1. **Klasifikasi Intensi & Deteksi Sarkasme Kontekstual:** Analisis intensi mengkategorikan tujuan komunikatif teks (`complaint`, `praise`, `question`, `suggestion`), sedangkan sarkasme diidentifikasi sebagai ketidaksesuaian semantik (*semantic incongruity*) ketika ungkapan pujian muncul bersamaan dengan situasi keluhan publik.
2. **Empat Paradigma Algoritma NLP:**
   - ***Custom Rule-Based Lexicon*:** Menghitung akumulasi skor valensi kata dengan jendela negasi 3 token, pengali intensifier/diminisher, pemecahan klausa kontras (*"tapi"*, *"padahal"*), disambiguasi pertanyaan retoris, serta aturan inversi sarkasme.
   - ***Complement Naive Bayes* (`ComplementNB`):** Memperkirakan peluang kelas menggunakan komplemen distribusi fitur untuk mengatasi bias antar-kelas pada representasi gabungan Word TF-IDF (1–3 gram), Character-WB TF-IDF (3–5 gram), dan 15 fitur sinyal linguistik/sarkasme.
   - ***Support Vector Machine* (`LinearSVC` + Platt Scaling):** Membentuk hyperplane pemisah margin maksimal antar-kelas dengan penyeimbangan norma L2 antarkelompok fitur `(1.0, 0.65, 0.38)` dan kalibrasi probabilitas *CalibratedClassifierCV* (3-fold sigmoid).
   - ***IndoBERT Transformer* (`indobenchmark/indobert-base-p1`):** Arsitektur *Bidirectional Encoder Representations from Transformers* 12 layer *self-attention* yang dilatih ulang pada korpus bahasa Indonesia dan di-*fine-tune* dengan *class-weighted CrossEntropyLoss* dan *label smoothing*.
3. **Explainable AI (XAI) Tingkat Kata:** Memberikan transparansi keputusan model secara seragam melalui skor bobot kata: kontribusi aturan pada Lexicon, selisih log-likelihood posterior pada Naive Bayes, koefisien linear pada SVM, serta rata-rata bobot *self-attention* token `[CLS]` pada dua layer teratas IndoBERT.
4. **Active Learning Human-in-the-Loop (HITL):** Mengurutkan prioritas pemeriksaan manusia menggunakan kombinasi skor ketidaksepakatan antar-model (*disagreement score*) dan margin kedekatan probabilitas teratas (*uncertainty score* = $1 - (p_1 - p_2)$) dengan pola otorisasi *Maker-Checker* (*Analyst* mengusulkan, *Admin* menyetujui).
5. **Uji Signifikansi *McNemar* & *Cohen's Kappa*:** *Cohen's Kappa* ($\kappa$) mengukur kesepakatan aktual dibanding kesepakatan acak; uji *McNemar* mengevaluasi tabel kontingensi 2x2 kesalahan berpasangan ($n_{10}$ vs $n_{01}$) dengan probabilitas *exact binomial* pada taraf nyata $\alpha = 0,05$.

---

## BAB III — METODOLOGI PENELITIAN

### 3.1 Metode Pengembangan: SDLC Prototyping Terintegrasi Sub-Proses CRISP-DM
Karena sistem **NLPayy** mencakup rekayasa perangkat lunak web utuh (basis data relasional, REST API, keamanan RBAC, dan antarmuka pengguna) sekaligus riset pemodelan AI, metodologi penelitian disusun memakai **SDLC *Prototyping*** sebagai kerangka utama, dengan **CRISP-DM** sebagai sub-proses khusus pengolahan data dan pemodelan NLP:

```mermaid
flowchart TB
    S1["1. SDLC: Analisis Kebutuhan & Observasi Mitra"] --> S2["2. SDLC: Perancangan Sistem, ERD 6 Tabel, & RBAC 3 Peran"]
    S2 --> C1

    subgraph CRISP["Sub-Proses CRISP-DM (Siklus Data & Pemodelan AI)"]
        C1["3a. Data Understanding & Preparation\nSterilisasi Zero-Leakage (29.225 Latih + 2.000 Uji), Slang, 15 Sinyal"] --> C2["3b. Modeling 4 Paradigma\nLexicon | Complement NB | LinearSVC | IndoBERT FP16"]
        C2 --> C3["3c. Evaluation & Registry\nConfusion Matrix, Tuning, Ablation Study, McNemar -> PostgreSQL"]
    end

    C3 --> S4["4. SDLC: Implementasi REST API FastAPI, Frontend XAI & Active Learning HITL"]
    S4 --> S5["5. SDLC: Evaluasi Prototipe & Pengujian 5 Lapis (Pytest, Locust, Black-Box, UAT/SUS)"]
    S5 -->|Revisi Prototipe / Retrain| C1
    S5 --> S6["6. SDLC: Pengemasan Docker & Deployment"]
```

### 3.2 Teknik Pengumpulan & Sterilisasi Data (*Zero-Leakage*)
1. **Korpus Latih Umum & Kebijakan:** Sebanyak **29.225 komentar** (`complaint=7.500`, `suggestion=7.500`, `praise=7.499`, `question=6.726`) yang disterilkan dengan menghapus komentar spam (< 10 karakter), menormalisasi teks dan singkatan gaul (`SLANG_MAP`), serta memeriksa irisan terhadap data uji.
2. **Data Uji Murni (*Unseen Gold Standard*):** Sebanyak **2.000 komentar organik YouTube** tervalidasi (`Dataset/gold_standard_testset.csv`) yang dikunci *read-only*. Verifikasi otomatis memastikan **0 tumpang tindih mentah (*raw*)** dan **0 tumpang tindih terbersihkan (*normalized clean*)** antara 29.225 data latih dan 2.000 data uji.

### 3.3 Perancangan Arsitektur, RBAC & Basis Data Relasional
- **Arsitektur REST API:** FastAPI menangani inferensi multi-model dengan penguncian konkurensi *thread lock* saat inisialisasi model serta pembaruan berkas `.joblib` secara atomik (`os.replace`) pada modul *background retraining*.
- **Keamanan Sesi & 3-Role RBAC:** Autentikasi memakai hashing `bcrypt` (12 rounds) dan JWT HS256 disertai pembatasan percobaan login (*rate limiter* 10 gagal/menit -> HTTP 429), proteksi *stored/reflected XSS*, dan sanitasi ekspor CSV:
  - `Viewer` (`viewer_mitra`): Akses baca dashboard, matriks benchmark, dan Experiment Registry.
  - `Analyst` (`analis_ivosights`): Akses `Viewer` + ekstraksi YouTube/CSV, inferensi batch, ekspor laporan, dan pengajuan koreksi HITL.
  - `Admin` (`admin_nlpayy`): Kontrol penuh verifikasi HITL, CRUD kamus dinamis, manajemen user, dan pemicu *Retraining*.
- **Basis Data 6 Tabel:** PostgreSQL Cloud (Supabase Session Pooler) via SQLAlchemy ORM dengan fallback otomatis ke SQLite WAL lokal (`users`, `analysis_sessions`, `comment_predictions`, `hitl_reviews`, `experiment_runs`, `lexicon_terms`).

### 3.4 Pemisahan Spesifikasi Komputasi (Pelatihan vs Uji Inferensi Lokal)

| Kebutuhan Komputasi | Lingkungan & Perangkat Keras | Konfigurasi & Tujuan |
| :--- | :--- | :--- |
| **Pelatihan & *Fine-Tuning* Model IndoBERT** | **Cloud GPU Google Colab (NVIDIA Tesla T4, 15 GB VRAM, 12 GB RAM)** | *Fine-tuning* `indobenchmark/indobert-base-p1` (*FP16 mixed precision*, *class-weighted CrossEntropyLoss*, *label smoothing* 0,05) pada lingkungan cloud GPU khusus pelatihan model *deep learning* agar terpisah dari pengujian lokal. |
| **Uji Inferensi, Profiling & Beban Lokal** | **Laptop Pengembang lokal** (Windows 11, Python 3.11, Intel Core i7-12650H 10C/16T, RAM 16 GB) — dipisah antara **mode GPU RTX 2050 (4 GB VRAM)** untuk IndoBERT dan **mode CPU / Container Docker** untuk model klasik | Pengukuran objektif latensi (*ms/komentar*), delta RAM/VRAM, uji otomatis Pytest + Coverage, dan uji konkurensi Locust (20 pengguna bersamaan). |

### 3.5 Rencana Pengujian 5 Lapis Terukur

| Lapisan | Metode & Instrumen | Ambang Keberhasilan Terukur |
| :---: | :--- | :--- |
| **1. Performa & Statistik AI** | Evaluasi pada 2.000 unseen Gold Test, *Ablation Study* (4 konfigurasi), & *McNemar's Test* | Accuracy & Macro F1 >= 70%, Cohen's Kappa >= 0,60, dan *McNemar p* < 0,05 atas baseline Lexicon |
| **2. Profiling & Uji Beban** | Profiling RAM/VRAM + `Locust` 20 *concurrent users* (15 detik) | *p95 latency* API model klasik <= 250 ms dengan tingkat kegagalan (*error rate*) <= 1% |
| **3. Automated API & Security** | `pytest` + `pytest-cov` terintegrasi di GitHub Actions CI | 100% kasus uji API & keamanan (RBAC, rate-limit, anti-XSS) lulus dengan *backend coverage* >= 80% |
| **4. Fungsional Web (Black-Box)** | Matriks kasus uji berstandar **ISO/IEC/IEEE 29119-3** | 100% skenario normal, batas karakter, negatif, XAI, HITL, dan ekspor PDF/CSV/XLS berstatus Valid |
| **5. Penerimaan Mitra (UAT & SUS)** | Demo terstruktur dan kuesioner *System Usability Scale* bersama PT Ivonesia Solusi Data | 100% skenario UAT disetujui (dengan berita acara) dan skor SUS rata-rata >= 75,0 |

### 3.6 Jadwal Pelaksanaan (16 Minggu)

1. **Minggu 1–2:** SDLC Analisis Kebutuhan & CRISP-DM Pemahaman Masalah/Data bersama mitra Ivosights.
2. **Minggu 2–4:** SDLC Perancangan Arsitektur, ERD 6 tabel PostgreSQL Supabase, dan autentikasi JWT RBAC 3 peran.
3. **Minggu 4–7:** Sub-proses CRISP-DM (persiapan 29.225 korpus + 2.000 gold test, pemodelan 4 algoritma, *tuning*, Experiment Registry).
4. **Minggu 7–9:** SDLC Implementasi Web (`login`, `ingestion`, `analytics`, `admin`), XAI tingkat token, Active Learning HITL, dan ekspor laporan.
5. **Minggu 9–12:** Pengujian Lapis 1–4 (McNemar, Ablation Study, Locust load test, Pytest CI >= 80%, Black-Box ISO/IEC/IEEE 29119-3).
6. **Minggu 12–16:** Pengemasan Docker, demo & pengesahan UAT/SUS bersama PT Ivonesia Solusi Data, serta penyusunan laporan akhir TA.

---

## DAFTAR PUSTAKA

[1] R. Saleh and R. Hidayat, "Evaluasi persepsi masyarakat terhadap kebijakan fiskal melalui pendekatan Text Mining dan Natural Language Processing," *Prosiding Seminar Nasional Penelitian dan Pengabdian Kepada Masyarakat LPPM Universitas 'Aisyiyah Yogyakarta*, vol. 4, pp. 984-994, Feb. 2026.

[2] G. I. Winata et al., "NusaX: Multilingual parallel sentiment dataset for 10 Indonesian local languages," in *Proc. 17th Conf. Eur. Chapter Assoc. Comput. Linguistics (EACL)*, May 2023, pp. 815-834.

[3] F. Koto, J. H. Lau, and T. Baldwin, "IndoBERTweet: A pretrained language model for Indonesian Twitter with effective domain-specific vocabulary initialization," in *Proc. 2021 Conf. Empirical Methods Natural Lang. Process. (EMNLP)*, Nov. 2021, pp. 10660-10668.

[4] S. Cahyawijaya et al., "NusaCrowd: Open source initiative for Indonesian NLP resources," in *Findings Assoc. Comput. Linguistics: ACL 2023*, 2023.

[5] B. Wilie et al., "IndoNLU: Benchmark and resources for evaluating Indonesian natural language understanding," in *Proc. 1st Conf. Asia-Pacific Chapter Assoc. Comput. Linguistics 10th Int. Joint Conf. Natural Lang. Process. (AACL-IJCNLP)*, Dec. 2020, pp. 843-857.
