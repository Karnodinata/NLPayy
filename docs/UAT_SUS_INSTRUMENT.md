# Instrumen User Acceptance Testing (UAT) dan System Usability Scale (SUS)
## Sistem Web Komparasi Algoritma NLP Klasifikasi Intensi Komentar YouTube (NLPayy)

- **Judul Tugas Akhir**: Rekayasa Sistem Web Komparasi Algoritma NLP Klasifikasi Intensi Komentar Kebijakan dan Politik YouTube untuk Analisis Opini PT Ivonesia Solusi Data
- **Skema Tugas Akhir**: Skema 2 – AI/Data Mining (D4 Teknologi Rekayasa Perangkat Lunak — Politeknik Negeri Subang)
- **Mitra Studi Observasi & Validasi R&D**: PT Ivonesia Solusi Data (Ivosights), Jl. Tebet Raya No. 62, Jakarta Selatan
- **Target Keberhasilan Pengujian Lapis 5**: Seluruh skenario UAT disetujui (100% diterima) dan rata-rata skor SUS >= 75,0 (kategori *Good* hingga *Excellent*).

---

## Bagian A. Identitas Responden / Penguji Mitra

| Atribut Responden | Isian |
| :--- | :--- |
| **Nama Lengkap** | .................................................................................... |
| **Jabatan / Divisi di PT Ivonesia Solusi Data** | .................................................................................... |
| **Peran Akun saat Pengujian** | `[ ] Viewer` &nbsp;&nbsp; `[ ] Analyst / Reviewer` &nbsp;&nbsp; `[ ] Administrator` |
| **Tanggal Pelaksanaan Uji** | .................................................................................... |

---

## Bagian B. Lembar Pemeriksaan Skenario User Acceptance Testing (UAT)

Petunjuk: Penguji menjalankan setiap skenario pada aplikasi web NLPayy lalu memberi tanda centang pada kolom **Diterima** atau **Perlu Revisi** beserta catatan observasi.

