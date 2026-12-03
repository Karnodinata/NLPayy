"""
Retrain Service — Background Task Runner
Melatih ulang model Naive Bayes dan SVM menggunakan data gabungan (dataset awal + feedback approved),
dan melacak status progress secara asinkron (NFR-06 / FR-18).
"""

import sys
import importlib
import threading
import pandas as pd
from pathlib import Path
from datetime import datetime
from typing import Dict, Any

from backend.config import (
    CORPUS_DATASET_PATH,
    FEEDBACK_DATASET_PATH,
    NB_MODEL_PATH,
    SVM_MODEL_PATH,
    NAIVE_BAYES_DIR,
    SVM_DIR,
)

# Pastikan folder NaiveBayes dan SVM ada di sys.path agar bisa di-import
_NB_DIR = str(NAIVE_BAYES_DIR)
_SVM_DIR = str(SVM_DIR)
if _NB_DIR not in sys.path:
    sys.path.insert(0, _NB_DIR)
if _SVM_DIR not in sys.path:
    sys.path.insert(0, _SVM_DIR)

# Status global retraining worker (thread-safe status tracker)
_RETRAIN_STATE = {
    "is_running": False,
    "progress": 0,
    "status": "IDLE",
    "step_description": "Belum ada pelatihan aktif",
    "started_at": None,
    "finished_at": None,
    "total_samples": 0,
    "metrics": {},
    "error": None,
}
_LOCK = threading.Lock()


def get_retrain_status() -> Dict[str, Any]:
    with _LOCK:
        return dict(_RETRAIN_STATE)


def _set_status(progress: int, status: str, desc: str, **kwargs):
    with _LOCK:
        _RETRAIN_STATE["progress"] = progress
        _RETRAIN_STATE["status"] = status
        _RETRAIN_STATE["step_description"] = desc
        for k, v in kwargs.items():
            _RETRAIN_STATE[k] = v


def run_retrain_pipeline():
    """
    Eksekusi retraining model Naive Bayes & SVM di thread background.
    """
    with _LOCK:
        if _RETRAIN_STATE["is_running"]:
            return
        _RETRAIN_STATE["is_running"] = True
        _RETRAIN_STATE["started_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        _RETRAIN_STATE["finished_at"] = None
        _RETRAIN_STATE["error"] = None

    try:
        # Step 1: Memuat dataset korpus utama
        _set_status(10, "LOADING_DATA", f"Memuat dataset korpus utama ({CORPUS_DATASET_PATH.name})...")
        df_clean = pd.read_csv(CORPUS_DATASET_PATH)
        base_row_count = len(df_clean)

        # Step 2: Menggabungkan data koreksi HITL yang disetujui (approved)
        _set_status(25, "MERGING_FEEDBACK", "Mengintegrasikan data koreksi pengguna yang disetujui...")
        approved_count = 0
        if FEEDBACK_DATASET_PATH.exists():
            df_fb = pd.read_csv(FEEDBACK_DATASET_PATH)
            approved = df_fb[df_fb["status"] == "approved"]
            approved_count = len(approved)
            if approved_count > 0:
                new_rows = []
                for _, r in approved.iterrows():
                    raw_val = str(r["raw_text"])
                    new_rows.append({
                        "komentar_raw": raw_val,
                        "komentar_bersih": raw_val.lower(),
                        "kategori_komentar": str(r["corrected_intent"]).lower().strip(),
                    })
                df_clean = pd.concat([df_clean, pd.DataFrame(new_rows)], ignore_index=True)

        total_rows = len(df_clean)
        # Step 3: Simpan dataset gabungan sementara bila ada data HITL baru
        merged_csv_path = str(CORPUS_DATASET_PATH)
        tmp_file = None

        if approved_count > 0:
            tmp_file = CORPUS_DATASET_PATH.with_name(f"{CORPUS_DATASET_PATH.stem}_merged_tmp.csv")
            df_clean.to_csv(tmp_file, index=False)
            merged_csv_path = str(tmp_file)
            _set_status(40, "TRAINING_NB", f"Melatih Complement Naive Bayes pada {total_rows:,} data (termasuk {approved_count} koreksi HITL)...", total_samples=total_rows)
        else:
            _set_status(40, "TRAINING_NB", f"Melatih Complement Naive Bayes pada {total_rows:,} data...", total_samples=total_rows)

        # Step 4: Latih Ulang Naive Bayes
        try:
            import naive_bayes_classifier as nbc
            importlib.reload(nbc)
            nb_res = nbc.train_model(dataset_path=merged_csv_path, save_path=str(NB_MODEL_PATH))
            nb_acc = float(nb_res["accuracy"])
            print(f"[Retrain] NB selesai — Akurasi: {nb_acc*100:.2f}%")
        except Exception as e:
            raise RuntimeError(f"Gagal melatih ulang Naive Bayes: {e}") from e

        _set_status(70, "TRAINING_SVM", "Melatih Support Vector Machine (LinearSVC Calibrated)...")

        # Step 5: Latih Ulang SVM
        try:
            import svm_classifier as svmc
            importlib.reload(svmc)
            svm_res = svmc.train_model(dataset_path=merged_csv_path, save_path=str(SVM_MODEL_PATH))
            svm_acc = float(svm_res["accuracy"])
            print(f"[Retrain] SVM selesai — Akurasi: {svm_acc*100:.2f}%")
        except Exception as e:
            raise RuntimeError(f"Gagal melatih ulang SVM: {e}") from e
        finally:
            if tmp_file is not None and tmp_file.exists():
                try:
                    tmp_file.unlink()
                except Exception:
                    pass

        # Step 6: Selesai
        finished_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        _set_status(
            100,
            "COMPLETED",
            f"Pelatihan selesai pada {total_rows:,} data ({base_row_count:,} korpus + {approved_count} HITL).",
            is_running=False,
            finished_at=finished_time,
            metrics={
                "nb_accuracy": round(nb_acc * 100, 2),
                "svm_accuracy": round(svm_acc * 100, 2),
                "total_trained_samples": total_rows,
            }
        )

    except Exception as e:
        with _LOCK:
            _RETRAIN_STATE["is_running"] = False
            _RETRAIN_STATE["status"] = "ERROR"
            _RETRAIN_STATE["step_description"] = f"Gagal saat retraining: {str(e)}"
            _RETRAIN_STATE["error"] = str(e)


def trigger_background_retrain() -> bool:
    """
    Memicu proses retraining pada thread latar belakang terpisah.
    """
    with _LOCK:
        if _RETRAIN_STATE["is_running"]:
            return False

    thread = threading.Thread(target=run_retrain_pipeline, daemon=True)
    thread.start()
    return True

