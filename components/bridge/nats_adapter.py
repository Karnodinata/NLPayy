"""
NATS + Protobuf Bridge Worker (Decoupled Adapter untuk Ekosistem Ripple10 / Mitra).

Alur kerja komponen:
  1. Subscribe ke subject NATS input (mis. `nlpayy.nlp.in`) menerima payload JSON dinamis.
  2. Deteksi otomatis jenis pesan:
     - Mode Teks Langsung: payload berisi komentar -> langsung ke NLPCoreEngine.
     - Mode URL YouTube: payload berisi `video_url` / `youtube_url` -> YouTubeCrawlerComponent -> NLPCoreEngine.
  3. Bungkus hasil analisis melalui OutputSerializer (`json` default, atau `protobuf` begitu file `.proto`
     mitra didaftarkan via `components.serializers.register_serializer("protobuf", ...)`).
  4. Publish byte hasil serialisasi ke subject NATS output (mis. `nlpayy.nlp.out` / pusher Ripple10).

Dapat diuji lokal tanpa server NATS via `--dry-run-json`:
  py -3.11 -m components.bridge.nats_adapter --dry-run-json '{"id":"r10-1","text":"Kebijakan ini sangat mengecewakan warga!"}'
"""

import argparse
import asyncio
import json
import logging
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from components.crawler.engine import YouTubeCrawlerComponent
from components.nlp_core.engine import NLPCoreEngine
from components.serializers import OutputSerializer, get_serializer

logger = logging.getLogger("nlpayy.bridge.nats")


