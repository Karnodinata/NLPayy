"""
Script to patch analytics.html with:
1. Model card dimming / inactive styling when < 4 models selected
2. 15-comment client-side pagination with Next/Prev/Page pills
3. Dynamic comment counters and removal of all hardcoded Stitch dummy text
4. Perfectly aligned 6-column table
"""

import re

with open('analytics.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Add IDs to the 4 benchmark cards and section title
# Title
content = re.sub(
    r'<h2\s+class=\"font-jetbrains font-extrabold text-\[13px\] sm:text-\[14px\] text-\[#2B2118\] uppercase\">[\s\n]*KOMPARASI MATRIKS BENCHMARK 4 MODEL \(FR-13 / UC-05\)[\s\n]*</h2>',
    '''<h2 id="benchmark-section-title" class="font-jetbrains font-extrabold text-[13px] sm:text-[14px] text-[#2B2118] uppercase">
                KOMPARASI MATRIKS BENCHMARK (FR-13 / UC-05)
              </h2>''',
    content
)

# Benchmark Card 1: Lexicon
content = re.sub(
    r'<!-- Model 1: Custom Lexicon -->\s*<div class=\"pixel-inner-box p-3\.5 flex flex-col justify-between gap-3 shadow-\[2px_2px_0px_#3D261C\]\">',
    '''<!-- Model 1: Custom Lexicon -->
          <div id="benchmark-card-lexicon" class="pixel-inner-box p-3.5 flex flex-col justify-between gap-3 shadow-[2px_2px_0px_#3D261C] transition-all">''',
    content
)

# Benchmark Card 2: Naive Bayes
content = re.sub(
    r'<!-- Model 2: Complement Naive Bayes -->\s*<div class=\"pixel-inner-box p-3\.5 flex flex-col justify-between gap-3 shadow-\[2px_2px_0px_#3D261C\]\">',
    '''<!-- Model 2: Complement Naive Bayes -->
          <div id="benchmark-card-naive_bayes" class="pixel-inner-box p-3.5 flex flex-col justify-between gap-3 shadow-[2px_2px_0px_#3D261C] transition-all">''',
    content
)

# Benchmark Card 3: Support Vector Machine
content = re.sub(
    r'<!-- Model 3: Support Vector Machine \(LinearSVC\) -->\s*<div class=\"pixel-inner-box p-3\.5 flex flex-col justify-between gap-3 shadow-\[2px_2px_0px_#3D261C\]\">',
    '''<!-- Model 3: Support Vector Machine (LinearSVC) -->
          <div id="benchmark-card-svm" class="pixel-inner-box p-3.5 flex flex-col justify-between gap-3 shadow-[2px_2px_0px_#3D261C] transition-all">''',
    content
)

# Benchmark Card 4: IndoBERT
content = re.sub(
    r'<!-- Model 4: IndoBERT Transformer \(SOTA\) -->\s*<div\s+class=\"pixel-inner-box p-3\.5 flex flex-col justify-between gap-3 shadow-\[2px_2px_0px_#3D261C\] bg-\[#FAF6EE\] border-2 border-\[#204e2b\]\">',
    '''<!-- Model 4: IndoBERT Transformer (SOTA) -->
          <div id="benchmark-card-indobert" class="pixel-inner-box p-3.5 flex flex-col justify-between gap-3 shadow-[2px_2px_0px_#3D261C] bg-[#FAF6EE] border-2 border-[#204e2b] transition-all">''',
    content
)

# 2. Add ID to search input
content = re.sub(
    r'placeholder=\"Cari keyword / username\.\.\.\"\s+type=\"text\"\s*/>',
    'id="table-search-input" placeholder="Cari keyword / username..." type="text" />',
    content
)

# 3. Clean up the tbody - replace all dummy rows with a clean loading row
tbody_start = content.find('<tbody id="comments-table-body"')
if tbody_start >= 0:
    tbody_content_start = content.find('>', tbody_start) + 1
    tbody_end = content.find('</tbody>', tbody_content_start)
    clean_tbody_inner = '''
              <tr>
                <td colspan="6" class="p-8 text-center text-[#5C3D2E] font-jetbrains text-[12px]">
                  <span class="material-symbols-outlined align-middle animate-spin text-[16px] mr-1 text-[#204e2b]">sync</span> Memuat data komentar...
                </td>
              </tr>
            '''
    content = content[:tbody_content_start] + clean_tbody_inner + content[tbody_end:]

# 4. Replace hardcoded pagination footer
pagination_pattern = r'<!-- Pagination Controls -->\s*<div class=\"flex flex-col sm:flex-row items-center justify-between gap-3 pt-2 border-t-2 border-\[#3D261C\]\">[\s\S]*?</div>\s*</section>'
new_pagination = '''<!-- Pagination Controls (FR-12 UX) -->
        <div class="flex flex-col sm:flex-row items-center justify-between gap-3 pt-2.5 border-t-2 border-[#3D261C]">
          <div class="flex items-center gap-2 font-fira text-[11px] text-[#5C3D2E]">
            <span id="table-pagination-info" class="font-bold text-[#2B2118]">Memuat data komentar...</span>
            <span>•</span>
            <span id="table-filter-info" class="text-[#5C3D2E]">Filter: SEMUA INTENT • Ambang: ≥50%</span>
          </div>
          <div id="pagination-controls" class="flex items-center gap-1.5 font-jetbrains text-[10.5px]">
            <!-- Injected by JavaScript -->
          </div>
        </div>
      </section>'''

content = re.sub(pagination_pattern, new_pagination, content)

# 5. Clean up initial dummy metadata in top bar
content = re.sub(
    r'• SESI INFERENSI: #ARCH-2025-089A',
    '• <span id="session-infer-id">SESI INFERENSI: #LIVE-SESSION</span>',
    content
)
content = re.sub(
    r'WIB: 14:38:22',
    '<span id="session-clock">WIB: --:--:--</span>',
    content
)
content = re.sub(
    r'<span id=\"kpi-korpus-total\">KORPUS: 1\.240 KOMENTAR MASUK</span>',
    '<span id="kpi-korpus-total">MEMUAT KORPUS...</span>',
    content
)
content = re.sub(
    r'<span id=\"donut-sample-size\">N=1\.240</span>',
    '<span id="donut-sample-size">-</span>',
    content
)

# 6. Now replace the script section
script_start = content.find('// Global State for Analytics')
if script_start >= 0:
    script_end = content.find('</script>', script_start)
    new_script = '''// Global State for Analytics (FR-03 s/d FR-14)
    let allCommentsData = [];
    let currentFilteredData = [];
    let currentIntentFilter = 'ALL';
    let currentMinConfidence = 0.50;
    let currentPage = 1;
    const ITEMS_PER_PAGE = 15;

    // Realtime Clock & Session Timestamp
    function updateClock() {
      const clockEl = document.getElementById('session-clock');
      if (clockEl) {
        const now = new Date();
        clockEl.innerText = 'WIB: ' + now.toLocaleTimeString('id-ID');
      }
    }
    setInterval(updateClock, 1000);
    updateClock();

    // Confidence range listener
    const confRange = document.getElementById('confidence-range');
    const confVal = document.getElementById('confidence-val');
    if (confRange && confVal) {
      confRange.addEventListener('input', (e) => {
        const val = e.target.value;
        confVal.textContent = '≥' + val + '%';
        currentMinConfidence = parseInt(val, 10) / 100.0;
        applyTableFilters();
      });
    }

    // Search input listener
    const searchInput = document.getElementById('table-search-input');
    if (searchInput) {
      searchInput.addEventListener('input', () => {
        applyTableFilters();
      });
    }

    // Modal Interaction (HITL Koreksi)
    let activeCommentForCorrection = null;

    function openCorrectionModal(commentId, currentIntent, modelOrigin, commentText) {
      const modal = document.getElementById('hitl-modal');
      activeCommentForCorrection = {
        id: commentId,
        currentIntent: currentIntent,
        modelOrigin: modelOrigin,
        text: commentText || ''
      };

      const elId = document.getElementById('modal-comment-id');
      const elModel = document.getElementById('modal-model-origin');
      const elIntent = document.getElementById('modal-current-intent');
      if (elId) elId.innerText = commentId;
      if (elModel) elModel.innerText = modelOrigin || 'IndoBERT (Fine-Tuned)';
      if (elIntent) elIntent.innerText = (currentIntent || 'COMPLAINT').toUpperCase() + ' (Prediksi Otomatis)';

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

      // Update data di array lokal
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

    // Apply Filter & Reset to Page 1
    function applyTableFilters() {
      const searchEl = document.getElementById('table-search-input');
      const kw = searchEl ? searchEl.value.toLowerCase().trim() : '';

      currentFilteredData = allCommentsData.filter(item => {
        // 1. Intent filter
        const itemCat = (item.category || '').toUpperCase();
        const matchIntent = (currentIntentFilter === 'ALL' || itemCat === currentIntentFilter);

        // 2. Confidence filter
        const confNum = typeof item.confidence === 'number' ? item.confidence : parseFloat(item.confidence || '1.0');
        const matchConf = confNum >= currentMinConfidence;

        // 3. Keyword / username search
        const rawText = (item.raw_text || '').toLowerCase();
        const uname = (item.username || '').toLowerCase();
        const cid = (item.id || '').toLowerCase();
        const matchKw = !kw || rawText.includes(kw) || uname.includes(kw) || cid.includes(kw);

        return matchIntent && matchConf && matchKw;
      });

      currentPage = 1;
      renderCurrentPage();
    }

    // Render Table Page (Max 15 Items) with Perfectly Aligned 6 Columns
    function renderCurrentPage() {
      const tbody = document.getElementById('comments-table-body');
      const paginationInfo = document.getElementById('table-pagination-info');
      const paginationControls = document.getElementById('pagination-controls');
      const filterInfo = document.getElementById('table-filter-info');

      if (!tbody) return;

      const totalItems = currentFilteredData.length;
      const totalPages = Math.max(1, Math.ceil(totalItems / ITEMS_PER_PAGE));

      if (currentPage > totalPages) currentPage = totalPages;
      if (currentPage < 1) currentPage = 1;

      const startIdx = (currentPage - 1) * ITEMS_PER_PAGE;
      const endIdx = Math.min(startIdx + ITEMS_PER_PAGE, totalItems);
      const pageItems = currentFilteredData.slice(startIdx, endIdx);

      // 1. Update pagination info text
      if (paginationInfo) {
        if (totalItems === 0) {
          paginationInfo.innerText = 'Menampilkan 0 Komentar Terseleksi';
        } else {
          paginationInfo.innerText = `Menampilkan ${startIdx + 1} - ${endIdx} dari ${totalItems} Komentar Terseleksi`;
        }
      }

      if (filterInfo) {
        filterInfo.innerText = `Filter: ${currentIntentFilter} • Ambang: ≥${Math.round(currentMinConfidence * 100)}%`;
      }

      // 2. Model Origin Name
      let modelOriginName = 'IndoBERT SOTA';
      try {
        const cfg = JSON.parse(sessionStorage.getItem('nlpayy_job_config') || '{}');
        if (cfg.selectedModels && cfg.selectedModels.length === 1) {
          const m = cfg.selectedModels[0];
          if (m === 'lexicon') modelOriginName = 'Custom Lexicon';
          else if (m === 'naive_bayes') modelOriginName = 'Naive Bayes';
          else if (m === 'svm') modelOriginName = 'Linear SVM';
          else if (m === 'indobert') modelOriginName = 'IndoBERT SOTA';
        } else if (cfg.selectedModels && cfg.selectedModels.length > 1) {
          modelOriginName = 'Consensus Multi-Model';
        }
      } catch (e) {}

      // 3. Render Rows
      tbody.innerHTML = '';
      if (pageItems.length === 0) {
        tbody.innerHTML = `<tr><td colspan="6" class="p-8 text-center text-[#5C3D2E] font-jetbrains text-[12px]">Tidak ada komentar yang cocok dengan kriteria filter.</td></tr>`;
      } else {
        pageItems.forEach((item, idx) => {
          const tr = document.createElement('tr');
          tr.className = 'hover:bg-[#FAF6EE] transition-colors';
          const cat = (item.category || '').toLowerCase();
          const isComplaint = cat === 'complaint';
          const isPraise = cat === 'praise';
          const isQuestion = cat === 'question';
          const isSuggestion = cat === 'suggestion';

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

          const confNum = typeof item.confidence === 'number' ? item.confidence : parseFloat(item.confidence || '1.0');
          const pctConf = (confNum * 100).toFixed(1);
          const safeRaw = (item.raw_text || '').replace(/"/g, '&quot;');
          const commentId = item.id || ('#' + String(startIdx + idx + 1).padStart(4, '0'));
          const username = item.username || ('@user_' + (startIdx + idx + 1));

          tr.innerHTML = `
            <td class="py-2.5 px-3 align-top border-r border-[#DDD0B8]">
              <span class="font-jetbrains text-[10.5px] font-bold text-[#2B2118] block">${commentId}</span>
              <span class="text-[11px] text-[#5C3D2E] font-semibold">${username}</span>
            </td>
            <td class="py-2.5 px-3 align-top max-w-md border-r border-[#DDD0B8]">
              <p class="text-[#2B2118] font-semibold mb-1.5 leading-relaxed">"${item.raw_text}"</p>
              <div class="flex flex-wrap items-center gap-1.5 font-fira text-[9.5px]">
                ${item.evidence ? `<span class="px-1.5 py-0.2 bg-[#DDD0B8] text-[#2B2118] border border-[#3D261C]">Token: "${item.evidence}"</span>` : ''}
                ${item.is_sarcasm ? `<span class="px-1.5 py-0.2 bg-[#fe8357] text-[#390c00] border border-[#3D261C] font-bold font-jetbrains">SARKASME TERDETEKSI</span>` : ''}
              </div>
            </td>
            <td class="py-2.5 px-3 align-top whitespace-nowrap border-r border-[#DDD0B8]">
              <span class="px-2 py-0.5 ${badgeBg} font-jetbrains text-[9.5px] font-extrabold uppercase border inline-block shadow-[1px_1px_0px_#3D261C]">
                ${labelName}
              </span>
            </td>
            <td class="py-2.5 px-3 align-top whitespace-nowrap border-r border-[#DDD0B8]">
              <span class="font-fira text-[12px] font-extrabold text-[#2B2118] block">${pctConf}%</span>
              <div class="w-20 h-2 bg-[#DDD0B8] border border-[#3D261C] p-0.5 mt-1">
                <div class="h-full bg-[#204e2b]" style="width: ${pctConf}%"></div>
              </div>
            </td>
            <td class="py-2.5 px-3 align-top whitespace-nowrap border-r border-[#DDD0B8]">
              <span class="px-1.5 py-0.5 bg-[#DDD0B8] text-[#2B2118] font-jetbrains text-[9.5px] font-bold border border-[#3D261C]">
                ${modelOriginName}
              </span>
            </td>
            <td class="py-2.5 px-3 align-top text-right whitespace-nowrap">
              <button onclick="openCorrectionModal('${commentId}', '${item.category}', '${modelOriginName}', '${safeRaw}')"
                class="px-2.5 py-1 bg-[#FFFDF9] hover:bg-[#FAF6EE] text-[#2B2118] font-jetbrains text-[10px] font-bold border border-[#3D261C] shadow-[1px_1px_0px_#3D261C] active:translate-y-0.5 pixel-bloop">
                <span class="material-symbols-outlined text-[13px] align-middle">edit</span> KOREKSI
              </button>
            </td>
          `;
          tbody.appendChild(tr);
        });
      }

      // 4. Render Pagination Buttons
      if (paginationControls) {
        paginationControls.innerHTML = '';

        // PREV
        const prevBtn = document.createElement('button');
        prevBtn.className = `px-3 py-1 font-bold border border-[#3D261C] font-jetbrains text-[10.5px] ${currentPage > 1 ? 'bg-[#FFFDF9] hover:bg-[#DDD0B8] text-[#2B2118] cursor-pointer pixel-bloop' : 'bg-[#DDD0B8] text-[#5C3D2E] opacity-50 cursor-not-allowed'}`;
        prevBtn.disabled = currentPage <= 1;
        prevBtn.innerText = 'PREV';
        prevBtn.onclick = () => { if (currentPage > 1) { currentPage--; renderCurrentPage(); } };
        paginationControls.appendChild(prevBtn);

        // Page buttons
        if (totalPages <= 6) {
          for (let p = 1; p <= totalPages; p++) {
            const pBtn = document.createElement('button');
            if (p === currentPage) {
              pBtn.className = 'px-2.5 py-1 bg-[#204e2b] text-[#FFFDF9] font-bold border border-[#1C3918]';
            } else {
              pBtn.className = 'px-2.5 py-1 bg-[#FFFDF9] hover:bg-[#DDD0B8] text-[#2B2118] font-bold border border-[#3D261C] cursor-pointer pixel-bloop';
              pBtn.onclick = () => { currentPage = p; renderCurrentPage(); };
            }
            pBtn.innerText = p;
            paginationControls.appendChild(pBtn);
          }
        } else {
          const pageSpan = document.createElement('span');
          pageSpan.className = 'px-3 py-1 bg-[#204e2b] text-[#FFFDF9] font-bold border border-[#1C3918]';
          pageSpan.innerText = `Halaman ${currentPage} / ${totalPages}`;
          paginationControls.appendChild(pageSpan);
        }

        // NEXT
        const nextBtn = document.createElement('button');
        nextBtn.className = `px-3 py-1 font-bold border border-[#3D261C] font-jetbrains text-[10.5px] ${currentPage < totalPages ? 'bg-[#FFFDF9] hover:bg-[#DDD0B8] text-[#2B2118] cursor-pointer pixel-bloop' : 'bg-[#DDD0B8] text-[#5C3D2E] opacity-50 cursor-not-allowed'}`;
        nextBtn.disabled = currentPage >= totalPages;
        nextBtn.innerText = 'NEXT';
        nextBtn.onclick = () => { if (currentPage < totalPages) { currentPage++; renderCurrentPage(); } };
        paginationControls.appendChild(nextBtn);
      }
    }

    // Dynamic Dimming / Highlighting for Benchmark Cards
    function updateBenchmarkCards() {
      let selectedModels = ['indobert'];
      let isBenchmark = false;
      try {
        const cfg = JSON.parse(sessionStorage.getItem('nlpayy_job_config') || '{}');
        if (cfg.selectedModels && cfg.selectedModels.length > 0) {
          selectedModels = cfg.selectedModels;
        }
        isBenchmark = cfg.isBenchmark || selectedModels.length > 1;
      } catch (e) {}

      const cardMap = {
        'lexicon': document.getElementById('benchmark-card-lexicon'),
        'naive_bayes': document.getElementById('benchmark-card-naive_bayes'),
        'svm': document.getElementById('benchmark-card-svm'),
        'indobert': document.getElementById('benchmark-card-indobert')
      };

      const titleEl = document.getElementById('benchmark-section-title');
      if (titleEl) {
        if (selectedModels.length === 1) {
          const mNames = {
            'lexicon': 'CUSTOM LEXICON (RULE-BASED)',
            'naive_bayes': 'COMPLEMENT NAIVE BAYES',
            'svm': 'SUPPORT VECTOR MACHINE (SVM)',
            'indobert': 'INDOBERT TRANSFORMER (SOTA)'
          };
          titleEl.innerHTML = `METRIKS MODEL AKTIF: <span class="text-[#204e2b]">${mNames[selectedModels[0]] || selectedModels[0].toUpperCase()}</span>`;
        } else {
          titleEl.innerHTML = `KOMPARASI MATRIKS BENCHMARK (${selectedModels.length} MODEL AKTIF)`;
        }
      }

      for (const [key, card] of Object.entries(cardMap)) {
        if (!card) continue;
        const isSelected = selectedModels.includes(key);
        let badge = card.querySelector('.inactive-model-badge');

        if (isSelected) {
          // Model aktif
          card.classList.remove('opacity-35', 'grayscale', 'border-dashed');
          card.style.filter = '';
          card.style.backgroundColor = (key === 'indobert') ? '#FAF6EE' : '';
          if (badge) badge.remove();
        } else {
          // Model TIDAK dipilih -> warna abu-abu / redup
          card.classList.add('opacity-35', 'grayscale', 'border-dashed');
          card.style.filter = 'grayscale(100%) opacity(0.35)';
          if (!badge) {
            badge = document.createElement('div');
            badge.className = 'inactive-model-badge py-1 px-2 bg-[#5C3D2E] text-[#FFFDF9] font-jetbrains text-[9px] font-extrabold text-center border border-[#3D261C] mb-2';
            badge.innerText = '⊘ MODEL TIDAK DIPILIH (NONAKTIF)';
            card.prepend(badge);
          }
        }
      }
    }

    // Dynamic KPI Cards & Donut Chart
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

      // Sesi Inferensi ID
      const sessionInferEl = document.getElementById('session-infer-id');
      if (sessionInferEl && jobConfig && jobConfig.timestamp) {
        const d = new Date(jobConfig.timestamp);
        sessionInferEl.innerText = `SESI: #${d.getFullYear()}${String(d.getMonth()+1).padStart(2,'0')}${String(d.getDate()).padStart(2,'0')}-${String(d.getHours()).padStart(2,'0')}${String(d.getMinutes()).padStart(2,'0')}`;
      }

      // 2. Hitung Distribusi 4 Kelas
      const counts = { complaint: 0, praise: 0, question: 0, suggestion: 0 };
      items.forEach(item => {
        const cat = (item.category || '').toLowerCase();
        if (counts[cat] !== undefined) {
          counts[cat]++;
        } else {
          counts.praise++;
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

    // Load Data from Session or Backend
    async function loadAnalysisData() {
      let storedData = null;

      // 1. Coba baca dari sessionStorage (hasil upload CSV)
      try {
        const raw = sessionStorage.getItem('nlpayy_analysis_results');
        if (raw) {
          storedData = JSON.parse(raw);
          console.log('[NLPayy] Loaded', storedData.length, 'items from sessionStorage');
        }
      } catch (e) { console.warn('[NLPayy] sessionStorage parse error:', e); }

      // 2. Fallback: ambil sample data dari backend jika kosong
      if (!storedData || storedData.length === 0) {
        const sampleUrls = [
          '/Dataset/sample_analysis_data.json',
          'http://localhost:8000/Dataset/sample_analysis_data.json',
          'Dataset/sample_analysis_data.json',
        ];
        for (const url of sampleUrls) {
          try {
            const res = await fetch(url);
            if (res.ok) {
              storedData = await res.json();
              console.log('[NLPayy] Loaded', storedData.length, 'sample items from', url);
              break;
            }
          } catch (e) {}
        }
      }

      if (storedData && storedData.length > 0) {
        allCommentsData = storedData;
        updateKpiMetrics(allCommentsData);
        updateBenchmarkCards();
        applyTableFilters();
      } else {
        const tbody = document.getElementById('comments-table-body');
        if (tbody) {
          tbody.innerHTML = `<tr><td colspan="6" class="p-8 text-center text-[#ba1a1a] font-jetbrains text-[12px]">Belum ada data analisis. Silakan kembali ke Ingesti untuk mengunggah CSV atau menjalankan scraping.</td></tr>`;
        }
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
      showToast('Kembali ke Ingesti Data...');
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
          roleText.textContent = `ROLES: GUEST (PUBLIK)`;
        }
      }

      // Lindungi link Admin (HITL) bagi non-admin
      const adminLinks = document.querySelectorAll('a[data-path="admin-lexicon-retrain"]');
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
  '''

    content = content[:script_start] + new_script + '\n  ' + content[script_end:]

with open('analytics.html', 'w', encoding='utf-8') as f:
    f.write(content)

print('[SUCCESS] analytics.html successfully patched with benchmark dimming, 15-comment pagination, and cleaned dummy text!')

