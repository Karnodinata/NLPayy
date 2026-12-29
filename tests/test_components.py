"""
Suite Uji Otomatis: Komponen Decoupled NLPayy (Headless NLP Core, Crawler, Serializers, & NATS Bridge).
Memverifikasi setiap komponen dapat berjalan sepenuhnya independen dari Frontend HTML, JWT Auth, dan DB.
"""

import json
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from components.bridge.nats_adapter import NatsNlpBridge
from components.crawler.engine import YouTubeCrawlerComponent
from components.nlp_core.cli import main as nlp_cli_main
from components.nlp_core.engine import NLPCoreEngine, extract_text_from_dynamic_payload
from components.nlp_core.service import app as headless_nlp_app
from components.serializers import (
    JsonOutputSerializer,
    ProtobufSchemaAdapter,
    get_serializer,
    map_intent_to_sentiment,
    register_serializer,
)

headless_client = TestClient(headless_nlp_app)


def test_sentiment_mapper_and_json_serializer():
    assert map_intent_to_sentiment("praise", is_sarcasm=False) == "positive"
    assert map_intent_to_sentiment("praise", is_sarcasm=True) == "negative"
    assert map_intent_to_sentiment("complaint") == "negative"
    assert map_intent_to_sentiment("question") == "neutral"
    assert map_intent_to_sentiment("suggestion") == "neutral"

    ser = JsonOutputSerializer()
    sample = {"id": "r10-1", "sentiment": "negative", "confidence": 0.91}
    raw = ser.serialize(sample)
    assert isinstance(raw, bytes)
    assert ser.deserialize(raw) == sample


def test_protobuf_adapter_unconfigured_and_custom_registration():
    unconfigured = ProtobufSchemaAdapter()
    assert not unconfigured.is_configured()
    with pytest.raises(RuntimeError):
        unconfigured.serialize({"sentiment": "positive"})

    # Simulasi class *_pb2 hasil compile `protoc` dari file .proto mitra
    class FakeProtoMessage:
        def __init__(self, doc_id="", sentiment="", intent="", confidence=0.0):
            self.doc_id = doc_id
            self.sentiment = sentiment
            self.intent = intent
            self.confidence = confidence

        def SerializeToString(self) -> bytes:
            return f"PB|{self.doc_id}|{self.sentiment}|{self.intent}|{self.confidence:.2f}".encode("utf-8")

        def ParseFromString(self, raw: bytes) -> None:
            parts = raw.decode("utf-8").split("|")
            self.doc_id, self.sentiment, self.intent, self.confidence = parts[1], parts[2], parts[3], float(parts[4])

    adapter = ProtobufSchemaAdapter(
        message_cls=FakeProtoMessage,
        mapper=lambda d, cls: cls(
            doc_id=str(d.get("id") or ""),
            sentiment=str(d.get("sentiment") or "neutral"),
            intent=str(d.get("intent") or "complaint"),
            confidence=float(d.get("confidence") or 0.0),
        ),
        reverse_mapper=lambda m: {
            "id": m.doc_id,
            "sentiment": m.sentiment,
            "intent": m.intent,
            "confidence": m.confidence,
        },
    )
    assert adapter.is_configured()
    encoded = adapter.serialize({"id": "doc-77", "sentiment": "negative", "intent": "complaint", "confidence": 0.88})
    assert encoded == b"PB|doc-77|negative|complaint|0.88"
    assert adapter.deserialize(encoded)["id"] == "doc-77"

    # Pastikan bisa didaftarkan dinamis ke registry tanpa ubah kode NLP
    register_serializer("proto_test_mock", adapter)
    assert get_serializer("proto_test_mock").content_type == "application/x-protobuf"


