# Receitas comerciais (Wibx Creative)

Receitas de layout, ritmo e movimento tiradas dos decks comerciais do Wibx Creative
(`wibx-creative.vercel.app`, 26 decks únicos lidos em 2026-12-08). Daqui vêm só técnica e estrutura:
nada de número, texto ou print de cliente. Cor, fonte e logo só valem para as marcas cujo deck é a
fonte oficial (BoostZone; ver `brands/`).

Como ler: cada item diz onde aparece (deck e slide), por que funciona e a técnica. Quando o item já
virou peça do motor, a seção aponta o arquivo. O que já existe na skill (controller, `data-seq`,
`data-packet`, Confronto, `viz`, catálogo de diagramas) não é repetido aqui.

Siglas dos decks: BZ = BoostZone Esportes; V4 = WibxCo Apresentação Completa; PV2 = Wibx Produtos V2;
FSV2 = Wibx × Fiserv V2; DEFY = Wibx × DEFY Corban; CBP = Casas Bahia Pay; ELO = Elo Direto;
ONDA = POC Onda Finance; BORA = Bora × MRV; JOR = Jornada Pontos Uau; ECO = Ecossistema Fiserv Uau
Caixa; CIC = Ciclo Financeiro; PUB = Publicis.

## 1. Componentes animados (ordem de prioridade para o motor)

Critério: aparece em mais de um deck, a qualidade foi aprovada em deck real, e dá para tirar a marca
trocando cor por variável CSS.

| # | Componente | Onde | Dependência |
|---|---|---|---|
| C1 | Tour de celulares em coverflow com lista de passos | BZ 13, 14, 15, 23; V4 40; DEFY 20, 24; JOR 3, 22 | JS de ~25 linhas, sem lib |
| C2 | Toque guiado: alvo pulsante, mão e onda | BZ 13 a 15, 21, 23; CBP 18 a 21; BORA 10 a 22; DEFY 20, 24 | só CSS + `<symbol id="i-hand">` |
| C3 | Divisor de capítulo em pôster tipográfico | V4 8, 28; FSV2 5, 11, 18, 23, 25; DEFY 11, 14, 16, 22, 27; BZ 10, 18, 25; BORA 8, 18 | só CSS + um asset com alfa |
| C4 | Tela que rola dentro do celular | BZ 21; V4 12, 22; ECO 12, 13, 15; DEFY 19 | só CSS + print longo |
| C5 | Canvas "origens, nó, destinos" (rio de luz) | V4 27; CIC 12; ECO 27 | canvas 2D, sem lib |
| C6 | Coreografia CSS por índice (`--i`, `--w`) ligada a `.slide.active` | V4 36, 38, 39, 41; PV2 4 | só CSS |
| C7 | Rig de celular com roteiro (mão, troca de tela, slider) | JOR (21 de 29 slides) | GSAP pelo controller |
| C8 | Números que o cliente mexe (toggle, slider) | ELO 9, 12, 15; DEFY 29; JOR 8, 17 | JS puro |
| C9 | Ganho entrando na carteira (antes e depois sobreposto) | BZ 14, 19 | só CSS + duas capturas alinhadas |
| C10 | Borda "melt" entre duas áreas de cor | BZ 1, 10, 18, 25, 28 | um path SVG |

### C1. Tour de celulares

No motor: `templates/motion/` (hook `tour`).


- O que faz: N telas do app passam sozinhas (3,4 s cada); a ativa fica grande no centro, as vizinhas
  menores e dessaturadas, o resto escondido; a lista à esquerda acende o passo com barra de progresso;
  clicar num passo salta para ele. Sem JS, no PDF ou com movimento reduzido, os celulares aparecem
  lado a lado e numerados.
- Técnica: posição circular `d = ((j - k) % n + n + floor(n/2)) % n - floor(n/2)`, gravada em
  `data-pos` (limitada a -2..2); o CSS move por `[data-pos]` (`translateX(±340px) scale(.74)`,
  `opacity .42`, `saturate(.5)`; ±2 a 560px e `.6`), transição `.9s`. Barra reiniciada com
  `animation = 'none'; void el.offsetWidth; animation = ''`. Tempo por tela com `data-hold` (BZ usa
  5600 ms na tela que rola antes do toque). O laço só avança com `slide.classList.contains('active')`.
