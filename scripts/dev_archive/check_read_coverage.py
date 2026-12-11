import json, re

lines_dict = {}

with open(r'C:\Users\Pongo\.gemini\antigravity\brain\269f38b5-327e-46c6-93be-91eda9d5e847\.system_generated\logs\transcript_full.jsonl', 'r', encoding='utf-8') as f:
    for line_num, line in enumerate(f):
        if 'Showing lines' in line and 'analytics.html' in line:
            d = json.loads(line)
            content = d.get('content', '')
            match = re.search(r'Showing lines (\d+)-(\d+) of (\d+)', content)
            if match:
                s, e, total = int(match.group(1)), int(match.group(2)), int(match.group(3))
                print(f"Read in line {line_num}: lines {s}-{e} of {total}")
                # extract lines
                body = content.split('Showing lines ')[1]
                body_lines = body.split('\n')[1:]
                for bl in body_lines:
                    m_ln = re.match(r'^(\d+):\s?(.*)$', bl)
                    if m_ln:
                        idx = int(m_ln.group(1))
                        txt = m_ln.group(2)
                        lines_dict[idx] = txt

print(f"Total lines captured: {len(lines_dict)}")
if lines_dict:
    max_line = max(lines_dict.keys())
    print(f"Max line: {max_line}")
    missing = [i for i in range(1, max_line + 1) if i not in lines_dict]
    print(f"Missing lines count: {len(missing)}")
    if len(missing) < 50:
        print("Missing lines:", missing)
