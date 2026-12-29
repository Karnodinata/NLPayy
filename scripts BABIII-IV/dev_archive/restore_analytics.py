import json

with open(r'C:\Users\Pongo\.gemini\antigravity\brain\269f38b5-327e-46c6-93be-91eda9d5e847\.system_generated\logs\transcript_full.jsonl', 'r', encoding='utf-8') as f:
    for line_num, line in enumerate(f):
        if 1555 <= line_num <= 1580:
            d = json.loads(line)
            c = d.get('content', '')
            tcs = [tc.get('args', {}) for tc in d.get('tool_calls', [])]
            if tcs:
                print(f"Line {line_num} tool calls: {tcs}")
            elif 'Showing lines' in c:
                print(f"Line {line_num} read output: {c.splitlines()[0:3]}")