- Por que o motor precisa dele: a regra F1 (uma tela por slide) gera 10 slides de celular seguidos
  (BORA, anti-padrão A7 abaixo); o tour mostra a jornada inteira num slide. O `viz phone` atual só
  troca a tela de um aparelho.
- Melhor base: a versão por timeline GSAP do JOR (o controller pausa e limpa) com o CSS do BZ. A
  versão por `setInterval` global (V4, DEFY) não é limpa pelo controller.

### C2. Toque guiado

No motor: `templates/motion/` (`.mo-screen`, `.mo-tgt`, `.mo-tap`).


- O que faz: o alvo ganha contorno pulsante, a mão entra de baixo, "toca" (escala .84) e solta uma
  onda. O público aprende o gesto antes de usar.
- Técnica: `.tgt` com contorno 3px e anel `0 0 0 6px` que pulsa até 14px (`tgtPulse 2.8s`); `.tap`
  é uma âncora 0x0 com `.tap-rip` e `svg.tap-hand` (`<use href="#i-hand">`); `@keyframes tapHand`
  1,8 s: 0% `translate(80px,110px)` invisível, 45% no alvo, 55% `scale(.84)`, 65% volta.
  Posição em fração da tela (BZ): `--x --y --w --h` medidos na captura e
  `left: calc(var(--pd) + (100% - 2 * var(--pd)) * var(--x))`, em que `--pd` é a espessura da
  moldura. Assim a mão fica no botão em qualquer escala.
- Cuidados já conhecidos: `.tap { max-width: none; max-height: none }` por causa do reset do palco
  (F2); o QA ignora `.tap`, `.tap-hand` (F1).

### C3. Divisor de capítulo

No motor: `templates/motion/` (`.mo-dv`, `.mo-dv-dark`).


- O que faz: pausa entre blocos densos. Fundo chapado na cor da marca, título de 3 linhas em caixa
  alta (138px, entrelinha .96) com um glifo dentro da linha, nota curta, asset 3D sangrando pela
  borda e um ticker mono apagado.
- Ritmo observado: um divisor a cada 4 a 8 slides (DEFY 5 em 31, FSV2 5 em 32, BZ 3 em 28). A
  polaridade pode alternar (claro e escuro) para marcar a virada.
- Técnica: `.dv.gr { --slide-bg: var(--accent); color: var(--ink) }`; logo recolorido por regra CSS
  no divisor; glifo `dv-spin 5.2s` (parado até 62%, passa a 375° e assenta em 360°); asset
  `dv-float 9s` (sobe 16px, gira de -3° a 2,5°); ticker `width: max-content` com a frase repetida e
  `translateX(-50%)` em 40 s (linhas pares ao contrário, 48 s).
- Variante fotográfica (CBP 5, 8, 11, 16): foto sangrada com dois scrims e número do capítulo; o
  texto troca de lado para acompanhar o sujeito da foto.
- Cuidado: título de 138px com `nowrap` estoura com mais de ~13 caracteres por linha; o QA de
  estouro (B1) precisa rodar no divisor.

### C4. Tela que rola dentro do celular

No motor: `templates/motion/` (`.mo-scroll`).


- Técnica: três camadas no aparelho (status fixo, corpo, abas fixas); o corpo anima
  `translateY` de 0 até `-(corpo - visível) / corpo` (BZ: 644 de 1332 pt = 48,35%), com pausas no
  topo e embaixo (`0%,14%` e `44%,56%`), 11 a 16 s, e a mão toca no fim. Vários celulares no mesmo
  slide ficam defasados por `--d` e cada um tem o seu `--sy`.
- Só roda com `.slide.active` e movimento permitido; sem isso a imagem parada mostra o estado
  final.

### C5. Canvas "origens, nó, destinos"

- O que faz: 3 fontes soltam partículas por curvas até um nó central (a moeda) e saem na cor da
  marca para 3 destinos. Explica "de onde vem e para onde vai o dinheiro" sem texto.
