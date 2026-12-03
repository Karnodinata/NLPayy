# Dokumen Use Case (Use Case Specification)
## Sistem Web Komparasi Algoritma NLP Klasifikasi Intensi Komentar YouTube (NLPayy)

- **Judul Tugas Akhir**: *Rekayasa Sistem Web Komparasi Algoritma NLP Klasifikasi Intensi Komentar Kebijakan dan Politik YouTube untuk Analisis Opini PT Ivonesia Solusi Data*
- **Mitra Industri**: PT Ivonesia Solusi Data (Ivosights)
- **Arsitektur**: *Decoupled API-First Web Architecture* (Backend Python FastAPI + Frontend HTML/Tailwind CSS/JavaScript + Penyimpanan Berkas CSV/JSON)
- **Versi**: 3.0.0 (Selaras Proposal Resmi TA & Implementasi Aktual)

---

## 1. Definisi Aktor Sistem

| No | Aktor | Deskripsi Peran | Hak Akses Utama |
| :---: | :--- | :--- | :--- |
| **1** | **User (Analis / Peneliti / Publik)** | Pengguna yang menguji dan membandingkan performa klasifikasi intensi komentar YouTube atau berkas CSV. | - Akses `ingestion.html` (scrape URL YouTube, unggah CSV, unduh Gold Dataset, pilih 1–4 model).<br>- Akses `analytics.html` (distribusi 4 intensi, matriks benchmark Gold Standard + Kappa + RAM, filter tabel keluhan, cetak laporan PDF).<br>- Mengirim koreksi label (*Human-in-the-Loop*). |
| **2** | **Admin (Knowledge Engineer)** | Pengelola kamus pengetahuan, verifikator koreksi HITL, dan pengelola pelatihan ulang model ML. | - Mewarisi seluruh hak akses **User**.<br>- Akses `admin.html` untuk CRUD kamus slang & bobot sentimen.<br>- Verifikasi (*approve/reject*) antrean koreksi HITL.<br>- Memicu *background retraining* model Naive Bayes & SVM. |

---

## 2. Use Case Diagram

```mermaid
flowchart LR
    User([User: Analis / Peneliti])
    Admin([Admin: Knowledge Engineer])

    subgraph Sistem_NLPayy["Sistem Web Komparasi NLP (NLPayy — FastAPI + Web UI)"]
        subgraph AuthGateway["Auth Gateway (login.html)"]
            UC00((UC-00: Pemilihan Peran Akses))
        end

        subgraph Page1["Page 1: Data Ingestion & Config (ingestion.html)"]
            UC01((UC-01: Ingesti Data - YouTube URL / Upload CSV))
            UC02((UC-02: Konfigurasi Mode Algoritma 1-4 Model))
        end

        subgraph Page2["Page 2: Analytics Dashboard & Report (analytics.html)"]
            UC03((UC-03: Visualisasi Distribusi 4 Intensi))
            UC04((UC-04: Filter Tabel Keluhan & Sarkasme))
            UC05((UC-05: Komparasi Matriks Benchmark Gold Standard))
            UC06((UC-06: Cetak / Export Laporan PDF A4))
            UC07((UC-07: Submit Koreksi Label HITL))
        end

        subgraph AdminPanel["Panel Admin (admin.html)"]
            UC08((UC-08: Kelola Kamus Slang & Bobot Sentimen))
            UC09((UC-09: Verifikasi Antrean Koreksi HITL))
            UC10((UC-10: Trigger Background Retraining NB & SVM))
        end

        subgraph BackendService["FastAPI AI Engine (REST API)"]
            PREP((Preprocessing & Normalisasi Slang))
            SARC((Contextual Sarcasm Detection))
            INFER((Multi-Model Inference: Lexicon, NB, SVM, IndoBERT))
        end

        UC00 -.->|redirect| Page1
        UC01 -.->|include| PREP
        UC02 -.->|include| INFER
        INFER -.->|extend| SARC
    end

    User --> UC00 & UC01 & UC02 & UC03 & UC04 & UC05 & UC06 & UC07
    Admin --> UC00 & UC01 & UC02 & UC03 & UC04 & UC05 & UC06 & UC07 & UC08 & UC09 & UC10
```

---

## 3. Spesifikasi Use Case (UC-00 s/d UC-10)

### UC-00: Pemilihan Peran Akses (`login.html`)
- **Aktor**: User, Admin.
- **Alur Utama**: Aktor memilih tab *Guest* atau *Admin*, menyimpan status sesi pada `sessionStorage`, lalu diarahkan ke `ingestion.html`.

### UC-01: Ingesti Data — YouTube URL Scraping atau Upload CSV (`ingestion.html`)
- **Aktor**: User, Admin.
- **Alur Utama**:
  1. Pada tab **URL Scraping YouTube**: Aktor memasukkan URL video/shorts YouTube publik, memilih kuota komentar (`limit`) serta urutan (`top` / `newest`), lalu klik *Eksekusi Penarikan (Scrape)*. Frontend memanggil `POST /api/scrape` dan menampilkan pratinjau komentar asli.
  2. Pada tab **Batch Upload CSV**: Aktor dapat mengunduh dataset acuan Gold Standard (`GET /api/dataset/download` — 2.000 baris) atau mengunggah berkas `.csv` lokal untuk dilihat pratinjaunya.
