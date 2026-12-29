import json, re

transcript_path = r'C:\Users\Pongo\.gemini\antigravity\brain\269f38b5-327e-46c6-93be-91eda9d5e847\.system_generated\logs\transcript_full.jsonl'

lines = []
with open(transcript_path, 'r', encoding='utf-8') as f:
    for line in f:
        lines.append(json.loads(line))

for target in ['analytics.html', 'admin.html']:
    captured_lines = {}
    total_file_lines = 0
    for idx, obj in enumerate(lines):
        calls = obj.get('tool_calls', [])
        for c in calls:
            if c.get('name') == 'read_file':
                p = c.get('args', {}).get('Path', '')
                if target in p:
                    # The response is in the next message or nearby tool response
                    if idx + 1 < len(lines):
                        resp_obj = lines[idx + 1]
                        content = resp_obj.get('content', '')
                        m = re.search(r'Showing lines (\d+)-(\d+) of (\d+)', content)
                        if m:
                            s, e, tot = int(m.group(1)), int(m.group(2)), int(m.group(3))
                            total_file_lines = max(total_file_lines, tot)
                            body = content[m.end():].strip().split('\n')
                            for bl in body:
                                m_num = re.match(r'^(\d+):\s?(.*)$', bl)
                                if m_num:
                                    ln = int(m_num.group(1))
                                    txt = m_num.group(2)
                                    captured_lines[ln] = txt
    print(f"Target {target}: Captured {len(captured_lines)} lines out of {total_file_lines}")
    if total_file_lines > 0:
        missing = [i for i in range(1, total_file_lines + 1) if i not in captured_lines]
        print(f"  Missing {len(missing)} lines: {missing[:30]}...")
