"""
CLI Runner — Komponen NLP Core Mandiri (Tanpa UI & Tanpa Web Server).

Contoh pemakaian dari terminal:
  1. Teks tunggal:
     py -3.11 -m components.nlp_core.cli --model naive_bayes --text "Kebijakan ini sangat memberatkan warga!"
  2. File JSON (array teks atau array objek dinamis ala Ripple10):
     py -3.11 -m components.nlp_core.cli --model svm --input-json comments.json --output-json predictions.json
  3. Pipe STDIN (cocok digabung dengan komponen crawler):
     py -3.11 -m components.crawler.cli --url "https://youtu.be/..." --limit 20 | py -3.11 -m components.nlp_core.cli --model naive_bayes --stdin
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, List

from components.nlp_core.engine import NLPCoreEngine


def _load_items_from_obj(obj: Any) -> List[Any]:
    if isinstance(obj, list):
        return obj
    if isinstance(obj, dict):
        if isinstance(obj.get("items"), list):
            return obj["items"]
        if isinstance(obj.get("comments"), list):
            return obj["comments"]
        return [obj]
    return [str(obj)]


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="NLPayy Headless NLP Core CLI — Klasifikasi Intensi, Sentimen & Sarkasme tanpa Web UI."
    )
    parser.add_argument(
        "--model",
        default="naive_bayes",
        help="Pilihan model: lexicon | naive_bayes | svm | indobert | all (default: naive_bayes)",
    )
    parser.add_argument("--text", default=None, help="Analisis satu teks komentar langsung")
    parser.add_argument("--input-json", default=None, help="Path file JSON input (objek tunggal atau array)")
    parser.add_argument("--stdin", action="store_true", help="Baca payload JSON atau teks baris-per-baris dari STDIN")
    parser.add_argument("--include-xai", action="store_true", help="Sertakan token XAI tingkat kata")
    parser.add_argument("--output-json", default=None, help="Opsional: simpan hasil ke file JSON")
    parser.add_argument("--pretty", action="store_true", help="Format JSON output dengan indentasi rapi")

    args = parser.parse_args(argv)
    engine = NLPCoreEngine(default_model=args.model)

    if args.text is not None:
        output = engine.predict_one(text=args.text, model=args.model, include_xai=args.include_xai)
    elif args.input_json:
        raw_obj = json.loads(Path(args.input_json).read_text(encoding="utf-8"))
        items = _load_items_from_obj(raw_obj)
        output = engine.predict_batch(items=items, model=args.model, include_xai=args.include_xai)
    elif args.stdin:
        raw_in = sys.stdin.read().strip()
        if not raw_in:
            print(json.dumps({"status": "error", "message": "STDIN kosong."}), file=sys.stderr)
            return 1
        try:
            parsed = json.loads(raw_in)
            items = _load_items_from_obj(parsed)
        except json.JSONDecodeError:
            items = [line.strip() for line in raw_in.splitlines() if line.strip()]
        output = engine.predict_batch(items=items, model=args.model, include_xai=args.include_xai)
    else:
        parser.print_help(sys.stderr)
        return 2

    formatted = json.dumps(output, ensure_ascii=False, indent=2 if args.pretty else None)
    if args.output_json:
        Path(args.output_json).write_text(formatted, encoding="utf-8")
    else:
        print(formatted)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
