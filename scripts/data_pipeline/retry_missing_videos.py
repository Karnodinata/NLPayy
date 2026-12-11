import sys
import time
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.services.scrape_service import extract_youtube_video_id
from youtube_comment_downloader import YoutubeCommentDownloader, SORT_BY_RECENT

downloader = YoutubeCommentDownloader()
raw_csv = ROOT / "Dataset" / "dataset_politik_kebijakan_raw.csv"

df_existing = pd.read_csv(raw_csv)
print(f"Dataset saat ini: {len(df_existing)} baris.")

missing_urls = [
    "https://youtu.be/2qj96nDKlgo",
    "https://youtu.be/tj790YUE6WQ"
]

# Hapus data parsial dari 2qj96nDKlgo agar tidak duplikat saat kita tarik ulang penuh
df_existing = df_existing[df_existing["video_id"] != "2qj96nDKlgo"]
print(f"Dataset setelah menghapus parsial: {len(df_existing)} baris.")

new_records = []
for u in missing_urls:
    vid = extract_youtube_video_id(u)
    canonical = f"https://www.youtube.com/watch?v={vid}"
    print(f"\n[Mencoba Ulang] Mengambil komentar dari: {u} (ID: {vid})...")
    
    for attempt in range(1, 4):
        try:
            count = 0
            raw_gen = downloader.get_comments_from_url(canonical, sort_by=SORT_BY_RECENT)
            for c in raw_gen:
                text = (c.get("text") or "").strip()
                if text:
                    new_records.append({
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
                    if count >= 500:
                        break
            print(f"    [OK] Berhasil menarik {count} komentar pada attempt {attempt}.")
            break
        except Exception as e:
            print(f"    [ATTEMPT {attempt}/3 GAGAL]: {e}")
            time.sleep(3)

if new_records:
    df_new = pd.DataFrame(new_records)
    df_combined = pd.concat([df_existing, df_new], ignore_index=True)
else:
    df_combined = df_existing

# Hapus duplikat teks komentar
df_combined.drop_duplicates(subset=["raw_text"], inplace=True)
df_combined.to_csv(raw_csv, index=False, encoding="utf-8")
print(f"\n[✓] TOTAL FINAL KOMENTAR BERSIH: {len(df_combined)}")
print("Distribusi per Video:")
print(df_combined["video_id"].value_counts())

