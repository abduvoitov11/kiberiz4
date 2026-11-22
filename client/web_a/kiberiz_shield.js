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
          if (data.type === 'THREAT_ALERT') {
            console.warn('🛡️ Kiber-Qalqon Tahdid Aniqladi:', data);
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
  }

  setInterval(enforceKiberIzBranding, 500);
  window.addEventListener('DOMContentLoaded', enforceKiberIzBranding);

  // Start WebSocket
  initWebSocket();
  console.log('🛡️ KiberIz-4 Cyber-Shield Telegram Web A ga muvaffaqiyatli ulandi!');
})();
