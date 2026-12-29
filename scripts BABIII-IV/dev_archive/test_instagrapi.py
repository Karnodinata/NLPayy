from instagrapi import Client

cl = Client()
shortcode = "DfgeXGuJQgZ"
try:
    media_id = cl.media_pk_from_url(f"https://www.instagram.com/reel/{shortcode}/")
    print("Media PK:", media_id)
    # Test getting comments
    comments = cl.media_comments(media_id, amount=20)
    print(f"Comments extracted: {len(comments)}")
    for c in comments[:5]:
        print(f"[{c.user.username}]: {c.text}")
except Exception as e:
    print("Instagrapi error:", type(e).__name__, e)

