"""
Fix loadAnalysisData function in analytics.html:
- Add multi-URL fallback for sample data (port 8000 + relative)
- Add console.log for debugging
"""
import re

with open('analytics.html', 'r', encoding='utf-8') as f:
    content = f.read()

OLD = "async function loadAnalysisData() {"
NEW_FUNC = '''async function loadAnalysisData() {
      let storedData = null;

      // 1. Coba baca dari sessionStorage (data hasil upload CSV / scrape)
      try {
        const raw = sessionStorage.getItem(\'nlpayy_analysis_results\');
        if (raw) {
          storedData = JSON.parse(raw);
          console.log(\'[NLPayy] Loaded\', storedData.length, \'items from sessionStorage\');
        }
      } catch (e) { console.warn(\'[NLPayy] sessionStorage parse error:\', e); }

      // 2. Fallback: ambil sample data dari backend (coba beberapa URL)
      if (!storedData || storedData.length === 0) {
        const sampleUrls = [
          \'/Dataset/sample_analysis_data.json\',
          \'http://localhost:8000/Dataset/sample_analysis_data.json\',
          \'Dataset/sample_analysis_data.json\',
        ];
        for (const url of sampleUrls) {
          try {
            const res = await fetch(url);
            if (res.ok) {
              storedData = await res.json();
              console.log(\'[NLPayy] Loaded\', storedData.length, \'sample items from\', url);
              break;
            }
          } catch (e) { /* coba URL berikutnya */ }
        }
      }

      if (storedData && storedData.length > 0) {
        allCommentsData = storedData;
        updateKpiMetrics(allCommentsData);
        renderCommentsTable(allCommentsData);
      } else {
        console.error(\'[NLPayy] Gagal memuat data dari semua sumber!\');
      }
    }'''

# Find the function and replace it
idx_start = content.find('async function loadAnalysisData()')
if idx_start < 0:
    print('[ERROR] Function not found!')
    exit(1)

# Find its closing brace
depth = 0
i = content.find('{', idx_start)
while i < len(content):
    if content[i] == '{':
        depth += 1
    elif content[i] == '}':
        depth -= 1
        if depth == 0:
            break
    i += 1

old_func = content[idx_start:i+1]
print(f'[OK] Found function ({len(old_func)} chars), replacing...')

new_content = content[:idx_start] + NEW_FUNC + content[i+1:]

with open('analytics.html', 'w', encoding='utf-8') as f:
    f.write(new_content)

print('[OK] analytics.html updated successfully!')
print('[OK] loadAnalysisData now has multi-URL fallback + console.log debugging')

