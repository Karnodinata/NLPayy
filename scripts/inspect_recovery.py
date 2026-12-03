import json

transcript_path = r'C:\Users\Pongo\.gemini\antigravity\brain\269f38b5-327e-46c6-93be-91eda9d5e847\.system_generated\logs\transcript_full.jsonl'
with open(transcript_path, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if idx in range(2580, 2640):
            data = json.loads(line)
            if 'tool_calls' in data:
                for c in data['tool_calls']:
                    arg = c.get('args', {}).get('CommandLine') or c.get('args', {}).get('Path')
                    print(f"Line {idx}: {c.get('name')} -> {str(arg)[:100]}")
            elif 'tool_responses' in data:
                for r in data['tool_responses']:
                    print(f"Line {idx} resp: {str(r.get('content', ''))[:100]}")
