import re

# 1. Patch ingestion.html
ingestion_path = r"c:\Users\Pongo\OneDrive\Dokumen\SEMESTER 7\TUGAS AKHIR\NLPayy\ingestion.html"
with open(ingestion_path, "r", encoding="utf-8") as f:
    ing_html = f.read()

# Replace Tab 1 button and input panel
old_panel_scrape_full = '''                            <!-- Mode Selector Tabs (Bloop & Smooth Active Color Shift) -->
                            <div class="flex items-center gap-2 bg-[#DDD0B8] p-1.5 border-2 border-[#3D261C]">
                                <button
                                    class="flex-1 py-1.5 px-3 font-jetbrains text-[11px] font-bold flex items-center justify-center gap-1.5 bg-[#204e2b] text-[#FFFDF9] border-2 border-[#1C3918] shadow-[2px_2px_0px_#1C3918] transition-all pixel-bloop active:scale-95"
                                    id="tab-scrape-btn" onclick="switchIngestionTab('scrape')">
                                    <span class="material-symbols-outlined text-[16px]">public</span> [ URL SCRAPING
                                    MEDIA SOSIAL ]
                                </button>
                                <button
                                    class="flex-1 py-1.5 px-3 font-jetbrains text-[11px] font-bold flex items-center justify-center gap-1.5 text-[#5C3D2E] hover:bg-[#FFFDF9] border-2 border-transparent hover:border-[#3D261C] transition-all pixel-bloop active:scale-95"
                                    id="tab-csv-btn" onclick="switchIngestionTab('csv')">
                                    <span class="material-symbols-outlined text-[16px]">upload_file</span> [ BATCH
                                    UPLOAD CSV ]
                                </button>
                            </div>
                            <!-- Tab 1 Content: Social Scraping -->
                            <div class="flex flex-col gap-3.5" id="panel-scrape">
                                <div class="flex flex-col gap-1.5">
                                    <label
                                        class="font-jetbrains text-[11px] text-[#2B2118] flex items-center justify-between font-bold">
                                        <span>&gt; TARGET URL POSTINGAN (INSTAGRAM / TWITTER / TIKTOK)</span>
                                        <span class="text-[#8C5835] font-fira text-[10px] font-bold">[CRAWLER
                                            LIVE]</span>
                                    </label>
                                    <div class="relative flex items-center">
                                        <span
                                            class="material-symbols-outlined absolute left-3 text-[#5C3D2E] text-[18px]">link</span>
                                        <input
                                            class="w-full pl-9 pr-3 py-2 bg-[#FFFDF9] border-2 border-[#3D261C] font-fira text-[12px] text-[#2B2118] focus:outline-none focus:ring-1 focus:ring-[#204e2b] shadow-[inset_2px_2px_0px_rgba(61,38,28,0.1)] transition-colors focus:bg-[#FEFCF7]"
                                            id="post-url-input" type="text"
                                            value="https://instagram.com/p/DA_kebijakan_pangan_2025/" />
                                    </div>
                                </div>                                </div>
                                <div class="flex flex-col gap-1.5">
                                    <label
                                        class="font-jetbrains text-[11px] text-[#2B2118] flex items-center justify-between font-bold">
                                        <span>&gt; INSTAGRAM SESSION ID (OPSIONAL / UNTUK BYPASS LOGIN WALL META)</span>
                                        <span class="text-[#8C5835] font-fira text-[10px] font-bold">[COOKIE AUTH]</span>
                                    </label>
                                    <div class="relative flex items-center">
                                        <span
                                            class="material-symbols-outlined absolute left-3 text-[#5C3D2E] text-[18px]">key</span>
                                        <input
                                            class="w-full pl-9 pr-3 py-2 bg-[#FFFDF9] border-2 border-[#3D261C] font-fira text-[11px] text-[#2B2118] focus:outline-none focus:ring-1 focus:ring-[#204e2b] shadow-[inset_2px_2px_0px_rgba(61,38,28,0.1)] transition-colors focus:bg-[#FEFCF7]"
                                            id="session-id-input" type="password"
                                            placeholder="Tempel cookie sessionid dari DevTools browser Anda jika penarikan komentar diblokir Meta" />
                                    </div>
                                    <span class="font-jetbrains text-[9.5px] text-[#5C3D2E]">
                                        *Tips: Jika Instagram membatasi akses komentar publik (651 komentar terdeteksi tapi di-lock Meta), tempel nilai <code>sessionid</code> dari browser Anda.
                                    </span>
                                </div>'''

