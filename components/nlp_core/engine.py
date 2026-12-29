"""
NLPCoreEngine — Mesin Inferensi NLP Independen (Decoupled dari Frontend UI & Database).

Mendukung:
- 4 paradigma NLP: 'lexicon', 'naive_bayes', 'svm', 'indobert' (serta 'all' untuk komparasi)
- Pemrosesan payload JSON dinamis (field teks fleksibel + passthrough metadata eksternal)
- Pemetaan otomatis 4 kelas intensi + polaritas sentimen 3 kelas (positive/negative/neutral)
- Opsi XAI token on-demand (dapat dimatikan untuk throughput streaming maksimum)
"""

import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from backend.services.model_service import (
    classify_text_live_benchmark,
    classify_text_single,
)
from components.serializers import map_intent_to_sentiment

AVAILABLE_MODELS: Tuple[str, ...] = ("lexicon", "naive_bayes", "svm", "indobert")

_DYNAMIC_TEXT_KEYS = (
    "text",
    "raw_text",
    "comment",
    "komentar",
    "komentar_raw",
    "content",
    "message",
    "body",
    "full_text",
    "caption",
)

_DYNAMIC_ID_KEYS = ("id", "comment_id", "post_id", "doc_id", "uid", "message_id")
_MIN_CHAR_LIMIT = 10
_MAX_CHAR_LIMIT = 500


def _normalize_model_name(model: str) -> str:
    m = str(model or "naive_bayes").strip().lower().replace("-", "_").replace(" ", "_")
    if m == "all":
        return "all"
    if any(k in m for k in ("indobert", "bert")):
        return "indobert"
    if any(k in m for k in ("svm", "linear")):
        return "svm"
    if any(k in m for k in ("naive", "nb", "bayes")):
        return "naive_bayes"
    if "lexicon" in m:
        return "lexicon"
    raise ValueError(
        f"Model '{model}' tidak dikenali. Pilihan valid: {', '.join(AVAILABLE_MODELS)} atau 'all'."
    )


def extract_text_from_dynamic_payload(payload: Dict[str, Any]) -> Tuple[str, Optional[str], Dict[str, Any]]:
    """
    Ekstrak teks komentar, ID item, dan metadata dinamis dari payload JSON yang skemanya
    dapat berubah-ubah (misal lintas platform sosmed dari Ripple10).
    """
    if not isinstance(payload, dict):
        return str(payload or "").strip(), None, {}

    text_val = ""
    used_text_key = None
    for key in _DYNAMIC_TEXT_KEYS:
        val = payload.get(key)
        if isinstance(val, str) and val.strip():
            text_val = val.strip()
            used_text_key = key
            break

    # Dukung struktur bersarang umum seperti {"data": {"text": "..."}} atau {"payload": {"content": "..."}}
    if not text_val:
        for container_key in ("data", "payload", "comment_data", "item"):
            nested = payload.get(container_key)
            if isinstance(nested, dict):
                for key in _DYNAMIC_TEXT_KEYS:
                    val = nested.get(key)
                    if isinstance(val, str) and val.strip():
                        text_val = val.strip()
                        used_text_key = f"{container_key}.{key}"
                        break
                if text_val:
                    break

    item_id: Optional[str] = None
    for key in _DYNAMIC_ID_KEYS:
        val = payload.get(key)
        if val is not None and str(val).strip():
            item_id = str(val).strip()
            break

    # Simpan seluruh field lain sebagai passthrough metadata agar tidak hilang saat diparsing ulang
    excluded = {used_text_key} if used_text_key and "." not in used_text_key else set()
    metadata = {k: v for k, v in payload.items() if k not in excluded}
    return text_val, item_id, metadata