def test_dynamic_payload_extractor_and_nlp_core_engine():
    # Flat dynamic JSON ala social listening
    txt, doc_id, meta = extract_text_from_dynamic_payload(
        {"post_id": "YT-99", "content": "Pelayanan ini sangat lambat dan mengecewakan!", "platform": "youtube"}
    )
    assert doc_id == "YT-99"
    assert "lambat" in txt
    assert meta["platform"] == "youtube"

    # Nested dynamic JSON
    txt2, doc_id2, _ = extract_text_from_dynamic_payload(
        {"uid": "IG-12", "data": {"message": "Sebaiknya fitur antrean dibuat otomatis saja."}}
    )
    assert doc_id2 == "IG-12"
    assert "otomatis" in txt2

    engine = NLPCoreEngine(default_model="naive_bayes")

    # Noise (< 10 karakter)
    noise_res = engine.predict_one("ok sip")
    assert noise_res["status"] == "skipped_noise"
    assert noise_res["intent"] == "noise"

    # Valid single inference (tanpa XAI untuk throughput)
    res = engine.predict_one(
        "Kebijakan kenaikan tarif ini sangat memberatkan masyarakat kecil setiap hari!",
        model="naive_bayes",
        include_xai=False,
        item_id="MSG-1",
    )
    assert res["status"] == "success"
    assert res["id"] == "MSG-1"
    assert res["intent"] in ("complaint", "praise", "question", "suggestion")
    assert res["sentiment"] in ("positive", "negative", "neutral")
    assert "xai_tokens" not in res

    # Batch inference dengan payload campuran string & dict dinamis
    batch = engine.predict_batch(
        items=[
            "Sebaiknya pemerintah segera membuka layanan pengaduan transparan.",
            {"doc_id": "R10-88", "komentar": "Terima kasih layanannya sangat cepat dan membantu sekali!", "source": "ripple10"},
        ],
        model="lexicon",
    )
    assert batch["status"] == "success"
    assert batch["count"] == 2
    assert batch["results"][1]["id"] == "R10-88"
    assert batch["results"][1]["metadata"]["source"] == "ripple10"

    with pytest.raises(ValueError):
        engine.predict_one("Komentar uji model tidak valid yang panjang.", model="unknown_algo")


def test_headless_nlp_service_no_ui_no_auth():
    # Headless service tidak menyajikan halaman HTML UI kampus
    assert headless_client.get("/login.html").status_code == 404
    assert headless_client.get("/admin.html").status_code == 404

    health = headless_client.get("/health")
    assert health.status_code == 200
    h_body = health.json()
    assert h_body["service"] == "nlpayy-nlp-core-headless"
    assert "naive_bayes" in h_body["available_models"]

    # Prediksi langsung tanpa token JWT / login
    r1 = headless_client.post(
        "/v1/predict",
        json={
            "payload": {
                "id": "r10-live-1",
                "content": "Kapan jadwal pencairan bantuan tahap berikutnya dibuka ya min?",
                "platform": "youtube",
            },
            "model": "lexicon",
        },
    )
    assert r1.status_code == 200
    b1 = r1.json()
    assert b1["id"] == "r10-live-1"
    assert b1["intent"] in ("complaint", "praise", "question", "suggestion")
    assert b1["sentiment"] in ("positive", "negative", "neutral")

    # Batch tanpa login
    r2 = headless_client.post(
        "/v1/predict/batch",
        json={
            "items": [
                {"id": "b1", "text": "Kinerja tim pelayanan publik sangat mantap dan responsif!"},
                {"id": "b2", "text": "Parah banget antreannya tidak jelas dari pagi sampai sore."},
            ],
            "model": "svm",
        },
    )
    assert r2.status_code == 200
    assert r2.json()["count"] == 2

    # Flat dynamic JSON langsung di root body + endpoint per model (/v1/predict/{model_name})
    r_flat = headless_client.post(
        "/v1/predict",
        json={"id": "r10-flat-1", "content": "Sistemnya sangat membantu dan memuaskan!", "platform": "youtube"},
    )
    assert r_flat.status_code == 200
    b_flat = r_flat.json()
    assert b_flat["id"] == "r10-flat-1"
    assert b_flat["sentiment"] == "positive"
    assert b_flat["metadata"]["platform"] == "youtube"

    r_direct = headless_client.post(
        "/v1/predict/naive_bayes",
        json={"id": "r10-nb-1", "content": "Kebijakan tarif baru ini bikin masyarakat makin susah!"},
    )
    assert r_direct.status_code == 200
    b_direct = r_direct.json()
    assert b_direct["model"] == "naive_bayes"
    assert b_direct["intent"] == "complaint"
    assert b_direct["sentiment"] == "negative"

    r_direct_batch = headless_client.post(
        "/v1/predict/lexicon/batch",
        json={"items": ["Terima kasih pelayanannya sangat cepat dan ramah!", "Aplikasi sering error dan lambat sekali!"]},
    )
    assert r_direct_batch.status_code == 200
    assert r_direct_batch.json()["model"] == "lexicon"
    assert r_direct_batch.json()["count"] == 2

    # Format protobuf yang belum dikonfigurasi .proto-nya -> 501 jelas
    r_proto = headless_client.post(
        "/v1/predict?format=protobuf",
        json={"text": "Sebaiknya aplikasi diperbaiki agar tidak sering error.", "model": "lexicon"},
    )
    assert r_proto.status_code == 501


