/* Report de perfil ou white label: página longa, um arquivo só, que lê o bloco JSON report-data (contrato em
   data.schema.json) e desenha cada seção com os componentes de dados (viz.js) e as partes do MCP do Maestro (seletor que
   desliza, número com rótulo, barra de divisão). Seção sem dado no JSON some. Todo texto do JSON entra como texto
   (textContent), nunca como HTML. */
(() => {
  const D = JSON.parse(document.getElementById('report-data').textContent);
  const $ = id => document.getElementById(id);
  const el = (tag, cls, text, parent) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; if (parent) parent.appendChild(e); return e; };
  const nf = (v, d = 0) => Number(v).toLocaleString('pt-BR', { minimumFractionDigits: d, maximumFractionDigits: d });
  const FMT = { int: v => nf(Math.round(v)), dec1: v => nf(v, 1), pct: v => nf(v, 1) + '%', brl: v => 'R$ ' + nf(Math.round(v)), brl2: v => 'R$ ' + nf(v, 2),
    compact: v => viz.fmt('compact', v), text: v => String(v ?? '') };
  const fmt = (f, v) => (FMT[f] || FMT.int)(v);
  const sum = a => a.reduce((x, y) => x + y, 0);
  const COLORS = ['var(--viz-1)', 'var(--viz-2)', 'var(--viz-3)', 'var(--viz-4)', 'var(--viz-5)'];

  /* Seletor que desliza: porte em JS puro do segmented.ts do MCP do Maestro (mesmas classes; o marcador estica e encolhe). */
  const seen = new Map();
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  function segmented(o) {
    const seg = el('div', 'ux-seg'); seg.setAttribute('role', 'tablist'); seg.setAttribute('aria-label', o.label);
    const thumb = el('span', 'ux-seg-thumb', null, seg);
    let cur = o.value;
    const btns = o.items.map(it => { const b = el('button', 'ux-seg-item', it.label, seg); b.type = 'button'; b.setAttribute('role', 'tab'); b.setAttribute('aria-selected', String(it.value === cur)); return b; });
    const place = anim => {
      const sel = btns.find(b => b.getAttribute('aria-selected') === 'true'); if (!sel || !sel.offsetWidth) return;
      const now = { l: sel.offsetLeft, r: seg.clientWidth - (sel.offsetLeft + sel.offsetWidth) }, was = seen.get(o.key);
      const right = was && now.l > was.l, fast = reduce ? 0 : .2, slow = reduce ? 0 : .42;
      thumb.style.transition = anim ? '' : 'none';
      thumb.style.setProperty('--dl', `${right ? slow : fast}s`); thumb.style.setProperty('--dr', `${right ? fast : slow}s`);
      thumb.style.setProperty('--l', now.l + 'px'); thumb.style.setProperty('--r', now.r + 'px'); seen.set(o.key, now);
      if (anim && !reduce && was && now.l !== was.l && thumb.animate) thumb.animate([{ transform: 'scale(1,1)' }, { transform: 'scale(1.05,.86)', offset: .38 }, { transform: 'scale(.99,1.03)', offset: .7 }, { transform: 'scale(1,1)' }],
        { duration: 300, delay: slow * 780, easing: 'cubic-bezier(.23,1,.32,1)' });
      seg.setAttribute('data-ready', ''); if (!anim) { void thumb.offsetWidth; thumb.style.transition = ''; }
    };
    const choose = i => { if (o.items[i].value === cur) return; cur = o.items[i].value; btns.forEach((b, j) => b.setAttribute('aria-selected', String(i === j))); o.onChange(cur); place(true); };
    btns.forEach((b, i) => b.addEventListener('click', () => choose(i)));
    seg.addEventListener('keydown', e => { const i = btns.indexOf(e.target), to = e.key === 'ArrowRight' ? i + 1 : e.key === 'ArrowLeft' ? i - 1 : -1;
      if (i < 0 || to < 0 || to >= btns.length) return; e.preventDefault(); choose(to); btns[to].focus(); });
    requestAnimationFrame(() => place(false));
    return seg;
  }
  /* Número com rótulo (stat-tile.ts) e barra de divisão (split-bar.ts), mesmas classes. */
  function tile(label, value, unit, note, hero, color) {
    const t = el('div', hero ? 'ux-tile ux-hero' : 'ux-tile'), k = el('span', 'ux-tile-k', null, t);
    if (color) el('i', null, null, k).style.background = color;
    k.append(label);
    const v = el('span', 'ux-tile-v', value, t); if (unit) el('small', null, unit, v);
    if (note) el('span', 'ux-tile-d', note, t);
    return t;
  }
  function splitBar(values, label) {
    const r = el('div', 'ux-splitbar'); r.setAttribute('role', 'img'); r.setAttribute('aria-label', label);
    values.forEach((v, i) => { if (v > 0) { const s = el('span', null, null, r); s.style.setProperty('--g', v); s.style.background = COLORS[i % COLORS.length]; } });
    return r;
  }
  /* Componente data-viz: troca o JSON e redesenha. */
  const put = (node, d) => { node.querySelector(':scope > script[type="application/json"]').textContent = JSON.stringify(d); viz.render(node); };
  const vizBox = (kind, cls, parent) => { const n = el('div', cls, null, parent); n.dataset.viz = kind; el('script', null, '{}', n).type = 'application/json'; return n; };

  /* Seção: cabeçalho com título, texto e controles à direita (o padrão "heading with a filter on the right"). */
  const main = $('report-main');
  function section(id, cfg) {
    const s = el('section', 'rp-block', null, main); s.id = 's-' + id;
    const head = el('div', 'rp-head', null, s), left = el('div', null, null, head);
    el('h2', null, cfg.titulo, left);
    const p = el('p', null, cfg.texto || '', left);
    const ctrls = el('div', 'rp-ctrls', null, head);
    return { s, p, ctrl: o => ctrls.append(segmented(o)) };
  }

  /* Cabeçalho */
  $('rp-kicker').textContent = D.kicker || '';
  $('rp-t1').textContent = D.titulo[0]; $('rp-t2').textContent = D.titulo[1] || '';
  document.title = D.titulo.join(' ') + (D.linha ? ' · ' + D.linha : '');
  const meta = $('rp-meta');
  (D.meta || []).forEach(([k, v], i) => { if (i) el('br', null, null, meta); meta.append(k + ': '); el('b', null, v, meta); });

  /* Números principais */
  if (D.kpis) {
    const S = section('kpis', D.kpis), box = vizBox('kpis', 'vz-kpis', S.s);
    const show = id => put(box, { items: D.kpis.grupos.find(g => g.id === id).items });
    if (D.kpis.grupos.length > 1) S.ctrl({ key: 'kpis', label: 'Grupo de números', value: D.kpis.grupos[0].id, items: D.kpis.grupos.map(g => ({ value: g.id, label: g.label })), onChange: show });
    show(D.kpis.grupos[0].id);
  }

  /* Ao longo do tempo: métrica x agrupamento x visualização */
  if (D.tempo) {
    const T = D.tempo, S = section('tempo', T), card = el('div', 'rp-card rp-glow', null, S.s), box = vizBox('chart', 'vz-chart rp-chart', card);
    const st = { m: T.metricas[0].id, g: T.grupos[0].id, v: 'bar' };
    const show = () => {
      const G = T.grupos.find(g => g.id === st.g), M = T.metricas.find(m => m.id === st.m), vals = G.series[st.m];
      let a = 0;
      const series = st.v === 'acum' ? [{ name: M.label + ' acumulado', values: vals.map(v => (a += v)), kind: 'line' }] : [{ name: M.label, values: vals, kind: st.v === 'line' ? 'line' : 'bar' }];
      const every = G.rotulo_a_cada || 1;
      put(box, { labels: G.labels.map((l, i) => i % every === 0 ? l : ''), series, fmt: M.fmt, axisFmt: M.fmt === 'brl' || M.fmt === 'brl2' ? 'brl' : 'compact', aria: M.label + ' por ' + G.label.toLowerCase() });
      const tot = (G.totais && G.totais[st.m] != null) ? G.totais[st.m] : sum(vals), pk = vals.indexOf(Math.max(...vals));
      S.p.textContent = `${M.label}: ${fmt(M.fmt === 'compact' ? 'int' : M.fmt, tot)} no total. ` + (st.v === 'acum' ? 'A linha soma período a período.' : `Pico em ${G.labels[pk]}.`) + (G.nota ? ' ' + G.nota : '');
    };
    S.ctrl({ key: 'tm', label: 'Métrica', value: st.m, items: T.metricas.map(m => ({ value: m.id, label: m.label })), onChange: v => { st.m = v; show(); } });
    if (T.grupos.length > 1) S.ctrl({ key: 'tg', label: 'Agrupar por', value: st.g, items: T.grupos.map(g => ({ value: g.id, label: g.label })), onChange: v => { st.g = v; show(); } });
    S.ctrl({ key: 'tv', label: 'Visualização', value: 'bar', items: [{ value: 'bar', label: 'Barras' }, { value: 'line', label: 'Linha' }, { value: 'acum', label: 'Acumulado' }], onChange: v => { st.v = v; show(); } });
    show();
  }

  /* Divisão (mecânica, produto, canal): barra de divisão + um número por parte */
  if (D.divisao) {
    const V = D.divisao, S = section('divisao', V), card = el('div', 'rp-card', null, S.s), bar = el('div', null, null, card), tiles = el('div', 'ux-tiles rp-split', null, card);
    const show = id => {
      const M = V.medidas.find(m => m.id === id), vals = V.items.map(it => it.values[id]), tot = sum(vals);
      bar.replaceChildren(splitBar(vals, V.titulo));
      tiles.replaceChildren(...V.items.map((it, i) => tile(it.name, fmt(M.fmt || 'int', it.values[id]), M.unit, `${nf(vals[i] / tot * 100, 1)}% do total` + (it.nota ? ' · ' + it.nota : ''), i === 0, COLORS[i % COLORS.length])));
    };
    if (V.medidas.length > 1) S.ctrl({ key: 'div', label: 'Medir por', value: V.medidas[0].id, items: V.medidas.map(m => ({ value: m.id, label: m.label })), onChange: show });
    show(V.medidas[0].id);
  }

  /* Funis */
  if (D.funis) {
    const F = D.funis, S = section('funis', F), card = el('div', 'rp-card', null, S.s), box = vizBox('funnel', 'vz-funnel rp-funnel', card);
    const show = id => { const g = F.grupos.find(x => x.id === id); put(box, { stages: g.stages, fmt: g.fmt || 'int' }); S.p.textContent = g.texto || F.texto || ''; };
    if (F.grupos.length > 1) S.ctrl({ key: 'fun', label: 'Funil', value: F.grupos[0].id, items: F.grupos.map(g => ({ value: g.id, label: g.label })), onChange: show });
    show(F.grupos[0].id);
  }

  /* Rankings (plataformas, campanhas, cidades...): race de um período só, com medida trocável */
  (D.rankings || []).forEach((R, ri) => {
    const S = section('rk' + ri, R), card = el('div', 'rp-card', null, S.s), box = vizBox('race', 'vz-race rp-race', card);
    const show = id => {
      const M = R.medidas.find(m => m.id === id), pool = M.min ? R.items.filter(it => (it.values[M.min.col] ?? 0) >= M.min.value) : R.items;
      const top = [...pool].sort((a, b) => b.values[id] - a.values[id]).slice(0, R.max || 10);
      box.style.height = Math.max(240, top.length * 72) + 'px';
      put(box, { periods: [''], fmt: M.fmt || 'int', highlight: top[0] && top[0].name, items: top.map(it => ({ name: it.name, values: [it.values[id]] })) });
      S.p.textContent = (M.texto || R.texto || '');
    };
    if (R.medidas.length > 1) S.ctrl({ key: 'rk' + ri, label: 'Ordenar por', value: R.medidas[0].id, items: R.medidas.map(m => ({ value: m.id, label: m.label })), onChange: show });
    show(R.medidas[0].id);
  });

  /* Tabela: ordena por coluna, filtra por uma coluna de texto */
  if (D.tabela) {
    const T = D.tabela, S = section('tabela', T), wrap = el('div', 'rp-tblwrap', null, el('div', 'rp-card', null, S.s)), tbl = el('table', 'rp-tbl', null, wrap);
    const st = { k: T.ordem || T.colunas[1].id, dir: -1, f: 'all' };
    const key = (r, c) => c.fmt === 'date' ? String(r[c.id]).slice(0, 10).split('/').reverse().join('') : r[c.id];
    const cell = (r, c) => c.fmt === 'date' ? String(r[c.id]).slice(0, 10) : c.fmt === 'text' ? String(r[c.id] ?? '') : fmt(c.fmt, r[c.id]);
    const show = () => {
      const c = T.colunas.find(x => x.id === st.k);
      const rows = T.linhas.filter(r => st.f === 'all' || r[T.filtro] === st.f).sort((a, b) => { const x = key(a, c), y = key(b, c); return (x > y ? 1 : x < y ? -1 : 0) * st.dir; });
      tbl.replaceChildren();
      const hr = el('tr', null, null, el('thead', null, null, tbl));
      T.colunas.forEach(col => { const th = el('th', null, col.label, hr); if (col.id === st.k) th.setAttribute('aria-sort', st.dir > 0 ? 'ascending' : 'descending');
        th.tabIndex = 0; const go = () => { st.dir = st.k === col.id ? -st.dir : (col.fmt === 'text' ? 1 : -1); st.k = col.id; show(); };
        th.onclick = go; th.onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } }; });
      const tb = el('tbody', null, null, tbl);
      rows.forEach(r => { const tr = el('tr', null, null, tb); T.colunas.forEach((col, i) => { const td = el('td', null, cell(r, col), tr); if (i === 0 && T.sub && r[T.sub]) el('small', null, r[T.sub], td); }); });
    };
    if (T.filtro) {
      const vals = [...new Set(T.linhas.map(r => r[T.filtro]))];
      S.ctrl({ key: 'tbl', label: 'Filtrar', value: 'all', items: [{ value: 'all', label: `Todas (${T.linhas.length})` }, ...vals.map(v => ({ value: v, label: `${String(v).split(' ')[0]} (${T.linhas.filter(r => r[T.filtro] === v).length})` }))], onChange: v => { st.f = v; show(); } });
    }
    show();
  }

  /* Rodapé: fonte e notas. Fonte é o nome do sistema e o recorte, sem endereço, id ou consulta (regra S1 do qa_static). */
  const foot = $('rp-foot');
  const f = el('p', null, null, foot); el('b', null, 'Fonte. ', f); f.append(D.fonte);
  if (D.notas && D.notas.length) { const ol = el('ol', null, null, foot); D.notas.forEach(n => el('li', null, n, ol)); }

  /* Lona de 1600 px que escala para a janela (os componentes de dados foram desenhados para o palco de deck). */
  const sc = $('rp-scaler');
  const fit = () => { const k = Math.min(1, innerWidth / 1600); sc.style.transform = `scale(${k})`; document.body.style.height = sc.offsetHeight * k + 'px'; };
  addEventListener('resize', fit); fit(); new ResizeObserver(fit).observe(sc);
})();