class NLPCoreEngine:
    """
    Fasad komponen NLP murni tanpa ketergantungan pada FastAPI UI, sesi DB, atau RBAC.
    Cocok dijalankan langsung dari terminal, worker NATS, atau microservice terpisah.
    """

    def __init__(self, default_model: str = "naive_bayes") -> None:
        self.default_model = _normalize_model_name(default_model)

    def predict_one(
        self,
        text: str,
        model: Optional[str] = None,
        include_xai: bool = False,
        item_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Prediksi 1 komentar teks menggunakan 1 model terpilih atau 'all' (4 model sekaligus)."""
        chosen_model = _normalize_model_name(model or self.default_model)
        clean_input = str(text or "").strip()

        if len(clean_input) < _MIN_CHAR_LIMIT:
            return {
                "status": "skipped_noise",
                "id": item_id,
                "raw_text": clean_input,
                "model": chosen_model,
                "intent": "noise",
                "sentiment": "neutral",
                "confidence": 0.0,
                "is_sarcasm": False,
                "probabilities": {},
                "xai_tokens": [],
                "latency_ms": 0.0,
                "metadata": metadata or {},
            }

        if len(clean_input) > _MAX_CHAR_LIMIT:
            clean_input = clean_input[:_MAX_CHAR_LIMIT]

        t0 = time.perf_counter()
        if chosen_model == "all":
            bench = classify_text_live_benchmark(clean_input)
            models_map = bench.get("models", {})
            consensus_intent = bench.get("consensus_category", "complaint")
            is_sarcasm = any(bool(m.get("is_sarcasm", False)) for m in models_map.values())
            avg_conf = (
                sum(float(m.get("confidence", 0.0)) for m in models_map.values())
                / max(len(models_map), 1)
            )
            if not include_xai:
                for m_res in models_map.values():
                    m_res.pop("xai_tokens", None)
            elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            return {
                "status": "success",
                "id": item_id,
                "raw_text": clean_input,
                "model": "all",
                "intent": consensus_intent,
                "sentiment": map_intent_to_sentiment(consensus_intent, is_sarcasm=is_sarcasm),
                "confidence": round(avg_conf, 4),
                "is_sarcasm": is_sarcasm,
                "models": models_map,
                "latency_ms": elapsed_ms,
                "metadata": metadata or {},
            }

        raw_res = classify_text_single(clean_input, chosen_model)
        intent = str(raw_res.get("category", "complaint")).lower()
        is_sarcasm = bool(raw_res.get("is_sarcasm", False))
        out: Dict[str, Any] = {
            "status": "success",
            "id": item_id,
            "raw_text": clean_input,
            "model": chosen_model,
            "model_label": raw_res.get("model", chosen_model),
            "intent": intent,
            "sentiment": map_intent_to_sentiment(intent, is_sarcasm=is_sarcasm),
            "confidence": round(float(raw_res.get("confidence", 0.0)), 4),
            "is_sarcasm": is_sarcasm,
            "evidence": raw_res.get("evidence") or "",
            "probabilities": raw_res.get("probabilities", {}),
            "latency_ms": float(raw_res.get("latency_ms", round((time.perf_counter() - t0) * 1000.0, 2))),
            "metadata": metadata or {},
        }
        if include_xai:
            out["xai_tokens"] = raw_res.get("xai_tokens", [])
        return out

    def predict_dynamic_item(
        self,
        item: Union[str, Dict[str, Any]],
        model: Optional[str] = None,
        include_xai: bool = False,
    ) -> Dict[str, Any]:
        """Menerima string mentah atau dict JSON dinamis (misal payload Ripple10)."""
        if isinstance(item, str):
            return self.predict_one(text=item, model=model, include_xai=include_xai)

        text_val, item_id, metadata = extract_text_from_dynamic_payload(item)
        item_model = item.get("model") if isinstance(item, dict) and item.get("model") else model
        return self.predict_one(
            text=text_val,
            model=item_model,
            include_xai=include_xai,
            item_id=item_id,
            metadata=metadata,
        )

    def predict_batch(
        self,
        items: List[Union[str, Dict[str, Any]]],
        model: Optional[str] = None,
        include_xai: bool = False,
    ) -> Dict[str, Any]:
        """Proses batch list teks atau list payload JSON dinamis tanpa UI/DB."""
        t0 = time.perf_counter()
        results = [
            self.predict_dynamic_item(it, model=model, include_xai=include_xai)
            for it in items
        ]
        total_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        return {
            "status": "success",
            "model": _normalize_model_name(model or self.default_model),
            "count": len(results),
            "total_latency_ms": total_ms,
            "results": results,
        }
