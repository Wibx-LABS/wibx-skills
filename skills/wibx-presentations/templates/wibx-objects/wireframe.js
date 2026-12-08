/* Objetos Wibx: wireframe girando (JSON do scripts/wireframe.py) num canvas sobre o SVG parado.
   O SVG é o quadro final (PDF, reduced-motion, slide inativo); o canvas só roda com o slide ativo e
   movimento liberado, e para quando sai. Cor: color do contêiner; preenchimento: --wf-fill (D8). */
(() => {
  const motion = matchMedia('(prefers-reduced-motion: no-preference)');
  const live = new Set();

  function frame(cv, m, yawDeg, pitchDeg) {
    const dpr = devicePixelRatio || 1, w = cv.clientWidth, h = cv.clientHeight;
    if (cv.width !== Math.round(w * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); }
    const g = cv.getContext('2d'), cs = getComputedStyle(cv.parentNode);
    g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, w, h);
    const cy = Math.cos(yawDeg * Math.PI / 180), sy = Math.sin(yawDeg * Math.PI / 180);
    const cp = Math.cos(pitchDeg * Math.PI / 180), sp = Math.sin(pitchDeg * Math.PI / 180);
    const f = 4, k = Math.min(w, h) * 0.8;
    const R = m.v.map(([x, y, z]) => { const x1 = x * cy + z * sy, z1 = -x * sy + z * cy; return [x1, y * cp + z1 * sp, -y * sp + z1 * cp]; });
    const P = R.map(([x, y, z]) => [w / 2 + k * x * f / (f - z), h / 2 + k * y * f / (f - z)]);
    const front = m.f.map(face => {   // normal de Newell, igual ao Python
      let nx = 0, ny = 0, nz = 0;
      face.forEach((i, n) => { const a = R[i], b = R[face[(n + 1) % face.length]];
        nx += (a[1] - b[1]) * (a[2] + b[2]); ny += (a[2] - b[2]) * (a[0] + b[0]); nz += (a[0] - b[0]) * (a[1] + b[1]); });
      const p = R[face[0]]; return nx * -p[0] + ny * -p[1] + nz * (f - p[2]) > 0;
    });
    const per = new Map();
    for (const [a, b, fa, fb, fixed] of m.e) {
      if (!fixed && !(fb >= 0 && front[fa] !== front[fb])) continue;
      for (const fi of [fa, fb]) if (fi >= 0) { if (!per.has(fi)) per.set(fi, []); per.get(fi).push(a, b); }
    }
    const depth = m.f.map(face => face.reduce((s, i) => s + R[i][2], 0) / face.length);
    const order = m.f.map((_, i) => i).sort((a, b) => depth[a] - depth[b]);
    g.fillStyle = cs.getPropertyValue('--wf-fill').trim() || '#000';
    g.strokeStyle = cs.color; g.lineWidth = parseFloat(cs.getPropertyValue('--wf-stroke')) || 1.4;
    g.lineCap = 'round';
    for (const i of order) {
      if (m.closed && !front[i]) continue;
      const face = m.f[i];
      g.beginPath(); face.forEach((j, n) => g[n ? 'lineTo' : 'moveTo'](P[j][0], P[j][1])); g.closePath(); g.fill();
      const e = per.get(i);
      if (e) { g.beginPath(); for (let n = 0; n < e.length; n += 2) { g.moveTo(...P[e[n]]); g.lineTo(...P[e[n + 1]]); } g.stroke(); }
    }
  }

  function mount(el) {
    const data = el.querySelector('script[type="application/json"]');
    if (!data || el._wo) return;
    const m = JSON.parse(data.textContent), cv = document.createElement('canvas');
    cv.setAttribute('aria-hidden', 'true'); el.appendChild(cv);
    const period = (parseFloat(el.dataset.spin) || 14) * 1000;
    let raf = 0, t0 = 0;
    const tick = t => { if (!t0) t0 = t; frame(cv, m, m.yaw + 360 * ((t - t0) % period) / period, m.pitch); raf = requestAnimationFrame(tick); };
    el._wo = { on: false,
      start() { if (raf) return; t0 = 0; el.classList.add('wo-live'); raf = requestAnimationFrame(tick); },
      stop() { cancelAnimationFrame(raf); raf = 0; el.classList.remove('wo-live'); },
    };
    live.add(el);
  }

  function sync() {
    for (const el of live) {
      const slide = el.closest('.slide');
      const on = motion.matches && !document.hidden && (!slide || slide.classList.contains('active'));
      if (on !== el._wo.on) { el._wo.on = on; on ? el._wo.start() : el._wo.stop(); }
    }
  }

  function init() {
    document.querySelectorAll('.wo-wire').forEach(mount);
    // observa só os slides (a classe .wo-live que o script põe no objeto não pode disparar o observer)
    const mo = new MutationObserver(sync);
    new Set([...live].map(el => el.closest('.slide')).filter(Boolean)).forEach(sl => mo.observe(sl, { attributes: true, attributeFilter: ['class'] }));
    document.addEventListener('visibilitychange', sync);
    motion.addEventListener('change', sync);
    sync();
  }
  document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', init) : init();
})();
