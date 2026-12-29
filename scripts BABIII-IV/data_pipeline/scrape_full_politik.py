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
    "https://youtu.be/65uf6jHMCEI",
    "https://youtu.be/_tka0EoT7Wk",
    "https://youtu.be/Pbj0TslYZUw",
    "https://youtu.be/a2-YH_aQbmc",
    "https://youtu.be/2qj96nDKlgo",
    "https://youtu.be/tj790YUE6WQ",
]

output_raw = ROOT / "Dataset" / "dataset_politik_kebijakan_raw.csv"
MAX_PER_VIDEO = 2500  # Target hingga 2.500 per video -> Total ~10.000 - 15.000 komentar

downloader = YoutubeCommentDownloader()
all_records = []

print("=" * 65)
print(f"MEMULAI DEEP SCRAPING YOUTUBE (TARGET: HINGGA {MAX_PER_VIDEO}/VIDEO)")
print(f"Output File: {output_raw}")
print("=" * 65)

for idx, u in enumerate(urls, 1):
    vid = extract_youtube_video_id(u)
    canonical = f"https://www.youtube.com/watch?v={vid}"
    print(f"\n[{idx}/{len(urls)}] Mengambil komentar dari: {u} (ID: {vid})...", flush=True)

    video_records = []
    t0 = time.time()
    
    # Retry hingga 3 kali jika ada gangguan koneksi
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
                        "topic": "politik_kebijakan"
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

    # Simpan progress sementara setiap selesai 1 video agar data aman
    df_temp = pd.DataFrame(all_records)
    df_temp.drop_duplicates(subset=["raw_text"], inplace=True)
    df_temp.to_csv(output_raw, index=False, encoding="utf-8")
    print(f"    [✓ Progress Tersimpan] Total akumulasi saat ini: {len(df_temp)} komentar unik.", flush=True)

print("\n" + "=" * 65)
print(f"SELESAI! TOTAL KOMENTAR BERHASIL DIAMBIL: {len(df_temp)}")
print("Distribusi per Video:")
print(df_temp["video_id"].value_counts())
print("=" * 65)

