"""
Feedback Service (Human-in-the-Loop)
Menampung koreksi label dari pengguna di antarmuka Page 2,
menyimpan ke Dataset/feedback_dataset.csv, dan menyajikan antrean verifikasi untuk Panel Admin.
"""

import os
import csv
from datetime import datetime
from typing import List, Dict, Any
from backend.config import FEEDBACK_DATASET_PATH

# Pastikan file CSV feedback terinisialisasi
def init_feedback_file():
    if not os.path.exists(FEEDBACK_DATASET_PATH):
        with open(FEEDBACK_DATASET_PATH, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "id", "timestamp", "comment_id", "raw_text",
                "previous_intent", "corrected_intent", "notes", "status"
            ])

init_feedback_file()


def save_user_feedback(feedback_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Menyimpan koreksi label dari antarmuka Page 2 ke CSV.
    """
    init_feedback_file()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Hitung ID unik
    with open(FEEDBACK_DATASET_PATH, "r", encoding="utf-8") as f:
        reader = list(csv.reader(f))
        next_id = len(reader)  # Header is row 0

    record = {
        "id": f"FB-{next_id:04d}",
        "timestamp": now_str,
        "comment_id": feedback_data.get("comment_id", "#UNKNOWN"),
        "raw_text": feedback_data.get("raw_text", ""),
        "previous_intent": feedback_data.get("previous_intent", "").lower(),
        "corrected_intent": feedback_data.get("corrected_intent", "").lower(),
        "notes": feedback_data.get("notes", "Koreksi pengguna via Page 2"),
        "status": "pending"  # 'pending' | 'approved' | 'rejected'
    }

    with open(FEEDBACK_DATASET_PATH, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            record["id"], record["timestamp"], record["comment_id"],
            record["raw_text"], record["previous_intent"],
            record["corrected_intent"], record["notes"], record["status"]
        ])

    return record


def get_feedback_queue(status_filter: str = "pending") -> List[Dict[str, Any]]:
    """
    Mengambil daftar antrean feedback HITL untuk Panel Admin.
    """
    init_feedback_file()
    items = []
    with open(FEEDBACK_DATASET_PATH, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if status_filter == "all" or row.get("status") == status_filter:
                items.append(row)
    return list(reversed(items))  # Terbaru di atas


def verify_feedback(feedback_id: str, new_status: str) -> bool:
    """
    Menyetujui ('approved') atau menolak ('rejected') entri koreksi.
    """
    init_feedback_file()
    rows = []
    found = False
    with open(FEEDBACK_DATASET_PATH, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        for row in reader:
            if row["id"] == feedback_id:
                row["status"] = new_status
                found = True
            rows.append(row)

    if found and fieldnames:
        with open(FEEDBACK_DATASET_PATH, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
    return found


def verify_feedback_batch(feedback_ids: List[str], new_status: str) -> int:
    """
    Menyetujui ('approved') atau menolak ('rejected') sejumlah entri koreksi sekaligus (Bulk Action).
    Mengembalikan total baris yang berhasil diubah.
    """
    init_feedback_file()
    rows = []
    count = 0
    id_set = set(feedback_ids)
    with open(FEEDBACK_DATASET_PATH, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        for row in reader:
            if row["id"] in id_set:
                row["status"] = new_status
                count += 1
            rows.append(row)

    if count > 0 and fieldnames:
        with open(FEEDBACK_DATASET_PATH, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
    return count


