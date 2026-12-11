import requests
import re
import json
import instaloader

shortcode = "DfgeXGuJQgZ"
print(f"Testing extraction for shortcode: {shortcode}")

# 1. Test Instaloader
print("\n--- Method 1: Instaloader ---")
L = instaloader.Instaloader(
    download_pictures=False,
    download_videos=False,
    download_video_thumbnails=False,
    download_geotags=False,
    download_comments=True,
    save_metadata=False,
    compress_json=False
)

try:
    post = instaloader.Post.from_shortcode(L.context, shortcode)
    print(f"Post caption: {post.caption[:100] if post.caption else 'None'}")
    print(f"Comments count: {post.comments}")
    count = 0
    for c in post.get_comments():
        print(f"[{c.owner.username}]: {c.text}")
        count += 1
        if count >= 5:
            break
except Exception as e:
    print(f"Instaloader failed: {type(e).__name__}: {e}")

# 2. Test Instagram Web API endpoint
print("\n--- Method 2: Instagram Web GraphQL / API ---")
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36',
    'Accept': '*/*',
    'Accept-Language': 'en-US,en;q=0.9',
    'Sec-Fetch-Mode': 'cors',
    'X-IG-App-ID': '936619743392459',
}
s = requests.Session()
# Visit post page first to obtain cookies and csrf
r_page = s.get(f"https://www.instagram.com/reel/{shortcode}/", headers=headers)
print("Page visit status:", r_page.status_code)
csrf = s.cookies.get("csrftoken", "")
print("CSRF token:", csrf)

# Check if there is embedded json in page HTML
for m in re.finditer(r'<script type="application/json"[^>]*>(.*?)</script>', r_page.text):
    content = m.group(1)
    if "edge_media_to_parent_comment" in content or "comment_count" in content:
        print("Found target script in HTML! Length:", len(content))
        try:
            data = json.loads(content)
            print("Successfully parsed embedded JSON!")
        except Exception as e:
            print("Parse error:", e)

# Test comments endpoint with X-IG-App-ID
# Instagram has a public endpoint: https://www.instagram.com/api/v1/media/{media_id}/comments/
# But we need media_id from shortcode!
def shortcode_to_media_id(code):
    alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'
    media_id = 0
    for char in code:
        media_id = media_id * 64 + alphabet.index(char)
    return media_id

media_id = shortcode_to_media_id(shortcode)
print("Calculated Media ID:", media_id)

api_url = f"https://www.instagram.com/api/v1/media/{media_id}/comments/?can_support_threading=true&permalink_enabled=false"
r_api = s.get(api_url, headers={**headers, 'X-CSRFToken': csrf, 'Referer': f'https://www.instagram.com/reel/{shortcode}/'})
print("Comments API Status:", r_api.status_code)
print("Comments API Response preview:", r_api.text[:300])
try:
    api_json = r_api.json()
    comments = api_json.get("comments", [])
    print(f"Comments extracted from API: {len(comments)}")
    for c in comments[:5]:
        print(f"[{c.get('user', {}).get('username')}]: {c.get('text')}")
except Exception as e:
    print("API JSON error:", e)