def test_crawler_component_and_nats_bridge_both_modes(monkeypatch):
    # Mock crawler supaya tidak hit jaringan YouTube saat unit test
    def _fake_crawl(video_url, max_comments=100, sort_by="top"):
        return {
            "status": "success",
            "video_id": "XVKUXi--rG8",
            "total_extracted": 2,
            "items": [
                {"username": "@warga_a", "raw_text": "Sebaiknya pemerintah memperjelas sosialisasi kebijakan ini."},
                {"username": "@warga_b", "raw_text": "Layanannya luar biasa cepat dan sangat membantu warga!"},
            ],
        }

    monkeypatch.setattr(YouTubeCrawlerComponent, "crawl", staticmethod(_fake_crawl))
    assert YouTubeCrawlerComponent.parse_video_id("https://youtu.be/XVKUXi--rG8") == "XVKUXi--rG8"

    bridge = NatsNlpBridge(default_model="naive_bayes", output_format="json")

    # Mode A: NATS kirim teks langsung (JSON in -> JSON out)
    in_text = json.dumps(
        {"id": "nats-101", "content": "Pelayanan sangat lambat dan bikin warga kecewa berat!", "platform": "x"}
    ).encode("utf-8")
    out_bytes = bridge.process_message_bytes(in_text)
    out_obj = json.loads(out_bytes.decode("utf-8"))
    assert out_obj["id"] == "nats-101"
    assert out_obj["sentiment"] in ("positive", "negative", "neutral")
    assert out_obj["metadata"]["platform"] == "x"

    # Mode B: NATS kirim URL YouTube (Crawler -> NLP -> serialized out)
    in_url = json.dumps(
        {"request_id": "req-yt-1", "video_url": "https://youtu.be/XVKUXi--rG8", "limit": 10, "model": "lexicon"}
    ).encode("utf-8")
    out_url_obj = json.loads(bridge.process_message_bytes(in_url).decode("utf-8"))
    assert out_url_obj["status"] == "success"
    assert out_url_obj["request_id"] == "req-yt-1"
    assert out_url_obj["video_id"] == "XVKUXi--rG8"
    assert out_url_obj["count"] == 2


def test_nlp_core_cli_smoke(capsys):
    rc = nlp_cli_main(["--model", "lexicon", "--text", "Terima kasih banyak, pelayanan hari ini sangat bagus dan ramah!"])
    assert rc == 0
    captured = json.loads(capsys.readouterr().out)
    assert captured["status"] == "success"
    assert captured["intent"] == "praise"
    assert captured["sentiment"] == "positive"
