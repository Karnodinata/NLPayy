/**
 * NLPayy Micro Cursor Click Shader & Particle FX (v2)
 * Ukuran kompak di sekeliling kursor (~46-60px, tidak ketutup panah kursor),
 * efek refraksi shader SVG real-time + partikel pixel crisp 60fps (0% CPU saat diam).
 */
(function () {
  if (typeof window === 'undefined' || typeof document === 'undefined') return;
  if (window.__nlpayyClickFxLoaded) return;
  window.__nlpayyClickFxLoaded = true;

  const PALETTES = {
    primary: {
      particles: ['#204e2b', '#D99B26', '#2F7A41', '#FFFDF9'],
      outline: '#1C3918',
      ring: 'rgba(32, 78, 43, 0.78)',
      glow: 'rgba(217, 155, 38, 0.34)',
      causticA: 'rgba(122, 212, 168, 0.55)',
      causticB: 'rgba(255, 214, 120, 0.50)',
    },
    danger: {
      particles: ['#BA1A1A', '#FE8357', '#D99B26', '#FFFDF9'],
      outline: '#3D261C',
      ring: 'rgba(186, 26, 26, 0.75)',
      glow: 'rgba(254, 131, 87, 0.34)',
      causticA: 'rgba(255, 148, 132, 0.55)',
      causticB: 'rgba(255, 218, 140, 0.45)',
    },
    control: {
      particles: ['#3D261C', '#D99B26', '#8C5835', '#204e2b'],
      outline: '#2B2118',
      ring: 'rgba(61, 38, 28, 0.68)',
      glow: 'rgba(217, 155, 38, 0.30)',
      causticA: 'rgba(148, 208, 255, 0.52)',
      causticB: 'rgba(232, 182, 255, 0.42)',
    },
    ambient: {
      particles: ['#8C5835', '#D99B26', '#3D261C', '#204e2b'],
      outline: '#3D261C',
      ring: 'rgba(140, 88, 53, 0.56)',
      glow: 'rgba(217, 155, 38, 0.24)',
      causticA: 'rgba(155, 210, 255, 0.46)',
      causticB: 'rgba(236, 195, 140, 0.44)',
    },
  };

  function injectStylesAndSvg() {
    const style = document.createElement('style');
    style.id = 'nlpayy-click-fx-style';
    style.textContent = `
      #nlpayy-click-fx-canvas {
        position: fixed;
        inset: 0;
        width: 100vw;
        height: 100vh;
        pointer-events: none;
        z-index: 2147483645;
      }
      .nlpayy-cursor-lens {
        position: fixed;
        left: 0;
        top: 0;
        width: 48px;
        height: 48px;
        margin-left: -24px;
        margin-top: -24px;
        border-radius: 9999px;
        border: none;
        outline: none;
        pointer-events: none;
        z-index: 2147483646;
        backdrop-filter: url(#nlpayy-cursor-shader) brightness(1.08) contrast(1.08) saturate(155%);
        -webkit-backdrop-filter: blur(1.6px) brightness(1.08) saturate(155%);
        -webkit-mask-image: radial-gradient(circle, rgba(0, 0, 0, 1) 34%, rgba(0, 0, 0, 0.55) 64%, rgba(0, 0, 0, 0) 100%);
        mask-image: radial-gradient(circle, rgba(0, 0, 0, 1) 34%, rgba(0, 0, 0, 0.55) 64%, rgba(0, 0, 0, 0) 100%);
        will-change: transform, opacity;
        animation: nlpayyMicroLens 440ms cubic-bezier(0.16, 1, 0.3, 1) forwards;
      }
      .nlpayy-cursor-lens.is-ambient {
        width: 40px;
        height: 40px;
        margin-left: -20px;
        margin-top: -20px;
        animation-duration: 390ms;
      }
      @keyframes nlpayyMicroLens {
        0% {
          transform: translate3d(var(--fx-x), var(--fx-y), 0) scale(0.35);
          opacity: 1;
        }
        38% {
          transform: translate3d(var(--fx-x), var(--fx-y), 0) scale(1.08);
          opacity: 0.92;
        }
        100% {
          transform: translate3d(var(--fx-x), var(--fx-y), 0) scale(1.38);
          opacity: 0;
        }
      }
      @media print {
        #nlpayy-click-fx-canvas,
        .nlpayy-cursor-lens,
        #nlpayy-click-fx-svg {
          display: none !important;
        }
      }
    `;
    document.head.appendChild(style);

    const svgWrap = document.createElement('div');
    svgWrap.innerHTML = `
      <svg id="nlpayy-click-fx-svg" aria-hidden="true" width="0" height="0"
           style="position:fixed;width:0;height:0;pointer-events:none;">
        <defs>
          <filter id="nlpayy-cursor-shader" x="-45%" y="-45%" width="190%" height="190%" color-interpolation-filters="sRGB">
            <feTurbulence id="nlpayy-shader-turb" type="fractalNoise" baseFrequency="0.036 0.036" numOctaves="2" seed="9" result="noise" />
            <feGaussianBlur in="noise" stdDeviation="0.9" result="softNoise" />
            <feDisplacementMap id="nlpayy-shader-disp" in="SourceGraphic" in2="softNoise" scale="24" xChannelSelector="R" yChannelSelector="G" result="warped" />
            <feColorMatrix in="warped" type="saturate" values="1.25" />
          </filter>
        </defs>
      </svg>
    `;
    document.body.appendChild(svgWrap.firstElementChild);
  }

  function init() {
    if (!document.body) return;
    injectStylesAndSvg();

    const canvas = document.createElement('canvas');
    canvas.id = 'nlpayy-click-fx-canvas';
    document.body.appendChild(canvas);
    const ctx = canvas.getContext('2d');

    let dpr = Math.min(window.devicePixelRatio || 1, 2);
    function resizeCanvas() {
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.floor(window.innerWidth * dpr);
      canvas.height = Math.floor(window.innerHeight * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    resizeCanvas();
    window.addEventListener('resize', resizeCanvas, { passive: true });

    const particles = [];
    const rings = [];
    let rafId = null;
    let shaderPulseEnd = 0;
    let shaderPulseStart = 0;

    function detectKind(target) {
      if (!target || !(target instanceof Element)) return 'ambient';
      const el = target.closest(
        'button, a, select, input, textarea, header, nav, .pixel-card, .pixel-card-sub, .pixel-inner-box, .hitl-dynamic-item, tr[data-exp-code], [role="button"]'
      );
      if (!el) return 'ambient';

      const cls = String(el.className || '').toLowerCase();
      const id = String(el.id || '').toLowerCase();
      const onclick = String(el.getAttribute('onclick') || '').toLowerCase();

      if (
        cls.includes('#ba1a1a') ||
        cls.includes('red') ||
        id.includes('delete') ||
        id.includes('logout') ||
        onclick.includes('logout') ||
        onclick.includes('delete') ||
        el.hasAttribute('data-del-slang') ||
        el.hasAttribute('data-del-sent')
      ) {
        return 'danger';
      }

      if (
        cls.includes('btn-primary') ||
        cls.includes('#204e2b') ||
        cls.includes('#2d5a27') ||
        id.includes('start-analysis') ||
        id.includes('retrain') ||
        id.includes('save')
      ) {
        return 'primary';
      }

      return 'control';
    }

    function spawnMicroShaderLens(x, y, kind, palette) {
      const lens = document.createElement('div');
      lens.className = 'nlpayy-cursor-lens' + (kind === 'ambient' ? ' is-ambient' : '');
      lens.style.setProperty('--fx-x', `${x}px`);
      lens.style.setProperty('--fx-y', `${y}px`);
      lens.style.background = `radial-gradient(circle at 38% 34%, rgba(255,253,249,0.52) 0%, ${palette.glow} 38%, ${palette.causticA.replace(/[\d.]+\)$/, '0.16)')} 62%, transparent 82%)`;
      lens.style.boxShadow = 'none';
      document.body.appendChild(lens);
      setTimeout(() => lens.remove(), 460);

      const now = performance.now();
      shaderPulseStart = now;
      shaderPulseEnd = now + 420;
    }

    function spawnBurst(x, y, kind) {
      const palette = PALETTES[kind] || PALETTES.control;
      const isAmbient = kind === 'ambient';
      const count = isAmbient ? 7 : 10;

      spawnMicroShaderLens(x, y, kind, palette);

      const baseAngle = Math.random() * Math.PI * 2;
      for (let i = 0; i < count; i++) {
        const angle = baseAngle + (Math.PI * 2 * i) / count + (Math.random() - 0.5) * 0.42;
        const speed = (isAmbient ? 1.9 : 2.5) + Math.random() * (isAmbient ? 1.3 : 1.9);
        particles.push({
          x: x + Math.cos(angle) * 4,
          y: y + Math.sin(angle) * 4,
          vx: Math.cos(angle) * speed,
          vy: Math.sin(angle) * speed - 0.35,
          size: isAmbient ? 3.0 + Math.random() * 1.4 : 3.4 + Math.random() * 1.8,
          color: palette.particles[i % palette.particles.length],
          outline: palette.outline,
          shape: i % 3 === 0 ? 'diamond' : 'pixel',
          life: 0,
          maxLife: (isAmbient ? 22 : 26) + Math.floor(Math.random() * 8),
        });
      }

      if (!rafId) {
        rafId = requestAnimationFrame(tick);
      }
    }

    function tick(now) {
      ctx.clearRect(0, 0, window.innerWidth, window.innerHeight);

      // Animate realtime SVG optical shader displacement
      if (now <= shaderPulseEnd) {
        const t = Math.min(1, (now - shaderPulseStart) / Math.max(1, shaderPulseEnd - shaderPulseStart));
        const disp = document.getElementById('nlpayy-shader-disp');
        const turb = document.getElementById('nlpayy-shader-turb');
        if (disp && turb) {
          const wave = 0.82 + 0.18 * Math.sin(t * Math.PI * 4);
          const scale = (25 * Math.pow(1 - t, 1.15) * wave).toFixed(2);
          const freq = (0.032 + 0.044 * t).toFixed(4);
          disp.setAttribute('scale', scale);
          turb.setAttribute('baseFrequency', `${freq} ${freq}`);
        }
      }

      // Draw crisp micro shockwave rings around cursor
      for (let i = rings.length - 1; i >= 0; i--) {
        const r = rings[i];
        r.life++;
        const p = r.life / r.maxLife;
        if (p >= 1) {
          rings.splice(i, 1);
          continue;
        }
        const eased = 1 - Math.pow(1 - p, 3);
        const radius = r.r + (r.maxR - r.r) * eased;
        ctx.save();
        ctx.globalAlpha = Math.max(0, (1 - p) * 0.9);
        ctx.strokeStyle = r.color;
        ctx.lineWidth = r.lineWidth * (1 - p * 0.45);
        ctx.beginPath();
        ctx.arc(r.x, r.y, radius, 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();
      }

      // Draw micro pixel & diamond particles with subtle ink outline for crisp contrast
      for (let i = particles.length - 1; i >= 0; i--) {
        const pt = particles[i];
        pt.life++;
        const p = pt.life / pt.maxLife;
        if (p >= 1) {
          particles.splice(i, 1);
          continue;
        }
        pt.x += pt.vx;
        pt.y += pt.vy;
        pt.vx *= 0.87;
        pt.vy = pt.vy * 0.87 + 0.08;

        const alpha = Math.max(0, 1 - Math.pow(p, 1.8));
        const s = pt.size * (1 - p * 0.35);

        ctx.save();
        ctx.globalAlpha = alpha;
        ctx.fillStyle = pt.color;
        ctx.strokeStyle = pt.outline;
        ctx.lineWidth = 0.75;
        if (pt.shape === 'diamond') {
          ctx.translate(pt.x, pt.y);
          ctx.rotate(Math.PI / 4);
          ctx.fillRect(-s / 2, -s / 2, s, s);
          ctx.strokeRect(-s / 2, -s / 2, s, s);
        } else {
          const rx = Math.round(pt.x - s / 2);
          const ry = Math.round(pt.y - s / 2);
          ctx.fillRect(rx, ry, s, s);
          ctx.strokeRect(rx, ry, s, s);
        }
        ctx.restore();
      }

      if (particles.length > 0 || rings.length > 0 || now <= shaderPulseEnd) {
        rafId = requestAnimationFrame(tick);
      } else {
        rafId = null;
      }
    }

    document.addEventListener(
      'pointerdown',
      (e) => {
        if (e.button !== undefined && e.button !== 0) return;
        const kind = detectKind(e.target);
        spawnBurst(e.clientX, e.clientY, kind);
      },
      { passive: true }
    );

    // Subtle micro burst when selecting a dropdown option
    document.addEventListener('change', (e) => {
      if (e.target && e.target.tagName === 'SELECT') {
        const rect = e.target.getBoundingClientRect();
        spawnBurst(rect.right - 18, rect.top + rect.height / 2, 'primary');
      }
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
