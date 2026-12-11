import urllib.request
import re
import json

url = 'https://www.youtube.com/@keretaapikita/videos'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
try:
    with urllib.request.urlopen(req) as resp:
        html = resp.read().decode('utf-8')
    video_ids = list(dict.fromkeys(re.findall(r'/watch\?v=([A-Za-z0-9_-]{11})', html)))
    print("Found video IDs from @keretaapikita:", video_ids[:8])
    for vid in video_ids[:5]:
        print(f"https://www.youtube.com/watch?v={vid}")
except Exception as e:
    print("Error:", e)

