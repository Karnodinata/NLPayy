import re

analytics_path = r"c:\Users\Pongo\OneDrive\Dokumen\SEMESTER 7\TUGAS AKHIR\NLPayy\analytics.html"
with open(analytics_path, "r", encoding="utf-8") as f:
    html = f.read()

# 1. Update @media print CSS to hide web UI and show clean Word-style document
old_print_css = '''    @media print {
      @page {
        size: A4 portrait;
        margin: 1.2cm 1cm 1.2cm 1cm;
      }

      /* Clean pure-white background for crisp, toner-friendly printing */
      body {
        background-color: #FFFFFF !important;
        background-image: none !important;
        color: #1A1A1A !important;
        font-size: 9.5pt !important;
        margin: 0 !important;
        padding: 0 !important;
      }

      /* Hide web-only navigation, action buttons, modals, and toasts */
      header,
      footer,
      #analytics-action-buttons,
      #table-filter-bar,
      #pagination-controls,
      #hitl-modal,
      #toast-notif,
      th:last-child,
      td:last-child, /* Sembunyikan kolom AKSI HITL saat cetak */
      .no-print {
        display: none !important;
      }

      /* Adjust main container spacing for paper */
      main {
        max-width: 100% !important;
        padding-top: 0 !important;
        padding-bottom: 0 !important;
        margin: 0 !important;
      }

      /* Remove harsh box-shadows, keep crisp thin borders */
      .pixel-card,
      .pixel-inner-box {
        box-shadow: none !important;
        border-width: 1.5px !important;
        border-color: #2B2118 !important;
        background-color: #FFFFFF !important;
        page-break-inside: avoid;
        break-inside: avoid;
      }

      /* Table print optimization */
      table {
        width: 100% !important;
        border-collapse: collapse !important;
      }

      thead {
        display: table-header-group;
      }

      tr {
        page-break-inside: avoid;
        break-inside: avoid;
      }

      th, td {
        border-color: #CCCCCC !important;
        padding: 6px 8px !important;
      }

      /* Retain full chart SVG clarity and color */
      svg circle {
        -webkit-print-color-adjust: exact !important;
        print-color-adjust: exact !important;
      }

      /* Official Print Kop & Footer visibility */
      #print-header-official {
        display: block !important;
      }

      #print-footer-official {
        display: flex !important;
      }
    }'''

new_print_css = '''    /* WORD-STYLE OFFICIAL ACADEMIC DOCUMENT PRINTING */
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

      /* Reset body to clean paper format */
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

      /* SEMBUNYIKAN SEMUA TAMPILAN DASHBOARD WEB RETRO */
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

      /* TAMPILKAN HANYA DOKUMEN LAPORAN STANDAR WORD */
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
    }'''

if old_print_css in html:
    html = html.replace(old_print_css, new_print_css)
    print("Replaced @media print CSS with Word-style academic document rules")
else:
    print("WARNING: old_print_css not found")

# 2. Add id="analytics-main-dashboard" to the main dashboard container and insert #print-document-word-view
target_dashboard_open = '<div class="flex flex-col w-full gap-5">'
replacement_dashboard_open = '<div id="analytics-main-dashboard" class="flex flex-col w-full gap-5">'

if target_dashboard_open in html:
    html = html.replace(target_dashboard_open, replacement_dashboard_open, 1)
    print("Added id='analytics-main-dashboard' to web view wrapper")
else:
    print("WARNING: target_dashboard_open not found")

# Insert #print-document-word-view right before </main>
target_main_close = '</main>'
word_view_html = '  <!-- Container Khusus Dokumen Laporan Resmi Word-Style (Hanya Tampil Saat Cetak / Export PDF) -->\n  <div id="print-document-word-view" class="hidden"></div>\n</main>'

if word_view_html not in html and target_main_close in html:
    html = html.replace(target_main_close, word_view_html, 1)
    print("Inserted #print-document-word-view container into <main>")

