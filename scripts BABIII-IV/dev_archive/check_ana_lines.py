import json, re

transcript_path = r'C:\Users\Pongo\.gemini\antigravity\brain\269f38b5-327e-46c6-93be-91eda9d5e847\.system_generated\logs\transcript_full.jsonl'

lines = []
with open(transcript_path, 'r', encoding='utf-8') as f:
    for line in f:
        lines.append(json.loads(line))

ana_captured = {}
for idx, obj in enumerate(lines):
    for c in obj.get('tool_calls', []):
        if c.get('name') == 'read_file' and 'analytics.html' in c.get('args', {}).get('Path', ''):
            if idx + 1 < len(lines):
                content = lines[idx + 1].get('content', '')
                m = re.search(r'Showing lines (\d+)-(\d+) of (\d+)', content)
                if m:
                    for bl in content[m.end():].strip().split('\n'):
                        m_num = re.match(r'^(\d+):\s?(.*)$', bl)
                        if m_num:
                            ana_captured[int(m_num.group(1))] = m_num.group(2)

print(f"Captured {len(ana_captured)} lines")
# Let's see some continuous chunks
keys = sorted(ana_captured.keys())
print("First 10 captured keys:", keys[:10])
print("Last 10 captured keys:", keys[-10:])
