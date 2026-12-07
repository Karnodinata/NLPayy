# Dokumen Use Case (Use Case Specification)
## Sistem Web Komparasi Algoritma NLP Klasifikasi Intensi Komentar YouTube (NLPayy)

- **Judul Tugas Akhir**: *Rekayasa Sistem Web Komparasi Algoritma NLP Klasifikasi Intensi Komentar Kebijakan dan Politik YouTube untuk Analisis Opini PT Ivonesia Solusi Data*
- **Program Studi & Skema**: D4 Teknologi Rekayasa Perangkat Lunak (Politeknik Negeri Subang) — **Skema 2: AI/Data Mining**
- **Mitra Studi Observasi & Validasi R&D**: PT Ivonesia Solusi Data (Ivosights)
- **Arsitektur**: FastAPI + PostgreSQL (Supabase) / SQLite Fallback + JWT 3-Role RBAC + Web UI
- **Versi**: 4.0.0

---

## 1. Definisi Aktor Sistem (3-Role RBAC)

| No | Aktor | Deskripsi Peran | Hak Akses Utama |
| :---: | :--- | :--- | :--- |
| **1** | **Viewer (`viewer`)** | Pengamat mitra atau penguji yang meninjau hasil komparasi dan eksperimen secara *read-only*. | - Login JWT (`login.html`) atau eksplorasi tamu.<br>- Melihat matriks benchmark Gold Standard 2.000 data, hasil XAI, dan Experiment Registry.<br>- Tidak diizinkan mengirim koreksi HITL atau mengakses fungsi mutasi Admin (ditolak HTTP 403). |
| **2** | **Analyst / Reviewer (`analyst`)** | Analis data opini yang mengekstrak komentar, menganalisis hasil XAI, dan melakukan koreksi HITL. | - Mewarisi seluruh akses baca **Viewer**.<br>- Menjalankan scraping komentar YouTube & unggah CSV (`ingestion.html`).<br>- Mengaktifkan pengurutan **Active Learning**, mengirim koreksi label HITL (`POST /api/feedback`), dan mengekspor laporan PDF A4, CSV, serta Excel (`analytics.html`). |
| **3** | **Administrator (`admin`)** | Pengelola basis pengetahuan leksikon, verifikator antrean HITL, dan pengelola eksperimen model. | - Mewarisi seluruh hak akses **Analyst**.<br>- Akses penuh `admin.html`: persetujuan/penolakan antrean HITL, CRUD kamus slang & bobot sentimen *zero-downtime*, manajemen akun RBAC (`/api/admin/users`), pemicu *background retraining*, serta inspeksi Experiment Registry (Confusion Matrix 4x4, Ablation Study, McNemar's Test). |

---

## 2. Use Case Diagram

```mermaid
flowchart LR
    Viewer(["Viewer (Read-Only)"])
    Analyst(["Analyst / Reviewer"])
    Admin(["Administrator"])

    subgraph NLPayy["Sistem Web Komparasi Multi-Model NLP (NLPayy)"]
        UC00(("UC-00: Autentikasi JWT 3-Role RBAC"))
        UC01(("UC-01: Ingesti YouTube URL / CSV"))
        UC02(("UC-02: Inferensi Multi-Model & XAI Token"))
        UC03(("UC-03: Inspeksi Benchmark & Uji Statistik"))
        UC04(("UC-04: Audit Active Learning & Koreksi HITL"))
        UC05(("UC-05: Ekspor Laporan PDF / CSV / Excel"))
        UC06(("UC-06: CRUD Kamus Leksikon Dinamis"))
        UC07(("UC-07: Verifikasi Antrean HITL"))
        UC08(("UC-08: Background Retraining & Experiment Registry"))
        UC09(("UC-09: Manajemen Akun Pengguna RBAC"))
    end

    Viewer --> UC00 & UC02 & UC03
    Analyst --> UC00 & UC01 & UC02 & UC03 & UC04 & UC05
    Admin --> UC00 & UC01 & UC02 & UC03 & UC04 & UC05 & UC06 & UC07 & UC08 & UC09
```

---

## 3. Spesifikasi Use Case Utama (UC-00 s/d UC-09)

### UC-00: Autentikasi JWT & Pemilihan Peran RBAC (`login.html`)
- **Aktor**: Viewer, Analyst, Admin.
- **Alur Utama**: Aktor memilih peran akses, memasukkan username dan kata sandi, lalu sistem memvalidasi hash `bcrypt` melalui `POST /api/auth/login` terhadap tabel `users` di PostgreSQL Supabase dan menerbitkan token Bearer JWT HS256.
- **Alur Alternatif**: Kata sandi salah -> backend mengembalikan HTTP `401 Unauthorized` dan menampilkan pesan penolakan.

### UC-01: Ingesti Data — YouTube URL Scraping atau Upload CSV (`ingestion.html`)
- **Aktor**: Analyst, Admin.
- **Alur Utama**: Aktor menarik komentar asli video YouTube publik melalui `POST /api/scrape` (dilengkapi retry 3x) atau mengunggah berkas CSV. Saat lanjut ke analisis, data hasil pratinjau dikirim via `scraped_items` (`mode="live_cached"`) agar bebas *double-scraping*.

### UC-02: Inferensi Multi-Model & Explainable AI Tingkat Token (`ingestion.html` -> `analytics.html`)
- **Aktor**: Viewer, Analyst, Admin.
- **Alur Utama**: Sistem menjalankan prediksi pada 1–4 model (*Lexicon, Complement NB, LinearSVC, IndoBERT*), menghitung atribusi kata pemicu (`xai_tokens`), skor ketidakpastian, dan skor ketidaksepakatan antar-model, menyimpan sesi ke `analysis_sessions` & `comment_predictions`, lalu menyorot kata pemicu di tabel `analytics.html`.

### UC-03: Inspeksi Matriks Benchmark Gold Standard & Uji Statistik (`analytics.html`, `admin.html`)
- **Aktor**: Viewer, Analyst, Admin.
- **Alur Utama**: Pengguna meninjau perbandingan 4 model pada 2.000 *unseen gold test set* (Accuracy, Macro F1, Cohen's Kappa, Latency, RAM/VRAM), heatmap **Confusion Matrix 4x4**, tabel **Ablation Study**, dan *p-value* **McNemar's Test**.

### UC-04: Audit Active Learning & Pengiriman Koreksi HITL (`analytics.html`)
- **Aktor**: Analyst, Admin.
- **Alur Utama**: Aktor mengaktifkan tombol `ACTIVE LEARNING: ON` untuk mengurutkan komentar paling ambigu/beda pendapat antar-model ke baris teratas, lalu mengirim koreksi label ground-truth melalui `POST /api/feedback` (dengan header Bearer JWT) ke tabel `hitl_reviews`.
- **Alur Alternatif**: Jika `Viewer` mencoba membuka/mengirim koreksi -> sistem menolak akses sesuai aturan RBAC (`403 Forbidden`).

### UC-05: Ekspor Laporan Multi-Format (`analytics.html`)
- **Aktor**: Analyst, Admin.
- **Alur Utama**: Aktor memilih dropdown *Export Laporan* untuk mengunduh laporan dalam bentuk **PDF A4 siap cetak**, **CSV UTF-8 BOM**, atau **Excel (`.xls`)**.

### UC-06: Kelola Kamus Leksikon Dinamis Zero-Downtime (`admin.html`)
- **Aktor**: Admin.
- **Alur Utama**: Admin menambah, memperbarui, atau menghapus entri `slang` dan `sentiment` melalui `/api/admin/lexicon/*` yang langsung tersimpan di tabel `lexicon_terms` PostgreSQL Supabase dan memperbarui kamus di memori runtime.

### UC-07: Verifikasi Antrean Koreksi HITL (`admin.html`)
- **Aktor**: Admin.
- **Alur Utama**: Admin meninjau antrean `hitl_reviews` yang diurutkan berdasarkan prioritas Active Learning (`GET /api/admin/feedback-queue?sort_by=priority`) dan menyetujui (`approved`) atau menolak (`rejected`) koreksi.

### UC-08: Trigger Background Retraining & Pencatatan Experiment Registry (`admin.html`)
- **Aktor**: Admin.
- **Alur Utama**: Admin memicu `POST /api/admin/retrain` untuk melatih ulang Complement NB dan LinearSVC di background thread menggunakan korpus utama + koreksi HITL `approved`, mengevaluasi hasilnya pada 2.000 *unseen gold test set*, dan mencatat Confusion Matrix 4x4 baru ke tabel `experiment_runs`.

### UC-09: Manajemen Akun Pengguna RBAC (`/api/admin/users`)
- **Aktor**: Admin.
- **Alur Utama**: Admin melihat daftar pengguna atau mendaftarkan/memperbarui peran akun pengguna (`viewer`, `analyst`, `admin`) melalui endpoint terproteksi `GET/POST /api/admin/users`.
