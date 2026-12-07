"""
Skrip Pengujian Beban & Konkurensi (Load Testing) NLPayy menggunakan Locust.
Mensimulasikan beban pengguna konkuren (Viewer & Analyst) pada endpoint REST API utama:
- GET  /api/health
- GET  /api/benchmark
- GET  /api/experiments
- GET  /api/statistical-tests
- POST /api/classify (Lexicon, Complement Naive Bayes, & SVM LinearSVC + XAI)
- POST /api/analyze  (Batch CSV Multi-Model)

Contoh eksekusi headless (20 concurrent users, spawn rate 5/s, durasi 15 detik):
    py -3.11 -m locust -f tests/locustfile.py --headless -u 20 -r 5 -t 15s --host http://127.0.0.1:8000
"""

import random
from locust import HttpUser, between, task

SAMPLE_POLICY_COMMENTS = [
    "Kebijakan subsidi tepat sasaran ini patut diapresiasi karena sangat membantu masyarakat kecil.",
    "Keren banget harga sembako melambung tinggi, makasih ya pak bikin rakyat kecil makin susah!",
    "Kapan aturan baru efisiensi anggaran daerah ini mulai berlaku secara resmi?",
    "Sebaiknya pemerintah melakukan audit transparansi anggaran sebelum menaikkan tarif pajak.",
    "Pelayanan publik digital sekarang makin cepat dan responsif, mantap kinerjanya.",
    "Gimana nasib pekerja harian kalau biaya transportasi umum ikut naik bulan depan?",
]


class NLPayyConcurrentUser(HttpUser):
    """Simulasi perilaku trafik campuran pembaca dashboard dan analis klasifikasi NLP."""

    wait_time = between(0.1, 0.4)

    @task(3)
    def view_benchmark_and_registry(self):
        self.client.get("/api/benchmark", name="GET /api/benchmark")
        self.client.get("/api/experiments", name="GET /api/experiments")

    @task(2)
    def view_statistical_tests_and_health(self):
        self.client.get("/api/statistical-tests", name="GET /api/statistical-tests")
        self.client.get("/api/health", name="GET /api/health")

    @task(4)
    def classify_single_comment_classical_xai(self):
        model_choice = random.choice(["lexicon", "naive_bayes", "svm"])
        comment = random.choice(SAMPLE_POLICY_COMMENTS)
        self.client.post(
            "/api/classify",
            json={"text": comment, "model": model_choice},
            name="POST /api/classify (classical+XAI)",
        )

    @task(1)
    def analyze_small_csv_batch(self):
        csv_text = "komentar\n" + "\n".join(random.sample(SAMPLE_POLICY_COMMENTS, 3))
        self.client.post(
            "/api/analyze",
            json={"models": ["lexicon", "naive_bayes", "svm"], "csv_data": csv_text, "limit": 5},
            name="POST /api/analyze (batch-3)",
        )
