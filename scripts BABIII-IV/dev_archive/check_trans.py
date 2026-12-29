import json

transcript_path = r'C:\Users\Pongo\.gemini\antigravity\brain\269f38b5-327e-46c6-93be-91eda9d5e847\.system_generated\logs\transcript_full.jsonl'
with open(transcript_path, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if idx in [46, 48, 50, 52, 2411, 2415, 2423, 2428, 2433, 2442, 2447, 2459]:
            data = json.loads(line)
            for c in data.get('tool_calls', []):
                print(f"Line {idx}: {c.get('name')} -> {c.get('args', {}).get('Path')}")
