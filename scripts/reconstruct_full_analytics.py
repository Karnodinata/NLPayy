import json, re

with open('scripts/captured_analytics_raw.json', 'r', encoding='utf-8') as f:
    raw = json.load(f)

# 1. Head and styles (lines 1 to 109)
head_part = """<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>NLPayy — Dashboard Analitika Sentimen & Intent (Page 2)</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Chakra+Petch:ital,wght@0,400;0,600;0,700;1,400&family=Fira+Code:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;700;800&family=VT323&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@20..48,100..700,0..1,-50..200" />
  <style>
    body {
      background-color: #F4EAD4;
      background-image: 
        linear-gradient(to right, rgba(61, 38, 28, 0.05) 1px, transparent 1px),
        linear-gradient(to bottom, rgba(61, 38, 28, 0.05) 1px, transparent 1px);
      background-size: 8px 8px;
      color: #2B2118;
    }

    .pixel-card {
      background-color: #FAF6EE;
      border: 2px solid #3D261C;
      box-shadow: 4px 4px 0px 0px #3D261C;
    }

    .pixel-inner-box {
      background-color: #F5EEDB;
      border: 1.5px solid #3D261C;
    }

    .pixel-btn-primary {
      background-color: #204e2b;
      color: #FFFDF9;
      border: 2px solid #1C3918;
      box-shadow: 2px 2px 0px 0px #1C3918;
      cursor: pointer;
      transition: all 0.15s ease-in-out;
    }

    .pixel-btn-primary:hover {
      background-color: #276336;
      transform: translate(-1px, -1px);
      box-shadow: 3px 3px 0px 0px #1C3918;
    }

    .pixel-btn-primary:active {
      transform: scale(0.97) translate(1px, 1px);
      box-shadow: 1px 1px 0px 0px #1C3918;
    }

    .pixel-btn-secondary {
      background-color: #EDE2CD;
      color: #2B2118;
      border: 2px solid #3D261C;
      box-shadow: 2px 2px 0px 0px #3D261C;
      cursor: pointer;
      transition: all 0.15s ease-in-out;
    }

    .pixel-btn-secondary:hover {
      background-color: #FFFDF9;
      transform: translate(-1px, -1px);
      box-shadow: 3px 3px 0px 0px #3D261C;
    }

    .pixel-btn-secondary:active {
      transform: scale(0.97) translate(1px, 1px);
      box-shadow: 1px 1px 0px 0px #3D261C;
    }

    /* Custom scrollbars */
    ::-webkit-scrollbar {
      width: 6px;
      height: 6px;
    }
    ::-webkit-scrollbar-track {
      background: #F4EAD4;
    }
    ::-webkit-scrollbar-thumb {
      background: #8C5835;
      border: 1px solid #3D261C;
    }

    /* WORD-STYLE OFFICIAL ACADEMIC DOCUMENT PRINTING */
    @media screen {
      #print-document-word-view {
        display: none !important;
      }
    }

    @media print {
      @page {
        size: A4 portrait;
        margin: 1.5cm 1.2cm 1.5cm 1.2cm;
      }

      body {
        background-color: #FFFFFF !important;
        background-image: none !important;
        color: #000000 !important;
        font-family: 'Times New Roman', Times, serif, 'Calibri', 'Arial', sans-serif !important;
        font-size: 9.5pt !important;
        margin: 0 !important;
        padding: 0 !important;
        -webkit-print-color-adjust: exact !important;
        print-color-adjust: exact !important;
      }

      header,
      footer,
      #analytics-main-dashboard,
      #print-header-official,
      #print-footer-official,
      #hitl-modal,
      #toast-notif,
      .no-print {
        display: none !important;
      }

      main {
        max-width: 100% !important;
        padding: 0 !important;
        margin: 0 !important;
      }

      #print-document-word-view {
        display: block !important;
        width: 100% !important;
        background: #FFFFFF !important;
        color: #000000 !important;
      }

      #print-document-word-view table {
        width: 100% !important;
        border-collapse: collapse !important;
        margin-bottom: 16px !important;
        page-break-inside: auto !important;
      }

      #print-document-word-view tr {
        page-break-inside: avoid !important;
        break-inside: avoid !important;
      }

      #print-document-word-view thead {
        display: table-header-group !important;
      }

      #print-document-word-view th {
        background-color: #F2F2F2 !important;
        color: #000000 !important;
        font-weight: bold !important;
        border: 1px solid #333333 !important;
        padding: 5px 7px !important;
        font-size: 9pt !important;
        -webkit-print-color-adjust: exact !important;
        print-color-adjust: exact !important;
      }

      #print-document-word-view td {
        border: 1px solid #555555 !important;
        padding: 4px 6px !important;
        font-size: 8.5pt !important;
        vertical-align: top !important;
      }
    }
  </style>
</head>
<body class="min-h-screen flex flex-col font-fira text-[#2B2118]">
"""

