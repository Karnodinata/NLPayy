import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import urllib.request
import json
from backend.services.scrape_service import extract_youtube_video_id

urls = [
    "https://youtu.be/3-VTmYbZhGU",
    "https://youtu.be/k_5-zOlqx0M",
    "https://youtu.be/gYHQJPidROE",
    "https://youtu.be/hlwN-ZTjoJw",
    "https://youtu.be/l_HuC6-3oQk",
    "https://youtu.be/s6mYUQk2XQI",
    "https://youtu.be/2qWR_b1HE18",
    "https://youtu.be/GIsIKYtuIyQ",
    "https://youtu.be/vCm1KeklKLI",
    "https://youtu.be/ZBz9Bf6CGDQ",
    "https://youtu.be/UI9m2tC-I5M"
]

print("Checking video titles & channels...")
for u in urls:
    vid = extract_youtube_video_id(u)
    oembed = f'https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={vid}&format=json'
    try:
        req = urllib.request.Request(oembed, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            title = data.get("title")
            author = data.get("author_name")
            print(f"[{vid}] {title} | {author}")
    except Exception as e:
        print(f"[{vid}] Err: {e}")