- Técnica: sem estado: cada partícula é função do tempo, então o quadro do PDF é só um instante
  escolhido (`frame(9000)`); sprites radiais pré-renderizados, `globalCompositeOperation = 'lighter'`,
  fundo com grade de pontos pré-desenhada; o laço de `requestAnimationFrame` só roda com o slide
  ativo. Rótulos ficam em HTML, não no canvas.
- Para o motor: cores por `getComputedStyle` (hoje são literais no código), posições e número de
  faixas por `data-layout` JSON (a "constelação" do ECO 18 já faz isso), e `devicePixelRatio`.

### C6. Coreografia CSS por índice

- Regra: `.slide.active .alvo { animation: nome dur ease calc(var(--t0) + var(--i) * var(--passo)) both }`
  dentro de `@media (prefers-reduced-motion: no-preference)`. O HTML parado já é o quadro final.
- Exemplos: V4 41 (linhas que acendem em onda com `--w` e `pathLength="1"`), V4 38 (parede de logos,
  `--i * .05s`), V4 39 (matriz de pontos que muda de cor em onda, `--d` = distância ao centro).
- Limite: o controller não conhece essas animações, então `tl.progress(1)` não as termina e a
  captura sai pela metade (lição E19). Publicar a duração total em `--anim-total` para a captura
  esperar.

### C7. Rig de celular com roteiro

- O que faz: telas do Figma empilhadas no aparelho; um roteiro encadeado move a mão, toca, troca de
  tela, rola, arrasta um slider e atualiza números do slide. Uma peça cobre 21 slides do JOR.
- Técnica: `rig(slide, gsap)` devolve verbos encadeáveis (`wait`, `tap`, `show`, `scroll`, `drag`,
  `leave`); alvos em pixels da imagem natural; estado inicial aplicado antes da timeline (C3 das
  lições); devolve `[timeline]` para o controller.
- Para o motor: alvos e telas em `<script type="application/json" data-rig>`, roteiro como texto
  curto interpretado (`"wait .4; tap verMais; show mh1"`), textos de domínio fora do JS. Custo médio;
  vem depois de C1 e C2.

### C8. Números que o cliente mexe

- Regras que os decks seguem: quadro final estático sem JS; `keydown` com `stopPropagation` nos
  `<input type="range">` (senão as setas trocam de slide); rótulo fixo "Simulação, não promessa";
  o cálculo roda no `input`, o hook só reanima a barra.
- Lacuna: o `viz chart` não tem toggle nem slider. Candidato a `data-viz="scenarios"` e
  `data-viz="simulator"` com dados em JSON. Hoje os decks têm cor e taxa fixas no código.

### C9. Ganho entrando na carteira

- A captura "antes" é a base; a "depois" entra por cima recortada por `clip-path: inset(...)` só na
  linha nova do extrato; anel no saldo e chip "+N" que sobe e some. Mostra o evento dentro da tela
  real sem desenhar UI. Precisa de duas capturas alinhadas pixel a pixel.

### C10. Borda "melt"

- `<svg viewBox="0 0 3602 140" preserveAspectRatio="none"><path fill="currentColor">` com 1920px de
  largura, sobreposto 1px à área de baixo para não abrir fresta. Trocar o path muda a assinatura
  (pixel, orgânico, serrilhado) sem mudar o contrato `currentColor`.

## 2. Receitas de slide

### Co-branding (Wibx × parceiro)

- **Três modos, decididos antes do `:root`.** (a) Wibx anfitriã, parceiro só pelo logo (CBP, DEFY,
  ONDA); (b) Wibx anfitriã com a paleta do parceiro só como categoria, nunca como fundo nem segundo
  destaque (ELO, FSV2 com o laranja da Fiserv no `.o` do título); (c) parceiro anfitrião, Wibx
  convidada (BORA: Wibx só no brilho da moeda).
- **Chrome sempre da marca anfitriã.** O parceiro entra como conteúdo (logo, telas, case). Cor das
  duas marcas nunca no mesmo nó de diagrama: verde = Wibx, azul = parceiro (JOR 20 e 28).
