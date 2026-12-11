"""
Patch admin.html to fully wire:
1. HITL Queue (load from backend, approve/reject via API)
2. Retraining Forge (trigger real background retraining, poll status)
3. Dynamic Lexicon (load existing 39 slang + 10 weights, save new entries via API)
"""

import re

with open('admin.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update Retraining Forge HTML: add IDs to KORPUS AKTIF and SIAP LATIH
content = re.sub(
    r'<div class=\"font-heading-mono font-extrabold text-\[14px\] text-\[#2B2118\]\">9\.389 BARIS\s*</div>',
    '<div id="retrainKorpusAktif" class="font-heading-mono font-extrabold text-[14px] text-[#2B2118]">6.631 BARIS</div>',
    content
)

content = re.sub(
    r'<div class=\"font-heading-mono font-extrabold text-\[14px\] text-\[#2D5A27\]\">\+48 DATA</div>',
    '<div id="retrainSiapLatih" class="font-heading-mono font-extrabold text-[14px] text-[#2D5A27]">+0 DATA</div>',
    content
)

# 2. Clean out static hitl-item-1 and hitl-item-2 from hitlQueueContainer
hitl_container_idx = content.find('id="hitlQueueContainer"')
if hitl_container_idx >= 0:
    empty_idx = content.find('id="hitl-empty"', hitl_container_idx)
    # Find the closing tag of hitl-empty
    empty_close_idx = content.find('</div>', content.find('</div>', empty_idx) + 1) + 6
    # Find closing tag of hitlQueueContainer
    container_close_idx = content.find('</div>', empty_close_idx)
    
    new_hitl_inner = '''
                    <div class="p-5 bg-[#DDD0B8] border-2 border-dashed border-[#2B231B] text-center space-y-1"
                        id="hitl-empty">
                        <span class="material-symbols-outlined text-[#2D5A27] text-[32px]">task_alt</span>
                        <div class="font-heading-mono font-bold text-[12px] text-[#2B231B]">SEMUA VERIFIKASI SELESAI</div>
                        <p class="text-[11px] text-[#553624] font-semibold">Semua koreksi berhasil disalurkan ke korpus latih.</p>
                    </div>
                '''
    content = content[:content.find('>', hitl_container_idx) + 1] + new_hitl_inner + content[container_close_idx:]

# 3. Clean out static chips from lexiconList
lex_idx = content.find('id="lexiconList"')
if lex_idx >= 0:
    lex_close_idx = content.find('</div>', lex_idx)
    clean_lex_inner = '''
                            <div class="p-3 text-center w-full font-heading-mono text-[11px] text-[#693B1B]">
                                <span class="material-symbols-outlined align-middle animate-spin text-[14px] text-[#2D5A27]">sync</span> Memuat kamus leksikon dari server...
                            </div>
                        '''
    content = content[:content.find('>', lex_idx) + 1] + clean_lex_inner + content[lex_close_idx:]

# 4. Now replace the script section
script_marker = '// Web Audio 8-bit sound synth for retro feedback'
script_start = content.find(script_marker)

if script_start >= 0:
    script_end = content.find('</script>', script_start)
    new_script = '''// Web Audio 8-bit sound synth for retro feedback
            let sfxEnabled = true;
            let audioCtx = null;

            function playTone(freq, type, duration) {
                if (!sfxEnabled) return;
                try {
                    if (!audioCtx) {
                        audioCtx = new (window.AudioContext || window.webkitAudioContext)();
                    }
                    const osc = audioCtx.createOscillator();
                    const gain = audioCtx.createGain();
                    osc.type = type || 'square';
                    osc.frequency.value = freq;
                    gain.gain.setValueAtTime(0.04, audioCtx.currentTime);
                    gain.gain.exponentialRampToValueAtTime(0.0001, audioCtx.currentTime + duration);
                    osc.connect(gain);
                    gain.connect(audioCtx.destination);
                    osc.start();
                    osc.stop(audioCtx.currentTime + duration);
                } catch (e) {}
            }

            // Haptic Shake Effect Helper for elements
            function triggerHapticShake(element) {
                if (!element) return;
                element.classList.remove('animate-shake');
                void element.offsetWidth; // Force reflow
                element.classList.add('animate-shake');
                setTimeout(() => {
                    element.classList.remove('animate-shake');
                }, 300);
            }

            document.querySelectorAll('.interactive-shake').forEach(el => {
                el.addEventListener('click', () => {
                    triggerHapticShake(el);
                });
            });

            const sfxToggleBtn = document.getElementById('sfxToggleBtn');
            const sfxIcon = document.getElementById('sfxIcon');
            const sfxLabel = document.getElementById('sfxLabel');

            if (sfxToggleBtn) {
                sfxToggleBtn.addEventListener('click', () => {
                    sfxEnabled = !sfxEnabled;
                    if (sfxEnabled) {
                        if (sfxIcon) sfxIcon.textContent = 'volume_up';
                        if (sfxLabel) sfxLabel.textContent = 'SFX: ON';
                        playTone(520, 'square', 0.08);
                    } else {
                        if (sfxIcon) sfxIcon.textContent = 'volume_off';
                        if (sfxLabel) sfxLabel.textContent = 'SFX: OFF';
                    }
                });
            }

            // Toast notification helper
            function showToast(message) {
                let toast = document.getElementById('admin-toast');
                if (!toast) {
                    toast = document.createElement('div');
                    toast.id = 'admin-toast';
                    toast.className = 'fixed bottom-5 right-5 z-50 bg-[#2D5A27] text-[#FAF6EE] border-2 border-[#2B231B] px-4 py-2.5 font-heading-mono font-bold text-[11px] shadow-[3px_3px_0px_#2B231B] transition-all transform translate-y-2 opacity-0 pointer-events-none flex items-center gap-2';
                    document.body.appendChild(toast);
                }
                toast.innerHTML = `<span class="material-symbols-outlined text-[16px]">check_circle</span> <span>${message}</span>`;
                toast.classList.remove('opacity-0', 'translate-y-2', 'pointer-events-none');
                toast.classList.add('opacity-100', 'translate-y-0');
                setTimeout(() => {
                    toast.classList.add('opacity-0', 'translate-y-2', 'pointer-events-none');
                    toast.classList.remove('opacity-100', 'translate-y-0');
                }, 3200);
            }

            // ==========================================
            // LEXICON MODE SWITCHER (Slang vs Sentiment Bobot)
            // ==========================================
            let currentLexiconMode = 'slang';
            const tabModeSlang = document.getElementById('tabModeSlang');
            const tabModeBobot = document.getElementById('tabModeBobot');
            const formSectionSlang = document.getElementById('formSectionSlang');
            const formSectionBobot = document.getElementById('formSectionBobot');
            const weightContainer = document.getElementById('weightContainer');
            const btnSaveLabel = document.getElementById('btnSaveLabel');

            function switchLexiconMode(mode) {
                currentLexiconMode = mode;
                playTone(520, 'square', 0.08);

                if (mode === 'slang') {
                    if (tabModeSlang) tabModeSlang.className = 'flex-1 py-1.5 px-3 font-heading-mono font-bold text-[11px] bg-[#2D5A27] text-[#FAF6EE] border-2 border-[#2B231B] shadow-[2px_2px_0px_0px_#2B231B] interactive-shake transition-all flex items-center justify-center gap-1.5';
                    if (tabModeBobot) tabModeBobot.className = 'flex-1 py-1.5 px-3 font-heading-mono font-bold text-[11px] bg-[#FFFDF7] text-[#2B231B] border-2 border-[#2B231B] shadow-[2px_2px_0px_0px_#2B231B] hover:bg-[#F3EEDD] interactive-shake transition-all flex items-center justify-center gap-1.5';

                    if (formSectionSlang) {
                        formSectionSlang.classList.remove('hidden');
                        formSectionSlang.classList.add('grid');
                    }
                    if (formSectionBobot) {
                        formSectionBobot.classList.add('hidden');
                        formSectionBobot.classList.remove('grid');
                    }

                    if (weightContainer) weightContainer.classList.add('opacity-40');
                    const wSlider = document.getElementById('weightSlider');
                    if (wSlider) wSlider.disabled = true;
                    if (btnSaveLabel) btnSaveLabel.textContent = 'SIMPAN SLANG';
                } else {
                    if (tabModeBobot) tabModeBobot.className = 'flex-1 py-1.5 px-3 font-heading-mono font-bold text-[11px] bg-[#2D5A27] text-[#FAF6EE] border-2 border-[#2B231B] shadow-[2px_2px_0px_0px_#2B231B] interactive-shake transition-all flex items-center justify-center gap-1.5';
                    if (tabModeSlang) tabModeSlang.className = 'flex-1 py-1.5 px-3 font-heading-mono font-bold text-[11px] bg-[#FFFDF7] text-[#2B231B] border-2 border-[#2B231B] shadow-[2px_2px_0px_0px_#2B231B] hover:bg-[#F3EEDD] interactive-shake transition-all flex items-center justify-center gap-1.5';

                    if (formSectionSlang) {
                        formSectionSlang.classList.add('hidden');
                        formSectionSlang.classList.remove('grid');
                    }
                    if (formSectionBobot) {
                        formSectionBobot.classList.remove('hidden');
                        formSectionBobot.classList.add('grid');
                    }

                    if (weightContainer) weightContainer.classList.remove('opacity-40');
                    const wSlider = document.getElementById('weightSlider');
                    if (wSlider) wSlider.disabled = false;
                    if (btnSaveLabel) btnSaveLabel.textContent = 'SIMPAN BOBOT SENTIMEN';
                }
            }

            if (tabModeSlang) tabModeSlang.addEventListener('click', () => switchLexiconMode('slang'));
            if (tabModeBobot) tabModeBobot.addEventListener('click', () => switchLexiconMode('bobot'));

            // ==========================================
            // DYNAMIC HITL QUEUE (Dataset/feedback_dataset.csv)
            // ==========================================
            let pendingCount = 0;
            let readyTrainCount = 0;

            async function loadFeedbackQueue() {
                const container = document.getElementById('hitlQueueContainer');
                const emptyEl = document.getElementById('hitl-empty');
                const badgePending = document.getElementById('pendingCount');
                const badgeReady = document.getElementById('readyTrainCount');
                const retrainReadyEl = document.getElementById('retrainSiapLatih');

                if (!container) return;

                try {
                    const res = await fetch('/api/admin/feedback-queue?status=all');
                    const data = await res.json();
                    const queue = data.queue || [];

                    const pendingItems = queue.filter(r => r.status === 'pending');
                    const approvedItems = queue.filter(r => r.status === 'approved');

                    pendingCount = pendingItems.length;
                    readyTrainCount = approvedItems.length;

                    // Update badges
                    if (badgePending) {
                        badgePending.textContent = `${pendingCount} MENUNGGU`;
                        if (pendingCount > 0) {
                            badgePending.className = 'px-2 py-0.5 bg-[#FE8357] border-2 border-[#2B231B] text-[#2B231B] font-heading-mono font-bold text-[9px] shadow-[1px_1px_0px_0px_#2B231B]';
                        } else {
                            badgePending.className = 'px-2 py-0.5 bg-[#DDD0B8] border-2 border-[#2B231B] text-[#2B231B] font-heading-mono font-bold text-[9px]';
                        }
                    }
                    if (badgeReady) badgeReady.textContent = `${readyTrainCount} SIAP LATIH`;
                    if (retrainReadyEl) retrainReadyEl.textContent = `+${readyTrainCount} DATA`;

                    // Remove existing dynamic cards, preserve empty state el
                    container.querySelectorAll('.hitl-dynamic-item').forEach(el => el.remove());

                    if (pendingItems.length === 0) {
                        if (emptyEl) emptyEl.classList.remove('hidden');
                    } else {
                        if (emptyEl) emptyEl.classList.add('hidden');

                        pendingItems.forEach(item => {
                            const card = document.createElement('div');
                            card.id = `hitl-card-${item.id}`;
                            card.className = 'hitl-dynamic-item bg-[#FFFDF7] border-2 border-[#2B231B] p-3 shadow-[3px_3px_0px_0px_#2B231B] flex flex-col md:flex-row md:items-center justify-between gap-3 transition-all';

                            const prevIntent = (item.previous_intent || 'complaint').toUpperCase();
                            const corrIntent = (item.corrected_intent || 'praise').toUpperCase();

                            let prevBadge = 'bg-[#FFDAD6] text-[#ba1a1a]';
                            if (prevIntent === 'PRAISE') prevBadge = 'bg-[#bcefc0] text-[#2D5A27]';
                            else if (prevIntent === 'QUESTION') prevBadge = 'bg-[#cde5ff] text-[#001d32]';
                            else if (prevIntent === 'SUGGESTION') prevBadge = 'bg-[#ffdbcf] text-[#390c00]';

                            let corrBadge = 'bg-[#2D5A27] text-[#FAF6EE]';
                            if (corrIntent === 'COMPLAINT') corrBadge = 'bg-[#ba1a1a] text-[#FAF6EE]';
                            else if (corrIntent === 'QUESTION') corrBadge = 'bg-[#004871] text-[#FAF6EE]';
                            else if (corrIntent === 'SUGGESTION') corrBadge = 'bg-[#D99B26] text-[#2B231B]';

                            card.innerHTML = `
                                <div class="flex-1 space-y-1.5">
                                    <div class="flex items-center gap-2 flex-wrap">
                                        <span class="px-1.5 py-0.5 bg-[#E2D5BE] border border-[#2B231B] font-heading-mono font-bold text-[9px] text-[#2B231B]">${item.id}</span>
                                        <span class="px-1.5 py-0.5 bg-[#FAF6EE] border border-[#2B231B] font-heading-mono font-bold text-[9px] text-[#2D5A27]">${item.comment_id}</span>
                                        <span class="text-[11px] text-[#693B1B] font-semibold">${item.timestamp}</span>
                                    </div>
                                    <p class="text-[13px] text-[#2B231B] font-semibold italic">“${item.raw_text}”</p>
                                    <div class="flex items-center gap-2 flex-wrap text-[11px]">
                                        <span class="px-2 py-0.5 ${prevBadge} border border-[#2B231B] font-heading-mono font-bold text-[9px]">PRED: ${prevIntent}</span>
                                        <span class="font-heading-mono font-bold text-[10px] text-[#2B231B]">➔</span>
                                        <span class="px-2 py-0.5 ${corrBadge} border border-[#2B231B] font-heading-mono font-bold text-[9px]">KOREKSI: ${corrIntent}</span>
                                        ${item.notes ? `<span class="text-[10px] text-[#693B1B] font-semibold">(${item.notes})</span>` : ''}
                                    </div>
                                </div>
                                <div class="flex gap-2 shrink-0 self-end md:self-center">
                                    <button class="px-3 py-1.5 rpg-btn-primary font-heading-mono font-bold text-[11px] flex items-center gap-1 interactive-shake" onclick="verifyHITL('${item.id}', 'approved')">
                                        <span class="material-symbols-outlined text-[15px]">check</span><span>SETUJUI</span>
                                    </button>
                                    <button class="px-3 py-1.5 rpg-btn-outline font-heading-mono font-bold text-[11px] flex items-center gap-1 interactive-shake" onclick="verifyHITL('${item.id}', 'rejected')">
                                        <span class="material-symbols-outlined text-[15px]">close</span><span>TOLAK</span>
                                    </button>
                                </div>
                            `;
                            container.appendChild(card);
                        });
                    }
                } catch (e) {
                    console.warn('[NLPayy Admin] Feedback queue load error:', e);
                }
            }

            async function verifyHITL(feedbackId, action) {
                const cardEl = document.getElementById(`hitl-card-${feedbackId}`);
                if (cardEl) {
                    triggerHapticShake(cardEl);
                    cardEl.style.opacity = '0.5';
                }

                try {
                    const res = await fetch('/api/admin/feedback-verify', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ feedback_id: feedbackId, action: action })
                    });
                    const data = await res.json();
                    if (data.status === 'success') {
                        if (action === 'approved') {
                            playTone(660, 'sine', 0.12);
                            showToast(`Koreksi ${feedbackId} Disetujui! Masuk antrean retrain.`);
                        } else {
                            playTone(280, 'square', 0.12);
                            showToast(`Koreksi ${feedbackId} Ditolak.`);
                        }
                        if (cardEl) {
                            cardEl.style.transform = (action === 'approved' ? 'translateX(30px)' : 'translateX(-30px)') + ' scale(0.96)';
                            setTimeout(() => {
                                cardEl.remove();
                                loadFeedbackQueue();
                            }, 200);
                        }
                    } else {
                        alert('Gagal memverifikasi: ' + (data.detail || 'Error'));
                        if (cardEl) cardEl.style.opacity = '1';
                    }
                } catch (e) {
                    console.error('[NLPayy Admin] verifyHITL error:', e);
                    alert('Gagal menghubungi server: ' + e.message);
                    if (cardEl) cardEl.style.opacity = '1';
                }
            }

            // ==========================================
            // REAL BACKGROUND RETRAINING PIPELINE
            // ==========================================
            const btnRetrain = document.getElementById('btnTriggerRetrain');
            const progressBar = document.getElementById('retrainProgressBar');
            const percentText = document.getElementById('retrainPercent');
            const statusTitle = document.getElementById('retrainStatusTitle');
            const pulsePip = document.getElementById('retrainPulse');
            let isTraining = false;
            let retrainPollInterval = null;

            async function checkRetrainStatus() {
                try {
                    const res = await fetch('/api/admin/retrain-status');
                    const data = await res.json();
                    if (data.status === 'success') {
                        const state = data.state;
                        const progress = state.progress || 0;

                        if (progressBar) progressBar.style.width = progress + '%';
                        if (percentText) percentText.textContent = progress + '%';
                        if (statusTitle) statusTitle.textContent = 'STATUS: ' + (state.step_description || 'IDLE');

                        if (state.is_running) {
                            isTraining = true;
                            if (btnRetrain) {
                                btnRetrain.disabled = true;
                                btnRetrain.classList.add('opacity-60', 'cursor-not-allowed');
                            }
                            if (pulsePip) pulsePip.className = 'w-2 h-2 bg-[#fe8357] border border-[#2B231B] animate-ping';
                            playTone(320 + progress * 2.5, 'sine', 0.04);
                        } else {
                            if (isTraining) {
                                isTraining = false;
                                clearInterval(retrainPollInterval);
                                retrainPollInterval = null;

                                if (btnRetrain) {
                                    btnRetrain.disabled = false;
                                    btnRetrain.classList.remove('opacity-60', 'cursor-not-allowed');
                                }

                                if (state.status === 'COMPLETED') {
                                    if (pulsePip) pulsePip.className = 'w-2 h-2 bg-[#2D5A27] border border-[#2B231B]';
                                    let metricsTxt = '';
                                    if (state.metrics && state.metrics.nb_accuracy) {
                                        metricsTxt = ` (NB: ${state.metrics.nb_accuracy}% | SVM: ${state.metrics.svm_accuracy}%)`;
                                    }
                                    if (statusTitle) statusTitle.textContent = 'STATUS: SUKSES (MODEL v2.2 SIAP)' + metricsTxt;
                                    playTone(880, 'square', 0.25);
                                    triggerHapticShake(document.getElementById('retrainStatusBox'));
                                    showToast('Pelatihan Selesai! Model Naive Bayes & SVM Berhasil Diperbarui.');
                                    loadFeedbackQueue();
                                } else if (state.status === 'ERROR') {
                                    if (pulsePip) pulsePip.className = 'w-2 h-2 bg-[#ba1a1a] border border-[#2B231B]';
                                    if (statusTitle) statusTitle.textContent = 'ERROR: ' + (state.error || 'Pelatihan Gagal');
                                    playTone(200, 'square', 0.3);
                                }
                            }
                        }
                    }
                } catch (e) {
                    console.warn('[NLPayy Admin] Retrain status polling error:', e);
                }
            }

            if (btnRetrain) {
                btnRetrain.addEventListener('click', async () => {
                    if (isTraining) return;
                    isTraining = true;
                    btnRetrain.disabled = true;
                    btnRetrain.classList.add('opacity-60', 'cursor-not-allowed');

                    playTone(700, 'square', 0.15);
                    triggerHapticShake(btnRetrain);
                    if (pulsePip) pulsePip.className = 'w-2 h-2 bg-[#fe8357] border border-[#2B231B] animate-ping';
                    if (statusTitle) statusTitle.textContent = 'STATUS: MEMULAI RETRAINING ASINKRON...';

                    try {
                        const res = await fetch('/api/admin/retrain', { method: 'POST' });
                        const data = await res.json();
                        showToast(data.message || 'Retraining dimulai di background...');

                        if (retrainPollInterval) clearInterval(retrainPollInterval);
                        retrainPollInterval = setInterval(checkRetrainStatus, 700);
                        checkRetrainStatus();
                    } catch (e) {
                        console.error('[NLPayy Admin] Trigger retrain error:', e);
                        alert('Gagal memicu retraining: ' + e.message);
                        isTraining = false;
                        btnRetrain.disabled = false;
                        btnRetrain.classList.remove('opacity-60', 'cursor-not-allowed');
                    }
                });
            }

            // ==========================================
            // DYNAMIC LEXICON & SLANG MANAGEMENT (Dataset/lexicon_dictionary.json)
            // ==========================================
            const btnSave = document.getElementById('btnSaveLexicon');
            const inputSlangText = document.getElementById('inputSlangText');
            const inputTargetText = document.getElementById('inputTargetText');
            const inputSentimentKeyword = document.getElementById('inputSentimentKeyword');
            const intentCategorySelect = document.getElementById('intentCategorySelect');
            const weightSlider = document.getElementById('weightSlider');
            const lexiconList = document.getElementById('lexiconList');
            const entryCountBadge = document.getElementById('entryCountBadge');

            async function loadLexiconData() {
                if (!lexiconList) return;

                try {
                    const res = await fetch('/api/admin/lexicon');
                    const data = await res.json();
                    if (data.status === 'success' && data.data) {
                        const slangMap = data.data.slang_map || {};
                        const sentimentWeights = data.data.sentiment_weights || {};

                        const slangKeys = Object.keys(slangMap);
                        const sentimentKeys = Object.keys(sentimentWeights);
                        const total = slangKeys.length + sentimentKeys.length;

                        if (entryCountBadge) {
                            entryCountBadge.textContent = `${total} ENTRI AKTIF (${slangKeys.length} Slang, ${sentimentKeys.length} Bobot)`;
                        }

                        lexiconList.innerHTML = '';

                        // Render Slang
                        slangKeys.forEach(slang => {
                            const target = slangMap[slang];
                            const chip = document.createElement('div');
                            chip.className = 'group flex items-center gap-2 px-2 py-1 bg-[#FFFDF7] border-2 border-[#2B231B] shadow-[2px_2px_0px_0px_#2B231B] text-[#2B231B] text-[11px]';
                            chip.innerHTML = `
                                <span class="w-2 h-2 bg-[#8C5835] border border-[#2B231B]"></span>
                                <span class="font-semibold">${slang}</span>
                                <span>→</span>
                                <span>${target}</span>
                                <span class="px-1.5 py-0.2 bg-[#E2D5BE] border border-[#2B231B] text-[9px] font-heading-mono font-bold">SLANG</span>
                            `;
                            lexiconList.appendChild(chip);
                        });

                        // Render Sentiment Weights
                        sentimentKeys.forEach(kw => {
                            const item = sentimentWeights[kw];
                            const intent = (item.intent || 'complaint').toLowerCase();
                            const weight = item.weight || 2.0;

                            let colorPip = 'bg-[#2D5A27]';
                            let intentBadgeClass = 'bg-[#bcefc0] text-[#2D5A27]';
                            if (intent === 'complaint') {
                                colorPip = 'bg-[#a23e18]';
                                intentBadgeClass = 'bg-[#ffdad6] text-[#a23e18]';
                            } else if (intent === 'question') {
                                colorPip = 'bg-[#004871]';
                                intentBadgeClass = 'bg-[#cde5ff] text-[#001d32]';
                            } else if (intent === 'suggestion') {
                                colorPip = 'bg-[#D99B26]';
                                intentBadgeClass = 'bg-[#ffdbcf] text-[#390c00]';
                            }

                            const chip = document.createElement('div');
                            chip.className = 'group flex items-center gap-2 px-2 py-1 bg-[#FFFDF7] border-2 border-[#2B231B] shadow-[2px_2px_0px_0px_#2B231B] text-[#2B231B] text-[11px]';
                            chip.innerHTML = `
                                <span class="w-2 h-2 ${colorPip} border border-[#2B231B]"></span>
                                <span class="font-semibold">${kw}</span>
                                <span class="${intentBadgeClass} border border-[#2B231B] px-1 font-heading-mono font-bold text-[9px] uppercase">${intent}</span>
                                <span class="text-[#2D5A27] font-semibold">${weight}x</span>
                            `;
                            lexiconList.appendChild(chip);
                        });
                    }
                } catch (e) {
                    console.warn('[NLPayy Admin] Load lexicon error:', e);
                }
            }

            if (btnSave) {
                btnSave.addEventListener('click', async () => {
                    if (currentLexiconMode === 'slang') {
                        const slangVal = inputSlangText ? inputSlangText.value.trim() : '';
                        const targetVal = inputTargetText ? inputTargetText.value.trim() : '';

                        if (!slangVal) {
                            if (inputSlangText) {
                                inputSlangText.focus();
                                triggerHapticShake(inputSlangText);
                            }
                            playTone(200, 'square', 0.2);
                            return;
                        }

                        try {
                            const res = await fetch('/api/admin/lexicon/slang', {
                                method: 'POST',
                                headers: { 'Content-Type': 'application/json' },
                                body: JSON.stringify({ slang_word: slangVal, formal_word: targetVal || slangVal })
                            });
                            const data = await res.json();
                            if (data.status === 'success') {
                                playTone(600, 'square', 0.08);
                                triggerHapticShake(btnSave);
                                showToast(`Kata gaul '${slangVal}' -> '${targetVal || slangVal}' Berhasil Disimpan!`);
                                if (inputSlangText) inputSlangText.value = '';
                                if (inputTargetText) inputTargetText.value = '';
                                loadLexiconData();
                            } else {
                                alert('Gagal: ' + (data.detail || 'Error'));
                            }
                        } catch (e) {
                            alert('Gagal menghubungi server: ' + e.message);
                        }
                    } else {
                        const keywordVal = inputSentimentKeyword ? inputSentimentKeyword.value.trim() : '';
                        if (!keywordVal) {
                            if (inputSentimentKeyword) {
                                inputSentimentKeyword.focus();
                                triggerHapticShake(inputSentimentKeyword);
                            }
                            playTone(200, 'square', 0.2);
                            return;
                        }

                        const intent = intentCategorySelect ? intentCategorySelect.value : 'complaint';
                        const weight = weightSlider ? parseFloat(weightSlider.value) : 2.0;

                        try {
                            const res = await fetch('/api/admin/lexicon/sentiment', {
                                method: 'POST',
                                headers: { 'Content-Type': 'application/json' },
                                body: JSON.stringify({ keyword: keywordVal, intent: intent, weight: weight })
                            });
                            const data = await res.json();
                            if (data.status === 'success') {
                                playTone(600, 'square', 0.08);
                                triggerHapticShake(btnSave);
                                showToast(`Bobot '${keywordVal}' (${intent}, ${weight}x) Berhasil Disimpan!`);
                                if (inputSentimentKeyword) inputSentimentKeyword.value = '';
                                loadLexiconData();
                            } else {
                                alert('Gagal: ' + (data.detail || 'Error'));
                            }
                        } catch (e) {
                            alert('Gagal menghubungi server: ' + e.message);
                        }
                    }
                });
            }

            // Inisialisasi Role & Cek Proteksi Akses Administrator (FR-00)
            const activeRole = sessionStorage.getItem('nlpayy_role');
            const activeUser = sessionStorage.getItem('nlpayy_user') || 'admin_nlpayy';
            const adminBadge = document.getElementById('adminUsernameBadge');
            if (adminBadge) {
                adminBadge.textContent = activeUser.toUpperCase();
            }

            if (activeRole === 'guest') {
                alert("Akses Ditolak (FR-00 Auth Guard):\\nPanel Admin hanya dapat diakses oleh Administrator.\\nSilakan masuk melalui halaman login.");
                window.location.href = 'login.html';
            }

            // On DOM Content Loaded
            document.addEventListener('DOMContentLoaded', () => {
                loadFeedbackQueue();
                loadLexiconData();
                checkRetrainStatus();
            });
        '''

    content = content[:script_start] + new_script + '\n    ' + content[script_end:]

with open('admin.html', 'w', encoding='utf-8') as f:
    f.write(content)

print('[SUCCESS] admin.html successfully patched with real HITL, Retraining, and Lexicon API connections!')

