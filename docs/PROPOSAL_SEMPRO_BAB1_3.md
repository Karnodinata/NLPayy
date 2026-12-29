# PROPOSAL TUGAS AKHIR (BAB I s.d. BAB IV)

**Judul Tugas Akhir (20 Kata):**
Rekayasa Sistem Web Komparasi Algoritma NLP Klasifikasi Intensi Komentar Kebijakan dan Politik YouTube untuk Analisis Opini PT Ivonesia Solusi Data

**Skema Tugas Akhir:** Skema 2 — AI / Data Mining
**Program Studi:** D4 Teknologi Rekayasa Perangkat Lunak — Jurusan Teknologi Informasi dan Komputer, Politeknik Negeri Subang
**Mitra Studi Observasi & Validasi R&D:** PT Ivonesia Solusi Data (Ivosights), Jl. Tebet Raya No. 62, Tebet Timur, Jakarta Selatan 12820
**Dokumen Resmi Word (Sesuai Template Polsub 2026):** [`docs/DRAFT_PROPOSAL_TA_KARNODINATA_10601019.docx`](DRAFT_PROPOSAL_TA_KARNODINATA_10601019.docx)

---

## ABSTRAK
Kolom komentar video bertema kebijakan pemerintah dan isu politik di YouTube memuat beragam opini warga yang sulit dipetakan secara akurat apabila hanya dikelompokkan menjadi sentimen positif dan negatif. Dalam observasi terhadap kebutuhan pemantauan opini digital di PT Ivonesia Solusi Data (Ivosights), analis memerlukan pemisahan maksud komentar menjadi empat kelas intensi, yaitu keluhan (*complaint*), pujian (*praise*), pertanyaan (*question*), dan saran (*suggestion*), beserta penanda indikasi sarkasme. Tugas akhir ini bertujuan merekayasa aplikasi web komparasi empat pendekatan *Natural Language Processing* (NLP) bernama NLPayy, yakni *Custom Rule-Based Lexicon*, *Complement Naive Bayes*, *Support Vector Machine* (*LinearSVC*), dan *IndoBERT Transformer*, melalui kerangka pengembangan perangkat lunak SDLC *Prototyping* yang memadukan sub-proses CRISP-DM khusus untuk pengolahan data teks dan pemodelan. Sistem dibangun di atas FastAPI, PostgreSQL Supabase dengan cadangan otomatis SQLite, autentikasi JWT tiga peran (*Viewer*, *Analyst*, *Admin*), penjelas kata *Explainable AI* (XAI), antrean koreksi manusia *Human-in-the-Loop* (HITL) berbasis *Active Learning*, serta pencatat eksperimen (*Experiment Registry*). Evaluasi awal secara *zero-leakage* pada 2.000 komentar uji murni terhadap 29.225 data latih menunjukkan bahwa *Complement Naive Bayes* mampu menyamai akurasi *IndoBERT* secara statistik (71,35% berbanding 71,15%; uji *McNemar* *p* = 0,8562) dengan pemakaian RAM hanya 24,27 MB tanpa kebutuhan VRAM GPU. Pengujian akhir sistem meliputi *Ablation Study*, uji beban Locust, `pytest` otomatis (cakupan >= 80%), uji *black-box*, serta uji penerimaan (*UAT* dan *System Usability Scale*) bersama perwakilan mitra.

**Kata kunci:** klasifikasi intensi; analisis opini YouTube; IndoBERT; Explainable AI; Active Learning HITL

---

## BAB I — PENDAHULUAN

### 1.1 Latar Belakang
Kolom komentar pada video pemberitaan kebijakan pemerintah dan isu politik di YouTube menghasilkan ribuan tanggapan publik setiap hari. Dalam praktik pemantauan percakapan media sosial (*social listening*) yang penulis amati selama melaksanakan magang di PT Ivonesia Solusi Data (Ivosights), pengelompokan opini yang hanya berhenti pada polaritas sentimen positif dan negatif sering kali masih terlalu umum bagi tim analis [1], [2]. Sebuah komentar bernadakan kritik belum tentu punya tindak lanjut yang sama: sebagian berisi keluhan yang mendesak ditangani, sebagian lainnya berupa pertanyaan klarifikasi aturan, atau justru usulan solusi yang konstruktif.

