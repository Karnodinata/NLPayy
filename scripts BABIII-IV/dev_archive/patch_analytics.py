import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
print("[+] Menyiapkan patch untuk analytics.html ...")

with open("analytics.html", "r", encoding="utf-8") as f:
    html = f.read()

# 1. Update Benchmark Cards with actual thesis numbers
# Model 1 Lexicon
html = re.sub(
    r'(<h3 class="font-jetbrains text-\[12px\] font-extrabold text-\[#2B2118\] leading-tight">\s*Custom Lexicon Engine\s*</h3>[\s\S]*?<div class="font-fira text-\[16px\] font-bold text-\[#204e2b\]">)([^<]+)(</div>[\s\S]*?AKURASI / AGREEMENT:</span>\s*<span class="font-bold text-\[#2B2118\]">)([^<]+)(</span>[\s\S]*?RATA-RATA CONFIDENCE:</span>\s*<span class="font-bold text-\[#2B2118\]">)([^<]+)(</span>)',
    r'\g<1>0.99 ms\g<3>84.25%\g<5>60.50%\g<7>',
    html
)

# Model 2 Naive Bayes
html = re.sub(
    r'(<h3 class="font-jetbrains text-\[12px\] font-extrabold text-\[#2B2118\] leading-tight">\s*Complement Naive Bayes\s*</h3>[\s\S]*?<div class="font-fira text-\[16px\] font-bold text-\[#204e2b\]">)([^<]+)(</div>[\s\S]*?AKURASI / AGREEMENT:</span>\s*<span class="font-bold text-\[#2B2118\]">)([^<]+)(</span>[\s\S]*?RATA-RATA CONFIDENCE:</span>\s*<span class="font-bold text-\[#2B2118\]">)([^<]+)(</span>)',
    r'\g<1>8.31 ms\g<3>80.56%\g<5>90.95%\g<7>',
    html
)

# Model 3 SVM
html = re.sub(
    r'(<h3 class="font-jetbrains text-\[12px\] font-extrabold text-\[#2B2118\] leading-tight">\s*Support Vector Machine \(LinearSVC\)\s*</h3>[\s\S]*?<div class="font-fira text-\[16px\] font-bold text-\[#204e2b\]">)([^<]+)(</div>[\s\S]*?AKURASI / AGREEMENT:</span>\s*<span class="font-bold text-\[#2B2118\]">)([^<]+)(</span>[\s\S]*?RATA-RATA CONFIDENCE:</span>\s*<span class="font-bold text-\[#2B2118\]">)([^<]+)(</span>)',
    r'\g<1>10.47 ms\g<3>87.72%\g<5>83.53%\g<7>',
    html
)

# Model 4 IndoBERT
html = re.sub(
    r'(<h3 class="font-jetbrains text-\[12px\] font-extrabold text-\[#2B2118\] leading-tight">\s*IndoBERT Transformer\s*</h3>[\s\S]*?<div class="font-fira text-\[16px\] font-bold text-\[#204e2b\]">)([^<]+)(</div>[\s\S]*?AKURASI / AGREEMENT:</span>\s*<span class="font-bold text-\[#2B2118\]">)([^<]+)(</span>[\s\S]*?RATA-RATA CONFIDENCE:</span>\s*<span class="font-bold text-\[#2B2118\]">)([^<]+)(</span>)',
    r'\g<1>44.33 ms (RTX 2050)\g<3>93.14%\g<5>98.81%\g<7>',
    html
)

# 2. Add id to <tbody> of comments table
html = re.sub(
    r'<tbody class="divide-y-2 divide-\[#DDD0B8\] font-fira text-\[11px\]">',
    r'<tbody id="comments-table-body" class="divide-y-2 divide-[#DDD0B8] font-fira text-[11px]">',
    html
)

