import re

# 1. Update ingestion.html
ingestion_path = r"c:\Users\Pongo\OneDrive\Dokumen\SEMESTER 7\TUGAS AKHIR\NLPayy\ingestion.html"
with open(ingestion_path, "r", encoding="utf-8") as f:
    ing_html = f.read()

# Add Instagram Session ID input field under post-url-input
session_field_html = '''                                </div>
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

# Target after post-url-input container
target_post_url = '''                                    <div class="relative flex items-center">
                                        <span
                                            class="material-symbols-outlined absolute left-3 text-[#5C3D2E] text-[18px]">link</span>
                                        <input
                                            class="w-full pl-9 pr-3 py-2 bg-[#FFFDF9] border-2 border-[#3D261C] font-fira text-[12px] text-[#2B2118] focus:outline-none focus:ring-1 focus:ring-[#204e2b] shadow-[inset_2px_2px_0px_rgba(61,38,28,0.1)] transition-colors focus:bg-[#FEFCF7]"
                                            id="post-url-input" type="text"
                                            value="https://instagram.com/p/DA_kebijakan_pangan_2025/" />
                                    </div>
                                </div>'''

if target_post_url in ing_html and "session-id-input" not in ing_html:
    replacement = target_post_url + session_field_html
    # replace first occurrence
    ing_html = ing_html.replace(target_post_url, target_post_url + session_field_html, 1)
    print("Added session-id-input field to ingestion.html")
else:
    print("Notice: target_post_url not found or session-id-input already present")

# Now update executeRealScrapeAction and startAnalysisPipeline in ingestion.html
old_exec_scrape = '''        async function executeRealScrapeAction() {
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
        }'''

new_exec_scrape = '''        async function executeRealScrapeAction() {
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

if old_exec_scrape in ing_html:
    ing_html = ing_html.replace(old_exec_scrape, new_exec_scrape)
    print("Updated executeRealScrapeAction with strict no-dummy error handling")
else:
    print("WARNING: old_exec_scrape not found in ingestion.html")

# Update startAnalysisPipeline in ingestion.html to eliminate sample_analysis_data.json fallback
old_pipeline_section = '''            // 3. Fallback jika Backend Offline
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
            }'''

new_pipeline_section = '''            // 3. Tangani Hasil Inferensi (Strict: NO DUMMY FALLBACK)
            if (analysisData && analysisData.length > 0) {
                sessionStorage.setItem('nlpayy_analysis_results', JSON.stringify(analysisData));
                if (label) label.innerHTML = `SELESAI! MEMBUKA DASHBOARD (${analysisData.length} DATA RIIL)...`;
                setTimeout(() => {
                    window.location.href = 'analytics.html';
                }, 400);
            } else {
                // Tampilkan pesan error resmi dari server, JANGAN memuat data dummy
                const serverErrMsg = window._lastAnalysisError || "Gagal memproses data komentar. Pastikan URL dapat diakses atau file CSV valid.";
                alert("ANALISIS GAGAL:\\n\\n" + serverErrMsg + "\\n\\nSistem NLPayy tidak menggunakan data dummy. Pastikan data yang dimasukkan valid dan dapat diakses.");
                if (label) label.innerHTML = originalText;
                if (icon) icon.className = 'material-symbols-outlined text-[17px]';
                if (btn) btn.disabled = false;
            }'''

if old_pipeline_section in ing_html:
    ing_html = ing_html.replace(old_pipeline_section, new_pipeline_section)
    print("Removed dummy fallback from startAnalysisPipeline in ingestion.html")
else:
    print("WARNING: old_pipeline_section not found in ingestion.html")

# Also pass session_id in startAnalysisPipeline payload and capture error
old_payload_block = '''                const payload = {
                    models: selectedModels,
                    post_url: postUrl,
                    csv_data: uploadedCSVText || null,
                    limit: scrapeLimit
                };'''

new_payload_block = '''                const sessionIdInput = document.getElementById('session-id-input');
                const sessionId = sessionIdInput ? sessionIdInput.value.trim() : '';
                const payload = {
                    models: selectedModels,
                    post_url: uploadedCSVText ? null : postUrl,
                    session_id: sessionId || null,
                    csv_data: uploadedCSVText || null,
                    limit: scrapeLimit
                };'''

if old_payload_block in ing_html:
    ing_html = ing_html.replace(old_payload_block, new_payload_block)
    print("Updated payload in startAnalysisPipeline to pass session_id")
else:
    print("WARNING: old_payload_block not found in ingestion.html")

# Capture server error response in startAnalysisPipeline
old_err_handling = '''                } else {
                    console.warn("[!] Server mengembalikan status error:", res.status);
                }'''

new_err_handling = '''                } else {
                    const errBody = await res.json().catch(() => ({}));
                    const detail = errBody.detail || {};
                    window._lastAnalysisError = typeof detail === 'object' ? (detail.message || JSON.stringify(detail)) : detail;
                    console.warn("[!] Server mengembalikan status error:", res.status, window._lastAnalysisError);
                }'''

if old_err_handling in ing_html:
    ing_html = ing_html.replace(old_err_handling, new_err_handling)
    print("Added detailed server error capture in startAnalysisPipeline")
else:
    print("WARNING: old_err_handling not found in ingestion.html")

with open(ingestion_path, "w", encoding="utf-8") as f:
    f.write(ing_html)

# 2. Update analytics.html - Remove silent sample_analysis_data.json fallback
analytics_path = r"c:\Users\Pongo\OneDrive\Dokumen\SEMESTER 7\TUGAS AKHIR\NLPayy\analytics.html"
with open(analytics_path, "r", encoding="utf-8") as f:
    an_html = f.read()

old_an_fallback = '''      // 2. Fallback: ambil sample data dari backend jika kosong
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
      }'''

new_an_fallback = '''      // 2. Strict Academic Integrity: JANGAN memuat data dummy jika sesi kosong
      if (!storedData || storedData.length === 0) {
        console.warn('[NLPayy] Tidak ada data di sessionStorage.');
        storedData = [];
      }'''

if old_an_fallback in an_html:
    an_html = an_html.replace(old_an_fallback, new_an_fallback)
    print("Removed sample fallback from analytics.html")
else:
    print("WARNING: old_an_fallback not found in analytics.html")

with open(analytics_path, "w", encoding="utf-8") as f:
    f.write(an_html)

print("Patch applied successfully!")

