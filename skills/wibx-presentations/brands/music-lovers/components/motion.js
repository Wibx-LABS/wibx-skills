/* Componentes animados Music Lovers (hooks do controller.js). Entra no deck pela parte ML_MOTION_JS,
   num <script> ANTES do script do controller. Cada hook aplica o estado inicial de forma síncrona e
   devolve as timelines em laço (o controller mata ao trocar de slide). Elemento animado aqui não leva data-r.
   Sem GSAP (PDF, reduced-motion) os hooks não rodam e vale o HTML estático: ingressos no lugar, onda parada. */
window.deckHooks = window.deckHooks || {};

/* ONDA (data-hook="ml-wave"): o traço do símbolo M vira sinal de áudio que corre pela tela.
   <svg class="ml-wave"> com três <path class="w1|w2|w3">; o d estático do HTML é o quadro t=0. */
window.mlWavePath = (t, layer) => {
  const L = [{ a: 150, k: 0.018, w: 2.1, p: 0 }, { a: 105, k: 0.024, w: -1.6, p: 1.7 }, { a: 70, k: 0.031, w: 2.8, p: 3.1 }][layer];
  // envelope: três lóbulos (como os três do M) que viajam devagar pela largura
  const lobes = [0, 1, 2].map(i => ((i * 640 + t * 90 * (1 + 0.25 * i)) % 2560) - 320);
  let d = '';
  for (let x = 0; x <= 1920; x += 6) {
    const env = lobes.reduce((s, c) => s + Math.exp(-((x - c) ** 2) / (2 * 190 ** 2)), 0.12);
    const y = 540 + L.a * Math.min(env, 1.15) * Math.sin(x * L.k - t * L.w + L.p);
    d += (x ? 'L' : 'M') + x + ' ' + y.toFixed(1);
  }
  return d;
};
window.deckHooks['ml-wave'] = (slide, g) => {
  const paths = [...slide.querySelectorAll('.ml-wave path')];
  const o = { t: 0 };
  const draw = () => paths.forEach((p, i) => p.setAttribute('d', window.mlWavePath(o.t, i)));
  draw();
  return g.to(o, { t: 600, duration: 600, ease: 'none', repeat: -1, onUpdate: draw });
};

/* INGRESSOS (data-hook="ml-tickets"): a pilha no centro é distribuída como cartas e cada ingresso cai
   inclinado no lugar (--r no style); depois flutuam e o nome corre na borda. */
window.deckHooks['ml-tickets'] = (slide, g) => {
  const box = slide.querySelector('.tickets');
  const tks = [...box.querySelectorAll('.tk')];
  const rot = tks.map(t => parseFloat(t.style.getPropertyValue('--r')) || 0);
  const cx = box.clientWidth / 2, cy = box.clientHeight / 2;
  tks.forEach((t, i) => g.set(t, {
    x: cx - (t.offsetLeft + t.offsetWidth / 2), y: cy - (t.offsetTop + t.offsetHeight / 2) - i * 6,
    rotation: (i % 2 ? 5 : -5) - i * 2, scale: 0.92, opacity: 0, transformOrigin: '50% 50%',
  }));
  const tl = g.timeline({ delay: 0.3 })
    .to(tks, { opacity: 1, duration: 0.3, stagger: 0.05, ease: 'power2.out' })
    .to(tks, { x: 0, y: 0, scale: 1, rotation: i => rot[i], duration: 0.95, ease: 'back.out(1.5)', stagger: 0.14 }, '+=0.15');
  const idle = g.to(tks, {
    y: i => (i % 2 ? 10 : -10), rotation: i => rot[i] + (i % 2 ? -1.2 : 1.2), duration: 2.6, ease: 'sine.inOut',
    yoyo: true, repeat: -1, stagger: { each: 0.35 }, delay: tl.duration(),
  });
  const rims = g.fromTo(box.querySelectorAll('.rim'), { xPercent: 0 }, { xPercent: -20, duration: 9, ease: 'none', repeat: -1 });
  return [tl, idle, rims];
};
