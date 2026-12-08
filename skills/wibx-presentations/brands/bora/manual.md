# Bora: identidade para decks (PROVISÓRIA)

Medido de `boraclub.digital` (referência visual) e do app Bora (white label `wibxcoin/wiboo.mobile`, prints da App Store) em
2026-12-07. **Não é a identidade oficial.** A oficial está na plataforma do Dom, em manutenção; quando chegar,
ela vence este arquivo e o `brand.json`. Deck Bora feito antes disso leva a ressalva no briefing.

Bora é um white label da Wibx (app de missões e recompensas). Assinatura "Powered by Wibx".

## Logo

`assets/logo.svg` (viewBox `0 0 130 37`): wordmark "BORA" + símbolo de seta no círculo (último path do SVG).
Arquivo do site, sem edição.

- `%%LOGO%%` = lockup inteiro; `%%SYMBOL%%` = só o símbolo (viewBox `109.9 0 19.4 19.7`).
- Fundo escuro. Sobre lima (`.on-lime`), o símbolo vai em `#111111`, como o manifesto e a pílula do starter fazem.
- Não esticar, não separar o símbolo do wordmark no lockup.

## Cor

| Nome | HEX | Uso no starter |
|---|---|---|
| Lima | `#d7ff1f` | cor da marca: faixa e slide cheio, rótulo, tag, número, pixels, barra de progresso, cartão de saldo |
| Tinta / Preto | `#111111` / `#000000` | fundo de slide / palco e fundo de dados; bloco e texto sobre lima |
| Card | `#1a1a1a` / `#222222` | cards e superfícies no escuro |
| Cinza / Branco | `#808285` / `#ffffff` | texto de apoio / texto; branco é a segunda cor de dado (`--viz-accent-2`) |

Só essas cores (Caio, 2026-12-07). Os verdes das telas do app (`#13c000`, `#049f04`...) não são da marca: aparecem só
dentro dos prints do app, nunca em fundo, texto, card, gráfico ou diagrama. Referência visual: o site `boraclub.digital`.
Proporção: escuro domina. Alguns slides são todo lima, como as faixas do site (`.on-lime`; no starter: Manifesto,
Passos e Números): fundo lima, blocos e texto em tinta, número em lima dentro do bloco preto, caixa vazada com
borda preta.

## Tipografia

- **Título:** Russo One (Google Fonts, OFL), caixa alta. Fica no lugar da Octic Gothic do site.
- **Texto:** JetBrains Mono 400/500/700 (Google Fonts, OFL).

## Elementos visuais

| Elemento | No starter |
|---|---|
| Pixels cheios e vazados (quadradinhos do site) | `.px-field`, hook `bora-pixels` |
| Slide todo lima (faixa do site) | slide `.on-lime` (manifesto, passos, números) |
| Tag lima em caixa alta | `.tag`, `.kicker` |
| Passos como missões | `.steps`, hook `bora-steps` |
| Letreiro de mecânicas | `.mq`, hook `bora-marquee` |
| Extrato da carteira | `.lg-row`, hook `bora-ledger` |
| Celular com telas do app | componente `phone` (`templates/viz/README.md`) |
| Selo de missão em 3D | `.seal` no fechamento |

## Componentes animados

- `components/motion.js` (parte `BORA_MOTION_JS`, num `<script>` antes do controller): hooks `bora-cover`,
  `bora-pixels`, `bora-marquee`, `bora-ledger`, `bora-steps`. Sem GSAP (PDF, reduced-motion) vale o HTML estático,
  que já é o quadro final. Elemento animado pelo hook não leva `data-r`.
- Selo (`components/seal/`): símbolo do logo em 3D, laço de 120 quadros. Partes `BORA_SEAL` (WebP animado) e
  `BORA_SEAL_STILL` (pose parada, usada no PDF). Regerar: `components/seal/make.sh <pasta_saida>` (precisa de
  `blender` e `webp`), depois copiar `seal.webp` e `seal-still.webp` para cá.

## O que quebra a identidade

Degradê de qualquer tipo (linear, radial, brilho, máscara que esfuma): Bora é só cor chapada (Caio, 2026-12-07); componentes compartilhados com degradê ganham override chapado no starter e no `report.css`. Fundo claro; lima em texto longo; verde de qualquer tom fora dos prints do app; amarelo `#f8f830`; o nome "Bora Club" (a marca é só "Bora"); verde Wibx `#22ff7b` como destaque (Wibx entra só como "Powered by");
título em caixa baixa ou em fonte estreita.

## Telas do app

`assets/app/tela-1..5.webp`: telas do app Bora recortadas dos prints da App Store em 2026-12-07. Partes
`BORA_APP_1..5`, para o componente `phone`. Quando o app mudar, trocar os prints.