Berdasarkan observasi dan uji pendahuluan (*pilot test*) mandiri terhadap **2.000 sampel komentar organik YouTube** (bukan pengujian sistem produksi internal mitra), ditemukan tiga kendala terukur:
1. **Dominasi bahasa gaul dan sarkasme:** Sebanyak **84,20%** (1.684 dari 2.000 komentar) memakai kata gaul/singkatan, **18,65%** memakai tanda baca berulang atau huruf kapital ekspresif, dan **7,90%** mengandung sarkasme [3]. Khusus topik kebijakan dan politik, komentar lebih panjang (rata-rata **18,66 kata**) dan didominasi kelas keluhan (**53,15%**).
2. **Tingginya kesalahan metode kamus kata dasar:** Pada evaluasi terpisah 2.000 data uji murni (*zero-leakage*, 0% tumpang tindih dengan 29.225 data latih), *Custom Lexicon* hanya meraih akurasi **61,75%** (kesalahan 38,25%) dan *Cohen's Kappa* **0,4897** [4], [5].
3. **Efisiensi biaya infrastruktur komputasi (*enterprise throughput*):** IndoBERT menuntut RAM **630,44 MB**, VRAM **616,93 MB**, dan latensi **19,98 ms/teks** (akurasi **71,15%**), sedangkan *Complement Naive Bayes* meraih akurasi setara secara statistik (**71,35%**, *McNemar p* = 0,8562) hanya dengan RAM **24,27 MB**, **0 MB VRAM**, dan **5,10 ms/teks** [6]–[8].

Untuk menjawab masalah tersebut, aplikasi web **NLPayy** dibangun melalui **SDLC *Prototyping*** [13] dengan **CRISP-DM** sebagai sub-proses pengolahan data, pemodelan empat algoritma (`Custom Lexicon`, `ComplementNB` [9], `LinearSVC` [10], `IndoBERT` [11]), *Explainable AI* (XAI), *Active Learning HITL* [12], serta *Experiment Registry* PostgreSQL [14], [15].

### 1.2 Rumusan Masalah
Rumusan masalah tugas akhir ini mencakup bagaimana merekayasa sistem web komparasi algoritma NLP berbasis SDLC *Prototyping* (FastAPI, PostgreSQL/SQLite, autentikasi JWT tiga peran) yang menyediakan fitur XAI tingkat kata, alur koreksi berjenjang *Active Learning* HITL, dan pencatat eksperimen *Experiment Registry*; bagaimana hasil perbandingan performa klasifikasi, *Ablation Study*, dan uji signifikansi *McNemar's Test* keempat algoritma pada sub-proses CRISP-DM; serta bagaimana komparasi beban komputasi (latensi, RAM/VRAM, ketahanan beban API) dan tingkat keberterimaan aplikasi menurut perwakilan mitra PT Ivonesia Solusi Data.

### 1.3 Batasan Masalah
1. Korpus 100% komentar publik YouTube berbahasa Indonesia lintas tujuh topik video (**29.225 latih** dari kolam 71.179 komentar via *Multi-View Co-Training* + **2.000 uji murni** validasi manual *zero-leakage*, 0% tumpang tindih); **tidak** mengambil data X/TikTok/IG dan **tidak** memproses audio, gambar, video, atau bahasa asing.
2. Pemodelan dibatasi pada 4 algoritma (*Custom Lexicon*, *Complement Naive Bayes*, *LinearSVC*, *IndoBERT-base-p1*) untuk 4 intensi (`complaint`, `praise`, `question`, `suggestion`), deteksi sarkasme, XAI tingkat kata, dan *Active Learning HITL*; **tidak** melatih LLM bermiliar parameter dan **tidak** mengerjakan *aspect-based sentiment*.
3. Hak akses terbagi menjadi 3 peran RBAC: `Viewer`, `Analyst`, dan `Admin`.
4. Prototipe web mandiri (**tidak** diintegrasikan langsung ke database/API produksi internal Ivosights), dan *retraining* otomatis dari panel Admin khusus untuk model klasik NB & SVM.

