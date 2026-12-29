"""
CLI Runner — Komponen Crawler YouTube Mandiri.

Contoh pemakaian:
  py -3.11 -m components.crawler.cli --url "https://www.youtube.com/watch?v=..." --limit 50 --pretty
  py -3.11 -m components.crawler.cli --url "https://youtu.be/..." --limit 25 | py -3.11 -m components.nlp_core.cli --model naive_bayes --stdin
"""

import argparse
import json
import sys
from pathlib import Path
from typing import List

from components.crawler.engine import YouTubeCrawlerComponent


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="NLPayy Standalone YouTube Crawler CLI — Ekstraksi komentar YouTube tanpa Web UI."
    )
    parser.add_argument("--url", required=True, help="URL video/shorts YouTube publik")
    parser.add_argument(
        "--limit",
        type=int,
        default=100,
        help="Jumlah maksimum komentar (0 = seluruh komentar tersedia, maks 50.000)",
    )
    parser.add_argument(
        "--sort",
        default="top",
        choices=["top", "newest"],
        help="Urutan komentar: top (unggulan) atau newest (terbaru)",
    )
    parser.add_argument("--output-json", default=None, help="Opsional: simpan hasil ke file JSON")
    parser.add_argument("--pretty", action="store_true", help="Format JSON output dengan indentasi rapi")

    args = parser.parse_args(argv)
    result = YouTubeCrawlerComponent.crawl(
        video_url=args.url,
        max_comments=args.limit,
        sort_by=args.sort,
    )

    formatted = json.dumps(result, ensure_ascii=False, indent=2 if args.pretty else None)
    if args.output_json:
        Path(args.output_json).write_text(formatted, encoding="utf-8")
    else:
        print(formatted)

    return 0 if result.get("status") == "success" else 1


if __name__ == "__main__":
    raise SystemExit(main())
