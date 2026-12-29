import json, re

transcript_path = r'C:\Users\Pongo\.gemini\antigravity\brain\269f38b5-327e-46c6-93be-91eda9d5e847\.system_generated\logs\transcript_full.jsonl'

lines = []
with open(transcript_path, 'r', encoding='utf-8') as f:
    for line in f:
        lines.append(json.loads(line))

captured = {}
total_lines = 0

for idx, obj in enumerate(lines):
    calls = obj.get('tool_calls', [])
    for c in calls:
        if c.get('name') == 'read_file':
            p = c.get('args', {}).get('Path', '')
            if 'analytics.html' in p:
                if idx + 1 < len(lines):
                    resp_obj = lines[idx + 1]
                    content = resp_obj.get('content', '')
                    m = re.search(r'Showing lines (\d+)-(\d+) of (\d+)', content)
                    if m:
                        s, e, tot = int(m.group(1)), int(m.group(2)), int(m.group(3))
                        total_lines = max(total_lines, tot)
                        body = content[m.end():].strip().split('\n')
                        for bl in body:
                            m_num = re.match(r'^(\d+):\s?(.*)$', bl)
                            if m_num:
                                ln = int(m_num.group(1))
                                captured[ln] = m_num.group(2)

print(f"Total lines: {total_lines}, captured: {len(captured)}")
missing_ranges = []
cur_start = None
for i in range(1, total_lines + 1):
    if i not in captured:
        if cur_start is None:
            cur_start = i
    else:
        if cur_start is not None:
            missing_ranges.append((cur_start, i - 1))
            cur_start = None
if cur_start is not None:
    missing_ranges.append((cur_start, total_lines))

print("Missing ranges:")
for r in missing_ranges:
    print(f"  {r[0]} to {r[1]} (length {r[1]-r[0]+1})")