### 1.4 Tujuan
1. Membangun prototipe sistem aplikasi web **NLPayy** mengikuti SDLC *Prototyping* (FastAPI, PostgreSQL Supabase + SQLite, JWT 3 peran, XAI, antrean *Active Learning* HITL, *Experiment Registry*, ekspor PDF/CSV/Excel).
2. Mengukur perbedaan performa klasifikasi dan membuktikan signifikansi statistiknya lewat sub-proses CRISP-DM (*Ablation Study*, *Confusion Matrix* 4x4, *McNemar's Test*, profiling latensi & RAM/VRAM).
3. Memvalidasi kualitas perangkat lunak lewat pengujian 5 lapis hingga UAT (dengan Berita Acara mitra) dan kuesioner *System Usability Scale* (SUS >= 75,0).

### 1.5 Manfaat
- **Bagi Mitra (PT Ivonesia Solusi Data / Ivosights):** Bahan kajian pembanding (*R&D benchmark*) mengenai kompromi akurasi vs biaya komputasi RAM/VRAM serta rujukan alur transparansi XAI dan kurasi berjenjang *Maker-Checker* HITL.
- **Bagi Akademik:** Referensi integrasi *SDLC Prototyping* dan sub-proses *CRISP-DM* yang menjaga sterilitas *zero-leakage* dan validasi statistik.

---

## BAB II — TINJAUAN PUSTAKA

### 2.1 Kajian Terdahulu (12 Penelitian 5 Tahun Terakhir: 2021–2026)

| No | Penulis (Tahun) | Judul / Fokus | Metode | Hasil Utama | Keterbatasan / Gap |
| :---: | :--- | :--- | :--- | :--- | :--- |
| 1 | Hidasalim & Razaq (2026) [1] | Komparasi SVM & IndoBERT komentar YouTube MBG | SVM vs IndoBERT-base | IndoBERT 96,52% mengungguli SVM (86,87%) | Baru 2 algoritma & 3 sentimen; belum ada XAI, HITL, atau RAM/VRAM |
| 2 | Saleh & Hidayat (2026) [2] | Persepsi masyarakat kebijakan fiskal | TF-IDF & Naive Bayes (70:30) | Akurasi NB 93,01%; sentimen negatif 74,53% | Satu algoritma klasik; belum ada 4 intensi, sarkasme, dan web API |
| 3 | Rahman & Maryani (2026) [5] | Hybrid VADER–IndoBERT teks panjang ambigu | Gabungan skor VADER + IndoBERT | Meningkatkan ketahanan teks ambigu | Fokus polaritas sentimen; belum ada alur HITL & uji beban API |
| 4 | Setiawan dkk. (2025) [6] | Sentimen putusan MK isu politik | Fine-tuning IndoBERT | Efektif menangkap polaritas isu politik | Belum bandingkan model probabilistik ringan & belum ada XAI |
| 5 | Wafda dkk. (2025) [16] | Sentimen aspek kebijakan Kurikulum Merdeka | Fine-tuning IndoBERT di X | Pemetaan sentimen aspek efektif | Fokus aspek di X; belum bandingkan 4 paradigma & uji beban API |
| 6 | Purba dkk. (2025) [17] | Fine-grained sentiment multi-platform | Fine-tuned IndoBERT bertingkat | Akurasi hingga 96% | Belum mengukur RAM/VRAM, McNemar, dan kurasi Maker-Checker HITL |
| 7 | Suhartono dkk. (2024) [3] | IdSarcasm: Deteksi sarkasme Indonesia | IndoBERT-Base, XLM-R, vs LLM | Fine-tuned IndoBERT unggul jauh atas zero-shot LLM | Terbatas sarkasme biner offline; belum terintegrasi web 4 intensi |
| 8 | Winata dkk. (2023) [7] | NusaX: Sentimen paralel multibahasa | NB, SVM, LogReg vs IndoBERT & XLM-R | IndoBERT F1 90,0% > SVM 78,7% > NB 73,1% | Sampel kecil ulasan lama; belum ada kamus aturan & audit memori |
| 9 | Cahyawijaya dkk. (2023) [8] | NusaCrowd: 137 dataset NLP Indonesia | Evaluasi lintas tugas & LLM multibahasa | LLM bermiliar parameter berat di perangkat lokal | Tidak membahas web operasional XAI, HITL, & Experiment Registry |
| 10 | Bahri & Suadaa (2023) [18] | Sentimen aspek ulasan tempat wisata | ML klasik vs IndoBERT | IndoBERT meraih akurasi 91,48% | Ulasan wisata pendek; belum menguji komentar politik bersarkasme |
| 11 | Sinapoy dkk. (2023) [19] | Identifikasi berita hoaks di Twitter | LSTM vs IndoBERT | IndoBERT unggul menangkap konteks | Deteksi hoaks biner; belum ada uji ablasi sinyal sarkasme & UAT |
| 12 | Koto dkk. (2021) [20] | IndoBERTweet untuk bahasa gaul | Pre-training 26 juta tweet | Rata-rata F1 86,5% pada 7 tugas | Fokus pre-training; belum mengukur efisiensi terhadap ML ringan |

### 2.2 Landasan Teori
Meliputi Klasifikasi Intensi & Sarkasme Kontekstual, Empat Paradigma NLP (`Custom Lexicon`, `ComplementNB`, `LinearSVC + Platt Scaling`, `IndoBERT-base-p1`), Explainable AI (XAI) tingkat token, Active Learning HITL (`uncertainty = 1 - (p1 - p2)` + `disagreement`), arsitektur SDLC *Prototyping* + sub-proses CRISP-DM + JWT 3-Role RBAC, serta evaluasi *Confusion Matrix*, *Cohen's Kappa*, *McNemar's Test*, dan pengujian 5 lapis.

---

## BAB III — METODE PENELITIAN

- **3.1 Data & Alat Penelitian:** Kolam 71.179 komentar mentah 7 topik YouTube disaring menjadi `29.225` latih (*Multi-View Co-Training*) + `2.000` uji murni validasi manual (`zero-leakage` 0% tumpang tindih); pemisahan tegas komputasi pelatihan IndoBERT di **Google Colab Cloud GPU (Tesla T4, 15 GB VRAM, 12 GB RAM, FP16)** dengan uji inferensi/profiling lokal di **Laptop Pengembang (i7-12650H, 16 GB RAM, RTX 2050 4 GB VRAM & CPU/Docker)**.
- **3.2 Prosedur Penelitian:** 6 tahap *SDLC Prototyping* dengan sub-proses *CRISP-DM* ([`proposal_figures/fig_3_1_alur_penelitian.png`](proposal_figures/fig_3_1_alur_penelitian.png)).
- **3.3 Perancangan:** Kebutuhan Fungsional (`FR-00`–`FR-10`), Nonfungsional (`NFR-01`–`NFR-05`), Arsitektur Pipeline AI, Use Case Diagram, Activity Diagram, Class Diagram 6 tabel ORM, serta Wireframe Low-Fidelity 4 halaman (`docs/proposal_figures/`).
- **3.4 Gambaran Hasil & Rencana Pengujian 5 Lapis:** Evaluasi **Prototipe Iterasi-1 (Baseline Pra-HITL)** pada 2.000 Gold Standard (`Complement NB 71,35%`, `IndoBERT 71,15%`, `LinearSVC 70,75%`, `Custom Lexicon 61,75%`; Ablation `+5,68%` F1; McNemar *p* = 0,8562 NB vs IndoBERT), dilanjutkan **Iterasi-2 (16 minggu)** mencakup evaluasi subset kebijakan/politik, siklus kurasi *Maker-Checker* pra/pasca-HITL, *deployment* Docker, pengujian `pytest >= 80%`, Locust `<= 250 ms` p95 klasik, Black-Box ISO/IEC/IEEE 29119-3, serta UAT berberita acara + SUS >= 75,0 bersama PT Ivonesia Solusi Data.

---

## BAB IV — PENUTUP (JADWAL PENELITIAN 16 MINGGU)

| No | Kegiatan Utama | Minggu Aktif |
| :---: | :--- | :---: |
| 1 | Studi literatur lanjutan & penyelarasan taksonomi label opini bersama mitra Ivosights | M1–M2 |
| 2 | Pemantapan arsitektur Prototipe, skema 6 tabel PostgreSQL Supabase, & JWT 3-Role RBAC | M2–M4 |
| 3 | Eksperimen CRISP-DM lanjutan (evaluasi subset kebijakan/politik, tuning, & Ablation Study) | M4–M7 |
| 4 | Pengembangan Iterasi-2 (XAI token, siklus kurasi Active Learning HITL, & uji pra/pasca-HITL) | M7–M10 |
| 5 | Deployment kontainer Docker & pengujian terukur Lapis 1–4 (McNemar, Locust, Pytest, Black-Box) | M10–M13 |
| 6 | Demo UAT (Berita Acara) & SUS bersama mitra Ivosights, laporan akhir TA, & artikel ilmiah | M13–M16 |

---

## DAFTAR PUSTAKA (21 Referensi IEEE Sesuai Urutan Kemunculan)

[1] M. F. H. Hidasalim dan J. A. Razaq, "Komparasi SVM dan IndoBERT dalam Analisis Sentimen Komentar YouTube terhadap Kebijakan Makan Bergizi Gratis (MBG)," *INTECOMS: Journal of Information Technology and Computer Science*, 2026, doi: 10.31539/g806q071.
[2] R. Saleh dan R. Hidayat, "Evaluasi persepsi masyarakat terhadap kebijakan fiskal melalui pendekatan Text Mining dan Natural Language Processing," dalam *Prosiding Seminar Nasional Penelitian dan Pengabdian Kepada Masyarakat LPPM Universitas 'Aisyiyah Yogyakarta*, vol. 4, Feb. 2026, hlm. 984–994.
[3] D. Suhartono, W. Wongso, dan A. T. Handoyo, "IdSarcasm: Benchmarking and Evaluating Language Models for Indonesian Sarcasm Detection," *IEEE Access*, vol. 12, hlm. 87323–87332, 2024, doi: 10.1109/ACCESS.2024.3416955.
[4] J. Cohen, "A Coefficient of Agreement for Nominal Scales," *Educational and Psychological Measurement*, vol. 20, no. 1, hlm. 37–46, 1960.
[5] B. Rahman dan Maryani, "A Hybrid VADER–IndoBERT Framework for Robust Sentiment Analysis of Long and Ambiguous Indonesian Texts," *Jurnal RESTI*, vol. 10, no. 4, 2026, doi: 10.29207/resti.v10i4.7377.
[6] V. D. Setiawan, D. U. Iswavigra, dan E. Anggiratih, "Implementation of IndoBERT for Sentiment Analysis of the Constitutional Court's Decision Regarding the Minimum Age of Vice Presidential Candidates," *Scientific Journal of Informatics*, vol. 12, no. 3, 2025, doi: 10.15294/sji.v12i3.26360.
[7] G. I. Winata dkk., "NusaX: Multilingual Parallel Sentiment Dataset for 10 Indonesian Local Languages," dalam *Proc. EACL*, Mei 2023, hlm. 815–834.
[8] S. Cahyawijaya dkk., "NusaCrowd: Open Source Initiative for Indonesian NLP Resources," dalam *Findings of ACL 2023*, Jul. 2023, hlm. 13745–13818.
[9] J. D. M. Rennie, L. Shih, J. Teevan, dan D. R. Karger, "Tackling the Poor Assumptions of Naive Bayes Text Classifiers," dalam *Proc. ICML*, 2003, hlm. 616–623.
[10] R.-E. Fan dkk., "LIBLINEAR: A Library for Large Linear Classification," *J. Machine Learning Research*, vol. 9, hlm. 1871–1874, 2008.
[11] B. Wilie dkk., "IndoNLU: Benchmark and Resources for Evaluating Indonesian Natural Language Understanding," dalam *Proc. AACL-IJCNLP*, Des. 2020, hlm. 843–857.
[12] B. Settles, "Active Learning Literature Survey," *Computer Sciences Technical Report 1648*, Univ. of Wisconsin–Madison, 2009.
[13] R. S. Pressman dan B. R. Maxim, *Software Engineering: A Practitioner's Approach*, ed. ke-9. New York: McGraw-Hill Education, 2020.
[14] R. Wirth dan J. Hipp, "CRISP-DM: Towards a Standard Process Model for Data Mining," dalam *Proc. PADD*, 2000, hlm. 29–39.
[15] Q. McNemar, "Note on the Sampling Error of the Difference Between Correlated Proportions or Percentages," *Psychometrika*, vol. 12, no. 2, hlm. 153–157, 1947.
[16] A. Wafda, D. H. Fudholi, dan J. Nugraha, "Aspect-Based Sentiment Analysis on Twitter Tweets about the Merdeka Curriculum using IndoBERT," *JITK*, vol. 10, no. 3, 2025, doi: 10.33480/jitk.v10i3.5692.
[17] R. Purba dkk., "Fine-Grained Sentiment Analysis on Big Data from Multi-Platform in Indonesia," *JITK*, vol. 11, no. 1, 2025, doi: 10.33480/jitk.v11i1.6549.
[18] C. A. Bahri dan L. H. Suadaa, "Aspect-Based Sentiment Analysis in Bromo Tengger Semeru National Park Indonesia Based on Google Maps User Reviews," *IJCCS*, vol. 17, no. 1, 2023, doi: 10.22146/ijccs.77354.
[19] M. I. K. Sinapoy, Y. Sibaroni, dan S. S. Prasetyowati, "Comparison of LSTM and IndoBERT Method in Identifying Hoax on Twitter," *Jurnal RESTI*, vol. 7, no. 3, 2023, doi: 10.29207/resti.v7i3.4830.
[20] F. Koto, J. H. Lau, dan T. Baldwin, "IndoBERTweet: A Pretrained Language Model for Indonesian Twitter with Effective Domain-Specific Vocabulary Initialization," dalam *Proc. EMNLP*, Nov. 2021, hlm. 10660–10668.
[21] J. Brooke, "SUS: A 'Quick and Dirty' Usability Scale," dalam *Usability Evaluation in Industry*, London: Taylor & Francis, 1996, hlm. 189–194.
