import re

# 1. Patch ingestion.html
ingestion_path = r"c:\Users\Pongo\OneDrive\Dokumen\SEMESTER 7\TUGAS AKHIR\NLPayy\ingestion.html"
with open(ingestion_path, "r", encoding="utf-8") as f:
    ingestion_html = f.read()

# Update simulateScrapeAction to executeRealScrapeAction
old_scrape_fn = '''        function simulateScrapeAction() {
            const btn = document.getElementById('trigger-scrape-btn');
            const status = document.getElementById('pipeline-status');
            const originalText = btn.innerHTML;

            btn.innerHTML = '<span class="material-symbols-outlined text-[17px] animate-spin">sync</span> Mengambil Data...';
            btn.style.backgroundColor = '#204e2b';
            btn.disabled = true;
            status.innerText = 'CRAWLER LIVE: Menghubungkan ke API...';

            setTimeout(() => {
                btn.innerHTML = '<span class="material-symbols-outlined text-[17px]">done_all</span> 500 Komentar Berhasil!';
                status.innerText = 'BERHASIL: 500 komentar baru dimuat ke buffer.';

                setTimeout(() => {
                    btn.innerHTML = originalText;
                    btn.style.backgroundColor = '';
                    btn.disabled = false;
                }, 2200);
            }, 1200);
        }'''

new_scrape_fn = '''        async function executeRealScrapeAction() {
            const btn = document.getElementById('trigger-scrape-btn');
            const status = document.getElementById('pipeline-status');
            const postUrlInput = document.getElementById('post-url-input');
            const limitSelect = document.getElementById('scrape-limit-select');

            const postUrl = postUrlInput ? postUrlInput.value.trim() : '';
            const limit = limitSelect ? parseInt(limitSelect.value, 10) || 50 : 50;

            if (!postUrl) {
                alert("Harap masukkan URL postingan Instagram.");
                return;
            }

            const originalHTML = btn.innerHTML;
            btn.innerHTML = '<span class="material-symbols-outlined text-[17px] animate-spin">sync</span> MENGHUBUNGKAN INSTAGRAM...';
            btn.disabled = true;
            status.innerHTML = 'MENGAKSES ENDPOINT: Mengirim request ke /api/scrape...';

            try {
                const apiUrl = window.location.port === '8000' ? '/api/scrape' : 'http://localhost:8000/api/scrape';
                const res = await fetch(apiUrl, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ post_url: postUrl, max_comments: limit })
                });

                if (res.ok) {
                    const data = await res.json();
                    window._lastScrapeData = data;
                    if (data.mode === 'live') {
                        btn.innerHTML = '<span class="material-symbols-outlined text-[17px]">done_all</span> ' + data.total_extracted + ' KOMENTAR LIVE!';
                        btn.classList.add('bg-[#204e2b]', 'text-[#FFFDF9]');
                        status.innerHTML = '<span class="text-[#204e2b] font-bold">LIVE BERHASIL:</span> ' + data.total_extracted + ' komentar publik berhasil ditarik dari post [' + (data.shortcode || 'IG') + '].';
                    } else {
                        btn.innerHTML = '<span class="material-symbols-outlined text-[17px]">verified</span> ' + data.total_extracted + ' KORPUS SIAP';
                        status.innerHTML = '<span class="text-[#8C5835] font-bold">SAFE MODE:</span> Akses anonim dibatasi Meta. Otomatis menggunakan ' + data.total_extracted + ' sampel korpus KAI terverifikasi.';
                    }
                } else {
                    throw new Error('Server mengembalikan HTTP ' + res.status);
                }
            } catch (err) {
                console.warn('Gagal memanggil /api/scrape:', err);
                status.innerHTML = '<span class="text-[#ba1a1a] font-bold">OFFLINE:</span> Menggunakan buffer korpus KAI terverifikasi untuk demo.';
                btn.innerHTML = '<span class="material-symbols-outlined text-[17px]">check_circle</span> KORPUS KAI SIAP';
            } finally {
                setTimeout(() => {
                    btn.innerHTML = originalHTML;
                    btn.disabled = false;
                    btn.classList.remove('bg-[#204e2b]', 'text-[#FFFDF9]');
                }, 4000);
            }
        }

        function simulateScrapeAction() {
            return executeRealScrapeAction();
        }'''

if old_scrape_fn in ingestion_html:
    ingestion_html = ingestion_html.replace(old_scrape_fn, new_scrape_fn)
    print("Ingestion simulateScrapeAction replaced with executeRealScrapeAction")
else:
    print("WARNING: old_scrape_fn not found in ingestion.html")

