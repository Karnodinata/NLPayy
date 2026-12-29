"""
Pluggable Output Serializers & Sentiment Polarity Mapper.
Menyediakan antarmuka serialisasi yang dapat diganti (JSON default, serta slot
ekstensi untuk Protocol Buffers / Protobuf begitu file .proto mitra tersedia).
"""

import json
from abc import ABC, abstractmethod
from typing import Any, Callable, Dict, Optional


def map_intent_to_sentiment(intent: str, is_sarcasm: bool = False) -> str:
    """
    Memetakan 4 kelas intensi NLPayy ke polaritas sentimen 3 kelas (standar social listening):
    - complaint -> negative
    - praise    -> positive (atau negative jika terdeteksi sarkasme)
    - question  -> neutral
    - suggestion -> neutral
    """
    norm = str(intent or "").strip().lower()
    if norm == "complaint":
        return "negative"
    if norm == "praise":
        return "negative" if is_sarcasm else "positive"
    if norm in ("question", "suggestion"):
        return "neutral"
    return "neutral"


class OutputSerializer(ABC):
    """Kontrak dasar serializer output komponen NLP (JSON, Protobuf, MsgPack, dll)."""

    content_type: str = "application/octet-stream"

    @abstractmethod
    def serialize(self, payload: Dict[str, Any]) -> bytes:
        """Mengubah dict hasil analisis NLP menjadi byte stream."""

    @abstractmethod
    def deserialize(self, raw: bytes) -> Dict[str, Any]:
        """Mengembalikan byte stream menjadi dict (berguna untuk verifikasi & pengujian)."""


class JsonOutputSerializer(OutputSerializer):
    """Serializer default berformat UTF-8 JSON ringkas."""

    content_type = "application/json; charset=utf-8"

    def serialize(self, payload: Dict[str, Any]) -> bytes:
        return json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")

    def deserialize(self, raw: bytes) -> Dict[str, Any]:
        return json.loads(raw.decode("utf-8"))


class ProtobufSchemaAdapter(OutputSerializer):
    """
    Adapter generik untuk Protocol Buffers (.proto).
    Begitu file `.proto` dari mitra (mis. Ripple10) dikompilasi via `protoc` menjadi
    `*_pb2.py`, cukup teruskan `message_cls` dan fungsi `mapper(payload) -> message`
    ke adapter ini tanpa mengubah kode NLP Core maupun UI.
    """

    content_type = "application/x-protobuf"

    def __init__(
        self,
        message_cls: Optional[Any] = None,
        mapper: Optional[Callable[[Dict[str, Any], Any], Any]] = None,
        reverse_mapper: Optional[Callable[[Any], Dict[str, Any]]] = None,
    ) -> None:
        self.message_cls = message_cls
        self.mapper = mapper
        self.reverse_mapper = reverse_mapper

    def is_configured(self) -> bool:
        return self.message_cls is not None and self.mapper is not None

    def serialize(self, payload: Dict[str, Any]) -> bytes:
        if not self.is_configured():
            raise RuntimeError(
                "ProtobufSchemaAdapter belum dikonfigurasi dengan file .proto mitra. "
                "Berikan message_cls (*_pb2) dan mapper saat mendaftarkan serializer 'protobuf'."
            )
        msg = self.mapper(payload, self.message_cls)
        return msg.SerializeToString()

    def deserialize(self, raw: bytes) -> Dict[str, Any]:
        if self.message_cls is None:
            raise RuntimeError("ProtobufSchemaAdapter belum memiliki message_cls untuk deserialisasi.")
        msg = self.message_cls()
        msg.ParseFromString(raw)
        if self.reverse_mapper is not None:
            return self.reverse_mapper(msg)
        return {"raw_proto_repr": str(msg)}


_SERIALIZER_REGISTRY: Dict[str, OutputSerializer] = {
    "json": JsonOutputSerializer(),
    "protobuf": ProtobufSchemaAdapter(),
}


def register_serializer(name: str, serializer: OutputSerializer) -> None:
    """Daftarkan atau timpa serializer output (misal saat memasang .proto resmi mitra)."""
    key = str(name).strip().lower()
    if not key:
        raise ValueError("Nama serializer tidak boleh kosong.")
    _SERIALIZER_REGISTRY[key] = serializer


def get_serializer(name: str = "json") -> OutputSerializer:
    """Ambil serializer berdasarkan nama ('json', 'protobuf', atau kustom)."""
    key = str(name or "json").strip().lower()
    if key not in _SERIALIZER_REGISTRY:
        available = ", ".join(sorted(_SERIALIZER_REGISTRY.keys()))
        raise KeyError(f"Serializer '{key}' tidak terdaftar. Tersedia: {available}")
    return _SERIALIZER_REGISTRY[key]


def list_serializers() -> Dict[str, Dict[str, Any]]:
    """Informasi ringkas seluruh serializer terdaftar dan status kesiapannya."""
    out: Dict[str, Dict[str, Any]] = {}
    for key, ser in _SERIALIZER_REGISTRY.items():
        ready = ser.is_configured() if isinstance(ser, ProtobufSchemaAdapter) else True
        out[key] = {
            "content_type": ser.content_type,
            "ready": ready,
        }
    return out