# Extract navbar and body from Block 2 (lines 200 to 455)
b2_lines = [raw[str(i)] for i in range(200, 456) if str(i) in raw]
b2 = "\n".join(b2_lines)

# Clean KAI references in b2
b2 = b2.replace("PT KERETA API INDONESIA (PERSERO) • MULTI-MODEL NLP BENCHMARK", "MULTI-DOMAIN SOCIAL MEDIA • MULTI-MODEL NLP BENCHMARK")
b2 = b2.replace("PT KAI (Persero)", "Analisis Sentimen & Intent Multi-Model")
b2 = b2.replace("@keretaapikita", "YouTube")
b2 = b2.replace("kai_comments.csv", "comments.csv")
b2 = b2.replace("DEFINISI & FOKUS LAYANAN PT KAI", "DEFINISI & FOKUS INTENT")
b2 = b2.replace("Keluhan operasional gerbong, AC rusak/panas, keterlambatan kereta, atau kendala tiket.", "Keluhan, kritik, protes publik, ketidakpuasan layanan, atau sarkasme/ironi.")
b2 = b2.replace("Pertanyaan terkait jadwal keberangkatan, harga tiket, rute baru, dan ketentuan bagasi.", "Pertanyaan informasi jadwal, harga, rute, tata cara, atau hal teknis.")
b2 = b2.replace("Usulan inovasi penambahan rute KRL, integrasi antarmoda, atau perbaikan armada INKA-KAI.", "Saran, masukan konstruktif, rekomendasi perbaikan, atau usulan fitur.")

# Gap 456 to 484: closing KPI cards & opening Donut chart container
gap_456_484 = """
              </div>
            </div>
          </div>

          <!-- Section 2: Visualisasi Intent Distribution (SVG Donut Chart) -->
          <div class="pixel-card p-4 sm:p-5 flex flex-col gap-4 shadow-[4px_4px_0px_#3D261C]">
            <div class="flex items-center justify-between border-b-2 border-[#3D261C]/30 pb-2">
              <div class="flex items-center gap-2">
                <span class="material-symbols-outlined text-[20px] text-[#204e2b]">pie_chart</span>
                <h2 class="font-jetbrains font-extrabold text-[13px] sm:text-[14px] text-[#2B2118] uppercase">
                  DISTRIBUSI INTENT KORPUS &amp; PROPORSI KATEGORI (FR-09 / UC-05)
                </h2>
              </div>
              <span id="donut-total-badge" class="font-fira text-[10px] font-bold px-2 py-0.5 bg-[#DDD0B8] border border-[#3D261C]">
                TOTAL: 0 SAMPEL
              </span>
            </div>
            
            <div class="grid grid-cols-1 md:grid-cols-12 gap-4 items-center">
              <!-- SVG Donut Chart Area -->
              <div class="md:col-span-5 flex flex-col items-center justify-center p-3">
                <div class="relative w-44 h-44 flex items-center justify-center">
                  <svg id="intent-donut-svg" class="w-full h-full transform -rotate-90" viewBox="0 0 36 36">
                    <path class="text-[#DDD0B8]" stroke-width="4.5" stroke="currentColor" fill="none"
                      d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" />
                    <path id="donut-segment-complaint" stroke-dasharray="0, 100" class="transition-all duration-700 ease-out text-[#BA1A1A]" stroke-width="4.5" stroke="currentColor" fill="none"
                      d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" />
                    <path id="donut-segment-praise" stroke-dasharray="0, 100" class="transition-all duration-700 ease-out text-[#204e2b]" stroke-width="4.5" stroke="currentColor" fill="none"
                      d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" />
                    <path id="donut-segment-question" stroke-dasharray="0, 100" class="transition-all duration-700 ease-out text-[#006699]" stroke-width="4.5" stroke="currentColor" fill="none"
                      d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" />
                    <path id="donut-segment-suggestion" stroke-dasharray="0, 100" class="transition-all duration-700 ease-out text-[#D97706]" stroke-width="4.5" stroke="currentColor" fill="none"
                      d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" />
                  </svg>
                  <div class="absolute flex flex-col items-center justify-center text-center">
                    <span id="donut-center-total" class="font-jetbrains font-extrabold text-[18px] text-[#2B2118]">0</span>
                    <span class="font-fira text-[9px] text-[#5C3D2E] uppercase font-bold">Komentar</span>
                  </div>
                </div>
              </div>
              
              <!-- Intent Legend & Stats List -->
              <div class="md:col-span-7 flex flex-col gap-2">
"""

