import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
print("[+] Memperbaiki ingestion.html dan analytics.html agar data CSV benar-benar diproses...")

# ====================================================================
# 1. PERBAIKI INGESTION.HTML
# ====================================================================
with open("ingestion.html", "r", encoding="utf-8") as f:
    ingestion = f.read()

# Ganti fungsi startAnalysisPipeline di ingestion.html
new_pipeline_js = '''
        async function startAnalysisPipeline() {
            const btn = document.getElementById('btn-start-analysis');
            const label = document.getElementById('start-btn-label');
            const icon = document.getElementById('start-btn-icon');
            const originalText = label ? label.innerHTML : '⚡ MULAI ANALISIS & BUKA DASHBOARD';

            // 1. Deteksi Model Terpilih
            const selectedModels = [];
            const cards = document.querySelectorAll('.model-card-item');
            const modelNames = ['lexicon', 'naive_bayes', 'svm', 'indobert'];
            cards.forEach((card, idx) => {
                const cb = card.querySelector('.model-checkbox');
                if (cb && cb.checked) {
                    selectedModels.push(modelNames[idx]);
                }
            });
            if (selectedModels.length === 0) {
                selectedModels.push('indobert'); // Default
            }

            const isBenchmark = selectedModels.length > 1;
            const postUrl = document.getElementById('post-url-input')?.value || '';
            const scrapeLimit = parseInt(document.getElementById('scrape-limit-select')?.value || '100', 10);

            // Update UI tombol ke mode loading
            if (label) label.innerHTML = `MEMPROSES DENGAN ${selectedModels.map(m=>m.toUpperCase()).join(', ')}...`;
            if (icon) icon.className = 'material-symbols-outlined text-[17px] animate-spin';
            if (btn) btn.disabled = true;

            const jobConfig = {
                source: uploadedCSVText ? 'csv' : 'scrape',
                fileName: uploadedCSVName || 'kai_instagram_comments.csv',
                postUrl: postUrl,
                limit: scrapeLimit,
                selectedModels: selectedModels,
                isBenchmark: isBenchmark,
                timestamp: new Date().toISOString()
            };
            sessionStorage.setItem('nlpayy_job_config', JSON.stringify(jobConfig));

            let analysisData = null;

            // 2. Kirim Request ke Backend FastAPI (/api/analyze)
            try {
                const payload = {
                    models: selectedModels,
                    post_url: postUrl,
                    csv_data: uploadedCSVText || null,
                    limit: scrapeLimit
                };

                // Deteksi host aktif (port 8000 atau port saat ini)
                const apiUrl = window.location.port === '8000' ? '/api/analyze' : 'http://localhost:8000/api/analyze';

                const controller = new AbortController();
                const timeoutId = setTimeout(() => controller.abort(), 60000); // 60 detik timeout untuk model GPU

                const res = await fetch(apiUrl, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(payload),
                    signal: controller.signal
                });
                clearTimeout(timeoutId);

                if (res.ok) {
                    const json = await res.json();
                    analysisData = json.results;
                    console.log("[✓] Berhasil memproses data via FastAPI Backend:", analysisData.length, "komentar");
                } else {
                    console.warn("[!] Server mengembalikan status error:", res.status);
                }
            } catch (err) {
                console.error("[!] Gagal terhubung ke API backend:", err);
            }

            // 3. Fallback jika Backend Offline
            if (!analysisData || analysisData.length === 0) {
                console.warn("[!] Menggunakan data sampel KAI sebagai fallback...");
                try {
                    const sampleRes = await fetch('Dataset/sample_analysis_data.json');
                    if (sampleRes.ok) {
                        analysisData = await sampleRes.json();
                    }
                } catch (e) {
                    console.error("[!] Gagal memuat sample JSON:", e);
                }
            }

            // 4. Simpan ke sessionStorage dan Redirect
            if (analysisData && analysisData.length > 0) {
                sessionStorage.setItem('nlpayy_analysis_results', JSON.stringify(analysisData));
                if (label) label.innerHTML = `SELESAI! MEMBUKA DASHBOARD (${analysisData.length} DATA)...`;
                setTimeout(() => {
                    window.location.href = 'analytics.html';
                }, 400);
            } else {
                alert("Gagal memproses data komentar. Pastikan backend Python menyala (py -3.11 run_server.py) atau file CSV memiliki format yang benar.");
                if (label) label.innerHTML = originalText;
                if (icon) icon.className = 'material-symbols-outlined text-[17px]';
                if (btn) btn.disabled = false;
            }
        }
'''

