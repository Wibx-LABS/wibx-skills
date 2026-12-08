# wibx-presentations multi-marca: design

## Intenção

Fazer decks HTML com as outras marcas da casa, não só a Wibx: Maestro, Bora e Music Lovers,
mais a identidade orgânica (papel, tinta, organismo) do `branding-v2` do Maestro. Trazer receitas
visuais das apresentações comerciais do Wibx Creative (`wibx-creative.vercel.app`).

Reverte a decisão "Multi-marca fica fora" do plano
`docs/plans/2026-10-20-wibx-presentations-creativecode.md`.

## Objetivos

- Uma skill e um motor (`build.py`, `controller.js`, `stage.css`), com vários pacotes de marca.
- Escolha por deck: marca (`wibx`, `maestro`, `bora`, `music-lovers`) e estilo (`escuro`, `organico`).
- O QA continua travando a marca: a paleta (D1) e a fonte (D4) vêm do pacote escolhido.
- O deck Wibx de hoje sai igual, sem flag nenhuma.

## Fora do escopo

- Modo B do creativecode (site, app, dashboard).
- Inventar identidade. A identidade da Bora não é a que aparece no app `boraclub.digital` (Caio,
  2026-12-07): ela vem da fonte oficial que o Caio indicar. Music Lovers: fonte a confirmar.
- Mudar `wibx-brand` ou `maestro/brand`. Os pacotes copiam deles, com a origem anotada.

## Antiobjetivos

- Quatro cópias do controller ou do QA.
- Deck de uma marca com cor ou fonte de outra passar no QA.
- Copiar cor, fonte, texto ou logo do Wibx Creative. Dele vêm só layout, ritmo e movimento.
  Exceção (decisão do Caio, 2026-12-08): BoostZone e Uau Caixa, cujos decks no Wibx Creative são a
  fonte da identidade. Mesmo assim, telas, fotos, textos e números das propostas não entram (repo público),
  nem as fontes proprietárias da Caixa.

## Abordagens

- **A. Pacote por marca + `--brand`/`--style` (escolhida pelo Caio).** Um motor e um QA, e as lições
  valem para todas as marcas.
- B. Uma skill por marca: descartada, porque as cópias divergem.
- C. Só variáveis CSS, sem QA de marca: descartada, porque perde a trava de qualidade visual.

## Design

```
skills/wibx-presentations/brands/
  wibx/          brand.json  manual.md -> ../../../wibx-brand/references/manual.md (referência, não cópia)
  maestro/       brand.json  manual.md  logo*.svg   (do maestro/brand: tokens + playbooks)
  bora/          brand.json  manual.md  logo*.svg   (medido de boraclub.digital)
  music-lovers/  brand.json  manual.md  logo*.svg   (medido de musiclovers.app)
  styles/organico/  tokens.css  bio.js (shader window.bio)  README.md (de maestro/brand/branding-v2)
```

- O `brand.json` traz o nome, a paleta (HEX permitidos), a família de fonte e a URL da CDN, os arquivos
  de logo e símbolo (com viewBox), os estilos permitidos e a origem de cada valor.
- `build.py <projeto> [--brand X] [--style Y]`: o padrão é `wibx` + `escuro`. A marca também pode vir de
  `<projeto>/deck.json`, que vale mais que o padrão e menos que a flag. Placeholders novos:
  `%%BRAND_TOKENS%%` (as variáveis CSS da marca), `%%FONT_LINK%%` e `%%STYLE_CSS%%`/`%%STYLE_JS%%`.
  `%%LOGO%%` e `%%SYMBOL%%` vêm da marca.
- O build grava `<meta name="apthtml-brand" content="X/Y">` no deck. O `qa_static.py` lê a meta para
  saber a paleta (D1), e o `qa_browser.js` lê a meta para saber a fonte (D4).
- O estilo `organico` só vale para `wibx` e `maestro`. Fora disso, o build falha com uma mensagem clara.
- O `brand_gallery.py` ganha `--brand`, e o mapa de cor dos diagramas sai do `brand.json`.
- Wibx Creative: feito em 2026-12-08, com 26 decks analisados (plano: `docs/plans/2026-12-08-creative-deck-recipes.md`).
  As receitas estão em `references/receitas-comerciais.md` e os componentes de movimento em
  `templates/motion/` (exemplo em `examples/`). Saíram também os pacotes `brands/boostzone/` e
  `brands/uau-caixa/`, o merge seletivo do creativecode V5 (só a parte de deck) e o diagram-design `0eeda75`.

## Verificação

- O deck do template com a marca `wibx` sai byte a byte igual ao do `main`.
- Um deck de exemplo por marca e estilo passa no `build.py` + `qa_static.py` + `qa_headless.mjs`, com
  capturas revisadas.
- Teste negativo: um deck `bora` com `#22ff7b` falha no D1, e um deck `organico` com `--brand bora`
  falha no build.

## Fica com quem constrói

- Os nomes exatos das chaves do `brand.json`.
- Como o shader orgânico é extraído do `deck.src.html` do Maestro.
- Adicionar `.worktrees/` ao `.gitignore` do repo (hoje ele aparece como não rastreado).