# Block 3 (lines 485 to 730)
b3_lines = [raw[str(i)] for i in range(485, 731) if str(i) in raw]
b3 = "\n".join(b3_lines)

# Gap 731 to 769: closing Naive Bayes card & opening SVM card
gap_731_769 = """
                    <span id="bm-nb-conf" class="font-bold text-[#2B2118]">90.95%</span>
                  </div>
                  <div class="flex items-center justify-between font-fira text-[10px]">
                    <span class="text-[#5C3D2E]">AVG LATENSI (CPU):</span>
                    <span id="bm-nb-latency" class="font-bold text-[#204e2b]">8.31 ms</span>
                  </div>
                </div>
              </div>

              <!-- Model 3: Support Vector Machine (LinearSVC) -->
              <div id="benchmark-card-svm" class="pixel-inner-box p-3.5 flex flex-col justify-between gap-3 shadow-[2px_2px_0px_#3D261C] transition-all">
                <div class="flex flex-col gap-1 border-b border-[#3D261C]/20 pb-2">
                  <div class="flex items-center justify-between">
                    <span class="font-fira text-[9px] bg-[#DDD0B8] px-1.5 py-0.5 border border-[#3D261C] font-bold text-[#2B2118]">
                      PARADIGMA 3
                    </span>
                    <span class="font-fira text-[9px] text-[#5C3D2E]">CPU CALIBRATED</span>
                  </div>
                  <h3 class="font-jetbrains text-[12px] font-extrabold text-[#2B2118] leading-tight">
                    Support Vector Machine (LinearSVC)
                  </h3>
                  <span class="font-jetbrains text-[9.5px] text-[#5C3D2E]">
                    Margin-Based Hyperplane + Platt Sigmoid Calibration
                  </span>
                </div>
                <div class="flex flex-col gap-1.5">
                  <div class="flex items-center justify-between font-fira text-[10.5px]">
                    <span class="text-[#5C3D2E]">AKURASI BENCHMARK:</span>
                    <span id="bm-svm-acc" class="font-bold text-[#204e2b] text-[13px]">87.72%</span>
                  </div>
                  <div class="flex items-center justify-between font-fira text-[10px]">
                    <span class="text-[#5C3D2E]">RATA-RATA CONFIDENCE:</span>
                    <span id="bm-svm-conf" class="font-bold text-[#2B2118]">83.53%</span>
                  </div>
                  <div class="flex items-center justify-between font-fira text-[10px]">
                    <span class="text-[#5C3D2E]">AVG LATENSI (CPU):</span>
                    <span id="bm-svm-latency" class="font-bold text-[#204e2b]">10.47 ms</span>
                  </div>
                </div>
              </div>
"""

# Block 4 (lines 770 to 872)
b4_lines = [raw[str(i)] for i in range(770, 873) if str(i) in raw]
b4 = "\n".join(b4_lines)

# Gap 873 to 949: Table header columns & tbody
gap_873_949 = """
                  <th class="py-2.5 px-3 border-r border-[#3D261C]">KOMENTAR ASLI (RAW TEXT)</th>
                  <th class="py-2.5 px-3 border-r border-[#3D261C] w-36 text-center">INTENT TERDETEKSI</th>
                  <th class="py-2.5 px-3 border-r border-[#3D261C] w-32 text-center">KEYAKINAN / MODEL</th>
                  <th class="py-2.5 px-3 w-28 text-center">AKSI HITL</th>
                </tr>
              </thead>
              <tbody id="comments-table-body" class="font-fira text-[11px] divide-y divide-[#3D261C]/20 bg-[#FFFDF9]">
                <tr>
                  <td colspan="6" class="p-8 text-center text-[#5C3D2E] font-jetbrains text-[12px]">
                    <span class="material-symbols-outlined align-middle animate-spin text-[20px] text-[#204e2b]">progress_activity</span>
                    <span class="ml-2">Memuat dan menganalisis dataset komentar publik...</span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          <!-- Pagination and Table Controls -->
          <div class="flex flex-col sm:flex-row items-center justify-between gap-3 pt-3 border-t-2 border-[#3D261C]/20">
            <div class="font-jetbrains text-[11px] text-[#5C3D2E]">
              <span id="pagination-info">Menampilkan 0 - 0 dari 0 data</span>
            </div>
            <div id="pagination-controls" class="flex items-center gap-1.5 flex-wrap">
"""