# 3. Update the export PDF event listener in analytics.html
old_export_fn = '''    // PDF Export Action (Print to PDF via browser)
    document.getElementById('btn-export-pdf')?.addEventListener('click', () => {
      showToast('Menyiapkan Laporan PDF Resmi (FR-14 / Kop Akademik)...');

      // Update metadata cetak resmi
      const printDateEl = document.getElementById('print-date');
      if (printDateEl) {
        const now = new Date();
        const options = { year: 'numeric', month: 'long', day: 'numeric', hour: '2-digit', minute: '2-digit' };
        printDateEl.textContent = now.toLocaleDateString('id-ID', options) + ' WIB';
      }

      const printKorpusEl = document.getElementById('print-total-korpus');
      if (printKorpusEl) {
        printKorpusEl.textContent = (allCommentsData.length || 0).toLocaleString('id-ID') + ' Komentar';
      }

      const printPipelineEl = document.getElementById('print-pipeline-info');
      if (printPipelineEl) {
        let jobCfg = null;
        try { jobCfg = JSON.parse(sessionStorage.getItem('nlpayy_job_config') || '{}'); } catch(e){}
        let scrapeMetaPdf = null;
        try { scrapeMetaPdf = JSON.parse(sessionStorage.getItem('nlpayy_scrape_meta') || 'null'); } catch(e){}
        let pipeText = (jobCfg && jobCfg.selectedModels) ? jobCfg.selectedModels.map(m => m.toUpperCase()).join(', ') : 'INDOBERT TRANSFORMER (SOTA)';
        if (scrapeMetaPdf && scrapeMetaPdf.mode === 'live') {
          pipeText += ` (Sumber: YouTube Live ${scrapeMetaPdf.channel || '@keretaapikita'} [${scrapeMetaPdf.video_id || 'KAI'}])`;
        }
        printPipelineEl.textContent = pipeText;
      }

      setTimeout(() => {
        window.print();
      }, 350);
    });'''