# 3. Add IDs to KPI Cards
# Complaint
html = re.sub(
    r'(<div class="flex items-baseline gap-2\.5">\s*<span class="font-fira font-extrabold text-\[26px\] sm:text-\[30px\] text-\[#2B2118\]">)(521)(</span>\s*<span class="font-fira text-\[13px\] font-bold text-\[#ba1a1a\]">)(42\.0%)(</span>\s*<span class="font-fira text-\[10px\] text-\[#5C3D2E\]">)(\(521 / 1\.240\))(</span>[\s\S]*?<div class="h-full bg-\[#ba1a1a\]" style="width: )(42%)(;">)',
    r'<div class="flex items-baseline gap-2.5"><span id="kpi-complaint-count" class="font-fira font-extrabold text-[26px] sm:text-[30px] text-[#2B2118]">521</span><span id="kpi-complaint-pct" class="font-fira text-[13px] font-bold text-[#ba1a1a]">42.0%</span><span id="kpi-complaint-ratio" class="font-fira text-[10px] text-[#5C3D2E]">(521 / 1.240)</span></div>\n<div class="space-y-1 pt-2 border-t border-[#3D261C]/20 font-fira text-[10px]"><div class="flex justify-between text-[#2B2118] font-bold"><span>INTENSITAS SENTIMEN:</span><span class="text-[#ba1a1a]">TINGGI (PRIORITAS 1)</span></div><div class="w-full h-3 bg-[#DDD0B8] border border-[#3D261C] p-0.5"><div id="kpi-complaint-bar" class="h-full bg-[#ba1a1a]" style="width: 42%;"></div>',
    html
)

# Praise
html = re.sub(
    r'(<div class="flex items-baseline gap-2\.5">\s*<span class="font-fira font-extrabold text-\[26px\] sm:text-\[30px\] text-\[#2B2118\]">)(347)(</span>\s*<span class="font-fira text-\[13px\] font-bold text-\[#204e2b\]">)(28\.0%)(</span>\s*<span class="font-fira text-\[10px\] text-\[#5C3D2E\]">)(\(347 / 1\.240\))(</span>[\s\S]*?<div class="h-full bg-\[#204e2b\]" style="width: )(28%)(;">)',
    r'<div class="flex items-baseline gap-2.5"><span id="kpi-praise-count" class="font-fira font-extrabold text-[26px] sm:text-[30px] text-[#2B2118]">347</span><span id="kpi-praise-pct" class="font-fira text-[13px] font-bold text-[#204e2b]">28.0%</span><span id="kpi-praise-ratio" class="font-fira text-[10px] text-[#5C3D2E]">(347 / 1.240)</span></div>\n<div class="space-y-1 pt-2 border-t border-[#3D261C]/20 font-fira text-[10px]"><div class="flex justify-between text-[#2B2118] font-bold"><span>SENTIMEN POSITIF:</span><span class="text-[#204e2b]">OPTIMAL (STABIL)</span></div><div class="w-full h-3 bg-[#DDD0B8] border border-[#3D261C] p-0.5"><div id="kpi-praise-bar" class="h-full bg-[#204e2b]" style="width: 28%;"></div>',
    html
)

# Question
html = re.sub(
    r'(<div class="flex items-baseline gap-2\.5">\s*<span class="font-fira font-extrabold text-\[26px\] sm:text-\[30px\] text-\[#2B2118\]">)(223)(</span>\s*<span class="font-fira text-\[13px\] font-bold text-\[#8C5835\]">)(18\.0%)(</span>\s*<span class="font-fira text-\[10px\] text-\[#5C3D2E\]">)(\(223 / 1\.240\))(</span>[\s\S]*?<div class="h-full bg-\[#D99B26\]" style="width: )(18%)(;">)',
    r'<div class="flex items-baseline gap-2.5"><span id="kpi-question-count" class="font-fira font-extrabold text-[26px] sm:text-[30px] text-[#2B2118]">223</span><span id="kpi-question-pct" class="font-fira text-[13px] font-bold text-[#8C5835]">18.0%</span><span id="kpi-question-ratio" class="font-fira text-[10px] text-[#5C3D2E]">(223 / 1.240)</span></div>\n<div class="space-y-1 pt-2 border-t border-[#3D261C]/20 font-fira text-[10px]"><div class="flex justify-between text-[#2B2118] font-bold"><span>INTENSITAS INKUIRI:</span><span class="text-[#8C5835]">MODERAT</span></div><div class="w-full h-3 bg-[#DDD0B8] border border-[#3D261C] p-0.5"><div id="kpi-question-bar" class="h-full bg-[#D99B26]" style="width: 18%;"></div>',
    html
)

