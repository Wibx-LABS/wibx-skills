/* Componentes de dados (data-viz). Entra pela parte VIZ_JS (build.py), num <script> ANTES do script do controller.
   Cada componente lê um <script type="application/json"> dentro do elemento:
     <div class="vz-kpis" data-viz="kpis"> + bloco script type="application/json" com os dados + </div>   (ver templates/viz/README.md)
   1) Ao carregar, TODOS são desenhados no quadro final (PDF, reduced-motion e sem GSAP mostram o resultado).
   2) O slide com data-hook="viz" anima os seus na entrada: estado inicial síncrono, depois a timeline.
   Ordem do movimento (padrão de report): números contam, tendências se desenham, barras sobem da mais antiga
   à mais nova, a linha vem depois das barras, meta e notas por último. Desacelera, nunca quica. ~4 s no total.
   Formatos de número (campo "fmt"): int, dec1, pct, brl, compact. */
(() => {
  const NS = 'http://www.w3.org/2000/svg';
  const nf = (v, d = 0) => v.toLocaleString('pt-BR', { minimumFractionDigits: d, maximumFractionDigits: d });
  const FMT = {
    int: v => nf(Math.round(v)),
    dec1: v => nf(v, 1),
    pct: v => nf(v, 1) + '%',
    brl: v => 'R$ ' + nf(Math.round(v)),
    compact: v => Math.abs(v) >= 1e6 ? nf(v / 1e6, 1) + ' mi' : Math.abs(v) >= 1e4 ? nf(Math.round(v / 1e3)) + ' mil' : nf(Math.round(v)),
  };
  const fmt = (f, v) => (FMT[f] || FMT.int)(v);
  const MES = ['JAN', 'FEV', 'MAR', 'ABR', 'MAI', 'JUN', 'JUL', 'AGO', 'SET', 'OUT', 'NOV', 'DEZ'];

  const json = el => JSON.parse(el.querySelector(':scope > script[type="application/json"]').textContent);
  const h = (tag, cls, text, parent) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  };
  const s = (tag, attrs, parent) => {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  };
  const clear = el => [...el.children].forEach(c => { if (c.tagName !== 'SCRIPT') c.remove(); });
  const source = (el, d) => { el.classList.toggle('vz-has-src', !!d.source); if (d.source) h('div', 'vz-source', d.source, el); };
  const SRC = 48;   // faixa da fonte embaixo do componente (vz-has-src)
  /* número que conta até o valor (o texto final já está no HTML: é o quadro parado) */
  const count = (g, tl, el, to, f, at, dur = 1.6) => {
    const o = { v: 0 };
    el.textContent = fmt(f, 0);
    tl.to(o, { v: to, duration: dur, ease: 'power3.out', onUpdate: () => { el.textContent = fmt(f, o.v); } }, at);
  };
  const draw = (g, tl, path, at, dur) => {
    const len = Math.ceil(path.getTotalLength()) + 2;
    g.set(path, { strokeDasharray: `${len} ${len}`, strokeDashoffset: len });
    tl.to(path, { strokeDashoffset: 0, duration: dur, ease: 'power2.inOut', clearProps: 'strokeDasharray,strokeDashoffset' }, at);
  };
  /* topo "redondo" do eixo: 1, 2, 2,5 ou 5 vezes potência de 10 */
  const niceMax = v => {
    const p = 10 ** Math.floor(Math.log10(v || 1));
    return [1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10].map(k => k * p).find(k => k >= v);
  };
  const delta = (v, prev, good = 'up') => {
    const d = prev ? (v - prev) / Math.abs(prev) * 100 : 0;
    const dir = Math.abs(d) < 0.05 ? 'flat' : d > 0 ? 'up' : 'down';
    const cls = dir === 'flat' ? 'vz-flat' : dir === good ? 'vz-up' : 'vz-down';
    return { txt: (dir === 'up' ? '▲ ' : dir === 'down' ? '▼ ' : '■ ') + nf(Math.abs(d), 1) + '%', cls };
  };

  const R = {};

  /* KPIs: {"vs": "vs out", "source": "...", "items": [{"label", "value", "prev", "fmt", "good": "up"|"down",
     "spark": [..], "ctx": "texto livre" | "target": n}]} */
  R.kpis = {
    render(el, d) {
      clear(el);
      const sparks = [];
      el._vz = d.items.map(it => {
        const c = h('div', 'vz-kpi', null, el);
        h('div', 'vz-label', it.label, c);
        const num = h('div', 'vz-num', fmt(it.fmt, it.value), c);

        let dl = null;
        if (it.prev != null) {
          const dd = delta(it.value, it.prev, it.good);
          dl = h('div', 'vz-delta ' + dd.cls, dd.txt, c);
          h('span', null, d.vs || 'vs período anterior', dl);
        }
        let line = null, dot = null;
        if (it.spark && it.spark.length > 1) {
          const svg = s('svg', { class: 'vz-spark', 'aria-hidden': 'true' }, c);
          line = s('polyline', {}, svg);
          dot = s('circle', { r: 6 }, svg);
          sparks.push([svg, line, dot, it.spark]);
        }
        let ctx = null;
        const ctxText = it.ctx || (it.target != null ? `Meta ${fmt(it.fmt, it.target)} · ${nf(it.value / it.target * 100)}% da meta` : null);
        if (ctxText) ctx = h('div', 'vz-ctx', ctxText, c);
        return { it, num, dl, line, dot, ctx };
      });
      // tendência: desenhada depois que a fileira inteira existe (a largura do card depende dos vizinhos)
      sparks.forEach(([svg, line, dot, v]) => {
        const W = svg.clientWidth || 300, H = 64;   // clientWidth: sem a escala do palco
        const mn = Math.min(...v), mx = Math.max(...v);
        const pts = v.map((x, i) => [i / (v.length - 1) * W, H - 6 - (mx === mn ? 0.5 : (x - mn) / (mx - mn)) * (H - 12)]);
        svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
        line.setAttribute('points', pts.map(p => p.map(n => n.toFixed(1)).join(',')).join(' '));
        dot.setAttribute('cx', pts[pts.length - 1][0]);
        dot.setAttribute('cy', pts[pts.length - 1][1]);
      });
      // CSS reduz a fonte quando o número é longo; mesmo tamanho na fileira toda (pelo mais longo)
      el.style.setProperty('--ch', Math.max(6, ...el._vz.map(k => k.num.textContent.length)));
      source(el, d);
    },
    animate(el, g, tl) {
      el._vz.forEach((k, i) => {
        count(g, tl, k.num, k.it.value, k.it.fmt, 0.25 + i * 0.12);
        if (k.line) draw(g, tl, k.line, 0.55 + i * 0.15, 0.6);
        if (k.dot) { g.set(k.dot, { scale: 0, transformOrigin: '50% 50%' }); tl.to(k.dot, { scale: 1, duration: 0.4, ease: 'power3.out' }, 1.15 + i * 0.15); }
        const late = [k.dl, k.ctx].filter(Boolean);
        g.set(late, { autoAlpha: 0, y: 10 });
        tl.to(late, { autoAlpha: 1, y: 0, duration: 0.6, ease: 'power2.out' }, 1.5 + i * 0.1);
      });
    },
  };

  /* Gráfico: {"labels": [..], "series": [{"name", "values": [..], "kind": "bar"|"line"}], "fmt",
     "goal": n, "goalLabel": "Meta", "notes": [{"at": índice, "text", "series": 0}], "source": "..."}
     class="vz-chart vz-eq" = barras-cápsula em degradê (equalizador do Music Lovers). Tamanho = o do elemento (CSS). */
  R.chart = {
    render(el, d) {
      clear(el);
      const W = el.offsetWidth || 1600, H = (el.offsetHeight || 560) - (d.source ? SRC : 0);
      const M = { l: 96, r: 24, t: 24, b: 56 };
      const pw = W - M.l - M.r, ph = H - M.t - M.b;
      const n = d.labels.length;
      const bars = d.series.filter(x => (x.kind || 'bar') === 'bar');
      const lines = d.series.filter(x => x.kind === 'line');
      const all = d.series.flatMap(x => x.values).concat(d.goal != null ? [d.goal] : []);
      const top = niceMax(Math.max(...all) * 1.08);
      const y = v => M.t + ph - v / top * ph;
      const slot = pw / n, cx = i => M.l + slot * (i + 0.5);
      const svg = s('svg', { viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': d.aria || d.series.map(x => x.name).join(', ') }, el);
      const defs = s('defs', {}, svg);
      const gr = s('linearGradient', { id: 'vz-eq-grad', x1: 0, y1: 1, x2: 0, y2: 0 }, defs);
      s('stop', { offset: 0, style: 'stop-color: var(--vz-a)' }, gr);
      s('stop', { offset: 1, style: 'stop-color: var(--vz-a2)' }, gr);
      for (let k = 0; k <= 4; k++) {
        const v = top * k / 4;
        s('line', { class: 'vz-grid', x1: M.l, x2: W - M.r, y1: y(v), y2: y(v) }, svg);
        s('text', { x: M.l - 18, y: y(v) + 6, 'text-anchor': 'end' }, svg).textContent = fmt(d.axisFmt || 'compact', v);
      }
      d.labels.forEach((l, i) => { s('text', { x: cx(i), y: H - 14, 'text-anchor': 'middle' }, svg).textContent = l; });
      const out = { bars: [], lines: [], pts: [], late: [] };
      const eq = el.classList.contains('vz-eq');
      const bw = Math.min(slot * (eq ? 0.3 : 0.62) / Math.max(bars.length, 1), eq ? 72 : 120);
      bars.forEach((ser, si) => ser.values.forEach((v, i) => {
        const x = cx(i) - bw * bars.length / 2 + si * bw;
        const r = s('rect', { class: 'vz-bar' + (i === n - 1 ? ' vz-hi' : ''), x, y: y(v), width: bw - 6, height: y(0) - y(v), rx: eq ? Math.min((bw - 6) / 2, (y(0) - y(v)) / 2) : 8 }, svg);
        out.bars.push(r);
        if (i === n - 1) {
          const t = s('text', { class: 'vz-val', x: x + (bw - 6) / 2, y: y(v) - 16, 'text-anchor': 'middle' }, svg);
          t.textContent = fmt(d.fmt, v);
          out.late.push(t);
        }
      }));
      lines.forEach(ser => {
        const pts = ser.values.map((v, i) => [cx(i), y(v)]);
        out.lines.push(s('path', { class: 'vz-line', d: pts.map((p, i) => (i ? 'L' : 'M') + p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join('') }, svg));
        pts.forEach(p => out.pts.push(s('circle', { class: 'vz-pt', cx: p[0], cy: p[1], r: 7 }, svg)));
        if (!bars.length) {
          const t = s('text', { class: 'vz-val', x: pts[n - 1][0], y: pts[n - 1][1] - 22, 'text-anchor': 'middle' }, svg);
          t.textContent = fmt(d.fmt, ser.values[n - 1]);
          out.late.push(t);
        }
      });
      if (d.goal != null) {
        const gg = s('g', {}, svg);
        s('line', { class: 'vz-goal', x1: M.l, x2: W - M.r, y1: y(d.goal), y2: y(d.goal) }, gg);
        s('text', { class: 'vz-goal-t', x: M.l + 12, y: y(d.goal) - 12 }, gg).textContent = `${d.goalLabel || 'Meta'} ${fmt(d.fmt, d.goal)}`;
        out.late.push(gg);
      }
      (d.notes || []).forEach(nt => {
        const ser = d.series[nt.series || 0];
        const px = cx(nt.at), py = y(ser.values[nt.at]);
        const up = py - 110 > M.t;
        let ty = up ? py - 82 : null;
        // texto da nota não pode cair em cima da linha de meta: sobe para acima dela
        if (d.goal != null && up && Math.abs(ty - y(d.goal)) < 30 && y(d.goal) - 36 > M.t) ty = y(d.goal) - 36;
        const gn = s('g', { class: 'vz-note' }, svg);
        const by = bars.length && !up ? Math.min(py + 70, y(0) - 30) : null;   // nota dentro da barra, perto da base
        s('line', { x1: px, x2: px, y1: up ? py - 14 : py + 14, y2: up ? ty + 12 : (by ?? py + 70) - 26 }, gn);
        s('text', { x: px, y: up ? ty : (by ?? py + 96), 'text-anchor': nt.at === 0 ? 'start' : nt.at === n - 1 ? 'end' : 'middle' }, gn).textContent = nt.text;
        out.late.push(gn);
      });
      if (d.series.length > 1) {
        const lg = h('div', 'vz-legend', null, el);
        d.series.forEach(ser => { const it = h('span', null, null, lg); h('i', ser.kind === 'line' ? 'vz-l' : null, null, it); it.append(ser.name); });
      }
      source(el, d);
      el._vz = out;
    },
    animate(el, g, tl) {
      const o = el._vz;
      g.set(o.bars, { scaleY: 0, transformOrigin: '50% 100%' });
      tl.to(o.bars, { scaleY: 1, duration: 0.9, ease: 'expo.out', stagger: 0.07 }, 0.3);
      const after = 0.3 + o.bars.length * 0.07 + (o.bars.length ? 0.4 : 0);
      o.lines.forEach(p => draw(g, tl, p, after, 1.1));
      g.set(o.pts, { scale: 0, transformOrigin: '50% 50%' });
      tl.to(o.pts, { scale: 1, duration: 0.35, ease: 'power3.out', stagger: 1.1 / Math.max(o.pts.length, 1) }, after);
      g.set(o.late, { autoAlpha: 0 });
      tl.to(o.late, { autoAlpha: 1, duration: 0.6, ease: 'power2.out', stagger: 0.25 }, after + (o.lines.length ? 1.2 : 0.2));
    },
  };

  /* Ranking por período: {"periods": ["SET", "OUT", "NOV"], "items": [{"name", "values": [..]}], "fmt",
     "highlight": "nome", "source"}. Quadro parado = último período, com a mudança de posição no lado. */
  R.race = {
    render(el, d) {
      clear(el);
      const P = d.periods.length, H = (el.offsetHeight || 600) - (d.source ? SRC : 0), rowH = H / d.items.length;
      const ranks = d.periods.map((_, p) => {
        const order = d.items.map((it, i) => i).sort((a, b) => d.items[b].values[p] - d.items[a].values[p]);
        const r = []; order.forEach((i, k) => { r[i] = k; }); return r;
      });
      const per = h('div', 'vz-period', d.periods[P - 1], el);
      const rows = d.items.map((it, i) => {
        const row = h('div', 'vz-row' + (it.name === d.highlight ? ' vz-hi' : ''), null, el);
        row.style.height = rowH + 'px';
        const rank = h('div', 'vz-rank', null, row);
        h('div', 'vz-name', it.name, row);
        const tr = h('div', 'vz-track', null, row);
        const bar = h('div', 'vz-rbar', null, tr);
        const val = h('div', 'vz-rval', null, tr);
        const mv = h('div', 'vz-move', null, tr);
        return { row, rank, bar, val, mv, it, i };
      });
      const place = p => {               // p contínuo entre 0 e P-1
        const a = Math.floor(p), b = Math.min(a + 1, P - 1), f = p - a;
        const vals = d.items.map(it => it.values[a] + (it.values[b] - it.values[a]) * f);
        const max = Math.max(...vals);
        rows.forEach(r => {
          const pos = ranks[a][r.i] + (ranks[b][r.i] - ranks[a][r.i]) * f;
          r.row.style.transform = `translateY(${(pos * rowH).toFixed(1)}px)`;
          r.rank.textContent = Math.round(pos) + 1;
          r.bar.style.width = `calc((100% - 200px) * ${(vals[r.i] / max).toFixed(4)})`;
          r.val.textContent = fmt(d.fmt, vals[r.i]);
        });
        per.textContent = d.periods[Math.round(p)];
      };
      rows.forEach(r => {
        const m = ranks[0][r.i] - ranks[P - 1][r.i];
        r.mv.textContent = m > 0 ? `▲ ${m}` : m < 0 ? `▼ ${-m}` : '';
        r.mv.className = 'vz-move ' + (m > 0 ? 'vz-up' : 'vz-down');
      });
      place(P - 1);
      source(el, d);
      el._vz = { place, P, moves: rows.map(r => r.mv), bars: rows.map(r => r.bar), rows: rows.map(r => r.row) };
    },
    animate(el, g, tl) {
      const o = el._vz, st = { p: 0 };
      o.place(0);
      g.set(o.moves, { autoAlpha: 0 });
      g.set(o.rows, { autoAlpha: 0, x: -24 });
      tl.to(o.rows, { autoAlpha: 1, x: 0, duration: 0.6, ease: 'power2.out', stagger: 0.06 }, 0.25);
      tl.to(st, { p: o.P - 1, duration: 0.8 * (o.P - 1), ease: 'power1.inOut', onUpdate: () => o.place(st.p) }, 0.9);
      tl.to(o.moves, { autoAlpha: 1, duration: 0.5, stagger: 0.05 }, 1.0 + 0.8 * (o.P - 1));
    },
  };

  /* Funil: {"stages": [{"label", "value"}], "fmt", "source"}. Marca a passagem com a maior queda. */
  R.funnel = {
    render(el, d) {
      clear(el);
      const max = d.stages[0].value;
      const conv = d.stages.slice(1).map((st, i) => st.value / d.stages[i].value * 100);
      const worst = conv.indexOf(Math.min(...conv));
      const out = { bars: [], nums: [], convs: [] };
      d.stages.forEach((st, i) => {
        if (i) {
          const c = h('div', 'vz-conv' + (i - 1 === worst ? ' vz-worst' : ''), null, el);
          h('span', null, `↓ ${nf(conv[i - 1], 1)}% passam${i - 1 === worst ? ' · maior queda' : ''}`, c);
          out.convs.push(c);
        }
        const row = h('div', 'vz-stage' + (i ? '' : ' vz-first'), null, el);
        h('div', 'vz-slabel', st.label, row);
        const w = h('div', 'vz-sbar-w', null, row);
        const b = h('div', 'vz-sbar', null, w);
        b.style.width = Math.max(st.value / max * 100, 4) + '%';
        out.bars.push(b);
        out.nums.push([h('div', 'vz-num', fmt(d.fmt, st.value), row), st.value]);
      });
      const t = h('div', 'vz-total', null, el);
      t.append('Conversão de ponta a ponta: ');
      h('b', null, nf(d.stages[d.stages.length - 1].value / max * 100, 1) + '%', t);
      out.total = t;
      source(el, d);
      el._vz = out;
      el._fmt = d.fmt;
    },
    animate(el, g, tl) {
      const o = el._vz;
      g.set(o.bars, { scaleX: 0, transformOrigin: '50% 50%' });
      o.bars.forEach((b, i) => {
        tl.to(b, { scaleX: 1, duration: 0.8, ease: 'expo.out' }, 0.3 + i * 0.28);
        count(g, tl, o.nums[i][0], o.nums[i][1], el._fmt, 0.3 + i * 0.28, 1.0);
      });
      g.set(o.convs.concat(o.total), { autoAlpha: 0 });
      tl.to(o.convs, { autoAlpha: 1, duration: 0.5, stagger: 0.28 }, 0.75);
      tl.to(o.total, { autoAlpha: 1, duration: 0.6 }, 0.6 + o.bars.length * 0.28);
    },
  };

  /* Roadmap: {"start": "2026-09", "end": "2027-06", "today": "2026-12-07",
     "items": [{"date": "2026-10-15", "title", "text"}]}. Feito = data até hoje; o primeiro depois de hoje = próximo. */
  R.roadmap = {
    render(el, d) {
      clear(el);
      const D = t => { const [yy, mm, dd] = t.split('-').map(Number); return new Date(yy, (mm || 1) - 1, dd || 1).getTime(); };
      const a = D(d.start), b = D(d.end), today = D(d.today);
      // 14px de folga nas pontas: o marco da última data não sai da caixa
      const X = t => `calc(14px + (100% - 28px) * ${((t - a) / (b - a)).toFixed(4)})`;
      h('div', 'vz-axis', null, el);
      const prog = h('div', 'vz-progress', null, el);
      prog.style.width = X(Math.min(Math.max(today, a), b));
      const ticks = [];
      for (let t = new Date(a); t.getTime() <= b; t.setMonth(t.getMonth() + 1)) {
        const k = h('div', 'vz-tick', MES[t.getMonth()] + (t.getMonth() === 0 ? ' ' + t.getFullYear() : ''), el);
        k.style.left = X(t.getTime());
        ticks.push([k, t.getTime()]);
      }
      // pontas: rótulo para dentro da linha, não para fora da caixa
      ticks.forEach(([k, t]) => { if (t === a) k.style.transform = 'none'; if (t === b) k.style.transform = 'translateX(-100%)'; });
      const td = h('div', 'vz-today', null, el);
      td.style.left = X(today);
      h('b', null, 'HOJE', td);
      let nextSet = false;
      const ms = d.items.map((it, i) => {
        const t = D(it.date);
        const st = t <= today ? 'vz-done' : nextSet ? '' : (nextSet = true, 'vz-next');
        const m = h('div', `vz-ms ${i % 2 ? 'vz-bot' : 'vz-top'} ${st}${(t - a) / (b - a) > 0.8 ? ' vz-end' : ''}`, null, el);
        m.style.left = X(t);
        h('div', 'vz-stem', null, m);
        h('div', 'vz-dot', null, m);
        const c = h('div', 'vz-card', null, m);
        const dt = new Date(t);
        h('small', null, (st === 'vz-next' ? 'Próximo · ' : '') + `${dt.getDate()} ${MES[dt.getMonth()]}`, c);
        h('b', null, it.title, c);
        if (it.text) h('span', null, it.text, c);
        return m;
      });
      source(el, d);
      el._vz = { prog, td, ms };
    },
    animate(el, g, tl) {
      const o = el._vz;
      g.set(o.prog, { scaleX: 0, transformOrigin: '0% 50%' });
      tl.to(o.prog, { scaleX: 1, duration: 1.2, ease: 'power2.inOut' }, 0.3);
      g.set(o.ms, { autoAlpha: 0, y: 16 });
      tl.to(o.ms, { autoAlpha: 1, y: 0, duration: 0.6, ease: 'power3.out', stagger: 0.18 }, 0.5);
      g.set(o.td, { autoAlpha: 0 });
      tl.to(o.td, { autoAlpha: 1, duration: 0.4 }, 1.5);
      return g.to(o.td, { autoAlpha: 0.35, duration: 0.9, ease: 'sine.inOut', yoyo: true, repeat: -1, delay: 2.2 });
    },
  };

  /* Celular: as telas são .vz-screen escritas no HTML (conteúdo livre); trocam a cada data-interval s. */
  R.phone = {
    render(el) {
      if (el._vz) return;
      const screens = [...el.querySelectorAll(':scope > .vz-screen')];
      const vp = h('div', 'vz-vp', null, el);
      h('div', 'vz-island', null, vp);
      screens.forEach(sc => vp.appendChild(sc));
      const dots = h('div', 'vz-dots', null, vp);
      const ds = screens.map((_, i) => h('i', i ? null : 'on', null, dots));
      el._vz = { screens, ds };
    },
    animate(el, g) {
      const { screens, ds } = el._vz, every = Number(el.dataset.interval || 3);
      if (screens.length < 2) return null;
      g.set(screens, { autoAlpha: 0, yPercent: 0 });
      g.set(screens[0], { autoAlpha: 1, visibility: 'visible' });
      ds.forEach((d, i) => d.classList.toggle('on', !i));
      const loop = g.timeline({ repeat: -1, delay: every });
      screens.forEach((sc, i) => {
        const nx = screens[(i + 1) % screens.length];
        loop.to(sc, { autoAlpha: 0, yPercent: -6, duration: 0.5, ease: 'power2.in' })
          // immediateRender false: senão o último fromTo (que volta à tela 1) esconde a tela 1 já no início
          .fromTo(nx, { autoAlpha: 0, yPercent: 8 }, { autoAlpha: 1, yPercent: 0, duration: 0.6, ease: 'power3.out', immediateRender: false }, '-=0.15')
          .call(() => ds.forEach((d, k) => d.classList.toggle('on', k === (i + 1) % screens.length)), null, '<')
          .to({}, { duration: every });
      });
      return loop;
    },
  };

  const all = root => [...root.querySelectorAll('[data-viz]')];
  const render = el => { const r = R[el.dataset.viz]; if (!r) { console.warn('data-viz desconhecido:', el.dataset.viz); return; } r.render(el, r === R.phone ? null : json(el)); };
  const go = () => all(document).forEach(render);
  /* fontes mudam a largura do texto: desenha já (quadro final) e de novo quando as fontes chegam */
  go();
  /* A fonte da marca só baixa quando algum texto a usa; até lá os números saem na fonte reserva, mais estreita.
     Pede a fonte dos números e do texto explicitamente e desenha de novo quando chegarem. */
  if (document.fonts && document.fonts.load) {
    const fams = new Set(all(document).flatMap(el => [...el.querySelectorAll('.vz-num, .vz-name, text')].slice(0, 1).concat(el))
      .map(e => getComputedStyle(e).fontFamily));
    const n = document.querySelector('.vz-num');
    if (n) fams.add(getComputedStyle(n).fontFamily);
    Promise.all([...fams].flatMap(f => [document.fonts.load(`700 40px ${f}`), document.fonts.load(`400 20px ${f}`)]))
      .catch(() => null).then(go);
  }

  window.viz = { R, render, fmt };
  window.deckHooks = window.deckHooks || {};
  window.deckHooks.viz = (slide, g) => {
    const tl = g.timeline();
    const loops = all(slide).map(el => R[el.dataset.viz] && R[el.dataset.viz].animate(el, g, tl)).filter(Boolean);
    return [tl, ...loops];
  };
})();
