"""
Headless NLP Core Microservice (Tanpa HTML UI, Tanpa Login JWT, Tanpa Database).
Cocok dijalankan mandiri oleh tim engineering / mitra (mis. di port 8001 atau container terpisah):
    py -3.11 -m uvicorn components.nlp_core.service:app --host 0.0.0.0 --port 8001
"""

import os
from typing import Any, Dict, List, Optional, Union

from fastapi import FastAPI, HTTPException, Path as ApiPath, Query, Response
from pydantic import BaseModel, ConfigDict, Field

from components.nlp_core.engine import AVAILABLE_MODELS, NLPCoreEngine
from components.serializers import get_serializer, list_serializers

DEFAULT_MODEL = os.getenv("NLPAYY_CORE_MODEL", "naive_bayes")
engine = NLPCoreEngine(default_model=DEFAULT_MODEL)

app = FastAPI(
    title="NLPayy — Standalone NLP Core Service (Headless)",
    version="1.1.0",
    description=(
        "Layanan inferensi NLP independen tanpa UI/Login/Database. "
        "Menerima payload teks/JSON dinamis dan mendukung serialisasi output pluggable (JSON & Protobuf)."
    ),
    docs_url="/docs",
)


class SinglePredictRequest(BaseModel):
    model_config = ConfigDict(extra="allow")

    text: Optional[str] = Field(default=None, description="Teks komentar mentah")
    payload: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Alternatif payload JSON dinamis (mis. struktur dinamis dari Ripple10)",
    )
    model: str = Field(default=DEFAULT_MODEL, description="lexicon | naive_bayes | svm | indobert | all")
    include_xai: bool = Field(default=False, description="Sertakan token XAI (matikan untuk latensi minimum)")
    id: Optional[str] = Field(default=None, description="ID opsional untuk pelacakan pesan")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="Metadata passthrough opsional")


class BatchPredictRequest(BaseModel):
    items: List[Union[str, Dict[str, Any]]] = Field(..., min_length=1, description="Daftar teks atau dict JSON dinamis")
    model: str = Field(default=DEFAULT_MODEL, description="lexicon | naive_bayes | svm | indobert | all")
    include_xai: bool = Field(default=False, description="Sertakan token XAI")


def _build_serialized_response(data: Dict[str, Any], output_format: str) -> Response:
    try:
        serializer = get_serializer(output_format)
        raw_bytes = serializer.serialize(data)
    except KeyError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=501, detail=str(exc)) from exc
    return Response(content=raw_bytes, media_type=serializer.content_type)


def _run_single_predict(req: SinglePredictRequest, model_override: Optional[str] = None) -> Dict[str, Any]:
    chosen_model = model_override or req.model
    if req.payload is not None:
        return engine.predict_dynamic_item(req.payload, model=chosen_model, include_xai=req.include_xai)
    if req.text is not None and req.text.strip():
        return engine.predict_one(
            text=req.text,
            model=chosen_model,
            include_xai=req.include_xai,
            item_id=req.id,
            metadata=req.metadata,
        )

    # Dukung JSON datar dinamis langsung di body (mis. {"id": "123", "content": "...", "platform": "youtube"})
    extra_flat = req.model_dump(exclude={"model", "include_xai", "payload"}, exclude_none=True)
    if extra_flat:
        res = engine.predict_dynamic_item(extra_flat, model=chosen_model, include_xai=req.include_xai)
        if res.get("raw_text"):
            return res

    raise HTTPException(status_code=422, detail="Harap isi field 'text', 'payload', atau key konten (content/komentar/message).")


@app.get("/health")
def health():
    return {
        "status": "online",
        "service": "nlpayy-nlp-core-headless",
        "default_model": engine.default_model,
        "available_models": list(AVAILABLE_MODELS),
        "endpoints": {
            "predict": "/v1/predict",
            "predict_by_model": "/v1/predict/{model_name}",
            "predict_batch": "/v1/predict/batch",
            "predict_batch_by_model": "/v1/predict/{model_name}/batch",
        },
        "serializers": list_serializers(),
    }


@app.post("/v1/predict")
def predict_single(
    req: SinglePredictRequest,
    output_format: str = Query(default="json", alias="format", description="Format output: 'json' atau 'protobuf'"),
):
    try:
        result = _run_single_predict(req)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return _build_serialized_response(result, output_format)


@app.post("/v1/predict/batch")
def predict_batch(
    req: BatchPredictRequest,
    output_format: str = Query(default="json", alias="format", description="Format output: 'json' atau 'protobuf'"),
):
    try:
        result = engine.predict_batch(items=req.items, model=req.model, include_xai=req.include_xai)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return _build_serialized_response(result, output_format)


@app.post("/v1/predict/{model_name}")
def predict_single_by_model(
    req: SinglePredictRequest,
    model_name: str = ApiPath(..., description="lexicon | naive_bayes | svm | indobert | all"),
    output_format: str = Query(default="json", alias="format", description="Format output: 'json' atau 'protobuf'"),
):
    """Endpoint langsung per model algoritma (tanpa wajib mengirim field 'model' di JSON body)."""
    try:
        result = _run_single_predict(req, model_override=model_name)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return _build_serialized_response(result, output_format)


@app.post("/v1/predict/{model_name}/batch")
def predict_batch_by_model(
    req: BatchPredictRequest,
    model_name: str = ApiPath(..., description="lexicon | naive_bayes | svm | indobert | all"),
    output_format: str = Query(default="json", alias="format", description="Format output: 'json' atau 'protobuf'"),
):
    """Endpoint batch langsung per model algoritma."""
    try:
        result = engine.predict_batch(items=req.items, model=model_name, include_xai=req.include_xai)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return _build_serialized_response(result, output_format)
