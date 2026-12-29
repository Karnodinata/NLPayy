import sys
import time
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.services.scrape_service import extract_youtube_video_id
from youtube_comment_downloader import YoutubeCommentDownloader, SORT_BY_RECENT

urls = [
    "https://youtu.be/zzt8_d4Bke0",
    "https://youtu.be/6QyRGE6Cg8E",
    "https://youtu.be/9adz2hzoGoU",
    "https://youtu.be/547QQM48070",
    "https://youtu.be/K-XCyl7_5jY",
    "https://youtu.be/a6Bbszpm9pk",
    "https://youtu.be/h7ztknW516o",
    "https://youtu.be/7HPV1Pe-cDY",
    "https://youtu.be/JaM-gagnCNY",
    "https://youtu.be/PEeVAzCgi5Q",
    "https://youtu.be/3o-GPqwq4fk"
]

output_raw = ROOT / "Dataset" / "dataset_popculture_entertainment_raw.csv"
MAX_PER_VIDEO = 3000

downloader = YoutubeCommentDownloader()
all_records = []

print("=" * 65)
print(f"MEMULAI SCRAPING YOUTUBE DOMAIN POP CULTURE & ENTERTAINMENT")
print(f"Target: Hingga {MAX_PER_VIDEO} komentar per video (Total 11 Video)")
print(f"Output File: {output_raw}")
print("=" * 65)

for idx, u in enumerate(urls, 1):
    vid = extract_youtube_video_id(u)
    canonical = f"https://www.youtube.com/watch?v={vid}"
    print(f"\n[{idx}/{len(urls)}] Mengambil komentar dari: {u} (ID: {vid})...", flush=True)

    video_records = []
    t0 = time.time()
    
    for attempt in range(1, 4):
        try:
            count = 0
            raw_gen = downloader.get_comments_from_url(canonical, sort_by=SORT_BY_RECENT)
            for c in raw_gen:
                text = (c.get("text") or "").strip()
                if text:
                    video_records.append({
                        "video_id": vid,
                        "video_url": u,
                        "comment_id": c.get("cid") or f"YT-{vid}-{len(video_records)+1:05d}",
                        "username": c.get("author") or f"@viewer_{len(video_records)+1}",
                        "raw_text": text,
                        "likes": c.get("votes") or 0,
                        "timestamp": c.get("time") or "",
                        "topic": "popculture_entertainment"
                    })
                    count += 1
                    if count % 500 == 0:
                        print(f"    ... sudah terkumpul {count} komentar dari video ini", flush=True)
                    if count >= MAX_PER_VIDEO:
                        break
            elapsed = time.time() - t0
            print(f"    [OK] Selesai: Berhasil menarik {len(video_records)} komentar dalam {elapsed:.1f} detik.", flush=True)
            break
        except Exception as e:
            print(f"    [ATTEMPT {attempt}/3 GAGAL]: {e}", flush=True)
            if attempt < 3:
                time.sleep(4)

    all_records.extend(video_records)

    df_temp = pd.DataFrame(all_records)
    df_temp.drop_duplicates(subset=["raw_text"], inplace=True)
    df_temp.to_csv(output_raw, index=False, encoding="utf-8")
    print(f"    [✓ Progress Tersimpan] Total akumulasi saat ini: {len(df_temp)} komentar unik.", flush=True)

print("\n" + "=" * 65)
print(f"SELESAI! TOTAL KOMENTAR POP CULTURE BERHASIL DIAMBIL: {len(df_temp)}")
print("Distribusi per Video:")
print(df_temp["video_id"].value_counts())
print("=" * 65)
