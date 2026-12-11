import json, re

transcript_path = r'C:\Users\Pongo\.gemini\antigravity\brain\269f38b5-327e-46c6-93be-91eda9d5e847\.system_generated\logs\transcript_full.jsonl'

captured = {}
for line in open(transcript_path, 'r', encoding='utf-8'):
    if 'read_file' in line and 'admin.html' in line:
        pass # need next line

# parse properly
lines = [json.loads(l) for l in open(transcript_path, 'r', encoding='utf-8')]
for idx, obj in enumerate(lines):
    for c in obj.get('tool_calls', []):
        if c.get('name') == 'read_file' and 'admin.html' in c.get('args', {}).get('Path', ''):
            if idx + 1 < len(lines):
                content = lines[idx + 1].get('content', '')
                m = re.search(r'Showing lines (\d+)-(\d+) of (\d+)', content)
                if m:
                    for bl in content[m.end():].strip().split('\n'):
                        m_num = re.match(r'^(\d+):\s?(.*)$', bl)
                        if m_num:
                            captured[int(m_num.group(1))] = m_num.group(2)

print(f"Total lines captured in admin: {len(captured)}")
for k in [440, 445, 950, 955, 1150, 1155, 1200]:
    if k in captured:
        print(f"{k}: {captured[k][:80]}")
