# Wibx × Uau Caixa: identidade para decks co-branded

Medido nos decks WibxCo do Wibx Creative (Matheus DOMM), lidos em 2026-12-08:
- PUB 15: case Uau CAIXA no deck Publicis;
- JOR: jornada de pontos Uau, o único deck co-branded de ponta a ponta;
- ECO 8 a 28: capítulo Uau Caixa do deck Ecossistema.

**Falta o guia de marca da Caixa.** Se ele aparecer, vence este arquivo.

Uau CAIXA é o programa de pontos da Caixa Econômica Federal, que roda no trilho Wibx (JV com a MINU).
O deck é da Wibx falando do parceiro.

## Regra de ouro: chrome Wibx, Uau como conteúdo

- **Wibx em todo slide:** logo, rodapé, eyebrow, barra de progresso, títulos em Clash Display e verde `#22ff7b`. É o Manual Wibx inteiro (`palette_from`).
- **Uau entra como conteúdo:**
  - logo branco;
  - slide de case com fundo azul;
  - barras diagonais;
  - nó do parceiro no diagrama;
  - telas do app.
- **Nunca as duas cores no mesmo nó:** verde é Wibx, azul é Uau. Exemplo: no JOR 20 e 28, "Suporte Wibx" é verde, "Suporte do programa" é azul, e os dois se ligam por uma caixa Wibx.
- **O azul `#0033ff` não vira destaque de slide Wibx.** Ele aparece só no slide da Uau e nas barras da jornada.

## Logo

| Parte | Arquivo | Uso |
|---|---|---|
| `%%LOGO%%` / `%%SYMBOL%%` | logo Wibx do manual | chrome, como em todo deck Wibx |
| `%%UAU_LOGO%%` | `assets/uau-logo.svg` (viewBox `0 0 1851.3 475.9`) | "uau CAIXA" em `fill="currentColor"`: branco sobre azul ou preto (`color: var(--white)`), azul sobre branco (`color: var(--uau)`) |

- **Origem:** export do Illustrator no deck JOR. Tirei o bloco `<metadata>` (241 KB de dados privados do Illustrator) e o `id="LOGO"`. O desenho é o mesmo, com 2,5 KB.
- **Lockup `.uau-lockup`:** Wibx a 40px, "×" cinza, Uau a 62px, como no JOR.

## Cor (além do Manual Wibx)

| Nome | HEX | Uso |
|---|---|---|
| Azul Uau | `#0033ff` | fundo do slide da Uau, número do KPI, barra diagonal |
| Azul-noite | `#001364` | texto no cartão branco, segunda barra, nó Uau no diagrama |
| Azul do app | `#251eec` | ícone e botões do app (só se reproduzir tela) |
| Coral | `#f95858` | zigzag do case |
| Ciano | `#35e0fc` | barra de impacto e destaque dentro dela |
| Cinza-azulado | `#bacad8` | nota e fonte sobre o azul |

**Ficam de fora:**
- as cores amostradas das telas do app (estão dentro das imagens);
- as cores de fluxo dos decks Wibx: roxo `#8e2cff` e laranja `#ff6600`. O roxo e o ciano `#19d6e0` já estão no Manual Wibx.

## Tipografia

- **Títulos e chrome:** Clash Display (Wibx).
- **Só no slide da Uau:**
  - `.uau-d`: `'Caixa Display', 'Fira Sans', sans-serif`, peso 700;
  - `.uau-t`: `'Caixa Text', 'Fira Sans', sans-serif`, peso 400.
- **Caixa Display e Caixa Text são proprietárias.** A tabela de nomes da woff2 diz "Copyright © 2026 by CAIXA ECONOMICA FEDERAL. All rights reserved" e "Under exclusive license to CAIXA ECONOMICA FEDERAL" (Borogodó Design). Por isso:
  - não entram no repositório;
  - não são embutidas no deck.
- **Decisão do Caio (2026-12-08):** o CSS mantém o nome Caixa e usa uma fonte aberta parecida como substituta.
  - Onde a fonte da Caixa estiver instalada, ela vale.
  - Nos outros lugares, entra a Fira Sans (Google Fonts, OFL).
- **Por que a Fira Sans:** comparei 17 fontes abertas renderizadas ao lado das originais (`a`, `g`, `y`, `Q`, `R$`, números e largura). Fira Sans 700 e 400 foram as mais próximas das duas; Asap e Source Sans 3 vieram em seguida.
- **Por que não a Futura do sistema** (a pilha que o JOR usa): ela só existe no Mac.

## Elementos

| Elemento | Classe / parte | Origem |
|---|---|---|
| Barras diagonais a 45 graus, sangrando pela direita | `.uau-bars > .uau-bar(.b2)` | JOR |
| Slide da Uau: fundo azul, logo branco, cartões brancos de KPI, impacto ciano | `.slide.uau-kv`, `.uau-kpi`, `.uau-impact` | PUB 15 |
| Zigzag coral | `%%UAU_ZIGZAG%%` (`.uau-zig`) | PUB 15 |
| Nota de procedência sobre o azul | `.uau-note` | PUB 15, JOR |
| Tour, toque guiado e tela que rola | `templates/motion/` | JOR, ECO |

- **Peças:** `components/uau.css` (`%%UAU_CSS%%`).
- **Diagramas:** usam o mapa Wibx (`assets/diagram-map.json`). O nó do parceiro é pintado à mão de azul-noite com borda azul.

## Texto

- No texto corrido, "Uau Caixa"; no logo, "uau CAIXA"; em rótulo, "UAU CAIXA".
- Número ou tela da Uau leva nota de procedência ou ressalva, por exemplo "Valores meramente ilustrativos." ou "Fonte: base de produção Wibx (Grafana).", com o período.

## O que fica de fora do repo

Este repositório é público. Por isso ficam fora:
- telas do app;
- fotos do case;
- textos e números das propostas (material só de sócios).

Num deck real, as telas entram pelo `parts.py` do projeto.

## O que quebra a identidade

- Chrome em azul Uau;
- verde e azul no mesmo nó;
- fonte da Caixa embutida;
- logo Uau recolorido fora do branco e do azul `#0033ff`;
- número da Uau sem fonte ou sem ressalva.
