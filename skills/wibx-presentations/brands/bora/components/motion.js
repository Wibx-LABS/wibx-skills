/* Componentes animados Bora (hooks do controller.js). Entra no deck pela parte BORA_MOTION_JS,
   num <script> ANTES do script do controller. Cada hook aplica o estado inicial de forma síncrona e
   devolve as timelines em laço (o controller mata ao trocar de slide). Elemento animado aqui não leva data-r.
   Sem GSAP (PDF, reduced-motion) os hooks não rodam e vale o HTML estático, que já é o quadro final. */
window.deckHooks = window.deckHooks || {};

/* PIXELS (qualquer slide com .px-field): os quadradinhos do site piscam e trocam cheio/vazado. */
window.boraPixels = (slide, g) => {
  const px = [...slide.querySelectorAll('.px-field i')];
  if (!px.length) return [];
  return px.map((p, i) => g.to(p, {
    keyframes: [{ opacity: 0.25, duration: 0.5 }, { opacity: 1, duration: 0.5 }],
    repeat: -1, repeatDelay: 1.2 + (i % 5) * 0.55, delay: (i * 0.37) % 2.4, ease: 'steps(2)',
    onRepeat: () => p.classList.toggle('o'),
  }));
};

/* CAPA (data-hook="bora-cover"): o símbolo rola da esquerda até o lugar (a seta termina apontando
   para a frente) e o wordmark gigante sobe do rodapé. */
window.deckHooks['bora-cover'] = (slide, g) => {
  const sym = slide.querySelector('.roll');
  const mark = slide.querySelector('.giant');
  const out = window.boraPixels(slide, g);
  const tl = g.timeline({ delay: 0.25 });
  if (sym) {
    g.set(sym, { x: -900, rotation: -540, opacity: 0, transformOrigin: '50% 50%' });
    tl.to(sym, { x: 0, rotation: 0, opacity: 1, duration: 1.4, ease: 'power3.out' }, 0);
    out.push(g.to(sym, { rotation: 360, duration: 1.2, ease: 'power2.inOut', repeat: -1, repeatDelay: 4, delay: 3 }));
  }
  if (mark) {
    const o = mark.dataset.o || (mark.dataset.o = getComputedStyle(mark).opacity);   // do CSS, lida uma vez
    g.set(mark, { yPercent: 70, opacity: 0 });
    tl.to(mark, { yPercent: 0, opacity: o, duration: 1.1, ease: 'expo.out' }, 0.5);
  }
  return [tl, ...out];
};

/* Só os pixels (data-hook="bora-pixels") */
window.deckHooks['bora-pixels'] = (slide, g) => window.boraPixels(slide, g);

/* LETREIRO (data-hook="bora-marquee"): as mecânicas correm em duas faixas, uma para cada lado.
   Cada .mq-row tem o texto duas vezes; andar 50% fecha o laço sem emenda. */
window.deckHooks['bora-marquee'] = (slide, g) => {
  const rows = [...slide.querySelectorAll('.mq-row')];
  return rows.map((r, i) => g.fromTo(r, { xPercent: i % 2 ? -50 : 0 }, { xPercent: i % 2 ? 0 : -50, duration: 22, ease: 'none', repeat: -1 }));
};

/* CARTEIRA (data-hook="bora-ledger"): o saldo conta até o valor e cada interação entra no extrato
   pelo topo, com o +valor piscando em verde. O HTML estático já mostra o extrato e o saldo finais. */
window.deckHooks['bora-ledger'] = (slide, g) => {
  const bal = slide.querySelector('.bal b');
  const rows = [...slide.querySelectorAll('.lg-row')];
  const final = Number(bal.dataset.value);
  const step = Number(bal.dataset.step || 1);
  const fmt = v => v.toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const start = final - step * rows.length;
  const o = { v: start };
  bal.textContent = fmt(start);
  g.set(rows, { opacity: 0, y: -40 });
  const tl = g.timeline({ delay: 0.4 });
  /* o extrato é do mais novo (topo) para o mais antigo: entra do fim para o começo */
  rows.slice().reverse().forEach((r, k) => {
    tl.to(r, { opacity: 1, y: 0, duration: 0.5, ease: 'power3.out' }, k * 0.45)
      .to(o, { v: start + step * (k + 1), duration: 0.4, ease: 'power2.out', onUpdate: () => { bal.textContent = fmt(o.v); } }, k * 0.45 + 0.1)
      .fromTo(r.querySelector('.amt'), { color: '#d7ff1f' }, { color: '#ffffff', duration: 0.8 }, k * 0.45 + 0.2);
  });
  const ping = g.timeline({ repeat: -1, repeatDelay: 2.2, delay: tl.duration() + 1 })
    .fromTo(slide.querySelector('.bal'), { scale: 1 }, { scale: 1.035, duration: 0.18, yoyo: true, repeat: 1, ease: 'power2.out' });
  return [tl, ping];
};

/* PASSOS (data-hook="bora-steps"): os blocos 01, 02 e 03 acendem em ordem, como missões concluídas;
   linhas e pixels ficam com o controller ([data-seq]) e com boraPixels. */
window.deckHooks['bora-steps'] = (slide, g) => {
  const nums = [...slide.querySelectorAll('.step .num')];
  const glow = g.timeline({ repeat: -1, delay: 2.4 });
  nums.forEach(n => glow.fromTo(n, { boxShadow: '0 0 0 0 rgba(215,255,31,0)' },
    { boxShadow: '0 0 0 14px rgba(215,255,31,0.25)', duration: 0.35, yoyo: true, repeat: 1, ease: 'power2.out' }));
  glow.to({}, { duration: 1.6 });
  return [glow, ...window.boraPixels(slide, g)];
};