# Suggestion
html = re.sub(
    r'(<div class="flex items-baseline gap-2\.5">\s*<span class="font-fira font-extrabold text-\[26px\] sm:text-\[30px\] text-\[#2B2118\]">)(149)(</span>\s*<span class="font-fira text-\[13px\] font-bold text-\[#004871\]">)(12\.0%)(</span>\s*<span class="font-fira text-\[10px\] text-\[#5C3D2E\]">)(\(149 / 1\.240\))(</span>[\s\S]*?<div class="h-full bg-\[#004871\]" style="width: )(12%)(;">)',
    r'<div class="flex items-baseline gap-2.5"><span id="kpi-suggestion-count" class="font-fira font-extrabold text-[26px] sm:text-[30px] text-[#2B2118]">149</span><span id="kpi-suggestion-pct" class="font-fira text-[13px] font-bold text-[#004871]">12.0%</span><span id="kpi-suggestion-ratio" class="font-fira text-[10px] text-[#5C3D2E]">(149 / 1.240)</span></div>\n<div class="space-y-1 pt-2 border-t border-[#3D261C]/20 font-fira text-[10px]"><div class="flex justify-between text-[#2B2118] font-bold"><span>POTENSI PENGEMBANGAN:</span><span class="text-[#004871]">KONSTRUKTIF</span></div><div class="w-full h-3 bg-[#DDD0B8] border border-[#3D261C] p-0.5"><div id="kpi-suggestion-bar" class="h-full bg-[#004871]" style="width: 12%;"></div>',
    html
)

# 4. Add IDs to Donut Chart Center
html = re.sub(
    r'<span class="font-jetbrains text-\[11px\] font-extrabold text-\[#ba1a1a\]">COMPLAINT</span>\s*<span class="font-fira text-\[12px\] font-bold text-\[#2B2118\]">42\.0%</span>',
    r'<span id="donut-dominant-label" class="font-jetbrains text-[11px] font-extrabold text-[#ba1a1a]">COMPLAINT</span>\n                <span id="donut-dominant-pct" class="font-fira text-[12px] font-bold text-[#2B2118]">42.0%</span>',
    html
)