# Block 5 (lines 950 to 990)
b5_lines = [raw[str(i)] for i in range(950, 991) if str(i) in raw]
b5 = "\n".join(b5_lines)

# Modal and closing
footer_and_modal = """
        </div>
      </div>
    </div>
    
    <!-- Container Khusus Dokumen Laporan Resmi Word-Style (Hanya Tampil Saat Cetak / Export PDF) -->
    <div id="print-document-word-view" class="hidden"></div>
  </main>

  <!-- Formal Academic Footer -->
  <footer class="w-full bg-[#E2D5BE] border-t-[3px] border-[#3D261C] mt-auto">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 py-3.5 flex flex-col md:flex-row items-center justify-between gap-3">
      <div class="flex items-center gap-2 text-[#5C3D2E] font-jetbrains text-[10.5px] font-semibold flex-wrap justify-center">
        <span>SKRIPSI TEKNIK INFORMATIKA</span>
        <span>•</span>
        <span>DECOUPLED FASTAPI BACKEND</span>
        <span>•</span>
        <span>MULTI-MODEL NLP PIPELINE (4 ENGINES)</span>
      </div>
      <div class="flex items-center gap-2.5 text-[#5C3D2E] font-fira text-[9.5px]">
        <span class="px-2 py-0.5 bg-[#FFFDF9] border border-[#3D261C] font-bold text-[#204e2b]">
          INDOBERT &amp; MULTI-MODEL CORE
        </span>
        <span>© 2026 NLPAYY RESEARCH LAB</span>
      </div>
    </div>
  </footer>

  <!-- Modal HITL Koreksi -->
  <div id="hitl-modal" class="fixed inset-0 bg-[#3D261C]/60 backdrop-blur-[2px] z-50 hidden items-center justify-center p-4">
    <div class="pixel-card w-full max-w-lg p-5 flex flex-col gap-4 shadow-[6px_6px_0px_#1C3918]">
      <div class="flex items-center justify-between border-b-2 border-[#3D261C]/30 pb-2.5">
        <div class="flex items-center gap-2">
          <span class="material-symbols-outlined text-[#BA1A1A]">verified_user</span>
          <h3 class="font-jetbrains font-extrabold text-[14px] text-[#2B2118]">
            HUMAN-IN-THE-LOOP (HITL) KOREKSI LABEL
          </h3>
        </div>
        <button onclick="closeCorrectionModal()" class="text-[#5C3D2E] hover:text-[#BA1A1A] font-bold text-[18px]">✕</button>
      </div>
      
      <div class="pixel-inner-box p-3 flex flex-col gap-1.5 text-[11px] font-fira">
        <div class="flex items-center justify-between">
          <span class="text-[#5C3D2E]">ID KOMENTAR:</span>
          <span id="modal-comment-id" class="font-bold text-[#204e2b]">#0001</span>
        </div>
        <div class="flex items-center justify-between">
          <span class="text-[#5C3D2E]">MODEL ASAL:</span>
          <span id="modal-model-origin" class="font-bold text-[#2B2118]">IndoBERT (Fine-Tuned)</span>
        </div>
        <div class="flex items-center justify-between">
          <span class="text-[#5C3D2E]">PREDIKSI AWAL:</span>
          <span id="modal-current-intent" class="font-bold text-[#BA1A1A]">COMPLAINT</span>
        </div>
      </div>

      <div class="flex flex-col gap-2">
        <label class="font-jetbrains text-[11px] font-bold text-[#2B2118]">PILIH KATEGORI KOREKSI (GROUND TRUTH):</label>
        <div class="grid grid-cols-2 gap-2 font-fira text-[11px]">
          <label class="flex items-center gap-2 p-2 bg-[#FFFDF9] border border-[#3D261C] cursor-pointer hover:bg-[#F5EEDB]">
            <input type="radio" name="target-intent" value="complaint" class="accent-[#BA1A1A]" />
            <span class="font-bold text-[#BA1A1A]">COMPLAINT (Keluhan)</span>
          </label>
          <label class="flex items-center gap-2 p-2 bg-[#FFFDF9] border border-[#3D261C] cursor-pointer hover:bg-[#F5EEDB]">
            <input type="radio" name="target-intent" value="praise" class="accent-[#204e2b]" />
            <span class="font-bold text-[#204e2b]">PRAISE (Pujian)</span>
          </label>
          <label class="flex items-center gap-2 p-2 bg-[#FFFDF9] border border-[#3D261C] cursor-pointer hover:bg-[#F5EEDB]">
            <input type="radio" name="target-intent" value="question" class="accent-[#006699]" />
            <span class="font-bold text-[#006699]">QUESTION (Tanya)</span>
          </label>
          <label class="flex items-center gap-2 p-2 bg-[#FFFDF9] border border-[#3D261C] cursor-pointer hover:bg-[#F5EEDB]">
            <input type="radio" name="target-intent" value="suggestion" checked class="accent-[#D97706]" />
            <span class="font-bold text-[#D97706]">SUGGESTION (Saran)</span>
          </label>
        </div>
      </div>

      <div class="flex flex-col gap-1.5">
        <label class="font-jetbrains text-[10.5px] font-bold text-[#5C3D2E]">CATATAN AUDIT / ALASAN KOREKSI (OPSIONAL):</label>
        <input id="correction-notes" type="text" placeholder="Misal: Frasa pujian bernada kritik/sarkasme..." 
          class="w-full px-3 py-1.5 bg-[#FFFDF9] border border-[#3D261C] font-fira text-[11px] text-[#2B2118] focus:outline-none focus:ring-1 focus:ring-[#204e2b]" />
      </div>

      <div class="flex items-center justify-end gap-2 pt-2 border-t border-[#3D261C]/20">
        <button onclick="closeCorrectionModal()" class="pixel-btn-secondary px-3.5 py-1.5 font-jetbrains text-[11px] font-bold">BATAL</button>
        <button onclick="submitCorrection()" class="pixel-btn-primary px-4 py-1.5 font-jetbrains text-[11px] font-bold flex items-center gap-1.5">
          <span class="material-symbols-outlined text-[16px]">save</span>
          <span>SIMPAN KOREKSI HITL</span>
        </button>
      </div>
    </div>
  </div>

  <!-- Tactical Toast Notification -->
  <div id="toast-notif" class="fixed bottom-5 right-5 pixel-card bg-[#204e2b] text-[#FFFDF9] px-4 py-2.5 font-jetbrains text-[11px] font-bold shadow-[4px_4px_0px_#1C3918] hidden items-center gap-2 z-50">
    <span class="material-symbols-outlined text-[18px]">check_circle</span>
    <span id="toast-text">Notifikasi berhasil!</span>
  </div>
"""

