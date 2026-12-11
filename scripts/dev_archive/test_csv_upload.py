import requests

csv_sample = """username,komentar_raw
@andi,kereta bersih dan nyaman banget suka pelayanan KAI
@budi,delay 3 jam parah sekali kecewa banget pelayanan buruk
@cici,kapan tiket kereta tambahan liburan buka ya min?
@dodi,tolong sediakan gerbong khusus lansia dan wanita min
@erik,min tolong cek dm ya urgent
"""

res = requests.post("http://127.0.0.1:8000/api/analyze", json={
    "models": ["indobert"],
    "csv_data": csv_sample,
    "limit": 50
})

print("Status Code:", res.status_code)
data = res.json()
print("Total analyzed:", data.get("total_analyzed"))
for r in data.get("results", []):
    print(f"{r['username']:<10} | {r['category']:<12} ({r['confidence']*100:.1f}%) | {r['raw_text']}")