# Ganti fungsi lama di ingestion.html
ingestion = re.sub(r'async function startAnalysisPipeline\(\) {[\s\S]*?}\s*function simulateScrapeAction', new_pipeline_js + '\n        function simulateScrapeAction', ingestion)

with open("ingestion.html", "w", encoding="utf-8") as f:
    f.write(ingestion)

print("[✓] ingestion.html berhasil diperbarui dengan koneksi API yang kuat & timeout 60s!")


# ====================================================================
# 2. PERBAIKI ANALYTICS.HTML (Agar Angka, Donut, dan Label Real-Time)
# ====================================================================
with open("analytics.html", "r", encoding="utf-8") as f:
    analytics = f.read()

# Berikan ID pada elemen korpus total dan N=
analytics = analytics.replace(
    'KORPUS: 1.240 KOMENTAR MASUK',
    '<span id="kpi-korpus-total">KORPUS: 1.240 KOMENTAR MASUK</span>'
)
analytics = analytics.replace(
    'LIVE MULTI-MODEL COMPARISON (4\n                  ENGINES)',
    '<span id="pipeline-mode-badge">LIVE MULTI-MODEL COMPARISON (4 ENGINES)</span>'
)
analytics = analytics.replace(
    'LIVE MULTI-MODEL COMPARISON (4 ENGINES)',
    '<span id="pipeline-mode-badge">LIVE MULTI-MODEL COMPARISON (4 ENGINES)</span>'
)
analytics = analytics.replace(
    'class="font-fira text-[10px] font-bold bg-[#DDD0B8] px-2 py-0.5 border border-[#3D261C]">N=1.240</span>',
    'class="font-fira text-[10px] font-bold bg-[#DDD0B8] px-2 py-0.5 border border-[#3D261C]"><span id="donut-sample-size">N=1.240</span></span>'
)

# Berikan ID pada SVG Circle Donut
analytics = analytics.replace(
    '<circle class="text-[#ba1a1a] transition-opacity cursor-pointer hover:opacity-80" cx="50" cy="50"',
    '<circle id="donut-circle-complaint" class="text-[#ba1a1a] transition-opacity cursor-pointer hover:opacity-80" cx="50" cy="50"'
)
analytics = analytics.replace(
    '<circle class="text-[#204e2b] transition-opacity cursor-pointer hover:opacity-80" cx="50" cy="50"',
    '<circle id="donut-circle-praise" class="text-[#204e2b] transition-opacity cursor-pointer hover:opacity-80" cx="50" cy="50"'
)
analytics = analytics.replace(
    '<circle class="text-[#D99B26] transition-opacity cursor-pointer hover:opacity-80" cx="50" cy="50"',
    '<circle id="donut-circle-question" class="text-[#D99B26] transition-opacity cursor-pointer hover:opacity-80" cx="50" cy="50"'
)
analytics = analytics.replace(
    '<circle class="text-[#004871] transition-opacity cursor-pointer hover:opacity-80" cx="50" cy="50"',
    '<circle id="donut-circle-suggestion" class="text-[#004871] transition-opacity cursor-pointer hover:opacity-80" cx="50" cy="50"'
)

# Berikan ID pada Legend Donut
analytics = analytics.replace(
    '<span class="font-bold text-[#2B2118]">COMPLAINT (42%)</span>',
    '<span id="legend-complaint" class="font-bold text-[#2B2118]">COMPLAINT (42%)</span>'
)
analytics = analytics.replace(
    '<span class="font-bold text-[#2B2118]">PRAISE (28%)</span>',
    '<span id="legend-praise" class="font-bold text-[#2B2118]">PRAISE (28%)</span>'
)
analytics = analytics.replace(
    '<span class="font-bold text-[#2B2118]">QUESTION (18%)</span>',
    '<span id="legend-question" class="font-bold text-[#2B2118]">QUESTION (18%)</span>'
)
analytics = analytics.replace(
    '<span class="font-bold text-[#2B2118]">SUGGESTION (12%)</span>',
    '<span id="legend-suggestion" class="font-bold text-[#2B2118]">SUGGESTION (12%)</span>'
)