# Update startAnalysisPipeline to save scrape_meta
old_store_res = '''                if (res.ok) {
                    const json = await res.json();
                    analysisData = json.results;
                    console.log("[✓] Berhasil memproses data via FastAPI Backend:", analysisData.length, "komentar");
                }'''

new_store_res = '''                if (res.ok) {
                    const json = await res.json();
                    analysisData = json.results;
                    if (json.scrape_meta) {
                        sessionStorage.setItem('nlpayy_scrape_meta', JSON.stringify(json.scrape_meta));
                    } else {
                        sessionStorage.removeItem('nlpayy_scrape_meta');
                    }
                    console.log("[✓] Berhasil memproses data via FastAPI Backend:", analysisData.length, "komentar");
                }'''

if old_store_res in ingestion_html:
    ingestion_html = ingestion_html.replace(old_store_res, new_store_res)
    print("Ingestion startAnalysisPipeline scrape_meta storage added")
else:
    print("WARNING: old_store_res not found in ingestion.html")

with open(ingestion_path, "w", encoding="utf-8") as f:
    f.write(ingestion_html)


# 2. Patch analytics.html to render scrape meta if present
analytics_path = r"c:\Users\Pongo\OneDrive\Dokumen\SEMESTER 7\TUGAS AKHIR\NLPayy\analytics.html"
with open(analytics_path, "r", encoding="utf-8") as f:
    analytics_html = f.read()

old_badge_logic = '''      const modeBadge = document.getElementById('pipeline-mode-badge');
      if (modeBadge && jobConfig && jobConfig.selectedModels) {
        if (jobConfig.selectedModels.length === 1) {
          modeBadge.innerText = `SINGLE MODEL: ${jobConfig.selectedModels[0].toUpperCase()}`;
        } else {
          modeBadge.innerText = `LIVE BENCHMARK (${jobConfig.selectedModels.length} MODEL)`;
        }
      }'''

new_badge_logic = '''      const modeBadge = document.getElementById('pipeline-mode-badge');
      let scrapeMeta = null;
      try { scrapeMeta = JSON.parse(sessionStorage.getItem('nlpayy_scrape_meta') || 'null'); } catch(e){}

      if (modeBadge && jobConfig && jobConfig.selectedModels) {
        let baseText = jobConfig.selectedModels.length === 1 
          ? `SINGLE MODEL: ${jobConfig.selectedModels[0].toUpperCase()}`
          : `LIVE BENCHMARK (${jobConfig.selectedModels.length} MODEL)`;
        
        if (scrapeMeta && scrapeMeta.mode === 'live') {
          baseText += ` • LIVE IG [${scrapeMeta.shortcode || 'POST'}]`;
        } else if (scrapeMeta && scrapeMeta.mode === 'fallback_offline') {
          baseText += ` • KORPUS KAI (SAFE FALLBACK)`;
        }
        modeBadge.innerText = baseText;
      }'''

if old_badge_logic in analytics_html:
    analytics_html = analytics_html.replace(old_badge_logic, new_badge_logic)
    print("Analytics modeBadge scrapeMeta logic updated")
else:
    print("WARNING: old_badge_logic not found in analytics.html")

# Update print pipeline text in PDF to mention scrape source
old_print_pipeline = '''        if (jobCfg && jobCfg.selectedModels) {
          printPipelineEl.textContent = jobCfg.selectedModels.map(m => m.toUpperCase()).join(', ');
        } else {
          printPipelineEl.textContent = 'INDOBERT TRANSFORMER (SOTA)';
        }'''

new_print_pipeline = '''        let scrapeMetaPdf = null;
        try { scrapeMetaPdf = JSON.parse(sessionStorage.getItem('nlpayy_scrape_meta') || 'null'); } catch(e){}
        let pipeText = (jobCfg && jobCfg.selectedModels) ? jobCfg.selectedModels.map(m => m.toUpperCase()).join(', ') : 'INDOBERT TRANSFORMER (SOTA)';
        if (scrapeMetaPdf && scrapeMetaPdf.mode === 'live') {
          pipeText += ` (Sumber: Instagram Live [${scrapeMetaPdf.shortcode || 'POST'}])`;
        } else if (scrapeMetaPdf && scrapeMetaPdf.mode === 'fallback_offline') {
          pipeText += ' (Sumber: Korpus Sampel PT KAI)';
        }
        printPipelineEl.textContent = pipeText;'''

if old_print_pipeline in analytics_html:
    analytics_html = analytics_html.replace(old_print_pipeline, new_print_pipeline)
    print("Analytics print pipeline info updated")
else:
    print("WARNING: old_print_pipeline not found in analytics.html")

with open(analytics_path, "w", encoding="utf-8") as f:
    f.write(analytics_html)

print("Patch complete!")

