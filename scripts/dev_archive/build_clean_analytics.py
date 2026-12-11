import os

analytics_html = """<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>NLPayy — Dashboard Analitika Sentimen &amp; Intent (Page 2)</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Chakra+Petch:ital,wght@0,400;0,600;0,700;1,400&family=Fira+Code:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;700;800&family=VT323&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@20..48,100..700,0..1,-50..200" />
  <style>
    body, * {
      image-rendering: pixelated;
    }

    .font-jetbrains {
      font-family: 'JetBrains Mono', monospace;
    }

    .font-fira {
      font-family: 'Fira Code', monospace;
    }

    /* Retro Pixel Card Styling */
    .pixel-card {
      background-color: #E2D5BE;
      border: 3px solid #3D261C;
      box-shadow: 4px 4px 0px 0px #3D261C;
    }

    .pixel-card-sub {
      background-color: #DDD0B8;
      border: 2px solid #3D261C;
      box-shadow: 3px 3px 0px 0px #3D261C;
    }

    .pixel-inner-box {
      background-color: #FFFDF9;
      border: 2px solid #3D261C;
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

    .pulse-emerald {
      animation: pulse-emerald 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
    }

    @keyframes pulse-emerald {
      0%, 100% { opacity: 1; transform: scale(1); }
      50% { opacity: 0.4; transform: scale(0.85); }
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
<body class="bg-[#F3EEDD] font-jetbrains text-[#2B2118] antialiased min-h-screen flex flex-col justify-between selection:bg-[#204e2b] selection:text-[#FFFDF9]">

  <!-- Top Sticky Navigation Bar -->
  <header class="fixed top-0 left-0 right-0 z-50 bg-[#E2D5BE] border-b-[3px] border-[#3D261C] shadow-[0_3px_0px_0px_#3D261C]">
    <div class="h-16 max-w-7xl mx-auto px-4 sm:px-6 flex items-center justify-between gap-4">
      <div class="flex items-center gap-3 shrink-0">
        <img alt="NLPayy Emblem" class="h-8 w-auto object-contain border-2 border-[#3D261C] p-0.5 bg-[#FFFDF9] shadow-[2px_2px_0px_#3D261C]"
          src="https://lh3.googleusercontent.com/aida-public/AB6AXuAZdI0-4KgSDOJbQo49W1r3hrvey4wUxUFfxYBlU2CoUUt-AB-xECFWZjzjsux1jMHKcJ3vUyLCKHAjs0AOL-qGn9PzqAsp6rFo0hkUhJkhLLihLsUidnJS97NhoWOyDo_pcc4PRXOR9-w9ngmQZQEAII4HmQwN8TN2myHlttx--wDoQ9JwgKOiygICmbOCahKXISXXtTQnwjx1O_5_N6unBQVbOIyY38RY5L4SYs4lC6nfZAIstaB9sw" />
        <div class="flex flex-col">
          <div class="flex items-center gap-2">
            <span class="font-jetbrains text-[15px] font-extrabold tracking-tight text-[#204e2b]">NLPayy</span>
            <span class="px-1.5 py-0.2 bg-[#D99B26] text-[#2B2118] font-jetbrains text-[9px] uppercase border border-[#3D261C] font-extrabold shadow-[1px_1px_0px_#3D261C]">FASTAPI ENGINE</span>
          </div>
          <span class="hidden md:inline text-[#5C3D2E] font-jetbrains text-[10px] font-semibold">Klasifikasi Sentimen &amp; Intent Komentar</span>
        </div>
      </div>
      
      <!-- Navigation Bar -->
      <nav class="hidden md:flex items-center gap-1.5 p-1 bg-[#DDD0B8] border-2 border-[#3D261C] shadow-[2px_2px_0px_#3D261C]">
        <a class="px-3 py-1.5 text-[#3D261C] hover:bg-[#FFFDF9] font-jetbrains text-[11px] font-bold border border-transparent hover:border-[#3D261C] transition-all flex items-center gap-1.5"
          data-path="data-ingestion-config" href="ingestion.html">
          <span class="material-symbols-outlined text-[15px]">input</span> [1] INGESTION
        </a>
        <a class="px-3 py-1.5 bg-[#204e2b] text-[#FFFDF9] font-jetbrains text-[11px] font-bold border border-[#1C3918] shadow-[1px_1px_0px_#1C3918] flex items-center gap-1.5"
          data-path="analytics-dashboard-report" href="analytics.html">
          <span class="material-symbols-outlined text-[15px]">analytics</span> [2] ANALYTICS
        </a>
        <a class="px-3 py-1.5 text-[#3D261C] hover:bg-[#FFFDF9] font-jetbrains text-[11px] font-bold border border-transparent hover:border-[#3D261C] transition-all flex items-center gap-1.5"
          data-path="panel-admin" href="admin.html">
          <span class="material-symbols-outlined text-[15px]">shield</span> [3] ADMIN (HITL)
        </a>
      </nav>

      <!-- Technical Status & Role Badge -->
      <div class="flex items-center gap-2.5 shrink-0">
        <div class="hidden xl:flex items-center gap-2 font-fira text-[10px]">
          <span class="flex items-center gap-1.5 bg-[#FFFDF9] px-2 py-1 border border-[#3D261C] font-bold text-[#204e2b] shadow-[1px_1px_0px_#3D261C]">
            <span class="w-2 h-2 bg-[#204e2b] inline-block pulse-emerald"></span>FASTAPI: ONLINE
          </span>
          <span class="bg-[#FFFDF9] px-2 py-1 border border-[#3D261C] text-[#5C3D2E] shadow-[1px_1px_0px_#3D261C]">WORKER: 4</span>
        </div>
        <div id="userRoleBadge" class="flex items-center px-3 py-1.5 bg-[#8C5835] text-[#FFFDF9] border-2 border-[#3D261C] font-jetbrains text-[10.5px] font-extrabold shadow-[2px_2px_0px_#3D261C]">
          <span class="material-symbols-outlined text-[15px] mr-1.5">verified_user</span>
          <span id="roleText">ROLES: GUEST (PUBLIK)</span>
        </div>
        <a href="login.html" id="btnLogout" title="Ganti Sesi Peran / Logout"
          class="flex items-center px-2.5 py-1.5 bg-[#FFFDF9] hover:bg-[#FAF5EA] text-[#3D261C] border-2 border-[#3D261C] font-jetbrains text-[10.5px] font-bold shadow-[2px_2px_0px_#3D261C] no-underline">
          <span class="material-symbols-outlined text-[15px] mr-1 text-[#8C5835]">logout</span> KELUAR
        </a>
      </div>
    </div>
  </header>

  <!-- Main Content Container -->
  <main class="pt-20 pb-10 max-w-7xl mx-auto px-4 sm:px-6 flex-1 w-full flex flex-col gap-5">
    
    <!-- WRAPPER DASHBOARD UTAMA WEB -->
    <div id="analytics-main-dashboard" class="flex flex-col w-full gap-5">

      <!-- Header Banner & Action Buttons -->
      <div class="pixel-card p-4 sm:p-5 flex flex-col gap-3 shadow-[4px_4px_0px_#3D261C]">
        <div class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 border-b-2 border-[#3D261C]/20 pb-3">
          <div class="flex items-center gap-2 flex-wrap">
            <span class="px-2 py-0.5 bg-[#D99B26] text-[#2B2118] border border-[#3D261C] font-jetbrains text-[10px] font-extrabold shadow-[1px_1px_0px_#3D261C]">
              SPESIFIKASI: UC-03 • UC-05 • UC-07
            </span>
            <span id="live-source-badge" class="px-2 py-0.5 bg-[#FFFDF9] text-[#2B2118] border border-[#3D261C] font-fira text-[10px] font-bold shadow-[1px_1px_0px_#3D261C]">
              LIVE BENCHMARK (4 MODEL) • DATA MEDIA SOSIAL MULTI-DOMAIN
            </span>
            <span id="kpi-korpus-total" class="px-2 py-0.5 bg-[#204e2b] text-[#FFFDF9] border border-[#1C3918] font-fira text-[10px] font-bold shadow-[1px_1px_0px_#1C3918]">
              KORPUS: 0 KOMENTAR MASUK
            </span>
          </div>

          <!-- Action Buttons -->
          <div id="analytics-action-buttons" class="flex items-center gap-2">
            <a href="ingestion.html" class="pixel-btn-secondary px-3 py-1.5 font-jetbrains text-[11px] font-extrabold flex items-center gap-1.5 no-underline">
              <span class="material-symbols-outlined text-[16px]">arrow_back</span>
              <span>KEMBALI KE INGESTI</span>
            </a>
            <button onclick="window.location.reload()" class="pixel-btn-secondary px-3 py-1.5 font-jetbrains text-[11px] font-extrabold flex items-center gap-1.5">
              <span class="material-symbols-outlined text-[16px]">refresh</span>
              <span>ANALISIS ULANG</span>
            </button>
            <button id="btn-export-pdf" class="pixel-btn-primary px-3.5 py-1.5 font-jetbrains text-[11px] font-extrabold flex items-center gap-1.5 shadow-[2px_2px_0px_#1C3918]">
              <span class="material-symbols-outlined text-[16px]">picture_as_pdf</span>
              <span>EXPORT LAPORAN PDF (UC-06)</span>
            </button>
          </div>
        </div>

        <div class="flex flex-col gap-1">
          <h1 class="font-jetbrains font-extrabold text-[16px] sm:text-[18px] text-[#2B2118]">
            DASHBOARD ANALITIKA SENTIMEN &amp; INTENT
          </h1>
          <p class="font-fira text-[11px] text-[#5C3D2E] leading-relaxed">
            Penyelarasan leksikon multi-paradigma: Komparasi performa algoritma heuristik, inferensi probabilistik Naive Bayes, Support Vector Machine, dan representasi kontekstual IndoBERT SOTA.
          </p>
        </div>
      </div>

      <!-- 4 KPI Metrics Cards -->
      <div class="grid grid-cols-2 md:grid-cols-4 gap-3.5">
        <!-- Complaint Card -->
        <div class="pixel-inner-box p-3.5 flex flex-col justify-between gap-2 shadow-[2px_2px_0px_#3D261C]">
          <div class="flex items-center justify-between border-b border-[#3D261C]/20 pb-1.5">
            <span class="font-jetbrains text-[10px] font-extrabold text-[#BA1A1A] uppercase flex items-center gap-1">
              <span class="material-symbols-outlined text-[14px]">warning</span> COMPLAINT (KELUHAN)
            </span>
            <span class="font-fira text-[9px] text-[#5C3D2E] font-bold">PRIORITAS 1</span>
          </div>
          <div class="flex items-baseline gap-2">
            <span id="kpi-count-complaint" class="font-jetbrains font-extrabold text-[22px] text-[#BA1A1A]">0</span>
            <span id="kpi-pct-complaint" class="font-fira text-[11px] text-[#5C3D2E]">0.0%</span>
          </div>
          <p class="font-fira text-[9.5px] text-[#5C3D2E] leading-tight">
            Kritik tajam, protes publik, ketidakpuasan layanan, atau sarkasme.
          </p>
        </div>

        <!-- Praise Card -->
        <div class="pixel-inner-box p-3.5 flex flex-col justify-between gap-2 shadow-[2px_2px_0px_#3D261C]">
          <div class="flex items-center justify-between border-b border-[#3D261C]/20 pb-1.5">
            <span class="font-jetbrains text-[10px] font-extrabold text-[#204e2b] uppercase flex items-center gap-1">
              <span class="material-symbols-outlined text-[14px]">thumb_up</span> PRAISE (APRESIASI)
            </span>
            <span class="font-fira text-[9px] text-[#5C3D2E] font-bold">SENTIMEN +</span>
          </div>
          <div class="flex items-baseline gap-2">
            <span id="kpi-count-praise" class="font-jetbrains font-extrabold text-[22px] text-[#204e2b]">0</span>
            <span id="kpi-pct-praise" class="font-fira text-[11px] text-[#5C3D2E]">0.0%</span>
          </div>
          <p class="font-fira text-[9.5px] text-[#5C3D2E] leading-tight">
            Pujian fasilitas, apresiasi kinerja, kepuasan, dan dukungan publik.
          </p>
        </div>

        <!-- Question Card -->
        <div class="pixel-inner-box p-3.5 flex flex-col justify-between gap-2 shadow-[2px_2px_0px_#3D261C]">
          <div class="flex items-center justify-between border-b border-[#3D261C]/20 pb-1.5">
            <span class="font-jetbrains text-[10px] font-extrabold text-[#006699] uppercase flex items-center gap-1">
              <span class="material-symbols-outlined text-[14px]">help</span> QUESTION (TANYA)
            </span>
            <span class="font-fira text-[9px] text-[#5C3D2E] font-bold">INFO REQUEST</span>
          </div>
          <div class="flex items-baseline gap-2">
            <span id="kpi-count-question" class="font-jetbrains font-extrabold text-[22px] text-[#006699]">0</span>
            <span id="kpi-pct-question" class="font-fira text-[11px] text-[#5C3D2E]">0.0%</span>
          </div>
          <p class="font-fira text-[9.5px] text-[#5C3D2E] leading-tight">
            Pertanyaan informasi jadwal, harga, spesifikasi, atau tata cara.
          </p>
        </div>

        <!-- Suggestion Card -->
        <div class="pixel-inner-box p-3.5 flex flex-col justify-between gap-2 shadow-[2px_2px_0px_#3D261C]">
          <div class="flex items-center justify-between border-b border-[#3D261C]/20 pb-1.5">
            <span class="font-jetbrains text-[10px] font-extrabold text-[#D97706] uppercase flex items-center gap-1">
              <span class="material-symbols-outlined text-[14px]">lightbulb</span> SUGGESTION (SARAN)
            </span>
            <span class="font-fira text-[9px] text-[#5C3D2E] font-bold">IDE &amp; USULAN</span>
          </div>
          <div class="flex items-baseline gap-2">
            <span id="kpi-count-suggestion" class="font-jetbrains font-extrabold text-[22px] text-[#D97706]">0</span>
            <span id="kpi-pct-suggestion" class="font-fira text-[11px] text-[#5C3D2E]">0.0%</span>
          </div>
          <p class="font-fira text-[9.5px] text-[#5C3D2E] leading-tight">
            Saran konstruktif, rekomendasi fitur, atau ide pengembangan.
          </p>
        </div>
      </div>

      <!-- Middle Grid: Donut Chart & Komparasi 4 Model -->
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-5">
        
        <!-- Donut Chart Card (lg:col-span-4) -->
        <div class="lg:col-span-4 pixel-card p-4 sm:p-5 flex flex-col justify-between gap-3 shadow-[4px_4px_0px_#3D261C]">
          <div class="flex items-center justify-between border-b-2 border-[#3D261C]/30 pb-2">
            <div class="flex items-center gap-1.5">
              <span class="material-symbols-outlined text-[18px] text-[#204e2b]">pie_chart</span>
              <h2 class="font-jetbrains font-extrabold text-[12px] sm:text-[13px] text-[#2B2118] uppercase">
                DISTRIBUSI INTENT (4 KELAS)
              </h2>
            </div>
            <span id="donut-total-badge" class="font-fira text-[9.5px] font-bold px-2 py-0.5 bg-[#DDD0B8] border border-[#3D261C]">
              N=0
            </span>
          </div>

          <!-- SVG Donut Graphic -->
          <div class="flex items-center justify-center p-2">
            <div class="relative w-40 h-40 flex items-center justify-center">
              <svg id="intent-donut-svg" class="w-full h-full transform -rotate-90" viewBox="0 0 36 36">
                <!-- Background track -->
                <path class="text-[#DDD0B8]" stroke-width="4.5" stroke="currentColor" fill="none"
                  d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" />
                <!-- 4 Segments -->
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
                <span id="donut-center-total" class="font-jetbrains font-extrabold text-[17px] text-[#2B2118]">0</span>
                <span class="font-fira text-[9px] text-[#5C3D2E] uppercase font-bold">Komentar</span>
              </div>
            </div>
          </div>

          <!-- Legend List -->
          <div class="flex flex-col gap-1.5 font-fira text-[10.5px]">
            <div class="flex items-center justify-between px-2 py-1 bg-[#FFFDF9] border border-[#3D261C]">
              <span class="flex items-center gap-1.5 text-[#BA1A1A] font-bold"><span class="w-2.5 h-2.5 bg-[#BA1A1A] inline-block"></span>COMPLAINT</span>
              <span id="legend-complaint-stat" class="font-bold">0 (0%)</span>
            </div>
            <div class="flex items-center justify-between px-2 py-1 bg-[#FFFDF9] border border-[#3D261C]">
              <span class="flex items-center gap-1.5 text-[#204e2b] font-bold"><span class="w-2.5 h-2.5 bg-[#204e2b] inline-block"></span>PRAISE</span>
              <span id="legend-praise-stat" class="font-bold">0 (0%)</span>
            </div>
            <div class="flex items-center justify-between px-2 py-1 bg-[#FFFDF9] border border-[#3D261C]">
              <span class="flex items-center gap-1.5 text-[#006699] font-bold"><span class="w-2.5 h-2.5 bg-[#006699] inline-block"></span>QUESTION</span>
              <span id="legend-question-stat" class="font-bold">0 (0%)</span>
            </div>
            <div class="flex items-center justify-between px-2 py-1 bg-[#FFFDF9] border border-[#3D261C]">
              <span class="flex items-center gap-1.5 text-[#D97706] font-bold"><span class="w-2.5 h-2.5 bg-[#D97706] inline-block"></span>SUGGESTION</span>
              <span id="legend-suggestion-stat" class="font-bold">0 (0%)</span>
            </div>
          </div>
        </div>

        <!-- Benchmark Matrix 4 Model Cards (lg:col-span-8) -->
        <div class="lg:col-span-8 pixel-card p-4 sm:p-5 flex flex-col gap-3 shadow-[4px_4px_0px_#3D261C]">
          <div class="flex items-center justify-between border-b-2 border-[#3D261C]/30 pb-2">
            <div class="flex items-center gap-2">
              <span class="material-symbols-outlined text-[18px] text-[#204e2b]">compare_arrows</span>
              <h2 id="benchmark-section-title" class="font-jetbrains font-extrabold text-[12px] sm:text-[13px] text-[#2B2118] uppercase">
                KOMPARASI MATRIKS BENCHMARK 4 MODEL (FR-13 / UC-05)
              </h2>
            </div>
            <span class="font-fira text-[9px] px-2 py-0.5 bg-[#FFFDF9] border border-[#3D261C] font-bold text-[#5C3D2E]">
              GOLD EVAL TEST SPLIT
            </span>
          </div>

          <!-- 4 Cards Grid 2x2 -->
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
            
            <!-- Model 1: Custom Lexicon Engine -->
            <div id="benchmark-card-lexicon" class="pixel-inner-box p-3 flex flex-col justify-between gap-2 shadow-[2px_2px_0px_#3D261C] transition-all">
              <div class="flex flex-col gap-0.5 border-b border-[#3D261C]/20 pb-1.5">
                <div class="flex items-center justify-between">
                  <span class="font-fira text-[8.5px] bg-[#DDD0B8] px-1 py-0.2 border border-[#3D261C] font-bold text-[#2B2118]">BASELINE RULE</span>
                  <span class="font-fira text-[9px] text-[#5C3D2E] font-bold">HEURISTIK</span>
                </div>
                <h3 class="font-jetbrains text-[11.5px] font-extrabold text-[#2B2118] leading-tight mt-0.5">Custom Lexicon Engine</h3>
                <span class="font-jetbrains text-[9px] text-[#5C3D2E]">Valence Shifters &amp; Sarcasm Inversion</span>
              </div>
              <div class="flex flex-col gap-1 font-fira text-[10px]">
                <div class="flex items-center justify-between">
                  <span class="text-[#5C3D2E]">AKURASI BENCHMARK:</span>
                  <span class="font-bold text-[#204e2b] text-[12px]">84.25%</span>
                </div>
                <div class="flex items-center justify-between">
                  <span class="text-[#5C3D2E]">RATA-RATA CONFIDENCE:</span>
                  <span class="font-bold text-[#2B2118]">60.50%</span>
                </div>
                <div class="flex items-center justify-between">
                  <span class="text-[#5C3D2E]">LATENSI INFERENSI:</span>
                  <span class="font-bold text-[#204e2b]">0.99 ms</span>
                </div>
              </div>
            </div>

            <!-- Model 2: Complement Naive Bayes -->
            <div id="benchmark-card-naive_bayes" class="pixel-inner-box p-3 flex flex-col justify-between gap-2 shadow-[2px_2px_0px_#3D261C] transition-all">
              <div class="flex flex-col gap-0.5 border-b border-[#3D261C]/20 pb-1.5">
                <div class="flex items-center justify-between">
                  <span class="font-fira text-[8.5px] bg-[#DDD0B8] px-1 py-0.2 border border-[#3D261C] font-bold text-[#2B2118]">BAYESIAN TF-IDF</span>
                  <span class="font-fira text-[9px] text-[#5C3D2E] font-bold">PROBABILISTIK</span>
                </div>
                <h3 class="font-jetbrains text-[11.5px] font-extrabold text-[#2B2118] leading-tight mt-0.5">Complement Naive Bayes</h3>
                <span class="font-jetbrains text-[9px] text-[#5C3D2E]">TF-IDF N-gram + 11 Fitur Sinyal</span>
              </div>
              <div class="flex flex-col gap-1 font-fira text-[10px]">
                <div class="flex items-center justify-between">
                  <span class="text-[#5C3D2E]">AKURASI BENCHMARK:</span>
                  <span class="font-bold text-[#204e2b] text-[12px]">80.56%</span>
                </div>
                <div class="flex items-center justify-between">
                  <span class="text-[#5C3D2E]">RATA-RATA CONFIDENCE:</span>
                  <span class="font-bold text-[#2B2118]">90.95%</span>
                </div>
                <div class="flex items-center justify-between">
                  <span class="text-[#5C3D2E]">LATENSI INFERENSI:</span>
                  <span class="font-bold text-[#204e2b]">8.31 ms</span>
                </div>
              </div>
            </div>

            <!-- Model 3: Support Vector Machine (LinearSVC) -->
            <div id="benchmark-card-svm" class="pixel-inner-box p-3 flex flex-col justify-between gap-2 shadow-[2px_2px_0px_#3D261C] transition-all">
              <div class="flex flex-col gap-0.5 border-b border-[#3D261C]/20 pb-1.5">
                <div class="flex items-center justify-between">
                  <span class="font-fira text-[8.5px] bg-[#DDD0B8] px-1 py-0.2 border border-[#3D261C] font-bold text-[#2B2118]">MAX-MARGIN</span>
                  <span class="font-fira text-[9px] text-[#5C3D2E] font-bold">CALIBRATED</span>
                </div>
                <h3 class="font-jetbrains text-[11.5px] font-extrabold text-[#2B2118] leading-tight mt-0.5">Support Vector Machine</h3>
                <span class="font-jetbrains text-[9px] text-[#5C3D2E]">LinearSVC + Platt Sigmoid Scaling</span>
              </div>
              <div class="flex flex-col gap-1 font-fira text-[10px]">
                <div class="flex items-center justify-between">
                  <span class="text-[#5C3D2E]">AKURASI BENCHMARK:</span>
                  <span class="font-bold text-[#204e2b] text-[12px]">87.72%</span>
                </div>
                <div class="flex items-center justify-between">
                  <span class="text-[#5C3D2E]">RATA-RATA CONFIDENCE:</span>
                  <span class="font-bold text-[#2B2118]">83.53%</span>
                </div>
                <div class="flex items-center justify-between">
                  <span class="text-[#5C3D2E]">LATENSI INFERENSI:</span>
                  <span class="font-bold text-[#204e2b]">10.47 ms</span>
                </div>
              </div>
            </div>

            <!-- Model 4: IndoBERT Transformer (SOTA) -->
            <div id="benchmark-card-indobert" class="pixel-inner-box p-3 flex flex-col justify-between gap-2 shadow-[2px_2px_0px_#3D261C] bg-[#FAF6EE] border-2 border-[#204e2b] transition-all">
              <div class="flex flex-col gap-0.5 border-b border-[#204e2b]/30 pb-1.5">
                <div class="flex items-center justify-between">
                  <span class="font-fira text-[8.5px] bg-[#204e2b] text-[#FFFDF9] px-1 py-0.2 border border-[#1C3918] font-bold">DEEP LEARNING</span>
                  <span class="font-fira text-[9px] text-[#204e2b] font-bold">BENCHMARK TOP</span>
                </div>
                <h3 class="font-jetbrains text-[11.5px] font-extrabold text-[#204e2b] leading-tight mt-0.5">IndoBERT Transformer</h3>
                <span class="font-jetbrains text-[9px] text-[#5C3D2E]">Contextual Self-Attention (SOTA)</span>
              </div>
              <div class="flex flex-col gap-1 font-fira text-[10px]">
                <div class="flex items-center justify-between">
                  <span class="text-[#5C3D2E]">AKURASI BENCHMARK:</span>
                  <span class="font-bold text-[#204e2b] text-[12px]">94.60%</span>
                </div>
                <div class="flex items-center justify-between">
                  <span class="text-[#5C3D2E]">RATA-RATA CONFIDENCE:</span>
                  <span class="font-bold text-[#2B2118]">98.81%</span>
                </div>
                <div class="flex items-center justify-between">
                  <span class="text-[#5C3D2E]">LATENSI INFERENSI (GPU):</span>
                  <span class="font-bold text-[#204e2b]">42.0 ms</span>
                </div>
              </div>
            </div>

          </div>
        </div>

      </div>

      <!-- Bottom Table Section: Tabel Komentar & Log Koreksi -->
      <div class="pixel-card p-4 sm:p-5 flex flex-col gap-3.5 shadow-[4px_4px_0px_#3D261C]">
        <div class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-2 border-b-2 border-[#3D261C]/30 pb-2.5">
          <div class="flex flex-col">
            <div class="flex items-center gap-2">
              <span class="material-symbols-outlined text-[20px] text-[#BA1A1A]">table_rows</span>
              <h2 class="font-jetbrains font-extrabold text-[13px] sm:text-[14px] text-[#2B2118] uppercase">
                TABEL KOMENTAR PRIORITAS &amp; LOG KOREKSI (HITL)
              </h2>
            </div>
            <span class="font-fira text-[10.5px] text-[#5C3D2E]">
              Penyaringan keluhan beresiko tinggi, evaluasi token slang Indonesia, dan koreksi Human-in-the-loop (FR-12 &amp; UC-07).
            </span>
          </div>
          <span class="font-fira text-[9px] px-2 py-0.5 bg-[#FFFDF9] border border-[#3D261C] font-bold text-[#5C3D2E]">
            TARGET KOREKSI: feedback_dataset.csv
          </span>
        </div>

        <!-- Filter Controls Bar -->
        <div id="table-filter-bar" class="flex flex-col md:flex-row items-stretch md:items-center justify-between gap-2.5 bg-[#DDD0B8] p-2.5 border-2 border-[#3D261C]">
          <!-- Intent Pill Buttons -->
          <div class="flex items-center gap-1.5 flex-wrap">
            <button onclick="filterIntent('COMPLAINT')" class="intent-filter-btn px-2.5 py-1 bg-[#BA1A1A] text-[#FFFDF9] font-jetbrains text-[10.5px] font-bold border border-[#3D261C] shadow-[1px_1px_0px_#3D261C]">
              COMPLAINT (PRIORITAS)
            </button>
            <button onclick="filterIntent('ALL')" class="intent-filter-btn px-2.5 py-1 bg-[#FFFDF9] text-[#2B2118] font-jetbrains text-[10.5px] font-bold border border-[#3D261C] shadow-[1px_1px_0px_#3D261C]">
              SEMUA INTENT
            </button>
            <button onclick="filterIntent('PRAISE')" class="intent-filter-btn px-2.5 py-1 bg-[#FFFDF9] text-[#2B2118] font-jetbrains text-[10.5px] font-bold border border-[#3D261C] shadow-[1px_1px_0px_#3D261C]">
              PRAISE
            </button>
            <button onclick="filterIntent('QUESTION')" class="intent-filter-btn px-2.5 py-1 bg-[#FFFDF9] text-[#2B2118] font-jetbrains text-[10.5px] font-bold border border-[#3D261C] shadow-[1px_1px_0px_#3D261C]">
              QUESTION
            </button>
            <button onclick="filterIntent('SUGGESTION')" class="intent-filter-btn px-2.5 py-1 bg-[#FFFDF9] text-[#2B2118] font-jetbrains text-[10.5px] font-bold border border-[#3D261C] shadow-[1px_1px_0px_#3D261C]">
              SUGGESTION
            </button>
          </div>

          <!-- Search Input & Confidence Slider -->
          <div class="flex items-center gap-2 flex-wrap">
            <div class="relative flex-1 sm:w-56">
              <input id="table-search-input" type="text" placeholder="Cari keyword / username..."
                class="w-full px-2.5 py-1 bg-[#FFFDF9] border border-[#3D261C] font-fira text-[10.5px] text-[#2B2118] focus:outline-none focus:ring-1 focus:ring-[#204e2b]" />
            </div>
            <div class="flex items-center gap-1.5 font-fira text-[10px] bg-[#FFFDF9] px-2 py-0.5 border border-[#3D261C]">
              <span class="text-[#5C3D2E]">AMBANG CONF:</span>
              <input id="confidence-range" type="range" min="0" max="100" value="50" class="w-16 accent-[#204e2b]" />
              <span id="confidence-val" class="font-bold text-[#204e2b]">≥50%</span>
            </div>
          </div>
        </div>

        <!-- Comments Table Container -->
        <div class="overflow-x-auto border-2 border-[#3D261C]">
          <table class="w-full text-left border-collapse">
            <thead>
              <tr class="bg-[#DDD0B8] border-b-2 border-[#3D261C] font-jetbrains text-[10.5px] text-[#2B2118] uppercase">
                <th class="py-2.5 px-3 border-r border-[#3D261C] w-28">ID &amp; USER</th>
                <th class="py-2.5 px-3 border-r border-[#3D261C]">KOMENTAR ASLI (RAW TEXT)</th>
                <th class="py-2.5 px-3 border-r border-[#3D261C] w-36 text-center">INTENT TERDETEKSI</th>
                <th class="py-2.5 px-3 border-r border-[#3D261C] w-24 text-center">KEYAKINAN</th>
                <th class="py-2.5 px-3 border-r border-[#3D261C] w-28 text-center">MODEL ASAL</th>
                <th class="py-2.5 px-3 w-24 text-center">AKSI HITL</th>
              </tr>
            </thead>
            <tbody id="comments-table-body" class="font-fira text-[11px] divide-y divide-[#3D261C]/20 bg-[#FFFDF9]">
              <tr>
                <td colspan="6" class="p-8 text-center text-[#5C3D2E] font-jetbrains text-[12px]">
                  <span class="material-symbols-outlined align-middle animate-spin text-[20px] text-[#204e2b]">progress_activity</span>
                  <span class="ml-2">Memuat dan menganalisis dataset komentar...</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- Table Footer: Pagination -->
        <div class="flex flex-col sm:flex-row items-center justify-between gap-2.5 pt-2 border-t-2 border-[#3D261C]/20">
          <span id="pagination-info" class="font-jetbrains text-[11px] text-[#5C3D2E]">
            Menampilkan 0 - 0 dari 0 data
          </span>
          <div id="pagination-controls" class="flex items-center gap-1.5 flex-wrap">
            <!-- Dynamic page buttons -->
          </div>
        </div>

      </div>

    </div>

    <!-- Word-Style Document Container (Hanya Tampil Saat Print PDF) -->
    <div id="print-document-word-view" class="hidden"></div>
  </main>

  <!-- Formal Academic Footer -->
  <footer class="w-full bg-[#E2D5BE] border-t-[3px] border-[#3D261C] mt-auto">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 py-3 flex flex-col md:flex-row items-center justify-between gap-2.5">
      <div class="flex items-center gap-2 text-[#5C3D2E] font-jetbrains text-[10.5px] font-semibold flex-wrap justify-center">
        <span>SKRIPSI TEKNIK INFORMATIKA</span>
        <span>•</span>
        <span>DECOUPLED FASTAPI BACKEND</span>
        <span>•</span>
        <span>MULTI-MODEL NLP PIPELINE (4 ENGINES)</span>
      </div>
      <div class="flex items-center gap-2 text-[#5C3D2E] font-fira text-[9.5px]">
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

  <!-- Client-Side JavaScript Logic -->
  <script>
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
              <button onclick="openCorrectionModal('${id}', '${cat}', '${model}', \`${rawText.replace(/`/g, '\\`').replace(/"/g, '&quot;')}\`)"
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
  </script>
</body>
</html>
"""

with open('analytics.html', 'w', encoding='utf-8') as f:
    f.write(analytics_html)

print("[✓] Rebuilt analytics.html cleanly! Size:", len(analytics_html))