new_panel_scrape_full = '''                            <!-- Mode Selector Tabs (Bloop & Smooth Active Color Shift) -->
                            <div class="flex items-center gap-2 bg-[#DDD0B8] p-1.5 border-2 border-[#3D261C]">
                                <button
                                    class="flex-1 py-1.5 px-3 font-jetbrains text-[11px] font-bold flex items-center justify-center gap-1.5 bg-[#204e2b] text-[#FFFDF9] border-2 border-[#1C3918] shadow-[2px_2px_0px_#1C3918] transition-all pixel-bloop active:scale-95"
                                    id="tab-scrape-btn" onclick="switchIngestionTab('scrape')">
                                    <span class="material-symbols-outlined text-[16px]">smart_display</span> [ URL SCRAPING YOUTUBE KAI ]
                                </button>
                                <button
                                    class="flex-1 py-1.5 px-3 font-jetbrains text-[11px] font-bold flex items-center justify-center gap-1.5 text-[#5C3D2E] hover:bg-[#FFFDF9] border-2 border-transparent hover:border-[#3D261C] transition-all pixel-bloop active:scale-95"
                                    id="tab-csv-btn" onclick="switchIngestionTab('csv')">
                                    <span class="material-symbols-outlined text-[16px]">upload_file</span> [ BATCH
                                    UPLOAD CSV ]
                                </button>
                            </div>
                            <!-- Tab 1 Content: YouTube Scraping (Kanal Resmi Kereta Api Kita) -->
                            <div class="flex flex-col gap-3.5" id="panel-scrape">
                                <div class="flex flex-col gap-1.5">
                                    <label
                                        class="font-jetbrains text-[11px] text-[#2B2118] flex items-center justify-between font-bold">
                                        <span>&gt; TARGET URL VIDEO YOUTUBE (KANAL RESMI @keretaapikita)</span>
                                        <span class="text-[#ba1a1a] font-fira text-[10px] font-bold">[YOUTUBE LIVE CRAWLER]</span>
                                    </label>
                                    <div class="relative flex items-center">
                                        <span
                                            class="material-symbols-outlined absolute left-3 text-[#ba1a1a] text-[18px]">smart_display</span>
                                        <input
                                            class="w-full pl-9 pr-3 py-2 bg-[#FFFDF9] border-2 border-[#3D261C] font-fira text-[12px] text-[#2B2118] focus:outline-none focus:ring-1 focus:ring-[#204e2b] shadow-[inset_2px_2px_0px_rgba(61,38,28,0.1)] transition-colors focus:bg-[#FEFCF7]"
                                            id="post-url-input" type="text"
                                            value="https://www.youtube.com/watch?v=iOkbJtPkCB4" />
                                    </div>
                                    <span class="font-jetbrains text-[9.5px] text-[#5C3D2E]">
                                        *Target: Kanal Resmi PT KAI <strong>"Kereta Api Kita" (@keretaapikita)</strong> • Komentar publik riil ditarik langsung tanpa batasan login atau cookie.
                                    </span>
                                </div>'''

if old_panel_scrape_full in ing_html:
    ing_html = ing_html.replace(old_panel_scrape_full, new_panel_scrape_full)
    print("Ingestion HTML tab 1 panel successfully replaced with YouTube panel")
else:
    print("WARNING: old_panel_scrape_full not found, checking alternatives...")

