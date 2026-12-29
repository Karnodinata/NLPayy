"""
CLI Runner — Komponen Retrainer NLP Mandiri (Tanpa Admin Web UI).

Menjalankan pelatihan ulang Complement Naive Bayes dan LinearSVC secara sinkron
langsung dari terminal (cocok untuk cron job, CI/CD, atau pelatihan ulang pasca-tambahan dataset baru).

Contoh pemakaian:
  py -3.11 -m components.retrainer.cli --triggered-by cli_engineer
  py -3.11 -m components.retrainer.cli --status-only
"""

import argparse
import json
import sys
from pathlib import Path
from typing import List

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from backend.services.db_seed_service import init_db_and_seed
from backend.services.retrain_service import get_retrain_status, run_retrain_pipeline


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="NLPayy Standalone Retrainer CLI — Latih ulang model NB & SVM tanpa membuka Admin UI."
    )
    parser.add_argument(
        "--triggered-by",
        default="cli_retrainer",
        help="Nama aktor/operator yang tercatat di Experiment Registry",
    )
    parser.add_argument(
        "--status-only",
        action="store_true",
        help="Hanya tampilkan status retrainer tanpa menjalankan pelatihan ulang",
    )

    args = parser.parse_args(argv)
    if args.status_only:
        print(json.dumps(get_retrain_status(), ensure_ascii=False, indent=2))
        return 0

    init_db_and_seed()
    run_retrain_pipeline(triggered_by=args.triggered_by)
    final_state = get_retrain_status()
    print(json.dumps(final_state, ensure_ascii=False, indent=2))
    return 0 if final_state.get("status") == "COMPLETED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
