# Componentes de movimento (motion)

Componentes animados sem marca, tirados dos decks comerciais do Wibx Creative
(`references/receitas-comerciais.md`, seção 1). A cor vem de variáveis; o HTML parado (PDF,
reduced-motion, sem GSAP) já é o quadro final.

| Componente | Marcação | JS | Receita |
|---|---|---|---|
| Tour de celulares | `<section data-hook="tour">` + `.mo-steps` + `.mo-track > .mo-ph` | hook `tour` | C1 |
| Toque guiado | `.mo-screen` com `--pd --x --y --w --h` + `.mo-tgt` + `.mo-tap` | não | C2 |
| Divisor de capítulo | `<section class="slide mo-dv">` (`.mo-dv-dark` inverte) | não | C3 |
| Tela que rola | `.mo-scroll` com `--sy --dur` + `.mo-scroll-body` | não | C4 |

A marcação completa de cada um está no comentário do bloco em `motion.css`.

## Como usar

1. No `<style>` do fonte, depois do `%%STAGE_CSS%%`: `%%MOTION_CSS%%`.
2. Num `<script>` ANTES do `<script>` do `%%CONTROLLER_JS%%`: `%%MOTION_JS%%` (só o tour precisa).
3. Variáveis da marca, no `.slide` (sem elas: `--viz-accent` e a cor do texto):

```css
.slide { --mo-accent: var(--orange); --mo-ink: var(--black); --mo-fg: var(--white); }
```

`--mo-muted` (texto apagado) sai de `--mo-fg`; `--mo-hand` é a cor da mão (padrão branco);
`--mo-ph-w` e `--mo-gap` (na `.mo-track`) dão a largura do celular e o afastamento dos vizinhos no tour.

## Regras

- Tour: `data-hold` (ms) por celular quando a tela precisa de mais tempo (padrão 3400). Até 7 telas;
  parado, as N dividem a largura da faixa, então a faixa precisa caber N celulares legíveis no PDF.
- Toque: meça `--x --y --w --h` na captura (fração da largura e da altura da imagem); `--pd` é a
  espessura da moldura em volta da imagem. A mão aponta para o centro do retângulo.
- Tela que rola: `--sy = -(altura do print - altura visível) / altura do print`. Print inteiro da
  tela, de cima a baixo; barras fixas (`.mo-scroll-top`, `.mo-scroll-bottom`) são opcionais.
- Divisor: até ~13 caracteres por linha no título; um divisor a cada 4 a 8 slides.
- O `qa_browser.js` já ignora o que sai do lugar de propósito: `.mo-tap`, `.mo-dv-tick`,
  `.mo-scroll` e os celulares do tour fora do trio visível.

## Exemplo

`examples/motion-music-lovers.src.html`: os quatro componentes com as telas do app
(`brands/music-lovers/assets/app/`). Para testar: copie para `<projeto>/deck.src.html`, rode
`build.py <projeto>`, `qa_static.py` e `qa_headless.mjs`.

## Origem

- Técnica: decks BoostZone, WibxCo V4, DEFY, Casas Bahia Pay e Bora × MRV do Wibx Creative (Matheus
  DOMM), lidos em 2026-12-08. O tour do deck original roda por `setTimeout`; aqui é uma timeline GSAP
  devolvida ao controller, que a mata ao trocar de slide.
- Ícone da mão: `touch_app` de `google/material-design-icons`
  (`src/action/touch_app/materialicons/24px.svg`), Apache-2.0.
