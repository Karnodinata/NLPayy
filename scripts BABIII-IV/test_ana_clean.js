
    let allCommentsData = [];
    let filteredComments = [];
    let currentIntentFilter = 'COMPLAINT';
    let currentSearchTerm = '';
    let currentMinConfidence = 0.50;
    let currentPage = 1;
    const pageSize = 15;
    let activeCommentForCorrection = null;

    // Toast helper
    function showToast(message) {
      const toast = document.getElementById('toast-notif');
      const text = document.getElementById('toast-text');
      if (toast && text) {
        text.innerText = message;
        toast.classList.remove('hidden');
        toast.classList.add('flex');
        setTimeout(() => {
          toast.classList.add('hidden');
          toast.classList.remove('flex');
        }, 3000);
      }
    }

    // Role & Session management
    function initUserRoleSession() {
      const role = sessionStorage.getItem('nlpayy_role') || 'guest';
      const userBadge = document.getElementById('userRoleBadge');
      const roleText = document.getElementById('roleText');
      if (role === 'admin') {
        if (userBadge) userBadge.className = 'flex items-center px-3 py-1.5 bg-[#204e2b] text-[#FFFDF9] border-2 border-[#1C3918] font-jetbrains text-[10.5px] font-extrabold shadow-[2px_2px_0px_#1C3918]';
        if (roleText) roleText.innerText = 'ROLES: ADMIN ANALYST';
      } else {
        if (userBadge) userBadge.className = 'flex items-center px-3 py-1.5 bg-[#8C5835] text-[#FFFDF9] border-2 border-[#3D261C] font-jetbrains text-[10.5px] font-extrabold shadow-[2px_2px_0px_#3D261C]';
        if (roleText) roleText.innerText = 'ROLES: GUEST (PUBLIK)';
      }
    }

    // Modal Interaction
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

      let feedbackQueue = [];
      try {
        feedbackQueue = JSON.parse(sessionStorage.getItem('nlpayy_feedback_queue') || '[]');
      } catch (e) { feedbackQueue = []; }
      feedbackQueue.unshift(correctionPayload);
      sessionStorage.setItem('nlpayy_feedback_queue', JSON.stringify(feedbackQueue));

      try {
        fetch('http://localhost:8000/api/feedback', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(correctionPayload)
        }).catch(() => {});
      } catch (e) {}

      if (activeCommentForCorrection) {
        const item = allCommentsData.find(c => c.id === activeCommentForCorrection.id);
        if (item) {
          item.category = targetIntent;
          item.confidence = 1.0;
          item.model = 'HITL (Koreksi Manusia)';
        }
      }

      closeCorrectionModal();
      showToast('Koreksi HITL berhasil disimpan ke antrean verifikasi!');
      updateKpiMetrics(allCommentsData);
      applyTableFilters();
    }

    // Filter Functions
    function filterIntent(intent) {
      currentIntentFilter = intent;
      const buttons = document.querySelectorAll('.intent-filter-btn');
      buttons.forEach(btn => {
        const txt = btn.innerText.toUpperCase();
        if ((intent === 'ALL' && txt.includes('SEMUA')) || txt.includes(intent)) {
          btn.className = 'intent-filter-btn px-2.5 py-1 bg-[#BA1A1A] text-[#FFFDF9] font-jetbrains text-[10.5px] font-bold border border-[#3D261C] shadow-[1px_1px_0px_#3D261C]';
        } else {
          btn.className = 'intent-filter-btn px-2.5 py-1 bg-[#FFFDF9] text-[#2B2118] font-jetbrains text-[10.5px] font-bold border border-[#3D261C] shadow-[1px_1px_0px_#3D261C]';
        }
      });
      applyTableFilters();
    }

    function applyTableFilters() {
      filteredComments = allCommentsData.filter(item => {
        const cat = (item.category || '').toUpperCase();
        const conf = typeof item.confidence === 'number' ? item.confidence : parseFloat(item.confidence || '0');
        const text = (item.raw_text || item.text || item.komentar || '').toLowerCase();
        const user = (item.username || item.author || '').toLowerCase();

        // Intent filter
        if (currentIntentFilter !== 'ALL' && cat !== currentIntentFilter) {
          return false;
        }

        // Confidence threshold
        if (conf < currentMinConfidence && conf <= 1.0) {
          return false;
        }

        // Search term
        if (currentSearchTerm) {
          const matchText = text.includes(currentSearchTerm);
          const matchUser = user.includes(currentSearchTerm);
          if (!matchText && !matchUser) return false;
        }

        return true;
      });

      currentPage = 1;
      renderCurrentPage();
    }

    // Render Table Page
    function renderCurrentPage() {
      const tbody = document.getElementById('comments-table-body');
      const info = document.getElementById('pagination-info');
      const controls = document.getElementById('pagination-controls');

      if (!tbody) return;

      if (filteredComments.length === 0) {
        tbody.innerHTML = `
          <tr>
            <td colspan="6" class="p-8 text-center text-[#5C3D2E] font-jetbrains text-[12px]">
              <span class="material-symbols-outlined text-[28px] block mb-1 text-[#8C5835]">search_off</span>
              Tidak ada komentar yang cocok dengan filter aktif.
            </td>
          </tr>
        `;
        if (info) info.innerText = 'Menampilkan 0 - 0 dari 0 data';
        if (controls) controls.innerHTML = '';
        return;
      }

      const total = filteredComments.length;
      const totalPages = Math.ceil(total / pageSize);
      if (currentPage > totalPages) currentPage = totalPages;
      if (currentPage < 1) currentPage = 1;

      const startIdx = (currentPage - 1) * pageSize;
      const endIdx = Math.min(startIdx + pageSize, total);
      const pageData = filteredComments.slice(startIdx, endIdx);

      if (info) {
        info.innerText = `Menampilkan ${startIdx + 1} - ${endIdx} dari ${total.toLocaleString('id-ID')} data`;
      }

      tbody.innerHTML = pageData.map((item, idx) => {
        const id = item.id || `#${String(startIdx + idx + 1).padStart(4, '0')}`;
        const user = item.username || item.author || `@user_${startIdx + idx + 1}`;
        const rawText = item.raw_text || item.text || item.komentar || '-';
        const cat = (item.category || 'COMPLAINT').toUpperCase();
        
        let catBadge = '';
        if (cat === 'COMPLAINT') {
          catBadge = '<span class="px-2 py-0.5 bg-[#BA1A1A] text-[#FFFDF9] font-bold border border-[#3D261C] text-[9.5px]">COMPLAINT</span>';
        } else if (cat === 'PRAISE') {
          catBadge = '<span class="px-2 py-0.5 bg-[#204e2b] text-[#FFFDF9] font-bold border border-[#1C3918] text-[9.5px]">PRAISE</span>';
        } else if (cat === 'QUESTION') {
          catBadge = '<span class="px-2 py-0.5 bg-[#006699] text-[#FFFDF9] font-bold border border-[#3D261C] text-[9.5px]">QUESTION</span>';
        } else {
          catBadge = '<span class="px-2 py-0.5 bg-[#D97706] text-[#FFFDF9] font-bold border border-[#3D261C] text-[9.5px]">SUGGESTION</span>';
        }

        const conf = typeof item.confidence === 'number' 
          ? (item.confidence <= 1.0 ? (item.confidence * 100).toFixed(1) : item.confidence.toFixed(1)) + '%'
          : (parseFloat(item.confidence || '0') <= 1.0 ? (parseFloat(item.confidence || '0') * 100).toFixed(1) : parseFloat(item.confidence || '0').toFixed(1)) + '%';

        const model = item.model || 'IndoBERT (Fine-Tuned)';

        return `
          <tr class="hover:bg-[#FAF6EE] transition-colors">
            <td class="py-2.5 px-3 border-r border-[#3D261C]/20 font-jetbrains">
              <span class="font-bold text-[#204e2b]">${id}</span><br/>
              <span class="text-[#5C3D2E] text-[10px]">${user}</span>
            </td>
            <td class="py-2.5 px-3 border-r border-[#3D261C]/20 text-[#2B2118] leading-tight max-w-md">
              "${rawText.replace(/"/g, '&quot;')}"
            </td>
            <td class="py-2.5 px-3 border-r border-[#3D261C]/20 text-center">
              ${catBadge}
            </td>
            <td class="py-2.5 px-3 border-r border-[#3D261C]/20 text-center font-bold text-[#2B2118]">
              ${conf}
            </td>
            <td class="py-2.5 px-3 border-r border-[#3D261C]/20 text-center text-[10px] text-[#5C3D2E]">
              ${model}
            </td>
            <td class="py-2.5 px-3 text-center">
              <button onclick="openCorrectionModal('${id}', '${cat}', '${model}', \`${rawText.replace(/`/g, '\`').replace(/"/g, '&quot;')}\`)"
                class="px-2 py-1 bg-[#FFFDF9] hover:bg-[#FAF5EA] border border-[#3D261C] font-jetbrains text-[9.5px] font-bold text-[#BA1A1A] shadow-[1px_1px_0px_#3D261C] flex items-center gap-1 mx-auto">
                <span class="material-symbols-outlined text-[13px]">edit_note</span> KOREKSI
              </button>
            </td>
          </tr>
        `;
      }).join('');

      // Build Pagination Buttons
      if (controls) {
        let btns = '';
        // Prev button
        btns += `
          <button onclick="changePage(${currentPage - 1})" ${currentPage === 1 ? 'disabled class="px-2 py-1 bg-[#DDD0B8] text-[#8C5835] border border-[#3D261C]/40 font-jetbrains text-[10px] cursor-not-allowed"' : 'class="pixel-btn-secondary px-2 py-1 font-jetbrains text-[10px] font-bold"'}>
            &laquo; PREV
          </button>
        `;

        // Number pills (show max 5)
        let startP = Math.max(1, currentPage - 2);
        let endP = Math.min(totalPages, startP + 4);
        if (endP - startP < 4) startP = Math.max(1, endP - 4);

        for (let p = startP; p <= endP; p++) {
          if (p === currentPage) {
            btns += `<button class="px-2.5 py-1 bg-[#204e2b] text-[#FFFDF9] font-jetbrains text-[10px] font-bold border border-[#1C3918] shadow-[1px_1px_0px_#1C3918]">${p}</button>`;
          } else {
            btns += `<button onclick="changePage(${p})" class="pixel-btn-secondary px-2.5 py-1 font-jetbrains text-[10px] font-bold">${p}</button>`;
          }
        }

        // Next button
        btns += `
          <button onclick="changePage(${currentPage + 1})" ${currentPage === totalPages ? 'disabled class="px-2 py-1 bg-[#DDD0B8] text-[#8C5835] border border-[#3D261C]/40 font-jetbrains text-[10px] cursor-not-allowed"' : 'class="pixel-btn-secondary px-2 py-1 font-jetbrains text-[10px] font-bold"'}>
            NEXT &raquo;
          </button>
        `;
        controls.innerHTML = btns;
      }
    }

    function changePage(p) {
      currentPage = p;
      renderCurrentPage();
    }

    // Update KPI & SVG Donut Chart
    function updateKpiMetrics(items) {
      if (!items || items.length === 0) return;
      const total = items.length;

      const counts = { complaint: 0, praise: 0, question: 0, suggestion: 0 };
      items.forEach(it => {
        const c = (it.category || '').toLowerCase();
        if (counts[c] !== undefined) counts[c]++;
      });

      // Update Top Badge
      const korpusBadge = document.getElementById('kpi-korpus-total');
      if (korpusBadge) korpusBadge.innerText = `KORPUS: ${total.toLocaleString('id-ID')} KOMENTAR MASUK`;

      // Update KPI Cards
      ['complaint', 'praise', 'question', 'suggestion'].forEach(cat => {
        const countEl = document.getElementById(`kpi-count-${cat}`);
        const pctEl = document.getElementById(`kpi-pct-${cat}`);
        const cnt = counts[cat] || 0;
        const pct = total > 0 ? ((cnt / total) * 100).toFixed(1) : '0.0';
        if (countEl) countEl.innerText = cnt.toLocaleString('id-ID');
        if (pctEl) pctEl.innerText = `${pct}%`;

        // Update Legend
        const legEl = document.getElementById(`legend-${cat}-stat`);
        if (legEl) legEl.innerText = `${cnt.toLocaleString('id-ID')} (${pct}%)`;
      });

      // Donut Center Total & Badge
      const donutBadge = document.getElementById('donut-total-badge');
      if (donutBadge) donutBadge.innerText = `N=${total.toLocaleString('id-ID')}`;
      const centerTotal = document.getElementById('donut-center-total');
      if (centerTotal) centerTotal.innerText = total.toLocaleString('id-ID');

      // SVG Donut Dasharrays (circumference = 100 on r=15.9155)
      const pComp = (counts.complaint / total) * 100;
      const pPraise = (counts.praise / total) * 100;
      const pQuest = (counts.question / total) * 100;
      const pSugg = (counts.suggestion / total) * 100;

      const segComp = document.getElementById('donut-segment-complaint');
      const segPraise = document.getElementById('donut-segment-praise');
      const segQuest = document.getElementById('donut-segment-question');
      const segSugg = document.getElementById('donut-segment-suggestion');

      if (segComp) {
        segComp.setAttribute('stroke-dasharray', `${pComp} ${100 - pComp}`);
        segComp.setAttribute('stroke-dashoffset', '0');
      }
      if (segPraise) {
        segPraise.setAttribute('stroke-dasharray', `${pPraise} ${100 - pPraise}`);
        segPraise.setAttribute('stroke-dashoffset', `-${pComp}`);
      }
      if (segQuest) {
        segQuest.setAttribute('stroke-dasharray', `${pQuest} ${100 - pQuest}`);
        segQuest.setAttribute('stroke-dashoffset', `-${pComp + pPraise}`);
      }
      if (segSugg) {
        segSugg.setAttribute('stroke-dasharray', `${pSugg} ${100 - pSugg}`);
        segSugg.setAttribute('stroke-dashoffset', `-${pComp + pPraise + pQuest}`);
      }
    }

    // Load Data
    async function loadAnalysisData() {
      let data = null;
      try {
        const stored = sessionStorage.getItem('nlpayy_analysis_results');
        if (stored) data = JSON.parse(stored);
      } catch (e) {}

      // Fallback: Fetch sample analysis data
      if (!data || data.length === 0) {
        try {
          const res = await fetch('Dataset/sample_analysis_data.json');
          if (res.ok) data = await res.json();
        } catch (err) {}
      }

      if (data && data.length > 0) {
        allCommentsData = data;
        updateKpiMetrics(allCommentsData);
        applyTableFilters();
      } else {
        const tbody = document.getElementById('comments-table-body');
        if (tbody) {
          tbody.innerHTML = `
            <tr>
              <td colspan="6" class="p-8 text-center text-[#5C3D2E] font-jetbrains text-[12px]">
                <span class="material-symbols-outlined text-[28px] block mb-1 text-[#8C5835]">hourglass_empty</span>
                Belum ada data analisis aktif.<br/>Silakan kembali ke <a href="ingestion.html" class="text-[#204e2b] underline font-bold">Halaman Ingesti</a> untuk memproses URL YouTube atau file CSV.
              </td>
            </tr>
          `;
        }
      }
    }

    // Word Style Printable Document Generator (FR-14 / UC-06)
    function generateWordStylePrintDocument() {
      const container = document.getElementById('print-document-word-view');
      if (!container) return;

      const now = new Date();
      const dateStr = now.toLocaleDateString('id-ID', { year: 'numeric', month: 'long', day: 'numeric', hour: '2-digit', minute: '2-digit' }) + ' WIB';
      const total = allCommentsData.length;

      let commentRowsHtml = allCommentsData.map((item, index) => {
        const cat = (item.category || '').toUpperCase();
        const conf = typeof item.confidence === 'number'
          ? (item.confidence <= 1 ? (item.confidence * 100).toFixed(1) : item.confidence.toFixed(1)) + '%'
          : '-';
        const safeText = (item.raw_text || '').replace(/</g, '&lt;').replace(/>/g, '&gt;');
        const safeUser = (item.username || '@user').replace(/</g, '&lt;').replace(/>/g, '&gt;');
        const safeId = item.id || '#' + String(index + 1).padStart(4, '0');

        return `
          <tr>
            <td style="text-align: center; width: 35px;">${index + 1}</td>
            <td style="width: 120px;"><strong>${safeId}</strong><br><span style="color: #4b5563; font-size: 8pt;">${safeUser}</span></td>
            <td style="line-height: 1.35;">${safeText}</td>
            <td style="width: 125px; font-weight: bold; text-align: center;">${cat}</td>
            <td style="width: 75px; text-align: center; font-weight: bold;">${conf}</td>
          </tr>
        `;
      }).join('');

      container.innerHTML = `
        <div style="border-bottom: 2.5px solid #000; padding-bottom: 8px; margin-bottom: 16px;">
          <h1 style="font-size: 13pt; font-weight: bold; margin: 0 0 3px 0; text-transform: uppercase;">
            LAPORAN HASIL ANALISIS SENTIMEN &amp; INTENT KOMENTAR PUBLIK
          </h1>
          <h2 style="font-size: 10.5pt; font-weight: bold; margin: 0 0 2px 0; color: #1f2937;">
            MULTI-DOMAIN SOCIAL MEDIA • MULTI-MODEL NLP BENCHMARK
          </h2>
          <div style="font-size: 8.5pt; color: #4b5563;">
            Platform AI: NLPayy AI Engine • Penelitian Tugas Akhir S1 Teknik Informatika
          </div>
          <div style="font-size: 8.5pt; color: #374151; margin-top: 4px;">
            <strong>TANGGAL CETAK:</strong> ${dateStr} • <strong>TOTAL KORPUS:</strong> ${total.toLocaleString('id-ID')} Komentar
          </div>
        </div>

        <h3 style="font-size: 10pt; font-weight: bold; margin: 15px 0 6px 0; border-bottom: 1.5px solid #374151; padding-bottom: 3px;">
          BAGIAN I. MATRIKS EVALUASI BENCHMARK 4 MODEL (GOLD TEST SPLIT)
        </h3>
        <table style="width: 100%; font-size: 8.5pt;">
          <thead>
            <tr>
              <th style="width: 30px; text-align: center;">NO</th>
              <th>MODEL ALGORITMA</th>
              <th>PARADIGMA</th>
              <th style="text-align: center;">AKURASI</th>
              <th style="text-align: center;">AVG CONF</th>
              <th style="text-align: center;">LATENSI</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td style="text-align: center;">1</td>
              <td><strong>Custom Lexicon Engine</strong></td>
              <td>Heuristik Berbasis Aturan &amp; Valensi</td>
              <td style="text-align: center;">84.25%</td>
              <td style="text-align: center;">60.50%</td>
              <td style="text-align: center;">0.99 ms</td>
            </tr>
            <tr>
              <td style="text-align: center;">2</td>
              <td><strong>Complement Naive Bayes</strong></td>
              <td>Bayesian Probabilistik + TF-IDF</td>
              <td style="text-align: center;">80.56%</td>
              <td style="text-align: center;">90.95%</td>
              <td style="text-align: center;">8.31 ms</td>
            </tr>
            <tr>
              <td style="text-align: center;">3</td>
              <td><strong>Support Vector Machine (LinearSVC)</strong></td>
              <td>Margin-Based Hyperplane (Calibrated)</td>
              <td style="text-align: center;">87.72%</td>
              <td style="text-align: center;">83.53%</td>
              <td style="text-align: center;">10.47 ms</td>
            </tr>
            <tr style="background-color: #f0fdf4;">
              <td style="text-align: center;">4</td>
              <td><strong>IndoBERT Transformer (SOTA)</strong></td>
              <td>Deep Contextual Self-Attention</td>
              <td style="text-align: center; font-weight: bold; color: #166534;">94.60%</td>
              <td style="text-align: center; font-weight: bold; color: #166534;">98.81%</td>
              <td style="text-align: center;">42.0 ms</td>
            </tr>
          </tbody>
        </table>

        <h3 style="font-size: 10pt; font-weight: bold; margin: 20px 0 6px 0; border-bottom: 1.5px solid #374151; padding-bottom: 3px;">
          BAGIAN II. LAMPIRAN SELURUH DATA KOMENTAR &amp; PREDIKSI
        </h3>
        <table style="width: 100%; font-size: 8.5pt;">
          <thead>
            <tr>
              <th style="width: 35px; text-align: center;">NO</th>
              <th style="width: 120px;">ID &amp; PENGGUNA</th>
              <th>TEKS KOMENTAR ASLI (RAW TEXT)</th>
              <th style="width: 125px; text-align: center;">PREDIKSI INTENT</th>
              <th style="width: 75px; text-align: center;">KEYAKINAN</th>
            </tr>
          </thead>
          <tbody>
            ${commentRowsHtml}
          </tbody>
        </table>
      `;
    }

    // Event Listeners on DOM Load
    document.addEventListener('DOMContentLoaded', () => {
      initUserRoleSession();
      loadAnalysisData();

      // Search input
      const searchInput = document.getElementById('table-search-input');
      if (searchInput) {
        searchInput.addEventListener('input', (e) => {
          currentSearchTerm = e.target.value.toLowerCase().trim();
          applyTableFilters();
        });
      }

      // Confidence slider
      const confSlider = document.getElementById('confidence-range');
      const confVal = document.getElementById('confidence-val');
      if (confSlider && confVal) {
        confSlider.addEventListener('input', (e) => {
          const val = parseInt(e.target.value);
          confVal.innerText = `≥${val}%`;
          currentMinConfidence = val / 100.0;
          applyTableFilters();
        });
      }

      // PDF Export
      const btnExport = document.getElementById('btn-export-pdf');
      if (btnExport) {
        btnExport.addEventListener('click', () => {
          showToast('Menyusun dokumen laporan resmi skripsi format A4...');
          generateWordStylePrintDocument();
          setTimeout(() => {
            window.print();
          }, 350);
        });
      }
    });
  