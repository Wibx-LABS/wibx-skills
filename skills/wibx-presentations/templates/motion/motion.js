/* Componentes animados sem marca (motion). Entra pela parte MOTION_JS (build.py), num <script> ANTES do
   script do controller. Só o tour precisa de JS; toque guiado, tela que rola e divisor são CSS (motion.css).
   Origem: decks comerciais do Wibx Creative, references/receitas-comerciais.md (C1). */
window.deckHooks = window.deckHooks || {};

/* HOOK "tour": jornada no app que passa sozinha. Cada .mo-ph fica data-hold ms (padrão 3400) no centro;
   o passo da lista acende com barra de progresso; clicar num passo salta para ele.
   Posição circular: d = ((j - k) mod n + floor(n/2)) mod n - floor(n/2), limitada a -2..2 (data-pos).
   Timeline GSAP em loop devolvida ao controller (morre ao trocar de slide). Sem GSAP o controller não chama
   o hook: fica o quadro parado do CSS (celulares lado a lado, numerados). */
window.deckHooks.tour = (slide, g) => {
  const ph = [...slide.querySelectorAll('.mo-ph')];
  const st = [...slide.querySelectorAll('.mo-steps li')];
  const n = ph.length;
  if (!n) return [];
  const hold = k => Number(ph[k].dataset.hold || 3400);
  const go = k => {
    ph.forEach((p, j) => {
      const d = ((j - k) % n + n + Math.floor(n / 2)) % n - Math.floor(n / 2);
      p.dataset.pos = Math.max(-2, Math.min(2, d));
    });
    st.forEach((s, j) => {
      s.classList.toggle('on', j === k);
      s.style.setProperty('--hold', `${hold(k)}ms`);
      const bar = s.querySelector('.mo-bar');
      if (bar && j === k) { bar.style.animation = 'none'; void bar.offsetWidth; bar.style.animation = ''; }
    });
  };
  /* estado inicial síncrono, antes do primeiro quadro (lição C3) */
  slide.classList.add('mo-tour-on');
  go(0);
  const tl = g.timeline({ repeat: -1 });
  let at = 0;
  ph.forEach((_, k) => { tl.call(go, [k], at); tl.addLabel(`p${k}`, at); at += hold(k) / 1000; });
  tl.set({}, {}, at);   // o último passo também dura o seu data-hold antes de voltar ao primeiro
  if (!slide.dataset.moTourWired) {
    slide.dataset.moTourWired = '1';
    st.forEach((s, j) => s.addEventListener('click', () => {
      const cur = slide.__moTour;
      if (cur) { cur.seek(`p${j}`, false); go(j); }
    }));
  }
  slide.__moTour = tl;
  return [tl];
};