| Kode | Fitur / Modul yang Diuji | Skenario Pengujian oleh Perwakilan Mitra | Hasil yang Diharapkan | Diterima | Perlu Revisi | Catatan Mitra |
| :---: | :--- | :--- | :--- | :---: | :---: | :--- |
| **UAT-01** | Autentikasi JWT & 3-Role RBAC | Login pada `login.html` menggunakan akun `Viewer`, `Analyst`, dan `Admin`, serta uji kata sandi salah. | Kredensial salah ditolak (HTTP 401); hak akses menu dan tombol menyesuaikan masing-masing peran RBAC. | `[ ]` | `[ ]` | |
| **UAT-02** | Ekstraksi Komentar YouTube | Masukkan URL video YouTube publik bertema kebijakan/politik di `ingestion.html` dan jalankan ekstraksi. | Komentar publik asli berhasil ditarik tanpa data dummy dan tampil pada panel pratinjau. | `[ ]` | `[ ]` | |
| **UAT-03** | Unggah CSV & Filter Noise | Unggah berkas CSV komentar atau unduh dataset acuan Gold Standard (2.000 baris) pada `ingestion.html`. | Kolom teks terdeteksi otomatis; komentar noise (< 10 karakter) tersaring sebelum inferensi. | `[ ]` | `[ ]` | |
| **UAT-04** | Komparasi Multi-Model (4 Paradigma) | Aktifkan keempat model (*Custom Lexicon, Complement NB, LinearSVC, IndoBERT*) dan jalankan analisis batch. | Dashboard `analytics.html` menampilkan distribusi 4 intensi (`complaint, praise, question, suggestion`) dan dropdown pengalih model bekerja instan. | `[ ]` | `[ ]` | |
| **UAT-05** | Explainable AI (XAI) Tingkat Token | Amati sorotan warna kata pada teks komentar di tabel `analytics.html` dan ganti model pada dropdown pengalih. | Kata pemicu keputusan disorot beserta persentase kontribusi XAI yang berubah sesuai paradigma model aktif. | `[ ]` | `[ ]` | |
| **UAT-06** | Deteksi Sarkasme Kontekstual | Uji kalimat pujian sarkastik terhadap isu keluhan publik (misal kenaikan harga atau layanan buruk). | Sistem memberi label `COMPLAINT` disertai lencana indikator `SARKASME`. | `[ ]` | `[ ]` | |
| **UAT-07** | Active Learning & Koreksi HITL | Aktifkan tombol `ACTIVE LEARNING: ON` di `analytics.html`, lalu kirim koreksi label sebagai `Analyst`. | Komentar paling ambigu/beda pendapat antar-model naik ke urutan teratas; koreksi tersimpan ke basis data PostgreSQL. | `[ ]` | `[ ]` | |
| **UAT-08** | Ekspor Laporan Multi-Format | Ekspor hasil analisis dari `analytics.html` ke format **PDF A4**, **CSV UTF-8**, dan **Excel (`.xls`)**. | Ketiga format berkas berhasil diunduh/dicetak dengan struktur tabel yang rapi dan terbaca di Microsoft Excel maupun PDF reader. | `[ ]` | `[ ]` | |
| **UAT-09** | Kamus Leksikon Dinamis & Retraining | Login sebagai `Admin` di `admin.html`, tambah/hapus kata slang, setujui antrean HITL, dan pantau status Retraining. | Perubahan kamus aktif tanpa mematikan server (*zero-downtime*) dan progres pelatihan ulang berjalan asinkron. | `[ ]` | `[ ]` | |
| **UAT-10** | Experiment Registry & Uji Statistik | Periksa panel Experiment Registry di `admin.html` (Confusion Matrix 4x4, Ablation Study, dan McNemar's Test). | Riwayat eksperimen, heatmap Confusion Matrix 4x4, selisih Ablation Study, dan *p-value* McNemar tampil akurat dari basis data. | `[ ]` | `[ ]` | |

---

## Bagian C. Kuesioner System Usability Scale (SUS — Brooke, 1996)

Petunjuk: Berikan nilai **1 sampai 5** pada setiap pernyataan berikut sesuai pengalaman Anda menggunakan sistem NLPayy:
- **1** = Sangat Tidak Setuju (STS)
- **2** = Tidak Setuju (TS)
- **3** = Netral / Ragu-ragu (N)
- **4** = Setuju (S)
- **5** = Sangat Setuju (SS)

| No | Pernyataan Kuesioner System Usability Scale (SUS) | 1 (STS) | 2 (TS) | 3 (N) | 4 (S) | 5 (SS) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **1** | Saya rasa saya akan sering menggunakan sistem komparasi NLP ini untuk kajian analisis opini. | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| **2** | Saya merasa sistem ini terlalu rumit padahal seharusnya dapat dibuat lebih sederhana. | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| **3** | Saya merasa sistem aplikasi web ini mudah digunakan. | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| **4** | Saya rasa saya membutuhkan bantuan teknisi khusus untuk dapat mengoperasikan sistem ini. | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| **5** | Saya menilai berbagai fitur pada sistem ini (Ingestion, XAI, Benchmark, HITL, Export) telah terintegrasi dengan baik. | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| **6** | Saya menemukan terlalu banyak ketidakkonsistenan di dalam antarmuka sistem ini. | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| **7** | Saya yakin sebagian besar analis data dapat mempelajari cara penggunaan sistem ini dengan sangat cepat. | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| **8** | Saya merasa sistem ini membingungkan atau merepotkan saat dioperasikan. | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| **9** | Saya merasa percaya diri dan yakin saat menggunakan fitur-fitur pada sistem ini. | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| **10** | Saya perlu mempelajari banyak hal teknis terlebih dahulu sebelum dapat mulai menggunakan sistem ini. | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |

### Rumus Perhitungan Skor SUS
1. Untuk pernyataan bernomor **ganjil** (1, 3, 5, 7, 9): $\text{Kontribusi}_i = X_i - 1$
2. Untuk pernyataan bernomor **genap** (2, 4, 6, 8, 10): $\text{Kontribusi}_j = 5 - X_j$
3. Jumlahkan seluruh kontribusi (rentang 0 s/d 40), lalu kalikan **2,5**:
   $$\text{Skor SUS} = 2,5 \times \left( \sum_{i \in \{1,3,5,7,9\}} (X_i - 1) + \sum_{j \in \{2,4,6,8,10\}} (5 - X_j) \right)$$
4. **Interpretasi Standar Skor SUS:**
   - `< 51,0` : *Poor* (Tidak Layak)
   - `51,0 – 67,9` : *OK / Marginal* (Cukup)
   - `68,0 – 74,9` : *Acceptable / Good* (Baik — di atas rata-rata industri 68)
   - `75,0 – 84,9` : **Good – Excellent (Target Keberhasilan NLPayy >= 75,0)**
   - `>= 85,0` : *Best Imaginable / Superior*

---

## Bagian D. Berita Acara Pengesahan Evaluasi Mitra

Berdasarkan hasil demonstrasi dan pengujian penerimaan pengguna (*User Acceptance Testing*) yang telah dilaksanakan, sistem **NLPayy** dinyatakan telah berjalan sesuai spesifikasi fungsional dan layak digunakan sebagai sarana studi komparasi serta validasi R&D analisis opini komentar berbahasa Indonesia.

Jakarta, ........................................ 2026

| Mahasiswa Pelaksana Tugas Akhir | Perwakilan Mitra / Pembimbing Lapangan<br>PT Ivonesia Solusi Data (Ivosights) |
| :---: | :---: |
| <br><br><br>**Karnodinata**<br>Prodi D4 TRPL — Politeknik Negeri Subang | <br><br><br>**( .................................................... )**<br>Jabatan: ............................................. |