# Now JavaScript logic (combining patch_analytics.py + patch_analytics_features.py + patch_pdf_word_style.py)
with open('scripts/patch_analytics.py', 'r', encoding='utf-8') as f:
    ana_p = f.read()

m_js = re.search(r"analytics_js = '''\s*<script>([\s\S]*?)</script>\s*'''", ana_p)
js_body = m_js.group(1) if m_js else ''

# Clean word export in JS
with open('scripts/patch_pdf_word_style.py', 'r', encoding='utf-8') as f:
    pdf_p = f.read()

m_export = re.search(r"new_export_fn = '''([\s\S]*?)'''", pdf_p)
export_code = m_export.group(1) if m_export else ''

# Replace the export button listener
js_body = re.sub(
    r'// PDF Export Action \(Print to PDF via browser\)[\s\S]*?window\.print\(\);\s*\}\,\s*350\);\s*\}\);',
    export_code,
    js_body
)

# Clean all KAI hardcoded texts
js_body = js_body.replace("PT KERETA API INDONESIA (PERSERO) • MULTI-MODEL NLP BENCHMARK", "MULTI-DOMAIN SOCIAL MEDIA • MULTI-MODEL NLP BENCHMARK")
js_body = js_body.replace("PT KAI (Persero)", "Analisis Sentimen & Intent Multi-Model")
js_body = js_body.replace("@keretaapikita", "YouTube")
js_body = js_body.replace("kai_comments.csv", "comments.csv")
js_body = js_body.replace("kai_instagram_comments.csv", "comments.csv")
js_body = js_body.replace("YouTube Video Kanal Kereta Api Kita (@keretaapikita)", "YouTube Video")
js_body = js_body.replace("PT KAI NLP Research Platform", "Multi-Model NLP Research Platform")
js_body = js_body.replace("PT KAI", "Platform NLP")

full_script_tag = f"""
  <script>
{js_body}
  </script>
"""

full_html = head_part + b2 + gap_456_484 + b3 + gap_731_769 + b4 + gap_873_949 + b5 + footer_and_modal + full_script_tag + "\n</body>\n</html>"

with open('analytics.html', 'w', encoding='utf-8') as f:
    f.write(full_html)

print("[✓] Generated full analytics.html successfully! Size:", len(full_html))