- **Alur Alternatif**: URL YouTube tidak valid atau kolom komentar dimatikan -> sistem menampilkan pesan galat tanpa data dummy.

### UC-02: Konfigurasi Mode Algoritma (`ingestion.html`)
- **Aktor**: User, Admin.
- **Alur Utama**: Aktor memilih mode *Single Model* atau *Benchmark Mode* (mencentang 1 hingga 4 model: Custom Lexicon, Complement Naive Bayes, SVM LinearSVC, IndoBERT), lalu klik *Mulai Analisis & Buka Dashboard*. Frontend mengirim `POST /api/analyze` ke FastAPI, menyimpan hasil di `sessionStorage`, dan membuka `analytics.html`.

### UC-03: Visualisasi Distribusi 4 Intensi (`analytics.html`)
- **Aktor**: User, Admin.
- **Alur Utama**: Halaman merender 4 kartu KPI dan diagram donat SVG interaktif yang menunjukkan jumlah serta persentase kelas `complaint`, `praise`, `question`, dan `suggestion`.

### UC-04: Filter Tabel Keluhan Prioritas & Sarkasme (`analytics.html`)
- **Aktor**: User, Admin.
- **Alur Utama**: Aktor memfilter komentar berdasarkan kategori (default `COMPLAINT`), kata kunci/username, dan slider ambang *confidence*, serta melihat *evidence tokens* dan lencana `SARKASME` bila terdeteksi.

### UC-05: Komparasi Matriks Benchmark Gold Standard (`analytics.html`)
- **Aktor**: User, Admin.
- **Alur Utama**: Halaman mengambil hasil evaluasi resmi dari `GET /api/benchmark` (`Dataset/gold_benchmark_results.json`, $N = 2.000$) dan menampilkan perbandingan berdampingan 4 model mencakup **Accuracy, Macro F1-Score, Cohen's Kappa ($\kappa$), Latency (ms/teks), dan konsumsi RAM (MB)**.

### UC-06: Cetak / Export Laporan PDF A4 (`analytics.html`)
- **Aktor**: User, Admin.
- **Alur Utama**: Aktor menekan tombol *Export Laporan PDF*, sistem menyusun dokumen formal A4 berisi tabel matriks benchmark 4 model (Accuracy, Precision/Recall, Macro F1, Kappa, Latency, RAM) dan lampiran data komentar, lalu memicu dialog cetak `window.print()`.

### UC-07: Submit Koreksi Label HITL (`analytics.html`)
- **Aktor**: User, Admin.
- **Alur Utama**: Aktor klik tombol *Koreksi* pada baris komentar yang prediksinya keliru, memilih label ground-truth dari 4 kelas + catatan opsional, lalu mengirim ke `POST /api/feedback` untuk dicatat ke `Dataset/feedback_dataset.csv` dengan status `pending`.

### UC-08: Kelola Kamus Leksikon & Slang Map (`admin.html`)
- **Aktor**: Admin.
- **Alur Utama**: Admin menambah, mengubah, atau menghapus entri `slang_map` dan `sentiment_weights` melalui `/api/admin/lexicon/*` yang tersimpan di `Dataset/lexicon_dictionary.json`.

### UC-09: Verifikasi Antrean Koreksi HITL (`admin.html`)
- **Aktor**: Admin.
- **Alur Utama**: Admin meninjau daftar koreksi `pending` dari `GET /api/admin/feedback-queue`, lalu menyetujui (`approved`) atau menolak (`rejected`) melalui `POST /api/admin/feedback-verify`.

### UC-10: Trigger Background Retraining NB & SVM (`admin.html`)
- **Aktor**: Admin.
- **Alur Utama**: Admin memicu `POST /api/admin/retrain` untuk melatih ulang model Naive Bayes dan SVM pada gabungan korpus utama (`dataset_general_corpus.csv`) + koreksi HITL berstatus `approved` secara asinkron di background thread, sambil memantau progres via `GET /api/admin/retrain-status`.

---

## 4. Activity Diagram Utama

```mermaid
stateDiagram-v2
    [*] --> IngestionPage: Buka ingestion.html
    IngestionPage --> InputSource: Pilih Sumber Data
    state InputSource <<choice>>
    InputSource --> YouTubeScrape: URL YouTube -> POST /api/scrape
    InputSource --> UploadCSV: Unggah CSV Lokal
    YouTubeScrape --> PilihModel
    UploadCSV --> PilihModel
    PilihModel --> AnalyzeAPI: Klik Mulai Analisis -> POST /api/analyze
    AnalyzeAPI --> AnalyticsPage: Buka analytics.html
    AnalyticsPage --> LoadBenchmark: GET /api/benchmark (Gold 2.000)
    LoadBenchmark --> Visualisasi: Donut Chart, Matriks Kappa/Latency/RAM, Tabel Komentar
    Visualisasi --> ExportPDF: Cetak Laporan A4 (window.print)
    Visualisasi --> SubmitHITL: Koreksi Label -> POST /api/feedback
    ExportPDF --> [*]
    SubmitHITL --> [*]
```