- **Lockup duplo no cabeçalho e rodapé espelhado em todo slide** (CBP, ELO, BORA). Logo do parceiro
  em cor errada para fundo escuro: máscara CSS monocromática (`-webkit-mask` + `background`, ELO).
  Parceiro só em texto no cabeçalho parece rascunho (FSV2, DEFY).
- **Assinatura do parceiro como detalhe**: faixa de 2px com as cores dele sob o cabeçalho e
  sublinhado do trecho-chave do título (ELO). Três regras CSS.
- **Papéis numa frase**: título paralelo de duas orações ("X conecta. Y autoriza.", FSV2 3) e um slide
  de papéis com uma linha por parte, logo à esquerda e verbo no começo (BORA 3, ELO 6, ONDA 8).
  Máximo 4 papéis.
- **Chips de status**: "Exemplo ilustrativo", "Em análise", "Hipótese de piloto", "Simulação, não
  promessa" (ONDA 2, ELO 5, 9, 14, DEFY 29). Um componente `.chip.status` com 4 estados.

### Arco de proposta comercial

Síntese de ELO, CBP, ONDA, DEFY e BORA, na ordem:

1. Capa com a tese visível (um mini-fluxo ou a promessa em uma frase).
2. O parceiro e a dor, com número dele.
3. Papéis.
4. Como é hoje × como fica (mesmo quadro, troca só o miolo; ver abaixo).
5. Exemplo com uma unidade redonda que se divide (R$ 100, 1 milhão de moedas).
6. Jornada e operação.
7. Ganho por parte ("Para X / Para Y / Para Z").
8. Riscos com mitigação; perfil de entrada; regulação, quando houver.
9. Cenários e plano.
10. Pendências e critérios de sucesso (só ONDA 10 a 12 tem; é a página que o cliente assina).
11. Próximos passos com dono, data alvo e contato (nenhum deck tem os três).

Um deck técnico (FSV2, Fiserv 14 slides) não segue esse arco: rotular como "Desenho", não
"Proposta".

### Diagramas e números

- **Mesmo quadro, troca só o miolo** (ELO 4 e 7, ONDA 4, FSV2 13, 20, 24): mesma geometria em slides
  vizinhos; só o que mudou anima (`.pop`/`.draw` com `data-seq`), o resto entra em bloco. Gerar os
  dois SVG da mesma função com coordenadas idênticas.
- **Cor fixa por ator no deck inteiro** (V4 14 a 34): cada ator tem a sua cor em todos os
  diagramas; a marca fica com a cor de destaque. O público aprende o mapa uma vez.
- **Valor a definir explícito** (FSV2 26 a 30): faixa tracejada com preenchimento fraco
  (`fill-opacity .16`, `stroke-dasharray 6 5`) e legenda "espessura ilustrativa". Não inventa número
  que o cliente não deu e ainda mostra a estrutura.
- **Unidade redonda que se divide** (ELO 5, ONDA 5, CBP 10): a unidade à esquerda, fita ou cadeia
  para a direita, leitura em 3 blocos; os valores ficam no JSON do slide, não no SVG.
- **Cadeia de KPIs ligados por seta** (DEFY 28): `grid-template-columns: 1fr auto 1fr auto 1fr`, o
  último cartão cheio na cor de destaque. Conta uma história, diferente do `viz kpis` (cartões
  soltos).
- **Escada com o último elevado** (V4 5, FSV2 3): 4 cartões com a mesma anatomia, o 4º maior e com
  borda de destaque. Comparação por posição sem atacar ninguém.
- **Tabela de risco em linha** (ELO 13): risco → seta → mitigação; linha sem mitigação fica cinza com
  "sem mitigação definida". Lê melhor que a grade de cartões da versão anterior.
- **Matriz de pontos que muda de cor em onda** (V4 39): "N unidades passam a ter X" sem gráfico de
  barras. Grade e `--d` gerados por script.
- **Halo que não orbita**: halo pulsante em SVG precisa de `transform-box: fill-box;
  transform-origin: center` (V4 4).

