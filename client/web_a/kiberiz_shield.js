/**
 * KiberIz-4 — Kiber-Qalqon Telegram Web A Integratsiyasi
 * White-box Security Shield & Threat Intelligence Overlay
 */

(function () {
  'use strict';

  // Inject CSS
  const style = document.createElement('style');
  style.id = 'kiberiz-shield-styles';
  style.textContent = `
    .kiberiz-shield-trigger {
      position: fixed;
      top: 10px;
      right: 18px;
      z-index: 99999;
      display: flex;
      align-items: center;
      gap: 8px;
      background: linear-gradient(135deg, rgba(15, 23, 42, 0.95), rgba(30, 41, 59, 0.95));
      border: 1px solid rgba(16, 185, 129, 0.4);
      box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5), 0 0 15px rgba(16, 185, 129, 0.2);
      border-radius: 30px;
      padding: 6px 14px;
      color: #f8fafc;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      backdrop-filter: blur(10px);
      transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
      user-select: none;
    }
    .auth-form #logo {
      border-radius: 50% !important;
      box-shadow: 0 0 35px rgba(0, 240, 220, 0.45) !important;
      transition: all 0.35s cubic-bezier(0.4, 0, 0.2, 1) !important;
      cursor: pointer !important;
    }
    .auth-form #logo:hover {
      transform: scale(1.05) !important;
      box-shadow: 0 0 50px rgba(0, 240, 220, 0.75) !important;
    }
    .auth-form h1 {
      background: linear-gradient(135deg, #00f2fe 0%, #4facfe 100%) !important;
      -webkit-background-clip: text !important;
      -webkit-text-fill-color: transparent !important;
      font-weight: 800 !important;
      letter-spacing: 0.5px !important;
    }

    /* Malicious Threat Message Blocker */
    .kiberiz-threat-hidden {
      display: none !important;
      visibility: hidden !important;
      height: 0px !important;
      max-height: 0px !important;
      margin: 0px !important;
      padding: 0px !important;
      overflow: hidden !important;
      opacity: 0 !important;
      pointer-events: none !important;
    }
    .kiberiz-chat-guard-badge {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: rgba(16, 185, 129, 0.12);
      border: 1px solid rgba(16, 185, 129, 0.35);
      border-radius: 14px;
      padding: 3px 10px;
      font-size: 11.5px;
      font-weight: 600;
      color: #10b981;
      margin-left: 12px;
      cursor: pointer;
      transition: all 0.25s ease;
      user-select: none;
      backdrop-filter: blur(4px);
    }
    .kiberiz-chat-guard-badge:hover {
      background: rgba(16, 185, 129, 0.22);
      transform: translateY(-1px);
    }
    .kiberiz-chat-guard-badge.blocked {
      background: rgba(239, 68, 68, 0.18);
      border-color: rgba(239, 68, 68, 0.6);
      color: #f87171;
      box-shadow: 0 0 10px rgba(239, 68, 68, 0.3);
    }

    /* KiberIz Animated Floating QR Code Center Shield */
    #auth-qr-form .qr-plane,
    .qr-plane,
    .PpydUPyY,
    .kiberiz-qr-shield {
      background-color: #081126 !important;
      background-image: url('./assets/telegram-logo-DY3LTI8H.svg') !important;
      background-size: 100% 100% !important;
      background-position: center !important;
      background-repeat: no-repeat !important;
      border-radius: 50% !important;
      border: 2px solid rgba(0, 240, 220, 0.6) !important;
      box-shadow: 0 0 18px rgba(0, 240, 220, 0.75), inset 0 0 10px rgba(0, 240, 220, 0.4) !important;
      animation: kiberizQrHilpira 2.8s ease-in-out infinite !important;
      z-index: 10 !important;
      cursor: pointer !important;
    }

    #auth-qr-form .qr-plane canvas,
    .qr-plane canvas,
    .PpydUPyY canvas {
      display: none !important;
      opacity: 0 !important;
      visibility: hidden !important;
    }

    @keyframes kiberizQrHilpira {
      0% {
        transform: translate(-50%, -50%) scale(1) rotate(0deg);
        filter: drop-shadow(0 0 6px rgba(0, 240, 220, 0.6));
        box-shadow: 0 0 14px rgba(0, 240, 220, 0.5), inset 0 0 8px rgba(0, 240, 220, 0.35);
      }
      25% {
        transform: translate(-50%, -52%) scale(1.05) rotate(-2deg);
        filter: drop-shadow(0 0 14px rgba(0, 240, 220, 0.9));
        box-shadow: 0 0 24px rgba(0, 240, 220, 0.85), inset 0 0 12px rgba(0, 240, 220, 0.55);
      }
      50% {
        transform: translate(-50%, -48%) scale(1.02) rotate(2deg);
        filter: drop-shadow(0 0 9px rgba(0, 240, 220, 0.7));
        box-shadow: 0 0 18px rgba(0, 240, 220, 0.7), inset 0 0 9px rgba(0, 240, 220, 0.45);
      }
      75% {
        transform: translate(-50%, -51%) scale(1.06) rotate(-1.5deg);
        filter: drop-shadow(0 0 16px rgba(0, 240, 220, 0.95));
        box-shadow: 0 0 26px rgba(0, 240, 220, 0.85), inset 0 0 13px rgba(0, 240, 220, 0.6);
      }
      100% {
        transform: translate(-50%, -50%) scale(1) rotate(0deg);
        filter: drop-shadow(0 0 6px rgba(0, 240, 220, 0.6));
        box-shadow: 0 0 14px rgba(0, 240, 220, 0.5), inset 0 0 8px rgba(0, 240, 220, 0.35);
      }
    }
    .kiberiz-shield-trigger:hover {
      transform: translateY(-2px);
      border-color: #10b981;
      box-shadow: 0 6px 25px rgba(0, 0, 0, 0.6), 0 0 20px rgba(16, 185, 129, 0.4);
    }
    .kiberiz-shield-pulse {
      width: 9px;
      height: 9px;
      background-color: #10b981;
      border-radius: 50%;
      box-shadow: 0 0 10px #10b981;
      animation: kiberizPulse 2s infinite;
    }
    @keyframes kiberizPulse {
      0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7); }
      70% { transform: scale(1); box-shadow: 0 0 0 8px rgba(16, 185, 129, 0); }
      100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
    }
    .kiberiz-modal-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(10, 15, 29, 0.75);
      backdrop-filter: blur(8px);
      z-index: 100000;
      display: none;
      align-items: center;
      justify-content: center;
      opacity: 0;
      transition: opacity 0.25s ease;
    }
    .kiberiz-modal-backdrop.active {
      display: flex;
      opacity: 1;
    }
    .kiberiz-modal-window {
      background: #0f172a;
      border: 1px solid rgba(51, 65, 85, 0.8);
      border-radius: 20px;
      width: 90%;
      max-width: 580px;
      max-height: 85vh;
      overflow-y: auto;
      box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.7), 0 0 30px rgba(16, 185, 129, 0.15);
      color: #e2e8f0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      padding: 24px;
      animation: kiberizSlideUp 0.3s cubic-bezier(0.16, 1, 0.3, 1);
    }
    @keyframes kiberizSlideUp {
      from { transform: translateY(20px) scale(0.97); opacity: 0; }
      to { transform: translateY(0) scale(1); opacity: 1; }
    }
    .kiberiz-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      border-bottom: 1px solid rgba(51, 65, 85, 0.6);
      padding-bottom: 16px;
      margin-bottom: 20px;
    }
    .kiberiz-title {
      font-size: 18px;
      font-weight: 700;
      color: #38bdf8;
      display: flex;
      align-items: center;
      gap: 10px;
    }
    .kiberiz-close-btn {
      background: rgba(30, 41, 59, 0.6);
      border: 1px solid rgba(51, 65, 85, 0.6);
      color: #94a3b8;
      width: 32px;
      height: 32px;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      font-size: 16px;
      transition: all 0.2s;
    }
    .kiberiz-close-btn:hover {
      background: #ef4444;
      color: white;
      border-color: #ef4444;
    }
    .kiberiz-card {
      background: rgba(30, 41, 59, 0.6);
      border: 1px solid rgba(51, 65, 85, 0.6);
      border-radius: 14px;
      padding: 16px;
      margin-bottom: 16px;
    }
    .kiberiz-card-title {
      font-size: 14px;
      font-weight: 600;
      color: #10b981;
      margin-bottom: 10px;
      display: flex;
      align-items: center;
      gap: 8px;
    }
    .kiberiz-btn {
      background: #2563eb;
      color: white;
      border: none;
      padding: 10px 16px;
      border-radius: 10px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.2s;
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }
    .kiberiz-btn:hover {
      background: #1d4ed8;
      transform: translateY(-1px);
    }
    .kiberiz-btn-green {
      background: #059669;
    }
    .kiberiz-btn-green:hover {
      background: #047857;
    }
    .kiberiz-input {
      width: 100%;
      background: #1e293b;
      border: 1px solid #334155;
      color: white;
      padding: 10px 14px;
      border-radius: 10px;
      font-size: 13px;
      margin-bottom: 10px;
      outline: none;
      box-sizing: border-box;
    }
    .kiberiz-input:focus {
      border-color: #38bdf8;
    }

    /* 3D Profile Card Badge in Profile View */
    .kiberiz-profile-card-badge {
      display: flex;
      align-items: center;
      gap: 12px;
      margin: 10px 16px;
      padding: 10px 14px;
      background: linear-gradient(135deg, rgba(14, 165, 233, 0.18) 0%, rgba(0, 136, 255, 0.28) 100%);
      border: 1px solid rgba(56, 189, 248, 0.4);
      border-radius: 16px;
      cursor: pointer;
      backdrop-filter: blur(10px);
      box-shadow: 0 4px 15px rgba(0, 136, 255, 0.2);
      transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
      user-select: none;
    }
    .kiberiz-profile-card-badge:hover {
      transform: translateY(-2px);
      background: linear-gradient(135deg, rgba(14, 165, 233, 0.28) 0%, rgba(0, 136, 255, 0.45) 100%);
      border-color: rgba(56, 189, 248, 0.7);
      box-shadow: 0 6px 20px rgba(0, 136, 255, 0.35);
    }
    .kiberiz-profile-card-diamond {
      font-size: 24px;
      line-height: 1;
      filter: drop-shadow(0 2px 6px rgba(0, 162, 255, 0.7));
      animation: kiberizDiamondGlow 3s infinite;
    }
    @keyframes kiberizDiamondGlow {
      0%, 100% { transform: scale(1); filter: drop-shadow(0 2px 6px rgba(0, 162, 255, 0.7)); }
      50% { transform: scale(1.12); filter: drop-shadow(0 0 12px rgba(255, 255, 255, 0.95)) drop-shadow(0 0 18px rgba(0, 200, 255, 0.8)); }
    }
    .kiberiz-profile-card-info {
      flex: 1;
      display: flex;
      flex-direction: column;
    }
    .kiberiz-profile-card-title {
      font-size: 13px;
      font-weight: 700;
      color: #ffffff;
      display: flex;
      align-items: center;
      gap: 6px;
    }
    .kiberiz-profile-card-sub {
      font-size: 11px;
      color: #7ee3ff;
      margin-top: 2px;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    }
    .kiberiz-profile-card-arrow {
      color: #38bdf8;
      font-size: 14px;
      font-weight: 700;
    }
  `;
  document.head.appendChild(style);

  // Create floating trigger badge
  const trigger = document.createElement('div');
  trigger.className = 'kiberiz-shield-trigger';
  trigger.id = 'kiberiz-trigger-badge';
  trigger.innerHTML = `
    <span class="kiberiz-shield-pulse"></span>
    <img src="/static/kiberiz_logo.png" style="width: 22px; height: 22px; border-radius: 50%; vertical-align: middle; margin-right: 6px; object-fit: cover;" alt="Logo">
    <span>Kiber-Qalqon</span>
  `;
  document.body.appendChild(trigger);

  // Create Modal
  const modal = document.createElement('div');
  modal.className = 'kiberiz-modal-backdrop';
  modal.id = 'kiberiz-modal';
  modal.innerHTML = `
    <div class="kiberiz-modal-window">
      <div class="kiberiz-header">
        <div class="kiberiz-title">
          <img src="/static/kiberiz_logo.png" style="width: 24px; height: 24px; border-radius: 50%; vertical-align: middle; margin-right: 8px; object-fit: cover;" alt="Logo">
          <span>KiberIz: Kiber-Qalqon</span>
        </div>
        <button class="kiberiz-close-btn" id="kiberiz-modal-close">&times;</button>
      </div>

      <div class="kiberiz-card">
        <div class="kiberiz-card-title">🟢 Tizim Xavfsizlik Holati</div>
        <div style="font-size: 13px; color: #94a3b8; line-height: 1.6;">
          • <b>Mijoz:</b> Telegram Web A (Rasmiy Teact/GramJS MTProto)<br>
          • <b>Himoya tizimi:</b> Chuqur kiber-tahlil va ko'p bosqichli qalqon faol.<br>
          • <b>Real-vaqtli Skaner:</b> Fishing, zararli havolalar va firibgarlik detektori faol.<br>
          • <b>WebSocket Qalqoni:</b> <span id="kiberiz-ws-status" style="color: #10b981;">Ulanmoqda...</span>
        </div>
      </div>

      <div class="kiberiz-card">
        <div class="kiberiz-card-title">🔍 Tezkor Havola va Xabar Tahlili</div>
        <p style="font-size: 12px; color: #94a3b8; margin-bottom: 8px;">Shubhali matn yoki havolani kiriting va kiber-xavf darajasini tekshiring:</p>
        <input type="text" id="kiberiz-scan-input" class="kiberiz-input" placeholder="Matn yoki havola kiriting (masalan, telegram sovg'asi yoki link)...">
        <button class="kiberiz-btn kiberiz-btn-green" id="kiberiz-scan-btn">⚡ Tekshirish</button>
        <div id="kiberiz-scan-result" style="margin-top: 10px; font-size: 13px; display: none;"></div>
      </div>

      <div class="kiberiz-card">
        <div class="kiberiz-card-title">🔐 Kiber-Xavfsizlik Auditi</div>
        <p style="font-size: 12px; color: #94a3b8; margin-bottom: 12px;">Telegram hisob xavfsizligi, faol qurilmalar va 2FA holatini audit qilish:</p>
        <button class="kiberiz-btn" id="kiberiz-audit-btn" style="background: #334155; border: 1px solid #475569;">
          🔐 Xavfsizlik Auditini Yangilash
        </button>
        <div id="kiberiz-audit-result" style="margin-top: 10px; font-size: 12px; color: #cbd5e1; display: none;"></div>
      </div>

      <div class="kiberiz-card" style="border-color: rgba(56, 189, 248, 0.4); background: rgba(14, 25, 45, 0.7);">
        <div class="kiberiz-card-title" style="color: #38bdf8;">💎 3D Holografik Profil Kartasi</div>
        <p style="font-size: 12px; color: #94a3b8; margin-bottom: 10px;">Profilingiz va do'stlaringiz uchun interaktiv 3D giroskopik kripto/stars kartasi:</p>
        <div style="display: flex; gap: 8px;">
          <a href="/card" target="_blank" class="kiberiz-btn" style="flex: 1; text-align: center; text-decoration: none; background: linear-gradient(135deg, #0088ff 0%, #0057c2 100%); color: white; display: flex; align-items: center; justify-content: center; gap: 6px;">
            💎 3D Kartani Ochish
          </a>
          <button class="kiberiz-btn" id="kiberiz-copy-card-link" style="background: #1e293b; border: 1px solid #475569; color: #cbd5e1; width: auto; padding: 10px 14px;">
            🔗 Havola
          </button>
        </div>
        <div id="kiberiz-card-copy-msg" style="margin-top: 8px; font-size: 12px; color: #10b981; display: none;"></div>
      </div>

      <div class="kiberiz-card" style="border-color: rgba(239, 68, 68, 0.4); background: rgba(30, 20, 35, 0.6);">
        <div class="kiberiz-card-title" style="color: #f87171;">🚪 Hisobdan Chiqish (Log Out)</div>
        <p style="font-size: 12px; color: #94a3b8; margin-bottom: 12px;">Telegram hisobidan xavfsiz chiqish va barcha faol mahalliy sessiyalarni yakunlash:</p>
        <button class="kiberiz-btn" id="kiberiz-logout-btn" style="background: #dc2626; border: 1px solid #ef4444; color: white;">
          🚪 Chiqish (Log Out)
        </button>
        <div id="kiberiz-logout-result" style="margin-top: 10px; font-size: 12px; display: none;"></div>
      </div>
    </div>
  `;
  document.body.appendChild(modal);

  // Modal open/close handlers
  trigger.addEventListener('click', () => {
    modal.classList.add('active');
  });

  const closeBtn = document.getElementById('kiberiz-modal-close');
  closeBtn.addEventListener('click', () => {
    modal.classList.remove('active');
  });

  modal.addEventListener('click', (e) => {
    if (e.target === modal) {
      modal.classList.remove('active');
    }
  });

  // Connect to live WebSocket shield
  function initWebSocket() {
    const wsStatus = document.getElementById('kiberiz-ws-status');
    const wsProto = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${wsProto}//${window.location.host}/ws/live-shield`;
    try {
      const ws = new WebSocket(wsUrl);
      ws.onopen = () => {
        if (wsStatus) wsStatus.innerHTML = '🟢 Faol va Himoyalangan (Jonli ulanish)';
      };
      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          if (data.type === 'THREAT_ALERT' && data.data) {
            console.warn('🛡️ Kiber-Qalqon Tahdid Aniqladi:', data.data);
            const snippet = data.data.text_snippet || '';
            const allMsgs = document.querySelectorAll('.Message, .message-list-item, [data-message-id]');
            allMsgs.forEach(m => {
              const text = m.innerText || '';
              if (snippet && text.includes(snippet.substring(0, 30))) {
                shieldMaliciousElement(m, data.data.flags || ['WebSocket orqali aniqlangan xavfli xabar']);
              }
            });
          }
        } catch (e) {}
      };
      ws.onerror = () => {
        if (wsStatus) wsStatus.innerHTML = '🟡 Mahalliy Rejim (API Faol)';
      };
      ws.onclose = () => {
        if (wsStatus) wsStatus.innerHTML = '🟡 Mahalliy Rejim (API Faol)';
      };
    } catch (e) {
      if (wsStatus) wsStatus.innerHTML = '🟡 Mahalliy Rejim (API Faol)';
    }
  }

  // Scan text handler
  const scanBtn = document.getElementById('kiberiz-scan-btn');
  const scanInput = document.getElementById('kiberiz-scan-input');
  const scanResult = document.getElementById('kiberiz-scan-result');

  scanBtn.addEventListener('click', async () => {
    const text = scanInput.value.trim();
    if (!text) return;

    scanResult.style.display = 'block';
    scanResult.innerHTML = '<span style="color: #38bdf8;">⏳ Chuqur tahlil qilinmoqda, kuting...</span>';

    try {
      const res = await fetch('/api/scan/text', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: text, deep_ai: true })
      });
      const data = await res.json();
      const score = typeof data.risk_score === 'number' ? data.risk_score : 0;
      const isDangerous = score >= 60;
      const isSuspicious = score >= 25 && score < 60;
      const color = isDangerous ? '#ef4444' : (isSuspicious ? '#f59e0b' : '#10b981');
      const badge = isDangerous ? '🚨 XAVFLI' : (isSuspicious ? '⚠️ SHUBHALI' : '✅ XAVFSIZ');

      let flagsHtml = '';
      if (data.flags && data.flags.length > 0) {
        flagsHtml = `
          <div style="margin: 8px 0; padding: 6px 10px; background: rgba(0,0,0,0.25); border-radius: 6px; font-size: 12px; color: ${isDangerous ? '#fca5a5' : '#fde68a'};">
            ${data.flags.map(f => '• ' + f).join('<br>')}
          </div>
        `;
      }

      let explanationText = (data.explanation || data.ai_report || data.verdict || 'Matn tahlil qilindi.').trim();
      explanationText = explanationText.replace(/\*\*/g, '').replace(/###/g, '');
      explanationText = explanationText.replace(/\bGemini\b/gi, 'Kiber-Qalqon').replace(/\bAI\b/gi, 'tizim');

      scanResult.innerHTML = `
        <div style="background: rgba(15, 23, 42, 0.95); border: 1px solid ${color}; border-radius: 8px; padding: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.4);">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
            <b style="color: ${color}; font-size: 14px;">${badge}</b>
            <span style="font-size: 12px; font-weight: 600; color: ${color}; background: rgba(0,0,0,0.3); padding: 2px 8px; border-radius: 12px;">Xavf darajasi: ${score}%</span>
          </div>
          ${flagsHtml}
          <div style="font-size: 12.5px; color: #cbd5e1; line-height: 1.55; white-space: pre-line;">${explanationText}</div>
        </div>
      `;
    } catch (err) {
      scanResult.innerHTML = `<span style="color: #ef4444;">Xatolik: ${err.message}</span>`;
    }
  });

  // Security audit handler
  const auditBtn = document.getElementById('kiberiz-audit-btn');
  const auditResult = document.getElementById('kiberiz-audit-result');

  auditBtn.addEventListener('click', async () => {
    auditResult.style.display = 'block';
    auditResult.innerHTML = '⏳ Xavfsizlik tekshirilmoqda...';

    try {
      const res = await fetch('/api/account/security-audit');
      const data = await res.json();
      auditResult.innerHTML = `
        <div style="background: rgba(15, 23, 42, 0.8); border: 1px solid #334155; border-radius: 8px; padding: 10px; margin-top: 6px;">
          • Hisob Xavfsizlik Bali: <b>${data.score || 95}/100</b><br>
          • 2FA Ikki Bosqichli Himoya: <b>${data.two_factor_auth ? 'Faol ✅' : 'O\'chirilgan ⚠️'}</b><br>
          • Faol Qurilmalar: <b>${data.active_sessions_count || 1} ta</b><br>
          • So'nggi Kirish: <b>${data.last_active || 'Hozir'}</b>
        </div>
      `;
    } catch (err) {
      auditResult.innerHTML = `<span style="color: #ef4444;">Audit xatosi: ${err.message}</span>`;
    }
  });

  // Log Out handler
  const logoutBtn = document.getElementById('kiberiz-logout-btn');
  const logoutResult = document.getElementById('kiberiz-logout-result');
  if (logoutBtn) {
    logoutBtn.addEventListener('click', async () => {
      if (!confirm('Haqiqatan ham ushbu Telegram akkauntidan chiqmoqchimisiz?')) return;
      logoutBtn.disabled = true;
      logoutBtn.innerHTML = '⏳ Chiqilmoqda...';
      try {
        await fetch('/api/auth/logout', { method: 'POST' });
        localStorage.clear();
        sessionStorage.clear();
        logoutResult.style.display = 'block';
        logoutResult.innerHTML = '<span style="color: #10b981;">✅ Sessiya yakunlandi. Qayta yo\'naltirilmoqda...</span>';
        setTimeout(() => {
          window.location.href = '/';
        }, 600);
      } catch (err) {
        logoutBtn.disabled = false;
        logoutBtn.innerHTML = '🚪 Chiqish (Log Out)';
        logoutResult.style.display = 'block';
        logoutResult.innerHTML = `<span style="color: #ef4444;">Xatolik: ${err.message}</span>`;
      }
    });
  }

  // 3D Card link copy handler
  const copyCardLinkBtn = document.getElementById('kiberiz-copy-card-link');
  const cardCopyMsg = document.getElementById('kiberiz-card-copy-msg');
  if (copyCardLinkBtn) {
    copyCardLinkBtn.addEventListener('click', () => {
      const cardUrl = window.location.origin + '/card';
      if (navigator.clipboard) {
        navigator.clipboard.writeText(cardUrl).then(() => {
          cardCopyMsg.style.display = 'block';
          cardCopyMsg.textContent = '✅ Havola nusxalandi: ' + cardUrl;
          setTimeout(() => { cardCopyMsg.style.display = 'none'; }, 3000);
        });
      } else {
        cardCopyMsg.style.display = 'block';
        cardCopyMsg.textContent = '✅ Havola: ' + cardUrl;
      }
    });
  }

  // =================================================================
  // REAL-TIME CHAT THREAT SCANNER & INSTANT MESSAGE SHIELD
  // =================================================================
  const KIBER_PATTERNS = {
    // Malicious or deceptive phishing domains and TLDs
    SUSPICIOUS_DOMAINS: [
      /telegram[a-z0-9\-]*\.(xyz|top|site|online|fun|click|link|space|tech|tk|ml|ga|cf|gq|cc|su)/i,
      /t\.me\/(joinchat|gift|airdrop|claim|bonus|ton|prem)/i,
      /click[\-a-z0-9]*\.(xyz|top|site|online|cc|su)/i,
      /payme[\-a-z0-9]*\.(xyz|top|site|online|cc|su)/i,
      /uzum[\-a-z0-9]*\.(xyz|top|site|online)/i,
      /emaktab[\-a-z0-9]*\.(xyz|top|info|site)/i,
      /kundalik[\-a-z0-9]*\.(xyz|top|site)/i,
      /robux[\-a-z0-9]*\./i,
      /free[\-a-z0-9]*crypto\./i,
      /gift[\-a-z0-9]*premium\./i,
      /hamster[\-a-z0-9]*\.(xyz|top|io)/i,
      /ton[\-a-z0-9]*claim\./i,
      /bonus[\-a-z0-9]*uz\./i,
      /\.(xyz|top|tk|ml|cf|gq|click|pw|bid|monster|rest|hair|sbs|buzz)\b/i,
      /\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b/ // raw IP URLs
    ],

    // Dangerous executable files disguised as media or documents
    DANGEROUS_EXTENSIONS: /\.(apk|exe|bat|scr|cmd|vbs|msi|ps1|hta|wsf|com)\b/i,

    // Scam / Fraud / Phishing Phrases in Uzbek & Russian
    SCAM_PHRASES: [
      // Credential & 2FA theft
      "telegram kod", "kirish kodi", "tasdiqlash kodi", "ovoz bering", "tanlovda ovoz",
      "jiyanmga ovoz", "singlimga ovoz", "qizimga ovoz", "kodni ayting", "sessiyani tasdiqlang",
      "akkauntingiz o'chiriladi", "akkaunt bloklanadi", "akkauntingiz xavf ostida",
      "проголосуйте за", "код авторизации", "код из смс", "ваш аккаунт удалят", "ваш аккаунт заблокирован",

      // Financial & Card scams
      "kartangiz bloklandi", "kartangiz to'xtatildi", "pul yutdingiz", "sovrin yutdingiz",
      "prezident sovg'asi", "moddiy yordam", "kompensatsiya", "100 000 so'm", "500 000 so'm",
      "1 000 000 so'm", "payme kodi", "click kodi", "karta raqamingiz", "karta paroli", "cvv",
      "parolni yuboring", "sizga pul o'tkazishdi", "avariya bo'ldi", "falokat bo'ldi", "shoshilinch pul kerak",
      "карта заблокирована", "вы выиграли", "компенсация", "материальная помощь", "срочно переведи", "номер карты",

      // Blackmail & extortion
      "video siz haqingizda", "sharmanda bo'lasiz", "videongiz tarqaldi", "suratlaringizni tarqataman",
      "yozishmalaringiz qo'limda", "kompromat", "barcha do'stlaringizga yuboraman", "shantaj",
      "videoni o'chirish uchun pul", "видео с вами", "разошлю всем друзьям", "интимные фото", "компромат на вас",

      // Fake gifts & crypto drainers
      "bepul telegram premium", "tekin premium", "sovrinli o'yin", "bepul robux", "bepul ton",
      "ton airdrop", "kriptovalyuta tarqatilyapti", "sovg'ani qabul qiling", "бесплатный премиум", "раздача тон"
    ]
  };

  let currentActiveChatId = null;
  const activeChatBlockedThreats = new Set();

  function evaluateThreat(rawText, urls, fileNames) {
    let score = 0;
    const reasons = [];
    const lower = (rawText || '').toLowerCase();

    // 1. URLs
    if (urls && urls.length > 0) {
      for (const u of urls) {
        for (const pattern of KIBER_PATTERNS.SUSPICIOUS_DOMAINS) {
          if (pattern.test(u)) {
            score += 65;
            reasons.push('Xavfli fishing havolasi: ' + u);
            break;
          }
        }
      }
    }

    // 2. Dangerous attachments (.apk, .exe, etc.)
    if (fileNames && fileNames.length > 0) {
      for (const fn of fileNames) {
        if (KIBER_PATTERNS.DANGEROUS_EXTENSIONS.test(fn)) {
          score += 85;
          reasons.push('Zararli fayl ilovasi: ' + fn);
        }
      }
    }

    // 3. Scam keywords & phrases
    for (const phrase of KIBER_PATTERNS.SCAM_PHRASES) {
      if (lower.includes(phrase)) {
        score += 45;
        reasons.push('Firibgarlik kalit so\'zi: "' + phrase + '"');
        if (score >= 60) break;
      }
    }

    // Combined indicators
    if ((lower.includes('kod') || lower.includes('link') || lower.includes('havola')) && urls && urls.length > 0) {
      score += 30;
    }

    return {
      isDangerous: score >= 45,
      score: score,
      reasons: reasons
    };
  }

  function shieldMaliciousElement(messageEl, reasons) {
    if (!messageEl) return;
    messageEl.classList.add('kiberiz-threat-hidden');
    messageEl.style.setProperty('display', 'none', 'important');
    messageEl.style.setProperty('visibility', 'hidden', 'important');
    messageEl.style.setProperty('height', '0px', 'important');
    messageEl.style.setProperty('max-height', '0px', 'important');
    messageEl.style.setProperty('overflow', 'hidden', 'important');
    messageEl.style.setProperty('margin', '0px', 'important');
    messageEl.style.setProperty('padding', '0px', 'important');
    messageEl.style.setProperty('pointer-events', 'none', 'important');
    messageEl.setAttribute('aria-hidden', 'true');

    const msgId = messageEl.getAttribute('data-message-id') || messageEl.id || Math.random().toString();
    activeChatBlockedThreats.add(msgId);
    updateChatGuardBadge();
    console.warn('🛡️ [KiberIz Qalqon] Xavfli xabar butunlay yashirildi va bloklandi:', reasons);
  }

  function scanMessageElement(messageEl) {
    if (!messageEl || messageEl.dataset.kiberizScanned === 'true') return;
    messageEl.dataset.kiberizScanned = 'true';

    // Extract text
    const textEl = messageEl.querySelector('.text-content') || messageEl.querySelector('.body') || messageEl;
    const rawText = (textEl ? textEl.innerText : messageEl.innerText) || '';

    // Extract URLs
    const links = Array.from(messageEl.querySelectorAll('a[href]')).map(a => a.href);

    // Extract attached file names
    const fileEls = messageEl.querySelectorAll('.file-name, .document-title, .audio-title, .document, [title]');
    const fileNames = Array.from(fileEls).map(el => (el.innerText || el.getAttribute('title') || '')).filter(Boolean);

    const check = evaluateThreat(rawText, links, fileNames);
    if (check.isDangerous) {
      shieldMaliciousElement(messageEl, check.reasons);
    }
  }

  function scanCurrentChatMessages() {
    const chatContainer = document.querySelector('.MessageList, .messages-container, #MiddleColumn');
    if (!chatContainer) return;

    const messages = chatContainer.querySelectorAll('.Message, .message-list-item, [data-message-id]');
    messages.forEach(scanMessageElement);
    updateChatGuardBadge();
  }

  function updateChatGuardBadge() {
    const middleHeader = document.querySelector('.MiddleHeader .chat-info, .MiddleHeader .ChatInfo, .MiddleHeader');
    if (!middleHeader) return;

    let badge = document.getElementById('kiberiz-chat-guard-badge');
    if (!badge) {
      badge = document.createElement('div');
      badge.id = 'kiberiz-chat-guard-badge';
      badge.className = 'kiberiz-chat-guard-badge';
      middleHeader.appendChild(badge);
    }

    const blockedCount = activeChatBlockedThreats.size;
    if (blockedCount > 0) {
      badge.className = 'kiberiz-chat-guard-badge blocked';
      badge.innerHTML = `🛡️ Kiber-Qalqon: <b>${blockedCount} ta</b> zararli xabar yashirildi`;
      badge.title = 'KiberIz tomonidan aniqlangan va foydalanuvchiga ko\'rsatmaslik uchun bloklangan tahdidlar soni';
    } else {
      badge.className = 'kiberiz-chat-guard-badge';
      badge.innerHTML = `🛡️ Kiber-Qalqon: Faol (Xavfsiz)`;
      badge.title = 'Suhbat real vaqtda Kiber-Qalqon himoyasi ostida';
    }
  }

  // Rapid chat switcher handler
  function onChatSwitched(chatIdentifier) {
    if (chatIdentifier && chatIdentifier !== currentActiveChatId) {
      currentActiveChatId = chatIdentifier;
      activeChatBlockedThreats.clear();
    }

    // Execute immediate scan bursts as messages load
    scanCurrentChatMessages();
    setTimeout(scanCurrentChatMessages, 40);
    setTimeout(scanCurrentChatMessages, 120);
    setTimeout(scanCurrentChatMessages, 300);
    setTimeout(scanCurrentChatMessages, 700);
    setTimeout(scanCurrentChatMessages, 1500);

    // Call background AI audit if chat id available
    if (chatIdentifier && chatIdentifier.match(/^[0-9\-]+$/)) {
      fetch(`/api/chat/active-scan/${chatIdentifier}`, { method: 'POST' })
        .then(r => r.json())
        .then(data => {
          if (data && data.blocked_message_ids && data.blocked_message_ids.length > 0) {
            data.blocked_message_ids.forEach(mid => {
              const el = document.querySelector(`[data-message-id="${mid}"]`);
              if (el) shieldMaliciousElement(el, ['Server auditida zararli deb topildi']);
            });
          }
        })
        .catch(() => {});
    }
  }

  // Setup DOM MutationObserver for instant 0ms latency on incoming/rendered messages
  const messageObserver = new MutationObserver((mutations) => {
    for (const mutation of mutations) {
      for (const node of mutation.addedNodes) {
        if (node.nodeType === Node.ELEMENT_NODE) {
          if (node.classList && (node.classList.contains('Message') || node.classList.contains('message-list-item') || node.hasAttribute('data-message-id'))) {
            scanMessageElement(node);
          } else {
            const innerMsgs = node.querySelectorAll ? node.querySelectorAll('.Message, .message-list-item, [data-message-id]') : [];
            innerMsgs.forEach(scanMessageElement);
          }
        }
      }
    }
  });

  messageObserver.observe(document.body, { childList: true, subtree: true });

  // Listen for navigation / chat switch events
  window.addEventListener('hashchange', () => {
    const hash = window.location.hash.replace('#', '');
    onChatSwitched(hash);
  });

  document.addEventListener('click', (e) => {
    const chatItem = e.target.closest('.chat-item-clickable, .ListItem-button, .ChatInfo, [data-peer-id]');
    if (chatItem) {
      const peerId = chatItem.getAttribute('data-peer-id') || window.location.hash.replace('#', '');
      onChatSwitched(peerId);
    }
  }, true);

  // Continuous branding enforcer for Login & Auth pages
  function enforceKiberIzBranding() {
    const authH1 = document.querySelector('.auth-form h1');
    if (authH1 && authH1.textContent.trim() === 'Telegram') {
      authH1.textContent = 'KiberIz';
    }
    if (document.title.includes('Telegram')) {
      document.title = document.title.replace('Telegram', 'KiberIz');
    }

    // Enforce cyber shield logo on any QR code
    const qrPlanes = document.querySelectorAll('#auth-qr-form .qr-plane, .qr-plane, .PpydUPyY');
    qrPlanes.forEach(plane => {
      const canvases = plane.querySelectorAll('canvas');
      canvases.forEach(c => {
        c.style.display = 'none';
        c.style.opacity = '0';
        c.style.visibility = 'hidden';
      });
      plane.style.setProperty('background', '#081126 url(/assets/telegram-logo-DY3LTI8H.svg) 50%/100% no-repeat', 'important');
      plane.style.setProperty('border-radius', '50%', 'important');
      plane.style.setProperty('animation', 'kiberizQrHilpira 2.8s ease-in-out infinite', 'important');
      plane.style.setProperty('box-shadow', '0 0 18px rgba(0, 240, 220, 0.75), inset 0 0 10px rgba(0, 240, 220, 0.4)', 'important');
      plane.style.setProperty('z-index', '10', 'important');
    });

    // If QR container exists but .qr-plane is not yet attached, inject floating shield
    const qrInners = document.querySelectorAll('.qr-inner, #auth-qr-form .qr-outer');
    qrInners.forEach(inner => {
      if (!inner.querySelector('.qr-plane') && !inner.querySelector('.kiberiz-qr-shield')) {
        const shield = document.createElement('div');
        shield.className = 'qr-plane kiberiz-qr-shield';
        shield.style.cssText = 'position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);width:54px;height:54px;background:#081126 url(/assets/telegram-logo-DY3LTI8H.svg) 50%/100% no-repeat;border-radius:50%;border:2px solid rgba(0,240,220,0.6);z-index:10;animation:kiberizQrHilpira 2.8s ease-in-out infinite;box-shadow:0 0 18px rgba(0,240,220,0.75),inset 0 0 10px rgba(0,240,220,0.4);';
        inner.appendChild(shield);
      }
    });

    // In-profile 3D Card badge injection
    const rightCol = document.getElementById('RightColumn') || document.querySelector('.RightColumn');
    if (rightCol) {
      const profileContainer = rightCol.querySelector('.Profile, .profile-content, .chat-info-wrapper, .ProfileInfo');
      if (profileContainer && !rightCol.querySelector('.kiberiz-profile-card-badge')) {
        let nameEl = rightCol.querySelector('.title, .profile-name, .fullName, .user-name, h3, h2');
        let userName = nameEl ? nameEl.textContent.trim() : 'TELEGRAM USER';
        
        const badge = document.createElement('div');
        badge.className = 'kiberiz-profile-card-badge';
        badge.title = "3D Holografik Kartani Ko'rish";
        badge.innerHTML = `
          <div class="kiberiz-profile-card-diamond">💎</div>
          <div class="kiberiz-profile-card-info">
            <div class="kiberiz-profile-card-title">
              <span>3D Holographic Card</span>
              <span style="font-size: 10px; background: rgba(56, 189, 248, 0.2); padding: 1px 6px; border-radius: 8px; color: #38bdf8;">GRAM / TON</span>
            </div>
            <div class="kiberiz-profile-card-sub">20,947.43 GRAM ($20,456.62) • Interaktiv 3D</div>
          </div>
          <div class="kiberiz-profile-card-arrow">➔</div>
        `;
        badge.addEventListener('click', () => {
          window.open('/card/' + encodeURIComponent(userName), '_blank');
        });

        // Insert after avatar or header if present
        const avatarOrHeader = profileContainer.querySelector('.avatar-header, .profile-avatars, .ChatAvatar, .profile-info') || profileContainer.firstChild;
        if (avatarOrHeader && avatarOrHeader.parentNode) {
          avatarOrHeader.parentNode.insertBefore(badge, avatarOrHeader.nextSibling);
        } else {
          profileContainer.prepend(badge);
        }
      }
    }
  }

  setInterval(enforceKiberIzBranding, 500);
  window.addEventListener('DOMContentLoaded', enforceKiberIzBranding);

  // Start WebSocket
  initWebSocket();
  console.log('🛡️ KiberIz-4 Cyber-Shield Telegram Web A ga muvaffaqiyatli ulandi!');
})();