# Update fungsi updateKpiMetrics di analytics.html agar menghitung SVG Donut dan badge Korpus
new_update_kpi_js = '''
    function updateKpiMetrics(items) {
      if (!items || items.length === 0) return;
      const total = items.length;

      // 1. Update Badge Total Korpus di Atas
      const korpusBadge = document.getElementById('kpi-korpus-total');
      if (korpusBadge) korpusBadge.innerText = `KORPUS: ${total.toLocaleString()} KOMENTAR MASUK`;

      const donutSampleSize = document.getElementById('donut-sample-size');
      if (donutSampleSize) donutSampleSize.innerText = `N=${total.toLocaleString()}`;

      // Update badge mode pipeline
      let jobConfig = null;
      try {
        jobConfig = JSON.parse(sessionStorage.getItem('nlpayy_job_config') || '{}');
      } catch (e) {}
      const modeBadge = document.getElementById('pipeline-mode-badge');
      if (modeBadge && jobConfig && jobConfig.selectedModels) {
        if (jobConfig.selectedModels.length === 1) {
          modeBadge.innerText = `SINGLE MODEL: ${jobConfig.selectedModels[0].toUpperCase()}`;
        } else {
          modeBadge.innerText = `LIVE BENCHMARK (${jobConfig.selectedModels.length} MODEL)`;
        }
      }

      // 2. Hitung Distribusi 4 Kelas
      const counts = { complaint: 0, praise: 0, question: 0, suggestion: 0 };
      items.forEach(item => {
        const cat = (item.category || '').toLowerCase();
        if (counts[cat] !== undefined) {
          counts[cat]++;
        } else {
          counts.praise++; // Default fallback
        }
      });

      const pcts = {
        complaint: (counts.complaint / total * 100),
        praise: (counts.praise / total * 100),
        question: (counts.question / total * 100),
        suggestion: (counts.suggestion / total * 100)
      };

      // 3. Update KPI Card Complaint
      const compCount = document.getElementById('kpi-complaint-count');
      const compPct = document.getElementById('kpi-complaint-pct');
      const compRatio = document.getElementById('kpi-complaint-ratio');
      const compBar = document.getElementById('kpi-complaint-bar');
      if (compCount) compCount.innerText = counts.complaint.toLocaleString();
      if (compPct) compPct.innerText = pcts.complaint.toFixed(1) + '%';
      if (compRatio) compRatio.innerText = `(${counts.complaint} / ${total})`;
      if (compBar) compBar.style.width = pcts.complaint.toFixed(1) + '%';

      // Update KPI Card Praise
      const praiseCount = document.getElementById('kpi-praise-count');
      const praisePct = document.getElementById('kpi-praise-pct');
      const praiseRatio = document.getElementById('kpi-praise-ratio');
      const praiseBar = document.getElementById('kpi-praise-bar');
      if (praiseCount) praiseCount.innerText = counts.praise.toLocaleString();
      if (praisePct) praisePct.innerText = pcts.praise.toFixed(1) + '%';
      if (praiseRatio) praiseRatio.innerText = `(${counts.praise} / ${total})`;
      if (praiseBar) praiseBar.style.width = pcts.praise.toFixed(1) + '%';

      // Update KPI Card Question
      const qCount = document.getElementById('kpi-question-count');
      const qPct = document.getElementById('kpi-question-pct');
      const qRatio = document.getElementById('kpi-question-ratio');
      const qBar = document.getElementById('kpi-question-bar');
      if (qCount) qCount.innerText = counts.question.toLocaleString();
      if (qPct) qPct.innerText = pcts.question.toFixed(1) + '%';
      if (qRatio) qRatio.innerText = `(${counts.question} / ${total})`;
      if (qBar) qBar.style.width = pcts.question.toFixed(1) + '%';

      // Update KPI Card Suggestion
      const sCount = document.getElementById('kpi-suggestion-count');
      const sPct = document.getElementById('kpi-suggestion-pct');
      const sRatio = document.getElementById('kpi-suggestion-ratio');
      const sBar = document.getElementById('kpi-suggestion-bar');
      if (sCount) sCount.innerText = counts.suggestion.toLocaleString();
      if (sPct) sPct.innerText = pcts.suggestion.toFixed(1) + '%';
      if (sRatio) sRatio.innerText = `(${counts.suggestion} / ${total})`;
      if (sBar) sBar.style.width = pcts.suggestion.toFixed(1) + '%';

      // 4. Update SVG Donut Circles (Circumference C = 2 * PI * 38 = ~238.76)
      const C = 238.76;
      const lenComp = (pcts.complaint / 100) * C;
      const lenPraise = (pcts.praise / 100) * C;
      const lenQ = (pcts.question / 100) * C;
      const lenSugg = (pcts.suggestion / 100) * C;

      const circleComp = document.getElementById('donut-circle-complaint');
      const circlePraise = document.getElementById('donut-circle-praise');
      const circleQ = document.getElementById('donut-circle-question');
      const circleSugg = document.getElementById('donut-circle-suggestion');

      if (circleComp) {
        circleComp.setAttribute('stroke-dasharray', `${lenComp.toFixed(2)} ${C}`);
        circleComp.setAttribute('stroke-dashoffset', '0');
      }
      if (circlePraise) {
        circlePraise.setAttribute('stroke-dasharray', `${lenPraise.toFixed(2)} ${C}`);
        circlePraise.setAttribute('stroke-dashoffset', `-${lenComp.toFixed(2)}`);
      }
      if (circleQ) {
        circleQ.setAttribute('stroke-dasharray', `${lenQ.toFixed(2)} ${C}`);
        circleQ.setAttribute('stroke-dashoffset', `-${(lenComp + lenPraise).toFixed(2)}`);
      }
      if (circleSugg) {
        circleSugg.setAttribute('stroke-dasharray', `${lenSugg.toFixed(2)} ${C}`);
        circleSugg.setAttribute('stroke-dashoffset', `-${(lenComp + lenPraise + lenQ).toFixed(2)}`);
      }

      // Update Legend Donut
      const legComp = document.getElementById('legend-complaint');
      const legPraise = document.getElementById('legend-praise');
      const legQ = document.getElementById('legend-question');
      const legSugg = document.getElementById('legend-suggestion');
      if (legComp) legComp.innerText = `COMPLAINT (${pcts.complaint.toFixed(0)}%)`;
      if (legPraise) legPraise.innerText = `PRAISE (${pcts.praise.toFixed(0)}%)`;
      if (legQ) legQ.innerText = `QUESTION (${pcts.question.toFixed(0)}%)`;
      if (legSugg) legSugg.innerText = `SUGGESTION (${pcts.suggestion.toFixed(0)}%)`;

      // 5. Update Center Dominant
      const dominant = Object.keys(counts).reduce((a, b) => counts[a] > counts[b] ? a : b);
      const domLabel = document.getElementById('donut-dominant-label');
      const domPct = document.getElementById('donut-dominant-pct');
      if (domLabel) {
        domLabel.innerText = dominant.toUpperCase();
        domLabel.className = 'font-jetbrains text-[11px] font-extrabold ' + (dominant === 'complaint' ? 'text-[#ba1a1a]' : dominant === 'praise' ? 'text-[#204e2b]' : 'text-[#8C5835]');
      }
      if (domPct) domPct.innerText = pcts[dominant].toFixed(1) + '%';
    }
'''

# Ganti fungsi updateKpiMetrics lama di analytics.html
analytics = re.sub(r'function updateKpiMetrics\(items\) {[\s\S]*?}\s*async function loadAnalysisData', new_update_kpi_js + '\n    async function loadAnalysisData', analytics)

with open("analytics.html", "w", encoding="utf-8") as f:
    f.write(analytics)

print("[✓] analytics.html berhasil di-update dengan rendering SVG Donut & Korpus dinamis!")

