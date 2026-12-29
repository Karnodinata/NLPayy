import re
import sys

def patch_analytics():
    with open('analytics.html', 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Insert Model Switcher Control Bar above table-filter-bar if not already present
    if 'id="model-switcher-bar"' not in html:
        target = '<div id="table-filter-bar"'
        switcher_bar = '''<!-- Model Switcher Control Bar (Pilihan Model Analisis Dinamis) -->
        <div id="model-switcher-bar" class="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3 bg-[#EAE0D0] p-3 border-2 border-[#3D261C] shadow-[2px_2px_0px_#3D261C] mb-2">
          <div class="flex flex-wrap items-center gap-2.5">
            <span class="material-symbols-outlined text-[#204e2b] text-[20px]">psychology</span>
            <span class="font-jetbrains text-[11px] font-extrabold uppercase text-[#2B2118]">TAMPILKAN HASIL MODEL:</span>
            <div class="relative">
              <select id="model-view-selector" onchange="switchModelView(this.value)"
                class="bg-[#FFFDF9] border-2 border-[#3D261C] px-3 py-1.5 font-jetbrains text-[11px] font-extrabold text-[#204e2b] outline-none cursor-pointer shadow-[1.5px_1.5px_0px_#3D261C] hover:bg-[#FAF6EE] transition-colors">
                <option value="indobert">IndoBERT Transformer (94.6% SOTA)</option>
                <option value="svm">Support Vector Machine (87.7%)</option>
                <option value="naive_bayes">Complement Naive Bayes (80.6%)</option>
                <option value="lexicon">Custom Lexicon (84.3%)</option>
              </select>
            </div>
            <span id="model-view-badge" class="font-jetbrains text-[9.5px] px-2 py-0.5 border border-[#3D261C] bg-[#204e2b] text-[#FFFDF9] font-bold">
              AKTIF
            </span>
          </div>
          <div class="font-fira text-[10.5px] text-[#5C3D2E] flex items-center gap-1.5">
            <span class="inline-block w-2 h-2 rounded-full bg-[#204e2b] animate-pulse"></span>
            <span id="model-view-caption">Seluruh metrik KPI, distribusi grafik donut, dan label tabel dihitung dari model ini.</span>
          </div>
        </div>
        <div id="table-filter-bar"'''
        if target in html:
            html = html.replace(target, switcher_bar, 1)
            print("[✓] Model Switcher Bar inserted")
        else:
            print("[!] Could not find target for Model Switcher Bar")
            return False

    # 2. Add currentActiveModel, MODEL_META, initModelSwitcher, switchModelView, highlightBenchmarkCard
    script_hook = "let allCommentsData = [];"
    if script_hook in html and "let currentActiveModel" not in html:
        state_code = '''let allCommentsData = [];
    let currentActiveModel = 'indobert';
    const MODEL_META = {
      'indobert': { label: 'IndoBERT Transformer (94.6% SOTA)', short: 'IndoBERT' },
      'svm': { label: 'Support Vector Machine (87.7%)', short: 'Linear SVM' },
      'naive_bayes': { label: 'Complement Naive Bayes (80.6%)', short: 'Naive Bayes' },
      'lexicon': { label: 'Custom Lexicon Engine (84.3%)', short: 'Lexicon' }
    };

    function initModelSwitcher() {
      let modelsUsed = [];
      try {
        modelsUsed = JSON.parse(sessionStorage.getItem('nlpayy_models_used') || '[]');
      } catch(e) {}

      if (!modelsUsed || modelsUsed.length === 0) {
        try {
          const cfg = JSON.parse(sessionStorage.getItem('nlpayy_job_config') || '{}');
          modelsUsed = cfg.selectedModels || [];
        } catch(e) {}
      }

      if ((!modelsUsed || modelsUsed.length === 0) && allCommentsData.length > 0 && allCommentsData[0].predictions) {
        modelsUsed = Object.keys(allCommentsData[0].predictions);
      }

      if (!modelsUsed || modelsUsed.length === 0) {
        modelsUsed = ['indobert'];
      }

      const normList = [];
      modelsUsed.forEach(m => {
        const mc = m.toLowerCase();
        let k = mc;
        if (mc.includes('bert')) k = 'indobert';
        else if (mc.includes('svm') || mc.includes('linear')) k = 'svm';
        else if (mc.includes('bayes') || mc.includes('nb')) k = 'naive_bayes';
        else if (mc.includes('lexicon') || mc.includes('rule')) k = 'lexicon';
        if (!normList.includes(k)) normList.push(k);
      });

      const selector = document.getElementById('model-view-selector');
      if (selector) {
        selector.innerHTML = '';
        normList.forEach(k => {
          const opt = document.createElement('option');
          opt.value = k;
          const meta = MODEL_META[k] || { label: k.toUpperCase() };
          opt.innerText = meta.label;
          selector.appendChild(opt);
        });

        let savedActive = sessionStorage.getItem('nlpayy_active_model');
        if (!savedActive || !normList.includes(savedActive)) {
          savedActive = normList.includes('indobert') ? 'indobert' : normList[0];
        }
        selector.value = savedActive;
        currentActiveModel = savedActive;
      }

      switchModelView(currentActiveModel, false);
    }

    function switchModelView(modelKey, shouldResetFilter = true) {
      currentActiveModel = modelKey;
      sessionStorage.setItem('nlpayy_active_model', modelKey);

      allCommentsData.forEach(item => {
        if (item.predictions && item.predictions[modelKey]) {
          const p = item.predictions[modelKey];
          item.category = p.category;
          item.confidence = p.confidence;
          if (p.probabilities) item.probabilities = p.probabilities;
          item.model = p.model || (MODEL_META[modelKey] ? MODEL_META[modelKey].short : modelKey);
          item.evidence = p.evidence || '';
          item.is_sarcasm = p.is_sarcasm || false;
          if (p.clean_text) item.clean_text = p.clean_text;
        }
      });

      const selector = document.getElementById('model-view-selector');
      if (selector && selector.value !== modelKey) selector.value = modelKey;

      const meta = MODEL_META[modelKey] || { label: modelKey.toUpperCase(), short: modelKey };
      const captionEl = document.getElementById('model-view-caption');
      if (captionEl) {
        captionEl.innerHTML = `Menampilkan analisis <strong>${allCommentsData.length.toLocaleString()} komentar</strong> berdasar model <strong>${meta.short}</strong>.`;
      }

      highlightBenchmarkCard(modelKey);
      updateKpiMetrics(allCommentsData);
      applyTableFilters(shouldResetFilter);
    }

    function highlightBenchmarkCard(activeKey) {
      const cardMap = {
        'lexicon': document.getElementById('benchmark-card-lexicon'),
        'naive_bayes': document.getElementById('benchmark-card-naive_bayes'),
        'svm': document.getElementById('benchmark-card-svm'),
        'indobert': document.getElementById('benchmark-card-indobert')
      };

      for (const [key, card] of Object.entries(cardMap)) {
        if (!card) continue;
        const activeMarker = card.querySelector('.active-table-model-marker');
        if (key === activeKey) {
          card.classList.add('ring-2', 'ring-[#204e2b]', 'ring-offset-2');
          if (!activeMarker) {
            const m = document.createElement('div');
            m.className = 'active-table-model-marker py-0.5 px-2 bg-[#204e2b] text-[#FFFDF9] font-jetbrains text-[9px] font-extrabold text-center border border-[#1C3918] mb-2';
            m.innerText = '★ DITAMPILKAN DI TABEL & GRAFIK';
            card.prepend(m);
          }
        } else {
          card.classList.remove('ring-2', 'ring-[#204e2b]', 'ring-offset-2');
          if (activeMarker) activeMarker.remove();
        }
      }
    }'''
        html = html.replace(script_hook, state_code, 1)
        print("[✓] Model Switcher JS logic inserted")

    # 3. Update loadAnalysisData to call initModelSwitcher
    target_load = '''      if (storedData && storedData.length > 0) {
        allCommentsData = storedData;
        updateKpiMetrics(allCommentsData);
        updateBenchmarkCards();
        applyTableFilters();
      }'''
    replacement_load = '''      if (storedData && storedData.length > 0) {
        allCommentsData = storedData;
        updateBenchmarkCards();
        initModelSwitcher();
      }'''
    if target_load in html:
        html = html.replace(target_load, replacement_load, 1)
        print("[✓] loadAnalysisData updated to trigger initModelSwitcher")

    # 4. In renderCurrentPage, ensure item.model is used in column 5
    old_col5 = '<span class="px-1.5 py-0.5 bg-[#DDD0B8] text-[#2B2118] font-jetbrains text-[9.5px] font-bold border border-[#3D261C]">\n                ${modelOriginName}\n              </span>'
    new_col5 = '<span class="px-1.5 py-0.5 bg-[#DDD0B8] text-[#2B2118] font-jetbrains text-[9.5px] font-bold border border-[#3D261C]">\n                ${item.model || modelOriginName}\n              </span>'
    if old_col5 in html:
        html = html.replace(old_col5, new_col5, 1)
        print("[✓] Column 5 row render updated to item.model")

    # 5. In generateWordStylePrintDocument, include active model details in header
    old_doc_hdr = "let pipelineStr = 'INDOBERT TRANSFORMER (SOTA)';"
    new_doc_hdr = """const activeModelMeta = (typeof MODEL_META !== 'undefined' && MODEL_META[currentActiveModel]) ? MODEL_META[currentActiveModel].label : (currentActiveModel || 'INDOBERT').toUpperCase();
      let pipelineStr = 'INDOBERT TRANSFORMER (SOTA)';"""
    if old_doc_hdr in html and "const activeModelMeta" not in html:
        html = html.replace(old_doc_hdr, new_doc_hdr, 1)
        # Also include activeModelMeta in the PDF kop summary table
        old_kop_tab = '<td style="border: 1px solid #3D261C; padding: 4px 8px; font-weight: bold; background: #f3f4f6; width: 140px;">Pipeline Model</td>'
        new_kop_tab = '<td style="border: 1px solid #3D261C; padding: 4px 8px; font-weight: bold; background: #f3f4f6; width: 140px;">Model Laporan</td>'
        old_val_tab = '<td style="border: 1px solid #3D261C; padding: 4px 8px;">\' + pipelineStr + \'</td>'
        new_val_tab = '<td style="border: 1px solid #3D261C; padding: 4px 8px;"><strong>\' + activeModelMeta + \'</strong> (Pipeline: \' + pipelineStr + \')</td>'
        if old_kop_tab in html and old_val_tab in html:
            html = html.replace(old_kop_tab, new_kop_tab, 1)
            html = html.replace(old_val_tab, new_val_tab, 1)
            print("[✓] Word-Style PDF report header updated with activeModelMeta")

    with open('analytics.html', 'w', encoding='utf-8') as f:
        f.write(html)
    print("[✓] analytics.html successfully patched!")
    return True

if __name__ == '__main__':
    patch_analytics()

