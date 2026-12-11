import requests
import re

url = 'https://dumpor.com/media/DfgeXGuJQgZ'
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}
r = requests.get(url, headers=headers)
print("Status:", r.status_code)
print("Bangil in text:", "bangil" in r.text.lower())
print("Length:", len(r.text))

# Print first 2000 chars of body
body_start = r.text.find('<body')
print(r.text[body_start:body_start+1500])
