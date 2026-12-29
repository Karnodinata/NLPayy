# NLPayy — Decoupled Headless Components (No UI, No Auth, No DB)

Komponen inti **NLPayy** di folder ini sepenuhnya terpisah dari Frontend HTML, JWT Auth, Database web, dan Crawler agar tim engineering (mis. ekosistem **Ripple10**) dapat memanggil mesin NLP secara langsung melalui **REST Endpoint**, **Docker**, **CLI**, maupun **NATS Bridge**.

---

## 1. Quickstart: Menyalakan Endpoint NLP-Only (Port `8001`)

### Opsi A — Langsung dengan Python (Tercepat)
```bash
git clone https://github.com/Karnodinata/NLPayy.git
cd NLPayy
pip install -r requirements.txt
uvicorn components.nlp_core.service:app --host 0.0.0.0 --port 8001
```

### Opsi B — Menggunakan Docker Compose (Profile `headless`)
```bash
docker compose --profile headless up --build -d nlpayy-nlp-core
```

> **Catatan Bobot IndoBERT:** Model **Custom Lexicon**, **Complement Naive Bayes**, dan **SVM (LinearSVC)** langsung siap pakai setelah `git clone`. Khusus bobot `IndoBERT/indobert_general_final/model.safetensors` (~475 MB) dikecualikan dari Git (`.gitignore`) karena batas ukuran file GitHub 100 MB — letakkan file tersebut di folder `IndoBERT/indobert_general_final/` jika ingin menguji IndoBERT secara lokal.

---

## 2. Daftar Endpoint Headless NLP (`http://localhost:8001`)

Dokumentasi interaktif Swagger tersedia di **`GET /docs`**.

| Method | Endpoint | Kegunaan |
| :---: | :--- | :--- |
| `GET` | `/health` | Cek status service, daftar model tersedia, & serializer |
| `POST` | `/v1/predict` | Prediksi 1 komentar (menerima `text`, `payload`, atau JSON datar dinamis) |
| `POST` | `/v1/predict/{model}` | Tembak langsung per model (`lexicon`, `naive_bayes`, `svm`, `indobert`, `all`) |
| `POST` | `/v1/predict/batch` | Prediksi banyak komentar sekaligus |
| `POST` | `/v1/predict/{model}/batch` | Batch langsung per model |

### Contoh Request JSON (Langsung dari Ripple10)
```bash
curl -X POST http://localhost:8001/v1/predict/naive_bayes \
  -H "Content-Type: application/json" \
  -d '{
    "id": "r10-991",
    "content": "Kebijakan tarif baru ini bikin masyarakat kecil makin terbebani setiap hari!",
    "platform": "youtube"
  }'
```

### Contoh Response JSON
```json
{
  "status": "success",
  "id": "r10-991",
  "raw_text": "Kebijakan tarif baru ini bikin masyarakat kecil makin terbebani setiap hari!",
  "model": "naive_bayes",
  "model_label": "Complement Naive Bayes",
  "intent": "complaint",
  "sentiment": "negative",
  "confidence": 0.9926,
  "is_sarcasm": false,
  "evidence": "",
  "probabilities": {
    "complaint": 0.9926,
    "praise": 0.0059,
    "question": 0.0003,
    "suggestion": 0.0011
  },
  "latency_ms": 4.82,
  "metadata": {
    "id": "r10-991",
    "platform": "youtube"
  }
}
```

*(Opsional: tambahkan `"include_xai": true` di body request jika ingin menyertakan bobot kata XAI.)*

---

## 3. Komponen Mandiri Lainnya

- **CLI NLP Core:**
  ```bash
  python -m components.nlp_core.cli --model naive_bayes --text "Layanannya cepat dan sangat membantu!" --pretty
  ```
- **Standalone YouTube Crawler:**
  ```bash
  python -m components.crawler.cli --url "https://www.youtube.com/watch?v=<VIDEO_ID>" --limit 25
  ```
- **NATS + Pluggable Protobuf Bridge** (`components/bridge/nats_adapter.py` & `components/serializers.py`):
  Mendukung alur *subscribe* JSON dari NATS ➔ `NLPCoreEngine` ➔ serialisasi output (`json` atau `protobuf` via `ProtobufSchemaAdapter`) ➔ *publish* balik ke NATS.
