import json, re

transcript_path = r'C:\Users\Pongo\.gemini\antigravity\brain\269f38b5-327e-46c6-93be-91eda9d5e847\.system_generated\logs\transcript_full.jsonl'

ana_captured = {}
lines = [json.loads(l) for l in open(transcript_path, 'r', encoding='utf-8')]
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

print("Line 110:", ana_captured.get(110))
print("Line 160:", ana_captured.get(160))
print("Line 168:", ana_captured.get(168))
print("Line 455:", ana_captured.get(455))
print("Line 485:", ana_captured.get(485))
print("Line 730:", ana_captured.get(730))
print("Line 770:", ana_captured.get(770))
print("Line 872:", ana_captured.get(872))
print("Line 950:", ana_captured.get(950))
print("Line 1040:", ana_captured.get(1040))
print("Line 1159:", ana_captured.get(1159))
print("Line 1320:", ana_captured.get(1320))
print("Line 1345:", ana_captured.get(1345))
print("Line 1650:", ana_captured.get(1650))
print("Line 1790:", ana_captured.get(1790))
print("Line 1805:", ana_captured.get(1805))