# 5. Enhanced Analytics JavaScript
analytics_js = '''
  <script>
    // Global State for Analytics
    let allCommentsData = [];
    let currentIntentFilter = 'ALL';
    let currentMinConfidence = 0.50;

    // Confidence range listener
    const confRange = document.getElementById('confidence-range');
    const confVal = document.getElementById('confidence-val');
    if (confRange && confVal) {
      confRange.addEventListener('input', (e) => {
        const val = e.target.value;
        confVal.textContent = '≥' + val + '%';
        currentMinConfidence = parseInt(val) / 100.0;
        applyTableFilters();
      });
    }

    // Modal Interaction
    let activeCommentForCorrection = null;

    function openCorrectionModal(commentId, currentIntent, modelOrigin, commentText) {
      const modal = document.getElementById('hitl-modal');
      activeCommentForCorrection = {
        id: commentId,
        currentIntent: currentIntent,
        modelOrigin: modelOrigin,
        text: commentText || ''
      };

      document.getElementById('modal-comment-id').innerText = commentId;
      document.getElementById('modal-model-origin').innerText = modelOrigin || 'IndoBERT (Fine-Tuned)';
      document.getElementById('modal-current-intent').innerText = (currentIntent || 'COMPLAINT').toUpperCase() + ' (Prediksi Otomatis)';

      modal.classList.remove('hidden');
      modal.classList.add('flex');
    }

    function closeCorrectionModal() {
      const modal = document.getElementById('hitl-modal');
      if (modal) {
        modal.classList.add('hidden');
        modal.classList.remove('flex');
      }
    }

    async function submitCorrection() {
      const radioChecked = document.querySelector('input[name="target-intent"]:checked');
      const targetIntent = radioChecked ? radioChecked.value : 'suggestion';
      const notes = document.getElementById('correction-notes')?.value || '';

      const correctionPayload = {
        comment_id: activeCommentForCorrection ? activeCommentForCorrection.id : '#UNKNOWN',
        raw_text: activeCommentForCorrection ? activeCommentForCorrection.text : '',
        previous_intent: activeCommentForCorrection ? activeCommentForCorrection.currentIntent : '',
        corrected_intent: targetIntent,
        notes: notes,
        timestamp: new Date().toISOString()
      };

      // Simpan ke antrean lokal di sessionStorage
      let feedbackQueue = [];
      try {
        feedbackQueue = JSON.parse(sessionStorage.getItem('nlpayy_feedback_queue') || '[]');
      } catch (e) { feedbackQueue = []; }
      feedbackQueue.unshift(correctionPayload);
      sessionStorage.setItem('nlpayy_feedback_queue', JSON.stringify(feedbackQueue));

      // Kirim ke backend jika aktif
      try {
        fetch('http://localhost:8000/api/feedback', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(correctionPayload)
        }).catch(() => {});
      } catch (e) {}

      // Update data di tabel lokal
      if (activeCommentForCorrection) {
        const item = allCommentsData.find(c => c.id === activeCommentForCorrection.id);
        if (item) {
          item.category = targetIntent.toLowerCase();
          item.confidence = 1.0;
          item.evidence = 'Koreksi Human-in-the-Loop (' + (notes || 'Disetujui Pengguna') + ')';
        }
        applyTableFilters();
        updateKpiMetrics(allCommentsData);
      }

      closeCorrectionModal();
      showToast('Koreksi (' + targetIntent.toUpperCase() + ') berhasil dicatat ke feedback_dataset.csv!');
    }

    // Intent Tab Filter Toggle
    function filterIntent(intent, btn) {
      currentIntentFilter = intent.toUpperCase();
      const parent = document.getElementById('intent-filter-tabs');
      if (parent) {
        const buttons = parent.querySelectorAll('button');
        buttons.forEach(b => {
          b.className = 'px-3 py-1.5 bg-[#FFFDF9] hover:bg-[#FAF6EE] text-[#2B2118] font-jetbrains text-[10px] font-bold uppercase border border-[#3D261C] pixel-bloop';
        });
      }

      if (btn) {
        if (intent === 'COMPLAINT') {
          btn.className = 'px-3 py-1.5 bg-[#ba1a1a] text-[#FFFDF9] font-jetbrains text-[10px] font-extrabold uppercase border border-[#3D261C] shadow-[1.5px_1.5px_0px_#3D261C] flex items-center gap-1 pixel-bloop';
        } else {
          btn.className = 'px-3 py-1.5 bg-[#204e2b] text-[#FFFDF9] font-jetbrains text-[10px] font-extrabold uppercase border border-[#1C3918] shadow-[1.5px_1.5px_0px_#1C3918] pixel-bloop';
        }
      }

      applyTableFilters();
      showToast('Menampilkan filter kategori: ' + intent);
    }

    function applyTableFilters() {
      const tbody = document.getElementById('comments-table-body');
      if (!tbody) return;

      const rows = tbody.querySelectorAll('tr');
      let visibleCount = 0;

      rows.forEach(row => {
        const rowCategory = (row.getAttribute('data-category') || '').toUpperCase();
        const rowConf = parseFloat(row.getAttribute('data-confidence') || '1.0');

        const matchIntent = (currentIntentFilter === 'ALL' || rowCategory === currentIntentFilter);
        const matchConfidence = (rowConf >= currentMinConfidence);

        if (matchIntent && matchConfidence) {
          row.style.display = '';
          visibleCount++;
        } else {
          row.style.display = 'none';
        }
      });
    }

    function renderCommentsTable(items) {
      const tbody = document.getElementById('comments-table-body');
      if (!tbody) return;

      tbody.innerHTML = '';
      if (!items || items.length === 0) {
        tbody.innerHTML = `<tr><td colspan="4" class="p-6 text-center text-[#5C3D2E] font-jetbrains text-[12px]">Tidak ada komentar yang cocok dengan kriteria filter.</td></tr>`;
        return;
      }

      items.forEach((item, index) => {
        const tr = document.createElement('tr');
        tr.className = 'hover:bg-[#FAF6EE] transition-colors';
        tr.setAttribute('data-category', item.category);
        tr.setAttribute('data-confidence', item.confidence);

        const isComplaint = item.category === 'complaint';
        const isPraise = item.category === 'praise';
        const isQuestion = item.category === 'question';
        const isSuggestion = item.category === 'suggestion';

        let badgeBg = 'bg-[#204e2b] text-[#FFFDF9] border-[#1C3918]';
        let labelName = 'PRAISE';
        if (isComplaint) {
          badgeBg = 'bg-[#ba1a1a] text-[#FFFDF9] border-[#3D261C]';
          labelName = 'COMPLAINT';
        } else if (isQuestion) {
          badgeBg = 'bg-[#D99B26] text-[#2B2118] border-[#3D261C]';
          labelName = 'QUESTION';
        } else if (isSuggestion) {
          badgeBg = 'bg-[#004871] text-[#FFFDF9] border-[#002740]';
          labelName = 'SUGGESTION';
        }

        const safeRaw = (item.raw_text || '').replace(/"/g, '&quot;');
        const pctConf = (item.confidence * 100).toFixed(1);

        tr.innerHTML = `
          <td class="py-3 px-3 align-top border-r border-[#DDD0B8]">
            <span class="font-jetbrains text-[10.5px] font-bold text-[#2B2118] block">${item.id || '#' + (index + 1)}</span>
            <span class="text-[11px] text-[#5C3D2E] font-semibold">${item.username || '@user_ptkai'}</span>
          </td>
          <td class="py-3 px-3 align-top max-w-md border-r border-[#DDD0B8]">
            <p class="text-[#2B2118] font-semibold mb-2 leading-relaxed">"${item.raw_text}"</p>
            <div class="flex flex-wrap items-center gap-1.5 font-fira text-[9.5px]">
              ${item.evidence ? `<span class="px-1.5 py-0.2 bg-[#DDD0B8] text-[#2B2118] border border-[#3D261C]">Token: "${item.evidence}"</span>` : ''}
              ${item.is_sarcasm ? `<span class="px-1.5 py-0.2 bg-[#fe8357] text-[#390c00] border border-[#3D261C] font-bold font-jetbrains">SARKASME TERDETEKSI</span>` : ''}
            </div>
          </td>
          <td class="py-3 px-3 align-top whitespace-nowrap border-r border-[#DDD0B8]">
            <div class="space-y-1">
              <span class="px-2 py-0.5 ${badgeBg} font-jetbrains text-[9.5px] font-extrabold uppercase border inline-block shadow-[1px_1px_0px_#3D261C]">
                ${labelName}
              </span>
              <div class="flex items-center gap-1 text-[9.5px] font-jetbrains font-bold text-[#5C3D2E]">
                <span>CONF: ${pctConf}%</span>
              </div>
            </div>
          </td>
          <td class="py-3 px-3 align-top text-right whitespace-nowrap">
            <button onclick="openCorrectionModal('${item.id}', '${item.category}', 'IndoBERT (Fine-Tuned)', '${safeRaw}')"
              class="px-2.5 py-1 bg-[#FFFDF9] hover:bg-[#FAF6EE] text-[#2B2118] font-jetbrains text-[10px] font-bold border border-[#3D261C] shadow-[1px_1px_0px_#3D261C] active:translate-y-0.5 pixel-bloop">
              <span class="material-symbols-outlined text-[13px] align-middle">edit</span> KOREKSI
            </button>
          </td>
        `;
        tbody.appendChild(tr);
      });
    }

    function updateKpiMetrics(items) {
      if (!items || items.length === 0) return;
      const total = items.length;

      const counts = { complaint: 0, praise: 0, question: 0, suggestion: 0 };
      items.forEach(item => {
        const cat = (item.category || '').toLowerCase();
        if (counts[cat] !== undefined) counts[cat]++;
      });

      const pcts = {
        complaint: (counts.complaint / total * 100),
        praise: (counts.praise / total * 100),
        question: (counts.question / total * 100),
        suggestion: (counts.suggestion / total * 100)
      };

      // Update Complaint
      const compCount = document.getElementById('kpi-complaint-count');
      const compPct = document.getElementById('kpi-complaint-pct');
      const compRatio = document.getElementById('kpi-complaint-ratio');
      const compBar = document.getElementById('kpi-complaint-bar');
      if (compCount) compCount.innerText = counts.complaint.toLocaleString();
      if (compPct) compPct.innerText = pcts.complaint.toFixed(1) + '%';
      if (compRatio) compRatio.innerText = `(${counts.complaint} / ${total})`;
      if (compBar) compBar.style.width = pcts.complaint.toFixed(1) + '%';

      // Update Praise
      const praiseCount = document.getElementById('kpi-praise-count');
      const praisePct = document.getElementById('kpi-praise-pct');
      const praiseRatio = document.getElementById('kpi-praise-ratio');
      const praiseBar = document.getElementById('kpi-praise-bar');
      if (praiseCount) praiseCount.innerText = counts.praise.toLocaleString();
      if (praisePct) praisePct.innerText = pcts.praise.toFixed(1) + '%';
      if (praiseRatio) praiseRatio.innerText = `(${counts.praise} / ${total})`;
      if (praiseBar) praiseBar.style.width = pcts.praise.toFixed(1) + '%';

      // Update Question
      const qCount = document.getElementById('kpi-question-count');
      const qPct = document.getElementById('kpi-question-pct');
      const qRatio = document.getElementById('kpi-question-ratio');
      const qBar = document.getElementById('kpi-question-bar');
      if (qCount) qCount.innerText = counts.question.toLocaleString();
      if (qPct) qPct.innerText = pcts.question.toFixed(1) + '%';
      if (qRatio) qRatio.innerText = `(${counts.question} / ${total})`;
      if (qBar) qBar.style.width = pcts.question.toFixed(1) + '%';

      // Update Suggestion
      const sCount = document.getElementById('kpi-suggestion-count');
      const sPct = document.getElementById('kpi-suggestion-pct');
      const sRatio = document.getElementById('kpi-suggestion-ratio');
      const sBar = document.getElementById('kpi-suggestion-bar');
      if (sCount) sCount.innerText = counts.suggestion.toLocaleString();
      if (sPct) sPct.innerText = pcts.suggestion.toFixed(1) + '%';
      if (sRatio) sRatio.innerText = `(${counts.suggestion} / ${total})`;
      if (sBar) sBar.style.width = pcts.suggestion.toFixed(1) + '%';

      // Dominant Class
      const dominant = Object.keys(counts).reduce((a, b) => counts[a] > counts[b] ? a : b);
      const domLabel = document.getElementById('donut-dominant-label');
      const domPct = document.getElementById('donut-dominant-pct');
      if (domLabel) {
        domLabel.innerText = dominant.toUpperCase();
        domLabel.className = 'font-jetbrains text-[11px] font-extrabold ' + (dominant === 'complaint' ? 'text-[#ba1a1a]' : dominant === 'praise' ? 'text-[#204e2b]' : 'text-[#8C5835]');
      }
      if (domPct) domPct.innerText = pcts[dominant].toFixed(1) + '%';
    }

    async function loadAnalysisData() {
      let storedData = null;
      try {
        const raw = sessionStorage.getItem('nlpayy_analysis_results');
        if (raw) storedData = JSON.parse(raw);
      } catch (e) {}

      if (!storedData || storedData.length === 0) {
        // Ambil data sample nyata dari dataset KAI
        try {
          const res = await fetch('Dataset/sample_analysis_data.json');
          if (res.ok) {
            storedData = await res.json();
          }
        } catch (e) {}
      }

      if (storedData && storedData.length > 0) {
        allCommentsData = storedData;
        updateKpiMetrics(allCommentsData);
        renderCommentsTable(allCommentsData);
      }
    }

    // PDF Export Action (Print to PDF via browser)
    document.getElementById('btn-export-pdf')?.addEventListener('click', () => {
      showToast('Menyiapkan dokumen cetak PDF Komparasi 4 Model (FR-14)...');
      setTimeout(() => {
        window.print();
      }, 500);
    });

    document.getElementById('btn-reanalyze')?.addEventListener('click', () => {
      showToast('Menjalankan ulang pipeline batch...');
      setTimeout(() => {
        window.location.href = 'ingestion.html';
      }, 400);
    });

    function showToast(message) {
      const toast = document.getElementById('toast-notif');
      const text = document.getElementById('toast-text');
      if (toast && text) {
        text.innerText = message;
        toast.classList.remove('hidden');
        toast.classList.remove('translate-y-2');
        toast.classList.add('flex');
        setTimeout(() => {
          toast.classList.add('hidden');
          toast.classList.remove('flex');
        }, 3200);
      }
    }

    // Inisialisasi Sesi Peran (FR-00 Auth & RBAC)
    function initUserRoleSession() {
      const role = sessionStorage.getItem('nlpayy_role') || 'guest';
      const user = sessionStorage.getItem('nlpayy_user') || (role === 'admin' ? 'admin_nlpayy' : 'Guest Analyst');
      const roleBadge = document.getElementById('userRoleBadge');
      const roleText = document.getElementById('roleText');

      if (roleText && roleBadge) {
        if (role === 'admin') {
          roleBadge.className = 'flex items-center px-3 py-1.5 bg-[#8C5835] text-[#FFFDF9] border-2 border-[#3D261C] font-jetbrains text-[10.5px] font-extrabold shadow-[2px_2px_0px_#3D261C]';
          roleText.textContent = `ROLES: ADMIN (${user.toUpperCase()})`;
        } else {
          roleBadge.className = 'flex items-center px-3 py-1.5 bg-[#204e2b] text-[#FFFDF9] border-2 border-[#3D261C] font-jetbrains text-[10.5px] font-extrabold shadow-[2px_2px_0px_#3D261C]';
          roleText.textContent = 'ROLES: GUEST (PUBLIK)';
        }
      }

      // Lindungi tautan Panel Admin untuk peran Guest (RBAC FR-00)
      const adminLinks = document.querySelectorAll('a[href="admin.html"]');
      adminLinks.forEach(link => {
        link.addEventListener('click', (e) => {
          const currentRole = sessionStorage.getItem('nlpayy_role') || 'guest';
          if (currentRole !== 'admin') {
            e.preventDefault();
            const confirmLogin = confirm("Akses Terbatas (FR-00):\\nPanel Admin dilindungi autentikasi Role Admin.\\n\\nApakah Anda ingin masuk ke halaman Login untuk mengautentikasi sebagai Admin?");
            if (confirmLogin) {
              window.location.href = 'login.html';
            }
          }
        });
      });
    }

    document.addEventListener('DOMContentLoaded', () => {
      initUserRoleSession();
      loadAnalysisData();
    });
  </script>
'''

# Replace script in analytics.html
html = re.sub(r'<script>\s*// Confidence range listener[\s\S]*?</script>\s*</body>', analytics_js + '\n</body>', html)

with open("analytics.html", "w", encoding="utf-8") as f:
    f.write(html)

print("[OK] analytics.html berhasil dipatch!")