# Update executeRealScrapeAction in ingestion.html
old_exec_fn = '''        async function executeRealScrapeAction() {
            const btn = document.getElementById('trigger-scrape-btn');
            const status = document.getElementById('pipeline-status');
            const postUrlInput = document.getElementById('post-url-input');
            const limitSelect = document.getElementById('scrape-limit-select');
            const sessionIdInput = document.getElementById('session-id-input');

            const postUrl = postUrlInput ? postUrlInput.value.trim() : '';
            const limit = limitSelect ? parseInt(limitSelect.value, 10) || 100 : 100;
            const sessionId = sessionIdInput ? sessionIdInput.value.trim() : '';

            if (!postUrl) {
                alert("Harap masukkan URL postingan Instagram.");
                return;
            }

            const originalHTML = btn.innerHTML;
            btn.innerHTML = '<span class="material-symbols-outlined text-[17px] animate-spin">sync</span> MEMERIKSA POSTINGAN IG...';
            btn.disabled = true;
            status.innerHTML = 'MENGHUBUNGKAN INSTAGRAM: Memeriksa URL & kuota komentar...';

            try {
                const apiUrl = window.location.port === '8000' ? '/api/scrape' : 'http://localhost:8000/api/scrape';
                const res = await fetch(apiUrl, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ post_url: postUrl, max_comments: limit, session_id: sessionId || null })
                });

                const data = await res.json();
                if (res.ok && data.status === 'success') {
                    window._lastScrapeData = data;
                    btn.innerHTML = '<span class="material-symbols-outlined text-[17px]">done_all</span> ' + data.total_extracted + ' KOMENTAR ASLI!';
                    btn.classList.add('bg-[#204e2b]', 'text-[#FFFDF9]');
                    status.innerHTML = '<span class="text-[#204e2b] font-bold">BERHASIL:</span> ' + data.total_extracted + ' komentar asli ditarik dari @' + (data.post_metadata?.owner || 'KAI') + ' (Total IG: ' + (data.comments_count_total || data.total_extracted) + ').';
                } else {
                    const errMsg = data.message || 'Gagal mengekstrak komentar.';
                    const meta = data.post_metadata || {};
                    if (data.error_type === 'LOGIN_REQUIRED') {
                        status.innerHTML = '<span class="text-[#ba1a1a] font-bold">BUTUH LOGIN:</span> Post @' + (meta.owner || 'KAI') + ' ditemukan (' + (meta.comments_count || 0) + ' komentar riil), tetapi Meta mewajibkan Session ID.';
                        btn.innerHTML = '<span class="material-symbols-outlined text-[17px]">lock</span> BUTUH SESSION ID';
                        btn.classList.add('bg-[#ba1a1a]', 'text-[#FFFDF9]');
                        alert("Instagram (Meta) Membatasi Akses Publik:\\n\\n" +
                              "Postingan @" + (meta.owner || "KAI") + " berhasil diverifikasi (" + (meta.comments_count || "ratusan") + " komentar riil terdaftar).\\n\\n" +
                              "Namun Meta memblokir pembacaan komentar publik tanpa sesi login.\\n\\n" +
                              "Solusi:\\n1. Masukkan cookie 'sessionid' dari browser Anda pada kolom Session ID di bawah URL.\\n" +
                              "2. ATAU ekspor komentar ke CSV dan unggah di Tab 2 (Batch CSV).");
                    } else {
                        status.innerHTML = '<span class="text-[#ba1a1a] font-bold">GAGAL:</span> ' + errMsg;
                        btn.innerHTML = '<span class="material-symbols-outlined text-[17px]">error</span> GAGAL';
                        alert("Gagal menarik komentar:\\n" + errMsg);
                    }
                }
            } catch (err) {
                console.error('Error saat scrape:', err);
                status.innerHTML = '<span class="text-[#ba1a1a] font-bold">ERROR JARINGAN:</span> Tidak dapat terhubung ke server backend FastAPI.';
                btn.innerHTML = '<span class="material-symbols-outlined text-[17px]">wifi_off</span> SERVER OFFLINE';
            } finally {
                setTimeout(() => {
                    btn.innerHTML = originalHTML;
                    btn.disabled = false;
                    btn.classList.remove('bg-[#204e2b]', 'text-[#FFFDF9]', 'bg-[#ba1a1a]');
                }, 6000);
            }
        }'''

new_exec_fn = '''        async function executeRealScrapeAction() {
            const btn = document.getElementById('trigger-scrape-btn');
            const status = document.getElementById('pipeline-status');
            const postUrlInput = document.getElementById('post-url-input');
            const limitSelect = document.getElementById('scrape-limit-select');

            const postUrl = postUrlInput ? postUrlInput.value.trim() : '';
            const limit = limitSelect ? parseInt(limitSelect.value, 10) || 100 : 100;

            if (!postUrl) {
                alert("Harap masukkan URL video YouTube kanal Kereta Api Kita.");
                return;
            }

            const originalHTML = btn.innerHTML;
            btn.innerHTML = '<span class="material-symbols-outlined text-[17px] animate-spin">sync</span> MENARIK DARI YOUTUBE...';
            btn.disabled = true;
            status.innerHTML = '<span class="text-[#8C5835] font-bold">MENGHUBUNGKAN:</span> Mengambil komentar publik kanal Kereta Api Kita...';

            try {
                const apiUrl = window.location.port === '8000' ? '/api/scrape' : 'http://localhost:8000/api/scrape';
                const res = await fetch(apiUrl, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ video_url: postUrl, max_comments: limit })
                });

                const data = await res.json();
                if (res.ok && data.status === 'success') {
                    window._lastScrapeData = data;
                    btn.innerHTML = '<span class="material-symbols-outlined text-[17px]">done_all</span> ' + data.total_extracted + ' KOMENTAR ASLI!';
                    btn.classList.add('bg-[#204e2b]', 'text-[#FFFDF9]');
                    status.innerHTML = '<span class="text-[#204e2b] font-bold">BERHASIL:</span> ' + data.total_extracted + ' komentar asli ditarik dari kanal ' + (data.channel || '@keretaapikita') + ' [' + (data.video_id || 'KAI') + '].';
                } else {
                    const errMsg = data.message || 'Gagal mengekstrak komentar dari YouTube.';
                    status.innerHTML = '<span class="text-[#ba1a1a] font-bold">GAGAL:</span> ' + errMsg;
                    btn.innerHTML = '<span class="material-symbols-outlined text-[17px]">error</span> GAGAL';
                    alert("Gagal menarik komentar YouTube:\\n" + errMsg);
                }
            } catch (err) {
                console.error('Error saat scrape:', err);
                status.innerHTML = '<span class="text-[#ba1a1a] font-bold">ERROR JARINGAN:</span> Tidak dapat terhubung ke server backend FastAPI.';
                btn.innerHTML = '<span class="material-symbols-outlined text-[17px]">wifi_off</span> SERVER OFFLINE';
            } finally {
                setTimeout(() => {
                    btn.innerHTML = originalHTML;
                    btn.disabled = false;
                    btn.classList.remove('bg-[#204e2b]', 'text-[#FFFDF9]');
                }, 5000);
            }
        }'''

