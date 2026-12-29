import json

transcript_path = r'C:\Users\Pongo\.gemini\antigravity\brain\269f38b5-327e-46c6-93be-91eda9d5e847\.system_generated\logs\transcript_full.jsonl'

with open(transcript_path, 'r', encoding='utf-8') as f:
    for idx, l in enumerate(f):
        if idx in [2541, 2547, 2553, 2559, 2570, 2580]:
            d = json.loads(l)
            c = d.get('tool_calls', [{}])[0]
            print(f"=== Line {idx} Content ===")
            print(c.get('args', {}).get('Content', ''))
