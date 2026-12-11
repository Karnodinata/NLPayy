import re

# Read admin script from patch_admin_full.py
with open('scripts/patch_admin_full.py', 'r', encoding='utf-8') as f:
    patch_adm_content = f.read()

idx = patch_adm_content.find("new_script = '''")
admin_script = patch_adm_content[idx+16:]
end_idx = admin_script.find("'''")
if end_idx >= 0:
    admin_script = admin_script[:end_idx]

# Clean any lingering KAI hardcodes
admin_script = admin_script.replace("kai_comments.csv", "comments.csv")
admin_script = admin_script.replace("@keretaapikita", "YouTube")

admin_html = f"""<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>NLPayy — Panel Kontrol Administrator &amp; Retraining Forge</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Chakra+Petch:ital,wght@0,400;0,600;0,700;1,400&family=Fira+Code:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;700;800&family=VT323&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@20..48,100..700,0..1,-50..200" />
  <style>
    body {{
      background-color: #F4EAD4;
      background-image: 
        linear-gradient(to right, rgba(61, 38, 28, 0.05) 1px, transparent 1px),
        linear-gradient(to bottom, rgba(61, 38, 28, 0.05) 1px, transparent 1px);
      background-size: 8px 8px;
      color: #2B2118;
    }}

    .pixel-card {{
      background-color: #FAF6EE;
      border: 2px solid #3D261C;
      box-shadow: 4px 4px 0px 0px #3D261C;
    }}

    .pixel-inner-box {{
      background-color: #F5EEDB;
      border: 1.5px solid #3D261C;
    }}

    .pixel-btn-primary {{
      background-color: #204e2b;
      color: #FFFDF9;
      border: 2px solid #1C3918;
      box-shadow: 2px 2px 0px 0px #1C3918;
      cursor: pointer;
      transition: all 0.15s ease-in-out;
    }}

    .pixel-btn-primary:hover {{
      background-color: #276336;
      transform: translate(-1px, -1px);
      box-shadow: 3px 3px 0px 0px #1C3918;
    }}

    .pixel-btn-primary:active {{
      transform: scale(0.97) translate(1px, 1px);
      box-shadow: 1px 1px 0px 0px #1C3918;
    }}

    .pixel-btn-secondary {{
      background-color: #EDE2CD;
      color: #2B2118;
      border: 2px solid #3D261C;
      box-shadow: 2px 2px 0px 0px #3D261C;
      cursor: pointer;
      transition: all 0.15s ease-in-out;
    }}

    .pixel-btn-secondary:hover {{
      background-color: #FFFDF9;
      transform: translate(-1px, -1px);
      box-shadow: 3px 3px 0px 0px #3D261C;
    }}

    .pixel-btn-secondary:active {{
      transform: scale(0.97) translate(1px, 1px);
      box-shadow: 1px 1px 0px 0px #3D261C;
    }}

    .animate-shake {{
      animation: shake 0.3s cubic-bezier(.36,.07,.19,.97) both;
    }}

    @keyframes shake {{
      10%, 90% {{ transform: translate3d(-1px, 0, 0); }}
      20%, 80% {{ transform: translate3d(2px, 0, 0); }}
      30%, 50%, 70% {{ transform: translate3d(-2px, 0, 0); }}
      40%, 60% {{ transform: translate3d(2px, 0, 0); }}
    }}

    /* Custom scrollbars */
    ::-webkit-scrollbar {{
      width: 6px;
      height: 6px;
    }}
    ::-webkit-scrollbar-track {{
      background: #F4EAD4;
    }}
    ::-webkit-scrollbar-thumb {{
      background: #8C5835;
      border: 1px solid #3D261C;
    }}
  </style>
</head>
<body class="min-h-screen flex flex-col font-fira text-[#2B2118]">

  <!-- Top Sticky Navigation Bar -->
  <header class="w-full bg-[#E2D5BE] border-b-[3px] border-[#3D261C] sticky top-0 z-40 shadow-[0_2px_4px_rgba(61,38,28,0.1)]">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 py-2.5 flex items-center justify-between">
      <div class="flex items-center gap-3">
        <a href="ingestion.html" class="flex items-center gap-2 group text-inherit no-underline">
          <div class="w-8 h-8 bg-[#204e2b] border-2 border-[#1C3918] flex items-center justify-center text-[#FFFDF9] font-jetbrains font-extrabold text-[14px] shadow-[2px_2px_0px_#1C3918]">
            NLP
          </div>
          <div class="flex flex-col">
            <span class="font-jetbrains font-extrabold text-[15px] tracking-tight text-[#2B2118] group-hover:text-[#204e2b] transition-colors leading-none">
              NLPayy
            </span>
            <span class="font-fira text-[9px] text-[#5C3D2E] tracking-wider uppercase font-semibold mt-0.5">
              Admin &amp; Retraining Forge
            </span>
          </div>
        </a>
        <span class="hidden md:inline-block px-2 py-0.5 bg-[#BA1A1A] text-[#FFFDF9] border border-[#3D261C] font-jetbrains text-[10px] font-bold">
          ADMIN CONSOLE (FR-16 / FR-18)
        </span>
      </div>

      <div class="flex items-center gap-3">
        <!-- SFX Toggle -->
        <button id="sfxToggleBtn" class="pixel-btn-secondary px-2.5 py-1 text-[11px] font-bold flex items-center gap-1.5" title="Toggle 8-bit Audio SFX">
          <span id="sfxIcon" class="material-symbols-outlined text-[16px] text-[#204e2b]">volume_up</span>
          <span id="sfxLabel" class="hidden sm:inline font-jetbrains text-[10px]">SFX: AKTIF</span>
        </button>

        <!-- Role Badge -->
        <div class="flex items-center gap-1 px-2.5 py-1 bg-[#FFFDF9] border border-[#3D261C] text-[11px] font-jetbrains">
          <span class="material-symbols-outlined text-[15px] text-[#204e2b]">admin_panel_settings</span>
          <span id="adminUsernameBadge" class="font-bold text-[#204e2b]">ADMIN</span>
        </div>

        <!-- Navigation Links -->
        <a href="analytics.html" class="pixel-btn-secondary px-3 py-1 font-jetbrains text-[11px] font-bold no-underline flex items-center gap-1">
          <span class="material-symbols-outlined text-[15px]">arrow_back</span>
          <span class="hidden sm:inline">DASHBOARD</span>
        </a>
        <a href="ingestion.html" class="pixel-btn-secondary px-3 py-1 font-jetbrains text-[11px] font-bold no-underline flex items-center gap-1">
          <span class="material-symbols-outlined text-[15px]">input</span>
          <span class="hidden sm:inline">INGESTI</span>
        </a>
        <button onclick="logoutAdmin()" class="px-2.5 py-1 bg-[#BA1A1A] text-[#FFFDF9] border border-[#3D261C] font-jetbrains text-[11px] font-bold shadow-[2px_2px_0px_#3D261C] hover:bg-[#8F1313] transition-colors">
          LOGOUT
        </button>
      </div>
    </div>
  </header>

  <!-- Main Container -->
  <main class="max-w-7xl mx-auto px-4 sm:px-6 py-6 flex-1 w-full flex flex-col gap-6">

    <!-- Header Panel -->
    <div class="pixel-card p-4 sm:p-5 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 shadow-[4px_4px_0px_#3D261C]">
      <div class="flex flex-col gap-1">
        <div class="flex items-center gap-2">
          <span class="material-symbols-outlined text-[#204e2b] text-[22px]">manufacturing</span>
          <h1 class="font-jetbrains font-extrabold text-[16px] sm:text-[18px] text-[#2B2118] uppercase">
            PANEL RETRAINING &amp; MANAJEMEN PENGETAHUAN LEKSIKON
          </h1>
        </div>
        <p class="font-fira text-[11.5px] text-[#5C3D2E]">
          Otorisasi tingkat tinggi: Verifikasi feedback koreksi manusia (HITL), pemicu pelatihan ulang model Naive Bayes &amp; SVM, serta manipulasi leksikon dinamis.
        </p>
      </div>
      <div class="flex items-center gap-2 font-fira text-[11px]">
        <div class="pixel-inner-box px-3 py-1.5 flex flex-col items-center">
          <span class="text-[#5C3D2E] text-[9.5px]">KORPUS AKTIF:</span>
          <span id="retrainKorpusAktif" class="font-bold text-[#204e2b] text-[13px]">71.376 BARIS</span>
        </div>
        <div class="pixel-inner-box px-3 py-1.5 flex flex-col items-center">
          <span class="text-[#5C3D2E] text-[9.5px]">ANTREAN VERIFIKASI:</span>
          <span id="pendingCount" class="font-bold text-[#BA1A1A] text-[13px]">0 MENUNGGU</span>
        </div>
      </div>
    </div>

    <!-- Grid 2 Kolom: Section HITL & Retraining Forge -->
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">

      <!-- Kolom Kiri (lg:7): HITL Verification Queue & Retraining Forge -->
      <div class="lg:col-span-7 flex flex-col gap-6">

        <!-- Modul 1: HITL Verification Queue (FR-17 / UC-09) -->
        <div class="pixel-card p-4 sm:p-5 flex flex-col gap-4 shadow-[4px_4px_0px_#3D261C]">
          <div class="flex items-center justify-between border-b-2 border-[#3D261C]/30 pb-2">
            <div class="flex items-center gap-2">
              <span class="material-symbols-outlined text-[#BA1A1A] text-[20px]">verified_user</span>
              <h2 class="font-jetbrains font-extrabold text-[13px] sm:text-[14px] text-[#2B2118] uppercase">
                ANTREAN VERIFIKASI HITL (HUMAN-IN-THE-LOOP)
              </h2>
            </div>
            <span id="readyTrainCount" class="font-fira text-[10px] font-bold px-2 py-0.5 bg-[#DDD0B8] border border-[#3D261C] text-[#204e2b]">
              +0 DATA SIAP LATIH
            </span>
          </div>

          <p class="font-fira text-[11px] text-[#5C3D2E]">
            Komentar yang dikoreksi secara manual oleh pengguna di Page 2 Analytics. Verifikasi oleh admin akan memasukkan data ini ke korpus pelatihan ulang model probabilistik.
          </p>

          <!-- HITL Cards Container -->
          <div id="hitlQueueContainer" class="flex flex-col gap-2.5 max-h-[320px] overflow-y-auto pr-1">
            <div class="p-5 bg-[#DDD0B8] border-2 border-dashed border-[#2B231B] text-center space-y-1" id="hitl-empty">
              <span class="material-symbols-outlined text-[#2D5A27] text-[32px]">task_alt</span>
              <div class="font-jetbrains font-bold text-[12px] text-[#2B2118]">SEMUA VERIFIKASI SELESAI</div>
              <p class="text-[11px] text-[#553624] font-semibold">Tidak ada koreksi pengguna yang menunggu persetujuan saat ini.</p>
            </div>
          </div>
        </div>

        <!-- Modul 2: Retraining Forge (FR-18 / UC-10) -->
        <div class="pixel-card p-4 sm:p-5 flex flex-col gap-4 shadow-[4px_4px_0px_#3D261C]">
          <div class="flex items-center justify-between border-b-2 border-[#3D261C]/30 pb-2">
            <div class="flex items-center gap-2">
              <span class="material-symbols-outlined text-[#204e2b] text-[20px]">model_training</span>
              <h2 class="font-jetbrains font-extrabold text-[13px] sm:text-[14px] text-[#2B2118] uppercase">
                RETRAINING FORGE (LATIH ULANG MODEL OFFLINE)
              </h2>
            </div>
            <div class="flex items-center gap-1.5">
              <div id="retrainPulse" class="w-2.5 h-2.5 bg-[#204e2b] rounded-full animate-ping"></div>
              <span id="retrainStatusTitle" class="font-fira text-[10px] font-bold text-[#204e2b]">SIAP LATIH</span>
            </div>
          </div>

          <p class="font-fira text-[11px] text-[#5C3D2E]">
            Latih ulang model Naive Bayes (ComplementNB) dan Support Vector Machine (LinearSVC) pada korpus terverifikasi (71.376 baris + koreksi baru) tanpa mematikan server.
          </p>

          <!-- Status Box & Progress Bar -->
          <div id="retrainStatusBox" class="pixel-inner-box p-3 flex flex-col gap-2 font-fira text-[11px]">
            <div class="flex items-center justify-between">
              <span class="text-[#5C3D2E]">STATUS PROSES:</span>
              <span id="retrainSiapLatih" class="font-bold text-[#204e2b]">IDLE (MENUNGGU PERINTAH)</span>
            </div>
            <div class="w-full bg-[#DDD0B8] border border-[#3D261C] h-3 relative overflow-hidden">
              <div id="retrainProgressBar" class="bg-[#204e2b] h-full transition-all duration-300" style="width: 0%;"></div>
            </div>
            <div class="flex items-center justify-between text-[10px] text-[#5C3D2E]">
              <span>Progress Pelatihan:</span>
              <span id="retrainPercent" class="font-bold">0%</span>
            </div>
          </div>

          <!-- Trigger Button -->
          <button id="btnTriggerRetrain" class="pixel-btn-primary py-2.5 px-4 font-jetbrains text-[12px] font-bold flex items-center justify-center gap-2 shadow-[3px_3px_0px_#1C3918]">
            <span class="material-symbols-outlined text-[18px]">play_circle</span>
            <span>JALANKAN OFFLINE BACKGROUND RETRAINING</span>
          </button>
        </div>

      </div>

      <!-- Kolom Kanan (lg:5): Dynamic Lexicon Knowledge Base CRUD (FR-16 / UC-08) -->
      <div class="lg:col-span-5 flex flex-col gap-6">

        <div class="pixel-card p-4 sm:p-5 flex flex-col gap-4 shadow-[4px_4px_0px_#3D261C]">
          <div class="flex items-center justify-between border-b-2 border-[#3D261C]/30 pb-2">
            <div class="flex items-center gap-2">
              <span class="material-symbols-outlined text-[#8C5835] text-[20px]">menu_book</span>
              <h2 class="font-jetbrains font-extrabold text-[13px] sm:text-[14px] text-[#2B2118] uppercase">
                KAMUS LEKSIKON DINAMIS (CRUD)
              </h2>
            </div>
            <span id="entryCountBadge" class="font-fira text-[10px] font-bold px-2 py-0.5 bg-[#DDD0B8] border border-[#3D261C]">
              MEMUAT...
            </span>
          </div>

          <!-- Tabs: Slang vs Bobot Sentimen -->
          <div class="flex border-b border-[#3D261C] font-jetbrains text-[11px] font-bold">
            <button id="tabModeSlang" onclick="switchLexiconMode('slang')" class="flex-1 py-1.5 px-3 bg-[#FFFDF9] border-t-2 border-l-2 border-r-2 border-[#3D261C] -mb-[2px] text-[#204e2b]">
              NORMALISASI SLANG
            </button>
            <button id="tabModeBobot" onclick="switchLexiconMode('bobot')" class="flex-1 py-1.5 px-3 bg-[#DDD0B8] border-b-2 border-[#3D261C] text-[#5C3D2E]">
              BOBOT SENTIMEN
            </button>
          </div>

          <!-- Section Form Tambah Slang -->
          <div id="formSectionSlang" class="flex flex-col gap-2.5">
            <div class="flex flex-col gap-1">
              <label class="font-jetbrains text-[10.5px] font-bold text-[#5C3D2E]">KATA GAUL / SLANG (KUNCI):</label>
              <input id="inputSlangText" type="text" placeholder="Misal: 'bgt', 'gaje', 'mantul'"
                class="w-full px-3 py-1.5 bg-[#FFFDF9] border border-[#3D261C] font-fira text-[11px] text-[#2B2118] focus:outline-none focus:ring-1 focus:ring-[#204e2b]" />
            </div>
            <div class="flex flex-col gap-1">
              <label class="font-jetbrains text-[10.5px] font-bold text-[#5C3D2E]">KATA BAKU KBBI (SUBSTITUSI):</label>
              <input id="inputTargetText" type="text" placeholder="Misal: 'banget', 'tidak jelas', 'mantap betul'"
                class="w-full px-3 py-1.5 bg-[#FFFDF9] border border-[#3D261C] font-fira text-[11px] text-[#2B2118] focus:outline-none focus:ring-1 focus:ring-[#204e2b]" />
            </div>
          </div>

          <!-- Section Form Tambah Bobot Sentimen -->
          <div id="formSectionBobot" class="flex flex-col gap-2.5 hidden">
            <div class="flex flex-col gap-1">
              <label class="font-jetbrains text-[10.5px] font-bold text-[#5C3D2E]">KATA KUNCI SENTIMEN:</label>
              <input id="inputSentimentKeyword" type="text" placeholder="Misal: 'terpuji', 'kecewa', 'penipuan'"
                class="w-full px-3 py-1.5 bg-[#FFFDF9] border border-[#3D261C] font-fira text-[11px] text-[#2B2118] focus:outline-none focus:ring-1 focus:ring-[#204e2b]" />
            </div>
            <div class="flex flex-col gap-1">
              <label class="font-jetbrains text-[10.5px] font-bold text-[#5C3D2E]">KATEGORI INTENT:</label>
              <select id="intentCategorySelect" class="w-full px-2.5 py-1.5 bg-[#FFFDF9] border border-[#3D261C] font-fira text-[11px] text-[#2B2118]">
                <option value="praise">PRAISE (Pujian / +Positif)</option>
                <option value="complaint">COMPLAINT (Keluhan / -Negatif)</option>
                <option value="question">QUESTION (Pertanyaan)</option>
                <option value="suggestion">SUGGESTION (Saran)</option>
              </select>
            </div>
            <div class="flex flex-col gap-1">
              <div class="flex items-center justify-between font-fira text-[10.5px]">
                <span class="text-[#5C3D2E]">BOBOT VALENSI:</span>
                <span id="weightContainer" class="font-bold text-[#204e2b]">+2.0</span>
              </div>
              <input id="weightSlider" type="range" min="-3" max="3" step="0.5" value="2" class="w-full accent-[#204e2b]" />
            </div>
          </div>

          <!-- Tombol Simpan Leksikon -->
          <button id="btnSaveLexicon" class="pixel-btn-primary py-2 px-3 font-jetbrains text-[11px] font-bold flex items-center justify-center gap-1.5 shadow-[2px_2px_0px_#1C3918]">
            <span class="material-symbols-outlined text-[16px]">save</span>
            <span id="btnSaveLabel">SIMPAN KE BASIS PENGETAHUAN</span>
          </button>

          <!-- List Entri Leksikon Terpasang -->
          <div class="flex flex-col gap-1.5 pt-2 border-t border-[#3D261C]/20">
            <span class="font-jetbrains text-[10.5px] font-bold text-[#5C3D2E]">ENTRI LEKSIKON AKTIF:</span>
            <div id="lexiconList" class="flex flex-wrap gap-1.5 max-h-[220px] overflow-y-auto p-2 bg-[#FFFDF9] border border-[#3D261C]/40">
              <div class="p-3 text-center w-full font-heading-mono text-[11px] text-[#693B1B]">
                <span class="material-symbols-outlined align-middle animate-spin text-[14px] text-[#2D5A27]">sync</span> Memuat kamus leksikon dari server...
              </div>
            </div>
          </div>
        </div>

      </div>

    </div>

  </main>

  <!-- Tactical Toast Notification -->
  <div id="admin-toast" class="fixed bottom-5 right-5 pixel-card bg-[#204e2b] text-[#FFFDF9] px-4 py-2.5 font-jetbrains text-[11px] font-bold shadow-[4px_4px_0px_#1C3918] hidden items-center gap-2 z-50">
    <span class="material-symbols-outlined text-[18px]">info</span>
    <span id="admin-toast-text">Notifikasi berhasil!</span>
  </div>

  <!-- Script Interactions -->
  <script>
    // Auth Guard (FR-00)
    function checkAdminAuth() {{
      const role = sessionStorage.getItem('nlpayy_role') || 'guest';
      if (role !== 'admin') {{
        alert("Akses Terbatas: Halaman Admin hanya dapat diakses dengan Role Administrator.");
        window.location.href = 'login.html';
      }}
    }}
    checkAdminAuth();

    function logoutAdmin() {{
      sessionStorage.removeItem('nlpayy_role');
      sessionStorage.removeItem('nlpayy_username');
      window.location.href = 'login.html';
    }}

{admin_script}
  </script>
</body>
</html>
"""

with open('admin.html', 'w', encoding='utf-8') as f:
    f.write(admin_html)

print("[✓] Reconstructed admin.html successfully! Size:", len(admin_html))
