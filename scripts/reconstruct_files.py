import json, re

transcript_path = r'C:\Users\Pongo\.gemini\antigravity\brain\269f38b5-327e-46c6-93be-91eda9d5e847\.system_generated\logs\transcript_full.jsonl'

lines = []
with open(transcript_path, 'r', encoding='utf-8') as f:
    for line in f:
        lines.append(json.loads(line))

def extract_captured(target):
    captured = {}
    max_tot = 0
    for idx, obj in enumerate(lines):
        calls = obj.get('tool_calls', [])
        for c in calls:
            if c.get('name') == 'read_file':
                p = c.get('args', {}).get('Path', '')
                if target in p:
                    if idx + 1 < len(lines):
                        resp_obj = lines[idx + 1]
                        content = resp_obj.get('content', '')
                        m = re.search(r'Showing lines (\d+)-(\d+) of (\d+)', content)
                        if m:
                            tot = int(m.group(3))
                            max_tot = max(max_tot, tot)
                            body = content[m.end():].strip().split('\n')
                            for bl in body:
                                m_num = re.match(r'^(\d+):\s?(.*)$', bl)
                                if m_num:
                                    ln = int(m_num.group(1))
                                    captured[ln] = m_num.group(2)
    return captured, max_tot

ana_lines, ana_tot = extract_captured('analytics.html')
adm_lines, adm_tot = extract_captured('admin.html')

print(f"Analytics: {len(ana_lines)} of {ana_tot}")
print(f"Admin: {len(adm_lines)} of {adm_tot}")

# Let's see what is at the start and end of ana_lines
print("Analytics lines captured sample:")
for k in sorted(ana_lines.keys())[:15]:
    print(f"{k}: {ana_lines[k][:60]}")
