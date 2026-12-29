import json

transcript_path = r'C:\Users\Pongo\.gemini\antigravity\brain\269f38b5-327e-46c6-93be-91eda9d5e847\.system_generated\logs\transcript_full.jsonl'

lines = []
with open(transcript_path, 'r', encoding='utf-8') as f:
    for idx, l in enumerate(f):
        if 'admin.html' in l or 'analytics.html' in l:
            d = json.loads(l)
            role = d.get('role', d.get('type', ''))
            calls = d.get('tool_calls', [])
            call_names = [c.get('name') for c in calls] if calls else []
            lines.append((idx, role, call_names, len(l)))

print(f"Total matching lines: {len(lines)}")
for item in lines[:30]:
    print(item)
print("...")
for item in lines[-30:]:
    print(item)