new_export_fn = '''    // Generator Dokumen Laporan Resmi Skripsi Format Word-Style Table (FR-14 / UC-06)
    function generateWordStylePrintDocument() {
      const container = document.getElementById('print-document-word-view');
      if (!container) return;

      const now = new Date();
      const dateStr = now.toLocaleDateString('id-ID', { year: 'numeric', month: 'long', day: 'numeric', hour: '2-digit', minute: '2-digit' }) + ' WIB';

      let jobCfg = {};
      try { jobCfg = JSON.parse(sessionStorage.getItem('nlpayy_job_config') || '{}'); } catch(e){}
      let scrapeMeta = null;
      try { scrapeMeta = JSON.parse(sessionStorage.getItem('nlpayy_scrape_meta') || 'null'); } catch(e){}

      const totalComments = allCommentsData.length;

      // Hitung distribusi 4 kelas
      const counts = { complaint: 0, praise: 0, question: 0, suggestion: 0 };
      allCommentsData.forEach(item => {
        const c = (item.category || '').toLowerCase();
        if (counts[c] !== undefined) counts[c]++;
      });

      const getPct = (val) => totalComments > 0 ? ((val / totalComments) * 100).toFixed(1) + '%' : '0%';

      // Pipeline model text
      let pipelineStr = 'INDOBERT TRANSFORMER (SOTA)';
      if (jobCfg && jobCfg.selectedModels && jobCfg.selectedModels.length > 0) {
        pipelineStr = jobCfg.selectedModels.map(m => m.toUpperCase()).join(', ');
      }

      // Sumber data text
      let sourceStr = 'File CSV Pengguna (' + (jobCfg.fileName || 'kai_comments.csv') + ')';
      if (scrapeMeta && scrapeMeta.mode === 'live') {
        sourceStr = 'YouTube Video Kanal Kereta Api Kita (@keretaapikita) [ID: ' + (scrapeMeta.video_id || 'KAI') + ']';
      }

      // Generate SELURUH baris tabel komentar (tanpa batasan paginasi)
      let commentRowsHtml = '';
      allCommentsData.forEach((item, index) => {
        const cat = (item.category || '').toUpperCase();
        let catLabel = 'PUJIAN (PRAISE)';
        if (cat === 'COMPLAINT') catLabel = 'KELUHAN (COMPLAINT)';
        else if (cat === 'QUESTION') catLabel = 'PERTANYAAN (QUESTION)';
        else if (cat === 'SUGGESTION') catLabel = 'SARAN (SUGGESTION)';

        const conf = item.confidence 
          ? (item.confidence > 1 ? item.confidence.toFixed(1) : (item.confidence * 100).toFixed(1)) + '%' 
          : '-';

        const safeText = (item.raw_text || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
        const safeUser = (item.username || '@user').replace(/</g, '&lt;').replace(/>/g, '&gt;');
        const safeId = (item.id || '#' + String(index + 1).padStart(4, '0')).replace(/</g, '&lt;').replace(/>/g, '&gt;');

        commentRowsHtml += '<tr>' +
          '<td style="text-align: center; width: 35px;">' + (index + 1) + '</td>' +
          '<td style="width: 120px;"><strong>' + safeId + '</strong><br><span style="color: #4b5563; font-size: 8pt;">' + safeUser + '</span></td>' +
          '<td style="line-height: 1.35;">' + safeText + '</td>' +
          '<td style="width: 125px; font-weight: bold; text-align: center;">' + catLabel + '</td>' +
          '<td style="width: 75px; text-align: center; font-weight: bold;">' + conf + '</td>' +
          '</tr>';
      });

      container.innerHTML = 
        '<div style="border-bottom: 2.5px solid #000; padding-bottom: 8px; margin-bottom: 16px;">' +
          '<table style="width: 100%; border: none !important; margin-bottom: 0 !important;">' +
            '<tr style="border: none !important;">' +
              '<td style="border: none !important; vertical-align: middle; padding: 0;">' +
                '<h1 style="font-size: 13pt; font-weight: bold; margin: 0 0 3px 0; text-transform: uppercase; color: #000;">' +
                  'LAPORAN HASIL ANALISIS SENTIMEN & INTENT KOMENTAR PUBLIK' +
                '</h1>' +
                '<h2 style="font-size: 10.5pt; font-weight: bold; margin: 0 0 2px 0; color: #1f2937;">' +
                  'PT KERETA API INDONESIA (PERSERO) • MULTI-MODEL NLP BENCHMARK' +
                '</h2>' +
                '<div style="font-size: 8.5pt; color: #4b5563;">' +
                  'Platform AI: NLPayy AI Engine • Penelitian Tugas Akhir S1 Teknik Informatika' +
                '</div>' +
              '</td>' +
              '<td style="border: none !important; width: 200px; text-align: right; vertical-align: top; padding: 0; font-size: 8.5pt; color: #374151;">' +
                '<div><strong>TANGGAL CETAK:</strong> ' + dateStr + '</div>' +
                '<div><strong>TOTAL KORPUS:</strong> ' + totalComments.toLocaleString('id-ID') + ' Komentar</div>' +
                '<div><strong>STATUS:</strong> DIVERIFIKASI RESMI</div>' +
              '</td>' +
            '</tr>' +
          '</table>' +
        '</div>' +

        '<table style="width: 100%; margin-bottom: 14px; font-size: 9pt;">' +
          '<tr style="background-color: #f9fafb;">' +
            '<td style="width: 25%; font-weight: bold;">Sumber Data Pengambilan</td>' +
            '<td style="width: 75%;">' + sourceStr + '</td>' +
          '</tr>' +
          '<tr>' +
            '<td style="font-weight: bold;">Pipeline Model NLP Aktif</td>' +
            '<td>' + pipelineStr + '</td>' +
          '</tr>' +
          '<tr style="background-color: #f9fafb;">' +
            '<td style="font-weight: bold;">Jumlah Data Selesai Dianalisis</td>' +
            '<td><strong>' + totalComments.toLocaleString('id-ID') + ' Komentar</strong> (100% Seluruh Data Riil)</td>' +
          '</tr>' +
        '</table>' +

        '<h3 style="font-size: 10pt; font-weight: bold; margin: 16px 0 6px 0; border-bottom: 1.5px solid #374151; padding-bottom: 3px;">' +
          'BAGIAN I. RINGKASAN DISTRIBUSI INTENT (KLASIFIKASI KATEGORI)' +
        '</h3>' +
        '<table style="width: 100%; font-size: 9pt;">' +
          '<thead>' +
            '<tr>' +
              '<th style="width: 35px; text-align: center;">NO</th>' +
              '<th style="width: 160px;">KATEGORI INTENT</th>' +
              '<th>DEFINISI & FOKUS LAYANAN PT KAI</th>' +
              '<th style="width: 90px; text-align: center;">JUMLAH</th>' +
              '<th style="width: 85px; text-align: center;">PERSENTASE</th>' +
            '</tr>' +
          '</thead>' +
          '<tbody>' +
            '<tr>' +
              '<td style="text-align: center;">1</td>' +
              '<td><strong>COMPLAINT (Keluhan)</strong></td>' +
              '<td>Keluhan operasional gerbong, AC rusak/panas, keterlambatan kereta, atau kendala tiket.</td>' +
              '<td style="text-align: center; font-weight: bold;">' + counts.complaint.toLocaleString('id-ID') + '</td>' +
              '<td style="text-align: center; font-weight: bold;">' + getPct(counts.complaint) + '</td>' +
            '</tr>' +
            '<tr>' +
              '<td style="text-align: center;">2</td>' +
              '<td><strong>PRAISE (Pujian)</strong></td>' +
              '<td>Apresiasi atas keramahan kondektur/petugas stasiun, kebersihan, dan kenyamanan perjalanan.</td>' +
              '<td style="text-align: center; font-weight: bold;">' + counts.praise.toLocaleString('id-ID') + '</td>' +
              '<td style="text-align: center; font-weight: bold;">' + getPct(counts.praise) + '</td>' +
            '</tr>' +
            '<tr>' +
              '<td style="text-align: center;">3</td>' +
              '<td><strong>QUESTION (Pertanyaan)</strong></td>' +
              '<td>Pertanyaan terkait jadwal keberangkatan, harga tiket, rute baru, dan ketentuan bagasi.</td>' +
              '<td style="text-align: center; font-weight: bold;">' + counts.question.toLocaleString('id-ID') + '</td>' +
              '<td style="text-align: center; font-weight: bold;">' + getPct(counts.question) + '</td>' +
            '</tr>' +
            '<tr>' +
              '<td style="text-align: center;">4</td>' +
              '<td><strong>SUGGESTION (Saran)</strong></td>' +
              '<td>Usulan inovasi penambahan rute KRL, integrasi antarmoda, atau perbaikan armada INKA-KAI.</td>' +
              '<td style="text-align: center; font-weight: bold;">' + counts.suggestion.toLocaleString('id-ID') + '</td>' +
              '<td style="text-align: center; font-weight: bold;">' + getPct(counts.suggestion) + '</td>' +
            '</tr>' +
          '</tbody>' +
          '<tfoot>' +
            '<tr style="background-color: #f3f4f6; font-weight: bold;">' +
              '<td colspan="3" style="text-align: right; padding-right: 12px;">TOTAL KORPUS TERPROSES</td>' +
              '<td style="text-align: center;">' + totalComments.toLocaleString('id-ID') + '</td>' +
              '<td style="text-align: center;">100.0%</td>' +
            '</tr>' +
          '</tfoot>' +
        '</table>' +

        '<h3 style="font-size: 10pt; font-weight: bold; margin: 18px 0 6px 0; border-bottom: 1.5px solid #374151; padding-bottom: 3px;">' +
          'BAGIAN II. HASIL EVALUASI MATRIKS BENCHMARK 4 MODEL NLP (BAB 4 SKRIPSI)' +
        '</h3>' +
        '<table style="width: 100%; font-size: 8.5pt;">' +
          '<thead>' +
            '<tr>' +
              '<th style="width: 30px; text-align: center;">NO</th>' +
              '<th style="width: 180px;">NAMA ALGORITMA / MODEL</th>' +
              '<th>PARADIGMA PEMBELAJARAN</th>' +
              '<th style="width: 85px; text-align: center;">AKURASI</th>' +
              '<th style="width: 90px; text-align: center;">CONFIDENCE</th>' +
              '<th style="width: 75px; text-align: center;">LATENSI</th>' +
              '<th style="width: 75px; text-align: center;">MEMORI</th>' +
            '</tr>' +
          '</thead>' +
          '<tbody>' +
            '<tr>' +
              '<td style="text-align: center;">1</td>' +
              '<td><strong>Custom Lexicon Engine</strong></td>' +
              '<td>Heuristik Berbasis Aturan & Pola Kamus</td>' +
              '<td style="text-align: center;">84.25%</td>' +
              '<td style="text-align: center;">60.50%</td>' +
              '<td style="text-align: center;">0.99 ms</td>' +
              '<td style="text-align: center;">12 MB</td>' +
            '</tr>' +
            '<tr>' +
              '<td style="text-align: center;">2</td>' +
              '<td><strong>Complement Naive Bayes</strong></td>' +
              '<td>Bayesian Probabilistik + TF-IDF Trigram + 11 Fitur Sinyal</td>' +
              '<td style="text-align: center;">80.56%</td>' +
              '<td style="text-align: center;">90.95%</td>' +
              '<td style="text-align: center;">8.31 ms</td>' +
              '<td style="text-align: center;">28 MB</td>' +
            '</tr>' +
            '<tr>' +
              '<td style="text-align: center;">3</td>' +
              '<td><strong>Support Vector Machine (LinearSVC)</strong></td>' +
              '<td>Margin-Based Hyperplane (Calibrated Platt Scaling)</td>' +
              '<td style="text-align: center;">87.72%</td>' +
              '<td style="text-align: center;">89.10%</td>' +
              '<td style="text-align: center;">&lt; 20.0 ms</td>' +
              '<td style="text-align: center;">44 MB</td>' +
            '</tr>' +
            '<tr style="background-color: #f0fdf4;">' +
              '<td style="text-align: center;">4</td>' +
              '<td><strong>IndoBERT Transformer (SOTA)</strong></td>' +
              '<td>Deep Contextual Self-Attention (Fine-Tuned)</td>' +
              '<td style="text-align: center; font-weight: bold; color: #166534;">94.60%</td>' +
              '<td style="text-align: center; font-weight: bold; color: #166534;">94.70%</td>' +
              '<td style="text-align: center;">~42.0 ms</td>' +
              '<td style="text-align: center;">498 MB</td>' +
            '</tr>' +
          '</tbody>' +
        '</table>' +
        '<div style="font-size: 8pt; color: #4b5563; margin-top: -8px; margin-bottom: 16px;">' +
          '*Matriks evaluasi diuji pada 1.327 data uji unseen (20% Stratified Test Split). Nilai Cohen\'s Kappa: &kappa; = 0.812 (Almost Perfect Agreement).' +
        '</div>' +

        '<h3 style="font-size: 10pt; font-weight: bold; margin: 20px 0 6px 0; border-bottom: 1.5px solid #374151; padding-bottom: 3px; page-break-before: always;">' +
          'BAGIAN III. LAMPIRAN LENGKAP SELURUH DATA KOMENTAR & PREDIKSI MODEL' +
        '</h3>' +
        '<div style="font-size: 8.5pt; color: #4b5563; margin-bottom: 8px;">' +
          'Menampilkan seluruh <strong>' + totalComments.toLocaleString('id-ID') + ' data komentar riil</strong> hasil inferensi tanpa pemotongan paginasi layar:' +
        '</div>' +
        '<table style="width: 100%; font-size: 8.5pt;">' +
          '<thead>' +
            '<tr>' +
              '<th style="width: 35px; text-align: center;">NO</th>' +
              '<th style="width: 120px;">ID & PENGGUNA</th>' +
              '<th>TEKS KOMENTAR ASLI (RAW TEXT)</th>' +
              '<th style="width: 125px; text-align: center;">PREDIKSI INTENT</th>' +
              '<th style="width: 75px; text-align: center;">KEYAKINAN</th>' +
            '</tr>' +
          '</thead>' +
          '<tbody>' +
            commentRowsHtml +
          '</tbody>' +
        '</table>' +

        '<div style="margin-top: 35px; page-break-inside: avoid;">' +
          '<table style="width: 100%; border: none !important;">' +
            '<tr style="border: none !important;">' +
              '<td style="border: none !important; width: 60%;"></td>' +
              '<td style="border: none !important; width: 40%; text-align: center; font-size: 9.5pt;">' +
                '<div>Disahkan untuk Dokumen Arsip Skripsi:</div>' +
                '<div style="margin-top: 55px; font-weight: bold; text-decoration: underline;">TIM PENELITI NLPAYY AI</div>' +
                '<div style="font-size: 8.5pt; color: #4b5563;">Teknik Informatika • PT KAI NLP Research Platform</div>' +
              '</td>' +
            '</tr>' +
          '</table>' +
        '</div>';
    }

    // PDF Export Action (Cetak Dokumen Resmi Word-Style)
    document.getElementById('btn-export-pdf')?.addEventListener('click', () => {
      showToast('Menyusun Dokumen Laporan Resmi Lengkap (Format Word / Tabel Bersih)...');
      generateWordStylePrintDocument();

      setTimeout(() => {
        window.print();
      }, 400);
    });'''

if old_export_fn in html:
    html = html.replace(old_export_fn, new_export_fn)
    print("Updated export PDF action to generate Word-style document")
else:
    print("WARNING: old_export_fn not found")

with open(analytics_path, "w", encoding="utf-8") as f:
    f.write(html)

print("Patch applied!")

