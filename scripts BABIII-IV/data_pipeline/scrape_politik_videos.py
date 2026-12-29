import sys
import os
import time
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.services.scrape_service import extract_youtube_video_id
from youtube_comment_downloader import YoutubeCommentDownloader, SORT_BY_RECENT

urls = [
    "https://youtu.be/65uf6jHMCEI",
    "https://youtu.be/_tka0EoT7Wk",
    "https://youtu.be/Pbj0TslYZUw",
    "https://youtu.be/a2-YH_aQbmc",
    "https://youtu.be/2qj96nDKlgo",
    "https://youtu.be/tj790YUE6WQ",
]

downloader = YoutubeCommentDownloader()
all_records = []

# Target: ambil hingga 500 komentar per video (atau semua jika < 500)
MAX_PER_VIDEO = 500

print("=" * 60)
print("MEMULAI EKSTRAKSI KOMENTAR YOUTUBE - TOPIK POLITIK & KEBIJAKAN")
print("=" * 60)

for idx, u in enumerate(urls, 1):
    vid = extract_youtube_video_id(u)
    canonical = f"https://www.youtube.com/watch?v={vid}"
    print(f"\n[{idx}/{len(urls)}] Mengambil komentar dari: {u} (ID: {vid})...")
    
    count = 0
    t0 = time.time()
    try:
        raw_gen = downloader.get_comments_from_url(canonical, sort_by=SORT_BY_RECENT)
        for c in raw_gen:
            text = (c.get("text") or "").strip()
            if text:
                all_records.append({
                    "video_id": vid,
                    "video_url": u,
                    "comment_id": c.get("cid") or f"YT-{vid}-{count+1:04d}",
                    "username": c.get("author") or f"@viewer_{count+1}",
                    "raw_text": text,
                    "likes": c.get("votes") or 0,
                    "timestamp": c.get("time") or "",
                    "topic": "politik_kebijakan"
                })
                count += 1
                if count >= MAX_PER_VIDEO:
                    break
        elapsed = time.time() - t0
        print(f"    [OK] Berhasil menarik {count} komentar dalam {elapsed:.1f} detik.")
    except Exception as e:
        print(f"    [ERR] Gagal menarik komentar dari {u}: {e}")

df_raw = pd.DataFrame(all_records)
print("\n" + "=" * 60)
print(f"TOTAL KOMENTAR TERKUMPUL: {len(df_raw)}")
print("Distribusi per Video:")
if not df_raw.empty:
    print(df_raw["video_id"].value_counts())

output_raw = ROOT / "Dataset" / "dataset_politik_kebijakan_raw.csv"
df_raw.to_csv(output_raw, index=False, encoding="utf-8")
print(f"\n[✓] Berhasil menyimpan file raw ke: {output_raw}")

