import os, json

brain_dir = r'C:\Users\Pongo\.gemini\antigravity\brain'
for conv_id in os.listdir(brain_dir):
    t_path = os.path.join(brain_dir, conv_id, '.system_generated', 'logs', 'transcript_full.jsonl')
    if os.path.exists(t_path):
        size = os.path.getsize(t_path)
        print(f"Checking {conv_id} ({size} bytes)...")
        with open(t_path, 'r', encoding='utf-8', errors='ignore') as f:
            for l_idx, line in enumerate(f):
                if 'write_file' in line and ('analytics.html' in line or 'admin.html' in line):
                    d = json.loads(line)
                    for tc in d.get('tool_calls', []):
                        if tc.get('name') == 'write_file':
                            p = tc.get('args', {}).get('Path', '')
                            c = tc.get('args', {}).get('Content', '')
                            if ('analytics.html' in p or 'admin.html' in p) and len(c) > 5000:
                                print(f"  FOUND write_file in {conv_id} line {l_idx}: {p} (len={len(c)})")
