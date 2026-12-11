import urllib.request
import re

urls = [
    "https://youtu.be/65uf6jHMCEI",
    "https://youtu.be/_tka0EoT7Wk",
    "https://youtu.be/Pbj0TslYZUw",
    "https://youtu.be/a2-YH_aQbmc",
    "https://youtu.be/2qj96nDKlgo",
    "https://youtu.be/tj790YUE6WQ"
]

for u in urls:
    vid = re.search(r"(?:youtu\.be/|v=)([A-Za-z0-9_-]{11})", u).group(1)
    req = urllib.request.Request(f"https://www.youtube.com/watch?v={vid}", headers={"User-Agent": "Mozilla/5.0"})
    try:
        html = urllib.request.urlopen(req, timeout=10).read().decode("utf-8", errors="ignore")
        m = re.search(r'"commentCount":\{"simpleText":"([0-9.,]+)"\}', html)
        if not m:
            m = re.search(r'"text":\s*"([0-9.,]+)\s+Komentar"', html, re.IGNORECASE)
        cnt = m.group(1) if m else "Unknown"
        title_m = re.search(r"<title>(.*?)</title>", html)
        title = title_m.group(1).replace("- YouTube", "").strip() if title_m else ""
        print(f"[{vid}] {cnt} komentar | Judul: {title[:60]}")
    except Exception as e:
        print(f"[{vid}] Error: {e}")

