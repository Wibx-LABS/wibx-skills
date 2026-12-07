/* Lâmina viva (estilo orgânico). Origem: maestro/brand/branding-v2/deck/fonte/deck.src.html (shader window.bio),
   com PLATES genéricas. Entra no deck pela parte BIO_JS do style.json. Precisa de <div class="bio"> em cada .slide[data-bio="nome"]. */
window.bio = (() => {
  const S = 0.75, W = 1920 * S, H = 1080 * S, N = 14;
  const VS = 'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}';
  const FS = `precision highp float;
uniform vec2 uR,uH;uniform float uT;uniform vec4 uC[${N}],uD[${N}],uB[${N}];
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
vec2 h2(vec2 p){return fract(sin(vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3))))*43758.5453);}
float n(vec2 p){vec2 i=floor(p),f=fract(p),u=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),u.x),mix(h(i+vec2(0,1)),h(i+1.),u.x),u.y);}
float fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<4;i++){s+=a*n(p);p=p*2.03+17.;a*=.5;}return s;}
float smin(float a,float b,float k){float x=clamp(.5+.5*(b-a)/k,0.,1.);return mix(b,a,x)-k*x*(1.-x);}
float vor(vec2 x){vec2 c=floor(x),f=fract(x);float d1=8.,d2=8.;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){vec2 g=vec2(i,j),o=h2(c+g);o=.5+.42*sin(uT*.35+6.2831*o);vec2 r=g+o-f;float d=dot(r,r);if(d<d1){d2=d1;d1=d;}else if(d<d2)d2=d;}return sqrt(d2)-sqrt(d1);}
vec2 warp(vec2 p){return p+(vec2(fbm(p*.0032+vec2(0.,uT*.05)),fbm(p*.0032+vec2(5.2,1.3)-uT*.045))-.5)*80.;}
float K,KB;vec2 KC;float KR;vec2 NC;float NR;
float body(vec2 q){float d=1e5,m=1e5;for(int i=0;i<${N};i++){vec4 c=uC[i],b=uB[i];if(c.z>0.){float e,s;
  if(b.w<.5){e=length(q-c.xy)-c.z;s=c.z;}
  else if(b.w<1.5){vec2 r=abs(q-c.xy)-b.xy+b.z;e=length(max(r,0.))+min(max(r.x,r.y),0.)-b.z;s=c.z*3.;}
  else{vec2 pa=q-c.xy,ba=b.xy-c.xy;e=length(pa-ba*clamp(dot(pa,ba)/max(dot(ba,ba),1.),0.,1.))-c.z;s=c.z*5.;}
  d=smin(d,e,uD[i].w);if(e/s<m){m=e/s;K=uD[i].z;KB=b.w;KC=c.xy;KR=b.w<.5?c.z:min(b.x,b.y);}}}return d;}
float nuc(vec2 q){float d=1e5;for(int i=0;i<${N};i++){vec4 c=uC[i];if(c.z>0.&&c.w>0.&&uB[i].w<.5){float e=length(q-c.xy-uD[i].xy)-c.z*c.w;if(e<d){d=e;NC=c.xy+uD[i].xy;NR=c.z*c.w;}}}return d;}
vec3 paper=vec3(.953,.933,.894),neon=vec3(.133,1.,.482),g=vec3(.055,.788,.353),mint=vec3(.624,1.,.776),deep=vec3(.035,.33,.16),ink=vec3(.027),sun=vec3(1.,.714,0.);
vec3 gel(vec2 p,vec2 c,float R,float dd){ /* cúpula de gel: normal da altura sqrt(1-(1-x)^2), x = profundidade/raio */
  float x=clamp(dd/R,0.,1.),hz=sqrt(x*(2.-x));vec2 dir=normalize(p-c+1e-4);vec3 nm=normalize(vec3(dir*(1.-x)/max(hz,.08)*.9,1.));
  vec3 L=normalize(vec3(-.55,-.65,.75));float df=max(dot(nm,L),0.),sp=pow(max(dot(reflect(-L,nm),vec3(0,0,1)),0.),30.);
  vec3 c0=mix(g,neon,smoothstep(0.,.8,x));c0=mix(c0,mix(neon,sun,.35),smoothstep(.55,1.,x)*.5);
  return c0*(.62+.48*df)+sp*.75+vec3(.15,.3,.2)*(1.-x)*.6;}
void main(){
  vec2 p=vec2(gl_FragCoord.x,uR.y-gl_FragCoord.y)/${S.toFixed(2)};
  vec2 q=warp(p);float d=body(q),dn=nuc(q);
  vec3 col=paper;float o=max(d,0.),halo=exp(-o/uH.x);
  col=mix(col,mix(paper,mint,.7),halo*.65);col=mix(col,mix(paper,neon,.4),exp(-o/45.)*.55);
  vec2 hc=fract(p/10.)-.5;float hr=.48*sqrt(halo)*(.5+.6*fbm(p*.008+uT*.02))*smoothstep(0.,40.,o);
  col=mix(col,g,(1.-smoothstep(hr-.07,hr+.07,length(hc)))*step(0.,d)*halo*uH.y);
  if(d<1.5){
    float dep=-d,ld=KR-length(q-KC);vec3 b;
    if(K<.5){float v=dep/15.+2.4*fbm(q*.005)-uT*.18,line=1.-smoothstep(.07,.16,abs(fract(v)-.5));
      b=mix(mix(paper,mint,.55),mix(mint,neon,.35),smoothstep(0.,320.,dep));b=mix(b,mix(g,deep,smoothstep(0.,400.,dep)),line*.85);}
    else if(K<1.5){float e=vor(q/(KB<.5?KR*.16:30.)+3.1);b=mix(deep,mix(neon,mint,smoothstep(.2,.7,e)),smoothstep(.03,.12,e));}
    else if(K<2.5){vec2 r=fract(q/9.)-.5;float rr=.5*sqrt(clamp(KB<.5?ld/KR:dep/60.,0.,1.));b=mix(mix(paper,mint,.6),deep,1.-smoothstep(rr-.08,rr+.08,length(r)));}
    else if(K<3.5){b=KB<.5?gel(q,KC,KR,ld):mix(neon,mint,smoothstep(0.,46.,dep))+.25*pow(max(sin(dep*.12-uT*1.5),0.),8.);}
    else{float s=sin(length(q-KC)*.16-uT*2.2+fbm(q*.01)*5.);b=mix(ink,paper,smoothstep(-.15,.15,s));}
    b=mix(b,g,1.-smoothstep(5.,13.,dep));
    if(KB>.5)b=mix(b,mix(paper,mint,.1),smoothstep(40.,60.,dep)); /* parede: textura só na borda, papel dentro */
    col=mix(col,b,smoothstep(-1.5,1.5,dep));
  }
  if(dn<1.5){float dd=-dn;col=mix(col,gel(q,NC,NR,dd),smoothstep(-1.5,1.5,dd));}
  col+=(h(p*1.7+fract(uT*7.))-.5)*.05;
  gl_FragColor=vec4(col,1.);
}`;
  const ease = k => (k = Math.min(Math.max(k, 0), 1), 1 - (1 - k) ** 3);
  const back = k => (k = Math.min(Math.max(k, 0), 1), 1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2);
  /* Formas: c = célula (círculo), w = parede em volta de um bloco do slide (retângulo medido + folga), f = filamento.
     Opções: nu núcleo (fração do raio), per pulso (s), dl atraso (s), o ponto de onde brota [x, y], sp espécie,
     sy pulso em compasso (mesma fase para todos), k maciez da fusão.
     Espécies: 0 anéis de crescimento, 1 poros, 2 retícula, 3 gel, 4 listras op-art. */
  const c = (x, y, r, o = {}) => ({ t: 0, x, y, r, ...o });
  const w = (l, t, ww, hh, pad, o = {}) => ({ t: 1, x: l + ww / 2, y: t + hh / 2, hw: ww / 2 + pad, hh: hh / 2 + pad, r: pad, k: 90, ...o });
  const f = (x, y, x2, y2, r, o = {}) => ({ t: 2, x, y, x2, y2, r, k: 40, ...o });
  /* Lâminas genéricas do starter (posições casam com o deck.src.html do estilo). Deck novo com outro layout:
     copie este arquivo para o projeto, ajuste PLATES e rode scripts/bake_bio.mjs para as poses paradas. */
  const PLATES = {
    /* o núcleo da marca gera as células-espécie; cada uma pulsa no seu ritmo */
    capa: { halo: 170, ht: 0.55, cells: [
      c(1470, 400, 330, { nu: 0.36, per: 7 }),
      c(1075, 150, 66, { per: 1.9, dl: 1.1, o: 0, sp: 1 }), c(1830, 900, 124, { per: 2.7, dl: 1.4, o: 0, sp: 4 }), c(1900, 560, 80, { per: 3.4, dl: 1.7, o: 0, sp: 3 }),
      c(1240, 46, 60, { per: 2.3, dl: 2.0, o: 0, sp: 2 }), c(1455, 905, 70, { per: 4.1, dl: 2.3, o: 0, sp: 1 }),
    ] },
    /* três blocos de texto, cada um abraçado por uma parede (espécies: anéis, poros, retícula) */
    tres: { halo: 80, ht: 0.18, cells: [
      w(128, 400, 520, 440, 24, { sp: 0 }), w(700, 400, 520, 440, 24, { sp: 1, dl: 0.25 }), w(1272, 400, 520, 440, 24, { sp: 2, dl: 0.5 }),
      c(40, 470, 34, { sp: 0, dl: 0.5, per: 2.2 }), c(58, 680, 24, { sp: 1, dl: 0.8, per: 3.1 }),
      c(1876, 430, 30, { sp: 2, dl: 1.4, per: 2.6, o: [1700, 560] }), c(1870, 720, 44, { sp: 3, dl: 1.8, per: 3.4, o: [1700, 560] }),
    ] },
    /* um número grande dentro de uma célula de gel; o contexto numa parede ao lado */
    destaque: { halo: 110, ht: 0.3, cells: [c(500, 640, 300, { nu: 0.26, per: 5, sp: 3 }), w(960, 420, 832, 420, 22, { sp: 2, dl: 0.5 })] },
    /* muitas células, uma só regência: ligadas ao núcleo por filamentos, pulsando juntas */
    fecho: { halo: 160, ht: 0.5, cells: (() => {
      const M = [1460, 360], B = [[1090, 150, 58, 1], [1810, 110, 52, 2], [1870, 560, 68, 3], [1660, 850, 82, 4], [1500, 760, 44, 1]];
      return [c(...M, 250, { nu: 0.36, per: 2.4, sy: 1 }),
        ...B.map(([x, y, r, sp], i) => c(x, y, r, { sp, per: 2.4, sy: 1, dl: 0.9 + i * 0.2, o: 0 })),
        ...B.map(([x, y], i) => f(...M, x, y, 7, { dl: 1.2 + i * 0.2 }))];
    })() },
  };
  let gl, cv, uC, uD, uB, uR, uT, uH, cur = null, t0 = 0;
  const slides = [...document.querySelectorAll('.slide[data-bio]')];
  const pose = (name, te, now) => { // formas no tempo te desde a entrada (Infinity = pose final)
    const P = PLATES[name], C = new Float32Array(N * 4), D = new Float32Array(N * 4), B = new Float32Array(N * 4), st = te === Infinity;
    P.cells.slice(0, N).forEach((e, i) => {
      const dl = e.dl || 0, per = e.per || 3, k = st ? 1 : ease((te - dl) / 2.2), g = st ? 1 : back((te - dl) / 1.6);
      const pul = st ? 0.5 : 0.5 - 0.5 * Math.cos(2 * Math.PI * Math.max(e.sy ? te : te - dl, 0) / per);
      const [ox, oy] = e.o === undefined ? [e.x, e.y] : Array.isArray(e.o) ? e.o : [P.cells[e.o].x, P.cells[e.o].y];
      const wob = st ? 0 : 1;
      if (e.t === 0) {
        C.set([ox + (e.x - ox) * k + 14 * wob * Math.sin(now * 0.4 + i * 1.7), oy + (e.y - oy) * k + 10 * wob * Math.cos(now * 0.33 + i), e.r * Math.max(g, 0) * (1 + 0.08 * pul), e.nu || 0], i * 4);
      } else if (e.t === 1) {
        const s = 0.9 + 0.1 * g, b = 5 * pul;
        C.set([e.x, e.y, g > 0 ? e.r : 0, 0], i * 4); B.set([e.hw * s + b, e.hh * s + b, 44, 1], i * 4);
      } else {
        C.set([e.x, e.y, k > 0 ? e.r * (1 + 0.3 * pul) : 0, 0], i * 4); B.set([e.x + (e.x2 - e.x) * k, e.y + (e.y2 - e.y) * k, 0, 2], i * 4);
      }
      D.set([8 * Math.sin(now * 0.5 + i), 6 * Math.cos(now * 0.41 + i * 2), e.sp || 0, e.k || 60 + e.r * 0.18], i * 4);
    });
    gl.uniform4fv(uC, C); gl.uniform4fv(uD, D); gl.uniform4fv(uB, B); gl.uniform2f(uH, P.halo, P.ht);
    gl.uniform1f(uT, st ? 3 : now); gl.drawArrays(gl.TRIANGLES, 0, 3);
  };
  const init = () => {
    cv = document.createElement('canvas'); cv.width = W; cv.height = H; cv.className = 'bio-cv';
    gl = cv.getContext('webgl', { antialias: false, alpha: false, preserveDrawingBuffer: false });
    if (!gl) return false;
    const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; };
    const prog = gl.createProgram(); gl.attachShader(prog, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(prog); gl.useProgram(prog);
    const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    const a = gl.getAttribLocation(prog, 'a'); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0);
    [uC, uD, uB, uR, uT, uH] = ['uC', 'uD', 'uB', 'uR', 'uT', 'uH'].map(k => gl.getUniformLocation(prog, k)); gl.uniform2f(uR, W, H); gl.viewport(0, 0, W, H);
    return true;
  };
  const ok = (() => { try { return slides.length > 0 && init(); } catch (e) { console.warn('bio:', e.message); return false; } })();
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  return {
    /* poses paradas para o build embutir (tools/bake_bio.mjs) */
    bake() { const o = {}; if (ok) for (const k in PLATES) { pose(k, Infinity, 0); o[k] = cv.toDataURL('image/jpeg', 0.86); } return o; },
    enter(i, now) {
      const s = document.querySelectorAll('.slide')[i];
      cur = ok && !still && s && s.dataset.bio ? s : null;
      if (cur) { cur.querySelector('.bio').appendChild(cv); t0 = now; pose(cur.dataset.bio, 0, now); }
    },
    tick() { if (cur && !cur.querySelector('.mod-pop:not([hidden])')) { const now = performance.now() / 1000; pose(cur.dataset.bio, now - t0, now); } },
  };
})();
/* Liga o organismo ao deck: um laço só no ticker do GSAP; troca de lâmina a cada deck.show (lições H8). */
(() => {
  if (!window.deck || !window.bio) return;
  if (deck.gsap) deck.gsap.ticker.add(bio.tick);
  let last = -1;
  const sync = () => { if (deck.current !== last) { last = deck.current; bio.enter(deck.current, performance.now() / 1000); } };
  const show = deck.show.bind(deck);
  deck.show = (i, first) => { show(i, first); sync(); };
  sync();
})();