class NatsNlpBridge:
    """
    Adapter mandiri penghubung pesan NATS (JSON in) -> Komponen Crawler/NLP -> Output Serializer (JSON/Protobuf out).
    """

    def __init__(
        self,
        default_model: str = "naive_bayes",
        output_format: str = "json",
        include_xai: bool = False,
        serializer: Optional[OutputSerializer] = None,
        crawler: Optional[YouTubeCrawlerComponent] = None,
    ) -> None:
        self.engine = NLPCoreEngine(default_model=default_model)
        self.crawler = crawler or YouTubeCrawlerComponent()
        self.output_format = output_format
        self.include_xai = include_xai
        self._custom_serializer = serializer

    def _resolve_serializer(self) -> OutputSerializer:
        if self._custom_serializer is not None:
            return self._custom_serializer
        return get_serializer(self.output_format)

    def process_payload(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Memproses 1 payload dict dinamis (dari NATS/HTTP/CLI) dan mengembalikan dict hasil terstandar.
        Mendukung:
        - Batch list: `{"items": [...]}`
        - URL YouTube: `{"video_url": "https://youtu.be/...", "limit": 50}`
        - Teks komentar tunggal dinamis: `{"id": "...", "text"|"content"|"komentar": "..."}`
        """
        if not isinstance(payload, dict):
            return self.engine.predict_one(str(payload), include_xai=self.include_xai)

        model_override = payload.get("model") or self.engine.default_model
        include_xai = bool(payload.get("include_xai", self.include_xai))

        # 1. Mode Batch Items
        if isinstance(payload.get("items"), list):
            res = self.engine.predict_batch(
                items=payload["items"],
                model=model_override,
                include_xai=include_xai,
            )
            res["request_id"] = payload.get("request_id") or payload.get("id")
            return res

        # 2. Mode URL YouTube (jika mitra mengirim URL untuk ditarik & dianalisis sekaligus)
        target_url = str(
            payload.get("video_url") or payload.get("youtube_url") or payload.get("post_url") or ""
        ).strip()
        has_direct_text = any(
            isinstance(payload.get(k), str) and payload.get(k).strip()
            for k in ("text", "raw_text", "comment", "komentar", "content", "message")
        )
        if target_url and not has_direct_text:
            limit = int(payload.get("limit", 100))
            sort_by = str(payload.get("sort_by", "top"))
            crawl_res = self.crawler.crawl(video_url=target_url, max_comments=limit, sort_by=sort_by)
            if crawl_res.get("status") != "success":
                return {
                    "status": "error",
                    "request_id": payload.get("request_id") or payload.get("id"),
                    "source_url": target_url,
                    "error": crawl_res.get("message", "Gagal menarik komentar YouTube."),
                }
            batch_res = self.engine.predict_batch(
                items=crawl_res.get("items", []),
                model=model_override,
                include_xai=include_xai,
            )
            batch_res["request_id"] = payload.get("request_id") or payload.get("id")
            batch_res["source_url"] = target_url
            batch_res["video_id"] = crawl_res.get("video_id", "")
            return batch_res

        # 3. Mode Teks Tunggal Dinamis (skema paling umum untuk streaming realtime NATS)
        return self.engine.predict_dynamic_item(
            item=payload,
            model=model_override,
            include_xai=include_xai,
        )

    def process_message_bytes(self, raw_bytes: bytes) -> bytes:
        """
        Terima byte JSON dari NATS -> jalankan pipeline NLP -> kembalikan byte hasil
        serialisasi (JSON atau Protobuf) siap publish ke NATS output / pusher Ripple10.
        """
        payload = json.loads(raw_bytes.decode("utf-8"))
        result_dict = self.process_payload(payload)
        serializer = self._resolve_serializer()
        return serializer.serialize(result_dict)


async def run_nats_worker(
    nats_url: str,
    subject_in: str,
    subject_out: str,
    default_model: str = "naive_bayes",
    output_format: str = "json",
    queue_group: str = "nlpayy-nlp-workers",
) -> None:
    """Jalankan worker headless permanen yang mendengarkan subject NATS dan mem-publish hasilnya."""
    try:
        import nats  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "Library 'nats-py' belum terpasang. Jalankan: py -3.11 -m pip install nats-py"
        ) from exc

    bridge = NatsNlpBridge(default_model=default_model, output_format=output_format)
    nc = await nats.connect(servers=[nats_url])
    logger.info(
        "[NLPayy NATS Worker] Terhubung ke %s | in=%s -> out=%s | model=%s | format=%s",
        nats_url,
        subject_in,
        subject_out,
        default_model,
        output_format,
    )

    async def _on_message(msg) -> None:
        try:
            out_bytes = await asyncio.to_thread(bridge.process_message_bytes, msg.data)
            target_subject = msg.reply or subject_out
            await nc.publish(target_subject, out_bytes)
        except Exception as exc:
            logger.exception("[NLPayy NATS Worker] Gagal memproses pesan: %s", exc)

    await nc.subscribe(subject_in, queue=queue_group, cb=_on_message)
    try:
        while True:
            await asyncio.sleep(3600)
    finally:
        await nc.drain()


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="NLPayy NATS Bridge Worker (JSON in -> NLP Core -> JSON/Protobuf out)."
    )
    parser.add_argument("--nats-url", default=os.getenv("NLPAYY_NATS_URL", "nats://127.0.0.1:4222"))
    parser.add_argument("--subject-in", default=os.getenv("NLPAYY_NATS_IN", "nlpayy.nlp.in"))
    parser.add_argument("--subject-out", default=os.getenv("NLPAYY_NATS_OUT", "nlpayy.nlp.out"))
    parser.add_argument("--model", default=os.getenv("NLPAYY_CORE_MODEL", "naive_bayes"))
    parser.add_argument("--format", dest="output_format", default=os.getenv("NLPAYY_OUTPUT_FORMAT", "json"))
    parser.add_argument(
        "--dry-run-json",
        default=None,
        help="Simulasi pemrosesan 1 payload JSON secara lokal tanpa server NATS",
    )
    parser.add_argument(
        "--dry-run-stdin",
        action="store_true",
        help="Simulasi pemrosesan payload JSON dari STDIN tanpa server NATS (aman di PowerShell/Bash)",
    )

    args = parser.parse_args(argv)
    if args.dry_run_json or args.dry_run_stdin:
        raw_payload = args.dry_run_json if args.dry_run_json else sys.stdin.read().strip()
        bridge = NatsNlpBridge(default_model=args.model, output_format=args.output_format)
        out_bytes = bridge.process_message_bytes(raw_payload.encode("utf-8"))
        if args.output_format == "json":
            print(out_bytes.decode("utf-8"))
        else:
            print(f"<binary {args.output_format}: {len(out_bytes)} bytes>")
        return 0

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    asyncio.run(
        run_nats_worker(
            nats_url=args.nats_url,
            subject_in=args.subject_in,
            subject_out=args.subject_out,
            default_model=args.model,
            output_format=args.output_format,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