### Ritmo e tela

- **Pausa a cada bloco**: divisor (C3), capítulo fotográfico ou slide de foto com lista curta (V4 21,
  26) a cada 4 a 8 slides. Sem isso, swimlanes seguidas cansam (A6).
- **Polaridade de fundo como código de jornada** (BORA): jornada 1 em fundo claro, jornada 2 em
  escuro; os componentes herdam a cor por variável (`.slide.inv { --slide-bg: ...; color: ... }`).
- **Página de produto com anatomia fixa** (PV2 12, 20, 23, 25): tag, título "Produto. Promessa.",
  blocos "O que é / Ideal para / Na prática", grade 2x2 de recursos. Quatro produtos, uma leitura.
- **Abertura e fecho como o mesmo objeto**: menu bento das frentes no começo (PV2 8) e tabela
  "necessidade, produto, para que serve" no fim (PV2 30); capa e encerramento com a mesma arte (ELO
  1 e 19).
- **UI desenhada em HTML em vez de print** (PV2 10, 13, 15 a 18): nítida em qualquer resolução e
  troca texto por cliente. Print real fica para jornada (C1, C2).
- **"Mesmo motor, várias peles"** (BZ 9, V4 20, DEFY 6): 4 a 5 celulares, cada um com halo na cor do
  app (`--c` por celular, `haloBreath 5s`).
- **Grade de construção sutil** (BZ, 15 slides): duas `linear-gradient` de 1px a 2,8% de alfa, passo
  24px, com máscara radial. Dá textura sem ruído.

## 3. Anti-padrões vistos (viraram lições ou checagens)

| ID | O que | Onde | Destino |
|---|---|---|---|
| A1 | Captura de quadro final sai vazia em slide com hook em laço ou CSS com atraso | V4 9, 36, 41; PV2 4; FSV2 21 | lição E19 |
| A2 | Hook com código morto (seletor que não existe no corpo; hook sem `data-hook` que o use) | V4 `ciclo`, `sim`; FSV2 `zoom`; BZ `wbcs`; ONDA `duel` | regra de revisão; o `qa_static.py` só pega o inverso (E24: `data-hook` sem hook), porque os JS de componente (`%%MOTION_JS%%`, `%%VIZ_JS%%`, duelo) definem hooks que o deck pode não usar |
| A3 | HTML salvo do navegador tratado como fonte (`saved from url`, CSS de extensão `stndz-`, estilos do GSAP gravados no DOM) | V4, PV2, FSV2 | lição E20 e checagem E20 |
| A4 | Conteúdo e rodapé de outro cliente; paginação manual errada | DEFY 7 a 9 | lição E4 (já existe) |
| A5 | Revelação de 22 a 24 s sem passo manual (`data-step` 2 com 11 passos) | FSV2 13, 20, 24 | lição E21 e checagem E21 |
| A6 | Cinco ou seis swimlanes seguidas sem pausa | V4 13 a 17, 29 a 34 | regra de ritmo (seção 2) |
| A7 | 40% do deck no mesmo molde celular + mão + stepper | BORA 10 a 22 | C1 (tour) |
| A8 | Gradiente numa marca chapada | BORA 2, 4 a 7, 20 a 23 (`.glow`) | já coberto: Bora sem degradê |
| A9 | Cor literal em vez de variável (`rgba(34,255,123,...)` 111 vezes; canvas sem `getComputedStyle`) | V4 | lição D8 |
| A10 | `role="button"` sem manipulador de clique | ELO 7 | lição e checagem E23 (só pega deck sem nenhum clique; o ELO tem outros cliques e passa) |
| A11 | Peso: retratos e telas em base64 cru, a mesma tela repetida 6 vezes | Leadership LinkedIn 18,8 MB; BZ 13,7% em cópias | lição E22 |
| A12 | Fechamento sem dono, data ou contato | CBP 26, ONDA 13, ELO 18 | arco de proposta, item 11 |

As lições E19 a E24 e D8 estão em `licoes.md`; as checagens E20, E21, E23 e E24 estão no `qa_static.py`.