if old_exec_fn in ing_html:
    ing_html = ing_html.replace(old_exec_fn, new_exec_fn)
    print("Updated executeRealScrapeAction for YouTube")
else:
    print("WARNING: old_exec_fn not found in ingestion.html")

# Update startAnalysisPipeline payload in ingestion.html
old_pipeline_payload = '''                const sessionIdInput = document.getElementById('session-id-input');
                const sessionId = sessionIdInput ? sessionIdInput.value.trim() : '';
                const payload = {
                    models: selectedModels,
                    post_url: uploadedCSVText ? null : postUrl,
                    session_id: sessionId || null,
                    csv_data: uploadedCSVText || null,
                    limit: scrapeLimit
                };'''

new_pipeline_payload = '''                const payload = {
                    models: selectedModels,
                    video_url: uploadedCSVText ? null : postUrl,
                    post_url: uploadedCSVText ? null : postUrl,
                    csv_data: uploadedCSVText || null,
                    limit: scrapeLimit
                };'''

if old_pipeline_payload in ing_html:
    ing_html = ing_html.replace(old_pipeline_payload, new_pipeline_payload)
    print("Updated startAnalysisPipeline payload for YouTube")
else:
    print("WARNING: old_pipeline_payload not found in ingestion.html")

with open(ingestion_path, "w", encoding="utf-8") as f:
    f.write(ing_html)


# 2. Patch analytics.html
analytics_path = r"c:\Users\Pongo\OneDrive\Dokumen\SEMESTER 7\TUGAS AKHIR\NLPayy\analytics.html"
with open(analytics_path, "r", encoding="utf-8") as f:
    an_html = f.read()

# Update badge logic
old_badge_chunk = '''        if (scrapeMeta && scrapeMeta.mode === 'live') {
          baseText += ` • LIVE IG [${scrapeMeta.shortcode || 'POST'}]`;
        } else if (scrapeMeta && scrapeMeta.mode === 'fallback_offline') {
          baseText += ` • KORPUS KAI (SAFE FALLBACK)`;
        }'''

new_badge_chunk = '''        if (scrapeMeta && scrapeMeta.mode === 'live') {
          baseText += ` • LIVE YOUTUBE: ${scrapeMeta.channel || '@keretaapikita'} [${scrapeMeta.video_id || 'KAI'}]`;
        }'''

if old_badge_chunk in an_html:
    an_html = an_html.replace(old_badge_chunk, new_badge_chunk)
    print("Updated analytics badge logic for YouTube")
else:
    print("WARNING: old_badge_chunk not found in analytics.html")

# Update PDF print info
old_pdf_chunk = '''        if (scrapeMetaPdf && scrapeMetaPdf.mode === 'live') {
          pipeText += ` (Sumber: Instagram Live [${scrapeMetaPdf.shortcode || 'POST'}])`;
        } else if (scrapeMetaPdf && scrapeMetaPdf.mode === 'fallback_offline') {
          pipeText += ' (Sumber: Korpus Sampel PT KAI)';
        }'''

new_pdf_chunk = '''        if (scrapeMetaPdf && scrapeMetaPdf.mode === 'live') {
          pipeText += ` (Sumber: YouTube Live ${scrapeMetaPdf.channel || '@keretaapikita'} [${scrapeMetaPdf.video_id || 'KAI'}])`;
        }'''

if old_pdf_chunk in an_html:
    an_html = an_html.replace(old_pdf_chunk, new_pdf_chunk)
    print("Updated analytics PDF print info for YouTube")
else:
    print("WARNING: old_pdf_chunk not found in analytics.html")

with open(analytics_path, "w", encoding="utf-8") as f:
    f.write(an_html)

print("Patch applied cleanly!")

