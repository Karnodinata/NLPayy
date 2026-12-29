import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
print("[+] Menyiapkan patch untuk admin.html ...")

with open("admin.html", "r", encoding="utf-8") as f:
    html = f.read()

# Enhanced logic for HITL queue dynamic rendering
admin_patch_js = '''
            // ==========================================
            // DYNAMIC HITL VERIFICATION QUEUE LOGIC
            // ==========================================
            let pendingCount = 2;
            let readyTrainCount = 48;

            function loadFeedbackQueue() {
                let queue = [];
                try {
                    queue = JSON.parse(sessionStorage.getItem('nlpayy_feedback_queue') || '[]');
                } catch (e) { queue = []; }

                const container = document.getElementById('hitl-queue-list') || document.querySelector('.space-y-3.overflow-y-auto') || document.getElementById('stackDeckContainer');
                
                if (queue && queue.length > 0) {
                    pendingCount += queue.length;
                    updateQueueCount();

                    // Cari kontainer list verifikasi HITL
                    const queueParent = document.getElementById('hitlCard1')?.parentElement;
                    if (queueParent) {
                        queue.forEach((item, idx) => {
                            const newCardId = 'hitl-user-dyn-' + idx;
                            const card = document.createElement('div');
                            card.id = newCardId;
                            card.className = 'pixel-card p-3 sm:p-3.5 flex flex-col gap-2.5 transition-all bg-[#FFFDF7] border-2 border-[#2B231B] shadow-[2px_2px_0px_#2B231B]';
                            card.innerHTML = `
                                <div class="flex items-center justify-between border-b border-[#2B231B]/20 pb-2">
                                    <div class="flex items-center gap-1.5">
                                        <span class="px-1.5 py-0.2 bg-[#fe8357] text-[#390c00] font-heading-mono font-bold text-[9px] border border-[#2B231B]">LIVE HITL</span>
                                        <span class="font-heading-mono font-bold text-[11px] text-[#2B231B]">${item.comment_id}</span>
                                    </div>
                                    <div class="flex items-center gap-1 text-[9.5px] font-heading-mono font-bold">
                                        <span class="text-[#ba1a1a] line-through uppercase">${item.previous_intent}</span>
                                        <span>→</span>
                                        <span class="text-[#2D5A27] uppercase font-extrabold bg-[#bcefc0] px-1 border border-[#2B231B]">${item.corrected_intent}</span>
                                    </div>
                                </div>
                                <p class="font-body-code text-[11px] text-[#2B231B] leading-relaxed">"${item.raw_text}"</p>
                                <div class="flex items-center justify-between gap-2 pt-1 font-heading-mono text-[10px]">
                                    <span class="text-[#693B1B] text-[9.5px]">Catatan: ${item.notes || 'Koreksi Langsung User'}</span>
                                    <div class="flex items-center gap-1.5">
                                        <button onclick="approveHITL('${newCardId}')" class="px-2 py-0.5 bg-[#2D5A27] text-[#FAF6EE] border border-[#2B231B] font-bold text-[9.5px] active:scale-95 shadow-[1px_1px_0px_#2B231B]">SETUJUI</button>
                                        <button onclick="rejectHITL('${newCardId}')" class="px-2 py-0.5 bg-[#FFFDF7] text-[#ba1a1a] border border-[#2B231B] font-bold text-[9.5px] active:scale-95 shadow-[1px_1px_0px_#2B231B]">TOLAK</button>
                                    </div>
                                </div>
                            `;
                            queueParent.prepend(card);
                        });
                    }
                }
            }

            function updateQueueCount() {
                const badge = document.getElementById('pendingCount');
                const readyBadge = document.getElementById('readyTrainCount');
                if (readyBadge) readyBadge.textContent = readyTrainCount + ' SIAP LATIH';
                if (badge) {
                    if (pendingCount > 0) {
                        badge.textContent = pendingCount + ' MENUNGGU';
                    } else {
                        badge.textContent = '0 MENUNGGU';
                        badge.className = 'px-2 py-0.5 bg-[#DDD0B8] text-[#2D5A27] font-heading-mono font-bold text-[9px] border-2 border-[#2B231B]';
                        const emptyEl = document.getElementById('hitl-empty');
                        if (emptyEl) emptyEl.classList.remove('hidden');
                    }
                }
            }
'''

# Replace updateQueueCount section
html = re.sub(
    r'// ==========================================\s*// HITL Verification Queue Logic\s*// ==========================================\s*let pendingCount = 2;\s*let readyTrainCount = 48;\s*function updateQueueCount\(\) {[\s\S]*?}\s*function approveHITL',
    admin_patch_js + '\n            function approveHITL',
    html
)

# Add loadFeedbackQueue() call at DOMContentLoaded
html = html.replace('updateDeckTransform();', 'updateDeckTransform();\n            loadFeedbackQueue();')

with open("admin.html", "w", encoding="utf-8") as f:
    f.write(html)

print("[OK] admin.html berhasil dipatch!")

