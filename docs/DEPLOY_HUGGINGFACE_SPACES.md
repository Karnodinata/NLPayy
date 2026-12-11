# Panduan Deploy Live Production: NLPayy ke Hugging Face Spaces (Docker SDK)

Panduan ini disiapkan agar aplikasi web **NLPayy** (FastAPI + 4 Mesin Model NLP + PostgreSQL Supabase) dapat dideploy ke server cloud gratis **Hugging Face Spaces (CPU Basic, 16 GB RAM, 2 vCPU)** kapan pun dalam waktu kurang dari 5 menit tanpa mengganggu pengembangan di lokal maupun repositori GitHub.

---

## Mengapa Hugging Face Spaces (Docker SDK)?

1. **Gratis 16 GB RAM:** Cukup lega untuk memuat model `IndoBERT-base-p1` (~498 MB weights) + PyTorch CPU + Scikit-Learn secara bersamaan tanpa OOM (*Out-of-Memory*) seperti free tier PaaS 512 MB.
2. **State Data Tetap Aman:** Database utama sudah terhubung ke **Supabase PostgreSQL**. Meskipun container free tier masuk mode *sleep* setelah 48 jam tidak ada trafik, seluruh riwayat sesi, koreksi HITL, kamus lexicon, akun RBAC, dan Experiment Registry tetap utuh di Supabase.
3. **Sudah Siap Container:** Proyek ini sudah memiliki `Dockerfile` non-root (`USER nlpayy`), `.dockerignore` yang mengecualikan berkas arsip/dokumen pengujian, dan `HEALTHCHECK`.

---

## Langkah 1: Unggah Bobot IndoBERT ke Hugging Face Model Hub

Karena berkas bobot model `IndoBERT/indobert_general_final/model.safetensors` (~498 MB) tidak di-push ke GitHub (`.gitignore`), opsi paling rapi adalah mengunggah folder `IndoBERT/indobert_general_final/` satu kali ke Model Repo pribadi di Hugging Face:

1. Buat **Model Repository** baru di [huggingface.co/new](https://huggingface.co/new), misalnya: `username/nlpayy-indobert-intent`.
2. Jalankan perintah berikut dari root proyek di komputer lokal (atau via Python SDK):

```powershell
pip install huggingface_hub
huggingface-cli login
huggingface-cli upload username/nlpayy-indobert-intent ./IndoBERT/indobert_general_final .
```

3. Alternatif tanpa mengubah kode aplikasi: saat membuat Space, tambahkan langkah unduh `snapshot_download` atau gunakan **Git LFS** langsung pada repository Space untuk folder `IndoBERT/indobert_general_final/`.

---

## Langkah 2: Buat Hugging Face Space (Docker SDK)

1. Buka [huggingface.co/new-space](https://huggingface.co/new-space).
2. Isi konfigurasi Space:
   - **Space name:** `nlpayy-analytics` (atau sesuai nama proyek).
   - **License:** `mit`.
   - **Select the Space SDK:** Pilih **Docker** -> **Blank**.
   - **Space hardware:** **CPU basic · 2 vCPU · 16 GB · FREE**.
   - **Visibility:** **Public** (agar dosen penguji dan perwakilan mitra PT Ivonesia Solusi Data dapat langsung membuka tanpa login Hugging Face).

---

## Langkah 3: Pasang Environment Variables & Secrets di Space

Masuk ke tab **Settings -> Variables and secrets** pada Space Anda, lalu tambahkan:

### A. Repository Secrets (Wajib Rahasia)
| Key | Keterangan Nilai |
| :--- | :--- |
| `DATABASE_URL` | Connection string **Supabase Session Pooler** (`postgresql://postgres.<ref>:<password>@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres`) |
| `NLPAYY_JWT_SECRET` | String acak minimal 32 karakter (wajib diisi karena `NLPAYY_DEBUG=false`) |
| `NLPAYY_ADMIN_PASSWORD` | Kata sandi akun `admin_nlpayy` untuk seeding awal bila DB kosong |
| `NLPAYY_ANALYST_PASSWORD` | Kata sandi akun `analis_ivosights` |
| `NLPAYY_VIEWER_PASSWORD` | Kata sandi akun `viewer_mitra` |

### B. Repository Variables (Non-Rahasia)
| Key | Nilai |
| :--- | :--- |
| `NLPAYY_PORT` | `7860` *(port standar wajib Hugging Face Spaces)* |
| `NLPAYY_DEBUG` | `false` *(menutup `/debug.html` dan mengaktifkan validasi strict JWT secret)* |
| `NLPAYY_CORS_ORIGINS` | `https://<username>-nlpayy-analytics.hf.space` |

*(Catatan: `Dockerfile` sudah memakai `${NLPAYY_PORT:-8000}` pada `CMD` dan `HEALTHCHECK`, sehingga otomatis menyesuaikan port `7860` di Hugging Face Spaces.)*

---

## Langkah 4: Push Kode ke Remote Hugging Face Space

Dari root folder proyek lokal, tambahkan remote Hugging Face (cukup sekali):

```powershell
git remote add hf https://huggingface.co/spaces/<username>/nlpayy-analytics
git push hf main
```

Atau hubungkan repositori GitHub Anda lewat **GitHub Actions** agar setiap rilis stabil di branch `main` otomatis ter-mirror ke Space tanpa mengganggu alur development harian di lokal.

---

## Langkah 5: Verifikasi Live Production URL

Setelah status Space berubah dari **Building** menjadi **Running**:

1. Buka `https://<username>-nlpayy-analytics.hf.space/api/health` -> pastikan JSON mengembalikan:
   - `"status": "online"`
   - `"database": {"dialect": "postgresql", "using_local_fallback": false, "status": "connected"}`
2. Buka `https://<username>-nlpayy-analytics.hf.space/login.html` dan uji login ke 3 role (`admin`, `analyst`, `viewer`), tarik komentar YouTube di `/ingestion.html`, cek sorotan XAI di `/analytics.html`, serta verifikasi antrean HITL & Experiment Registry di `/admin.html`.
3. Pastikan `GET /Dataset/nlpayy_local.db` dan `GET /debug.html` mengembalikan `404` pada mode produksi.
