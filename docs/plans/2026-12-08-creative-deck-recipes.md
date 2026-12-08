# wibx-presentations ← Wibx Creative + creativecode V5: plano

Fecha o item pendente do spec `docs/specs/2026-12-07-multi-brand-decks-design.md` (receitas do
Wibx Creative), agora que a conta do Caio foi liberada, e traz a parte de deck do creativecode V5
(Matheus DOMM, zip "CreativeCode by DomM V5", recebido em 2026-12-08).

Branch `creative-deck-recipes`, worktree `.worktrees/creative-deck-recipes`, um commit por tarefa.

## Decisões do Caio (2026-12-08)

- O deck `BOOSTZONE ESPORTES/deck/BoostZone-Esportes.html` do Wibx Creative é a fonte oficial da
  identidade da BoostZone. Isso abre uma exceção ao antiobjetivo do spec ("copiar cor, fonte, texto
  ou logo do Wibx Creative"): para BoostZone e Uau Caixa, cor, fonte e logo vêm dos decks.
- Pacotes novos agora: BoostZone e Uau Caixa.
- Do V5 entra só o que serve a deck (Modo A), com a regra de outubro: merge seletivo, nada copiado
  por cima de arquivo existente. Modo B (site, app) e Modo C (branding, brandbook) ficam fora.

## Fontes

- Decks: 29 no Wibx Creative, 26 únicos por SHA-256 (3 cópias). Baixados para
  `~/LABS/_wibx-creative-decks/` (fora do repo: arquivos "só sócios", não vão para o git), índice em
  `_index.json`.
- Zip V5 extraído em `~/.hermes/cache/scratch/cc5/creativecode` (abaixo, `$CC`). Skill de destino
  `skills/wibx-presentations` (abaixo, `$SK`).

## Tarefas

- [x] 1. Inventário V5 × `$SK` (esta seção abaixo).
- [x] 2. Análise dos 26 decks: captura headless e catálogo de receitas em
      `references/receitas-comerciais.md` (deck e slide de origem em cada receita).
- [x] 3. Componentes animados padronizados no motor (`templates/`), sem marca, com QA.
- [x] 4. Pacote BoostZone (`brands/boostzone/`), origem anotada.
- [x] 5. Pacote Uau Caixa (`brands/uau-caixa/`). Licença checada (ver tarefa 2): as fontes não entram
      no repo. Decisão do Caio (2026-12-08): o CSS mantém o nome da família e embute uma fonte aberta
      parecida como substituta (venceu Futura local, que só existe no Mac, e esperar licença da Caixa).
- [x] 6. Merge seletivo do V5 (lista "Entra" abaixo).
- [x] 7. Deck de exemplo por marca nova, `build.py` + `qa_static.py` + `qa_headless.mjs`, testes
      negativos de D1, spec atualizado, PR.

## Tarefa 1: inventário V5 × `$SK`

Método: `cmp`/`diff` de cada arquivo de `$CC/templates`, `$CC/scripts` e `$CC/references` com o
homônimo em `$SK` (fora de `vendor/`); lições comparadas por título (os IDs colidem porque o merge de
outubro renumerou as nossas).

### `$SK` já está à frente (fica o nosso)

Nos arquivos abaixo o diff mostra correções nossas que o V5 não tem; o V5 não traz nada novo além do
nome `creativecode`.

| Arquivo | O que só o nosso tem |
|---|---|
| `templates/controller.js` | contador no valor real sem GSAP (E5); dasharray com dois valores (A8); `--packet` por marca; hook que devolve um só tween |
| `templates/stage.css` | `box-sizing` (B7); pausa só com movimento ligado; `@page` 1920×1080 |
| `templates/duel*.{css,js,html}` | tokens do deck e prefixo `duel-` |
| `scripts/export_pdf.sh` | `CHROME=` configurável; sai 3 sem Pillow |
| `scripts/blender_to_webp.py` | acha o Blender.app; `--disable-autoexec` |
| `scripts/qa_browser.js` | B8, B9, D4 por marca (`meta apthtml-fonts`) |
| `scripts/qa_static.py` | D1 pelo `brands/<marca>/brand.json` (o V5 lê `~/.creativecode/brands/<slug>/BRAND.md`) |
| `scripts/brand_gallery.py`, `templates/diagrams.py`, `extract_svg.py`, `frames_to_webp.py`, `video_to_webp.py`, `check_verbatim.py` | só nome, caminho ou exemplo |

### Entra (tarefa 6)

| Item | Por quê | Cuidado |
|---|---|---|
| `scripts/strip_editor.py` | cópia "só apresentação" sem as ferramentas de edição (lição L5, nascida no deck BoostZone) | trocar `creativecode` por `apthtml` nos seletores |
| Correção J6 do `controller.js` (chave das edições com assinatura do texto original) | edições salvas caem no slide errado quando o deck muda | a chave `apthtml-edits-${SLUG}-v1` é restrição de outubro: ler a v1 uma vez e migrar, nunca apagar |
| `scripts/check_glyphs.py` | confere acento na fonte antes de usar; serve aos pacotes novos (Caixa Display/Text) | precisa de Pillow; sai com mensagem clara sem ele |
| `templates/kit.py` + `icon-anim.{css,js}` | ícones da marca animados e globo; fora em outubro porque a Wibx não tem ícones | só se a tarefa 4 ou 5 achar kit de ícones nos decks |
| Lições novas de deck: B7 (texto de card pequeno), E15, E16, E18 (PDF: gradiente, links, `mask`), E17 (fotos de equipe), F9 (barra do iPhone), H3, H13, H14, H15, I1, J1 a J6, L1 a L5, A4 (self-check do diagram-design) | regras que custaram rodadas em decks reais | IDs novos sem colisão; sem travessão |
| `vendor/diagram-design` para `0eeda75` (52 tipos, 82 modelos; o nosso é mais antigo, 290 arquivos diferem) | tipos novos que servem a deck (unit-grid, steps, arc-diagram, git-graph) | recopiar do upstream no commit fixado e rodar `security-audit`, não copiar do zip |

### Fica fora

- Modo B e Modo C: `extract_brand_kit.py`, `notion_assets.py`, `brandbook-modelo.md`, `templates/brandbook/`, `templates/branding/`, lições D7, E9, K1 a K11.
- Manutenção do bundle: `verify_bundle.py`, `playwright-cli.sh`, `upstreams.md`, `novidades.md`, `diagram-map.example.json` (o nosso `brand_gallery.py --brand` lê o `brand.json`).
- Skills do bundle que não servem a deck ou exigem decisão à parte: tasteskill, classics, react-bits, lenis, threejs-r3f, hairline, playwright-cli, web-design-guidelines. `higgsfield` gera mídia paga: fora sem decisão explícita do Caio. `algorithmic-art` (fundo generativo) fica como candidato da tarefa 3 se a análise dos decks mostrar uso.
- `frontend-slides/scripts/deploy.sh`: fora de propósito desde outubro (`vendor/SOURCES.md`).

## Tarefa 2: o que saiu

- Capturas: `puppeteer-core` 26.0.0 (fixado, só em scratch) com o Brave, 1920x1080, pose depois de
  2,6 s por slide. 26 de 26 decks, número de slides igual ao da API em todos. Ficam em
  `~/LABS/_wibx-creative-decks/_shots/` (fora do repo).
- Análise em 4 frentes paralelas (BoostZone, Uau Caixa, decks grandes da Wibx, decks de parceiros), um
  relatório cada em `~/LABS/_wibx-creative-decks/_analysis/` (fora do repo: citam conteúdo de cliente).
  Consolidado em `references/receitas-comerciais.md`, só técnica e estrutura.
- Conferido à parte, por outro caminho, antes de usar:
  - `tour`, `tapHand`, `tgtPulse`, `shScroll` e `dv-spin` existem nos decks (BZ, V4, DEFY) e não
    existem na skill (`/usr/bin/grep` na skill: 0).
  - Licença das fontes Caixa: tabela `name` lida com `zlib.brotliDecompressSync` do node, mesmo
    resultado do relatório: nameID 0 `Copyright © 2026 by CAIXA ECONOMICA FEDERAL. All rights reserved.`,
    nameID 13 `Under exclusive license to CAIXA ECONOMICA FEDERAL.`, fabricante Borogodó Design Ltda.
    Consequência: o woff2 não entra no repo. O próprio deck JOR já não embute "por licença" e usa
    Futura local (que também é fonte do sistema da Apple, não redistribuível).
- Achados que mudam tarefas seguintes:
  - Captura de quadro final engana em slide com laço ou CSS atrasado (lição E19). A captura de 2,6 s
    desta tarefa tem esse limite; as frentes refizeram as capturas tardias onde importava.
  - ScrollTrigger e d3 não são usados nos decks (o scan inicial contou a string dentro do GSAP
    embutido). Movimento = controller + `@keyframes` ligados a `.slide.active` + canvas 2D.
  - `brands/bora/` não está no `main`; existe a branch aberta `bora-brand-package`. Fora deste plano.
  - Lições novas desta tarefa: D8, E19 a E22. As lições do V5 (tarefa 6) entram com IDs a partir de
    E25 e D9, sem reaproveitar números (E23 e E24 viraram as checagens da tarefa 3).

## Tarefa 3: lista curta (de `receitas-comerciais.md`, seção 1)

Ordem: C1 tour, C2 toque guiado, C3 divisor, C4 tela que rola. C5 (canvas) e C6 (contrato de pose
final) logo depois. C7 rig e C8 números interativos ficam para um segundo PR: custo médio, e C8 pede
contrato de dados no `viz`. Checagens novas no `qa_static.py`: hook sem seção, `role="button"` sem
manipulador, `saved from url`/`stndz-`, `data-step` longo.

## Tarefa 3: o que saiu

- `templates/motion/` (`motion.css`, `motion.js`, `README.md`, `examples/motion-music-lovers.src.html`):
  C1 tour (hook `tour`), C2 toque guiado, C3 divisor (`.mo-dv`, `.mo-dv-dark`), C4 tela que rola.
  Prefixo `mo-` (B5), cor só por variável (`--mo-accent`, `--mo-ink`, `--mo-fg`), movimento só com
  `.slide.active` e `prefers-reduced-motion: no-preference`.
- `build.py`: partes `MOTION_CSS` e `MOTION_JS`. Deck sem esses placeholders sai igual: o deck do template
  construído pelo `main` e por esta branch é byte a byte igual (`cmp`).
- `qa_browser.js`: ignora `.mo-tap`, `.mo-dv-tick`, `.mo-scroll` e os celulares do tour fora do trio
  visível (saem do lugar de propósito), como já fazia com `.tap`.
- `qa_static.py`: E20 (HTML salvo do navegador), E21 (revelação acima de 8 s), E23 (`role="button"` sem
  clique), E24 (`data-hook` sem hook). Os 9 casos novos do selftest falharam antes da implementação.
  O E24 deu falso positivo no Elo (hooks em objeto literal): caso novo no selftest, falhou, corrigido.
  Rodado nos 26 decks: E20 em 10, E21 em 2 (FSV2 13, 20, 24, igual ao relatório), E23 e E24 em 0.
- Escolhas feitas sem o Caio:
  - Tour por timeline GSAP devolvida ao controller, não `setTimeout` como no BZ: o controller já mata
    os laços ao trocar de slide; o `setTimeout` do original continua rodando.
  - Ícone da mão: `touch_app` do `google/material-design-icons` (Apache-2.0), conferido no repositório
    oficial; o BZ usa o mesmo desenho sem dizer a origem.
  - Exemplo na marca Music Lovers, porque é o único pacote com telas de app.
  - Checagem de hook morto (definido e não usado) não entrou: os JS de componente definem hooks que o
    deck pode não usar, então ela daria falso positivo em todo deck com `%%MOTION_JS%%`.
- Verificado: exemplo passa `build.py`, `qa_static.py` (exit 0) e `qa_headless.mjs` (QA de navegador
  OK). Tour testado no navegador: gira, clique no passo salta, reentrar no slide volta ao início. Com
  reduced-motion, a mão fica no centro do alvo (770, 486 nos dois).
- Fica para depois (segundo PR): C5 canvas, C6 contrato `--anim-total`, C7 rig, C8 números interativos.

## Tarefa 4: o que saiu

- `brands/boostzone/`: `brand.json`, `manual.md`, `diagram-map.json`, `deck.src.html` (6 slides: capa em
  duas metades com melt, capítulo verde, cartões chanfrados, número, diagrama, fecho),
  `components/pixel.css` e `melt.svg`, `assets/` (logo horizontal e vertical, 5 grafismos 8-bit e o selo
  Wibx em duas versões). Tudo extraído do deck oficial, sem redesenho.
- Paleta: 13 HEX do núcleo e dos acentos de diagrama. Ficam de fora o `#ed2b2b` (vermelho repetido), as
  cores de outras comunidades e o verde e o preto da Wibx.
- `build.py`: `.svg` em `MIME`; parte `*.img.svg` vira data URI (para `<img>`), e o resto do SVG continua
  inline. Só assim o selo "Powered by Wibx" entra sem pôr `#22ff7b` na paleta BoostZone. Nenhuma parte
  `.svg` existia antes, então nada muda para as outras marcas.
- `brand_gallery.py`: `css_url` aceita lista (Clash vem do Fontshare, Inter do Google).
- `qa_static.py` selftest: `#22ff7b` num deck BoostZone falha no D1, e `#4af82c` passa.
- Escolha feita sem o Caio: o repositório é público (`gh repo view`: PUBLIC). Ficam fora as telas do
  app, os retratos, a moeda 3D e os textos da proposta, que são material só de sócios. Logo, cores e
  grafismos são a identidade pública do app (BoostZone está na Play Store e no Instagram).
- Verificado: starter passa `build.py`, `qa_static.py` e `qa_headless.mjs` (QA de navegador OK depois de 3
  correções: ticker com `data-qa-ignore`, melt fora da faixa, entrelinha do número). A galeria de 61
  diagramas foi gerada na marca sem HEX sobrando.
- Achado fora do escopo: a galeria Music Lovers deixa `#3d4460` em 4 arquivos `high-level` claros (sem
  mapa no `light`), e o script não avisa. Não corrigido aqui.

## Tarefa 5: o que saiu

- `brands/uau-caixa/` como pacote co-branded ("Wibx × Uau Caixa"): o chrome é Wibx (logo, paleta do
  manual, Clash) e a Uau entra como conteúdo, que é a regra observada nos decks (relatório B, seção 1.1).
  `brand.json` com `palette_from` do Manual Wibx mais 6 HEX da Uau; logo Uau em `currentColor`
  (branco ou azul pela cor do contêiner), sem os 241 KB de metadata do Illustrator; `uau.css` (barras
  diagonais, slide de case, KPI, impacto, nota), `zigzag.svg`; starter de 5 slides (capa com lockup,
  case azul, passo de jornada, diagrama verde x azul, fecho); `manual.md`.
- Fonte: `'Caixa Display'`/`'Caixa Text'` primeiro, Fira Sans (OFL) de substituta. Escolhida por
  comparação visual de 17 fontes abertas renderizadas ao lado das woff2 originais (Fira Sans a mais
  próxima nas duas; depois Asap e Source Sans 3). As woff2 da Caixa não entram no repo nem no deck.
- Diagramas: mapa Wibx; o nó Uau é pintado à mão.
- Fica fora do repo (público): telas do app, fotos do case, textos e números das propostas.
- `qa_static.py` selftest: laranja Music Lovers num deck Uau falha no D1; azul Uau e verde Wibx passam.
- Verificado: starter passa `build.py`, `qa_static.py` e `qa_headless.mjs` (D4 com Fira Sans aceito).
- Achado fora do escopo: o starter Wibx do `main` (`templates/deck.src.html`) falha no `qa_headless.mjs`
  com 5 problemas de entrelinha (h1 0.91, `.num`, `.div`). No starter Uau o `h1` ganhou
  `padding-bottom`. O do `main` não foi mexido aqui.

## Tarefa 6: o que saiu (parte 1, scripts)

- J6 no `controller.js`: a chave das edições leva a assinatura do texto original do build
  (`apthtml-edits-<slug>-<hash>`) e guarda `{n, t}`; só aplica se o número de elementos bate. A chave
  `-v1` de outubro é lida uma vez, migrada e marcada com `-v1-migrated`, sem ser apagada. O `input`
  só salva no modo edição. Sem botão e sem canto (cópia só apresentação), o modo edição não liga.
- `scripts/strip_editor.py` (L5 do V5): tira botão, canto e lixo de extensão; recusa sobrescrever o
  original e recusa gravar se sobrar ferramenta de edição.
- `scripts/check_glyphs.py` reescrito sem Pillow: lê a `cmap` (formatos 4 e 12) de TTF, OTF e WOFF com
  a stdlib; WOFF2 dá erro claro (Brotli não é stdlib). Selftest monta TTFs mínimas.
- `scripts/test_edits.mjs`: 9 casos no navegador. No `main` falha "cópia sem edição: sem erro de
  página" (`Cannot set properties of null`) e, com a chave v1, a edição velha cai no deck mudado. No
  branch passa tudo.
- `kit.py` e `icon-anim` ficam fora: as tarefas 4 e 5 não trouxeram kit de ícones (o do BoostZone tem
  licença não verificada; a Uau não tem).

## Tarefa 6: o que saiu (parte 2, lições e diagram-design)

- `licoes.md`: 21 lições novas do V5 e 4 fundidas em lições existentes.
  - Novas: A10 a A15, B9, B10, C4, C5, D9 a D13, E25 a E29, F4.
  - Fundidas: E15 do V5 na E17, J3 na E24, I1 na A9, A4 na A4.
  - H3 continua livre.
- Lições que pedem código ainda não feito: guardadas como trabalho futuro, fora deste PR.
  - fonte mínima em card;
  - fallback de `background-clip:text` no print;
  - `mask` e `clipPath` em SVG no PDF;
  - hook definido depois do controller;
  - `.cls-N` repetida em logo embutido;
  - links no PDF;
  - componente de ícone animado;
  - barra de status do iPhone;
  - enquadramento de fotos.
- `vendor/diagram-design`: de `dc1ace4` para `0eeda75` (cathrynlavery/diagram-design).
  - Auditoria `security-audit`: 0 achados na pasta copiada. Os achados HIGH ficam em `scripts/` da raiz do upstream, que não vem junto.
  - Depois da cópia, `diff -rq` contra o upstream fica igual, com uma exceção: o LICENSE da raiz, como antes.
  - Agora são 90 modelos em 52 tipos (antes, 61 em 41). O "82" do V5 não confere.
  - `references/diagramas.md` cataloga os 90. As contagens foram atualizadas em SKILL.md, MANUAL.md e README.
- Mapas de cor: o upstream trocou os tokens padrão.
  - Trocas: `#eb6c36` virou `#bf4520`, `#7a8399` virou `#5a6580`, `#8e98ac` virou `#949eb2` e `#6a95d8` virou `#739fdf`.
  - Os mapas foram estendidos pelo mesmo papel da cor antiga, e o `#3d4460` do modo claro foi fechado.
  - Conferido: as galerias de wibx, maestro, music-lovers, boostzone e uau-caixa (240 arquivos cada) saem com 0 HEX fora da paleta.
  - Sobram 5 tuplas `rgba()` antigas no modo claro (radar, dp-integration, it-state, high-level-vertical), que o script não verifica. Também ficam como trabalho futuro.

## Tarefa 7: verificação final

- Rodados de novo depois de todas as mudanças: `build.py`, `qa_static.py`, `qa_headless.mjs` e `test_edits.mjs` nos 4 decks de exemplo (BoostZone, Uau Caixa, Music Lovers e o exemplo de movimento). Os 4 passam nos quatro.
- `test_edits.mjs` no `main`: 3 falhas, como esperado.
- Correção do próprio teste: ele gravava a edição no índice 0, que no exemplo de movimento é o `.kicker`, e depois conferia o `h1`. Agora ele grava no índice do `h1`.
- Testes negativos no selftest do `qa_static.py`, que já cobre E20, E21, E23 e E24:
  - verde Wibx num deck BoostZone: reprovado;
  - laranja Music Lovers num deck Uau: reprovado.
- Spec atualizado: item do Wibx Creative feito e a exceção BoostZone e Uau registrada no antiobjetivo.

## Continuação: PR #72 (objetos Wibx, wireframes, botão de editar)

Feito no branch `wibx-objects`, empilhado sobre o #71: commits `c53c31a` (botão de editar visível) e `8726ed2` (objetos Wibx e `scripts/wireframe.py`). Contrato em `templates/wibx-objects/README.md`, receita nas lições C6 e E30.

Pendências:
- ~~Merges~~ feitos: #71 `3a017b0`, #72 `04a7d29`, #70 `eba8561` (o deck do Bora já passa com o botão novo).
- ~~`wireframe.py` com modelo real~~ feito: 5 modelos reais (GLB, OBJ, STL) leram certo; saiu `--simplify`, faces repetidas removidas e SVG 40 a 50% menor. Detalhes nas lições C6.
- ~~Checagens do V5~~ fechado: E17 e E27 entraram no `qa_static.py` (E17 reproduzida no Quartz nos decks do Creative, acusa 13 dos 26 e os 2 reports; `.rp-hl` do report corrigido). B9 e a ordem dos scripts da E24 descartadas: a revisão visual pega texto pequeno e hook fora de ordem quebra à vista.
