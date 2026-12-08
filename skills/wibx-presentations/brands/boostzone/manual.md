# BoostZone: identidade para decks

Fonte: o deck oficial `BOOSTZONE ESPORTES/deck/BoostZone-Esportes.html` (28 slides) do Wibx Creative,
feito por Matheus DOMM e lido em 2026-12-08. Em 2026-12-08 o Caio decidiu que esse deck é a fonte
da identidade. Se surgir um manual oficial, ele vence este arquivo.

BoostZone é o super app gamer e de esportes feito em parceria com a Wibx, com a assinatura
"Powered by Wibx". Público: torcida e comunidade de jogos. Linguagem visual: pixel art 8-bit.

## Logo

| Parte | Arquivo | viewBox | Uso |
|---|---|---|---|
| `%%LOGO%%` | `assets/logo.svg` | `0 0 1031 257` | horizontal (mascote + "Boost / Zone"): capa a 1060px, cabeçalho a 46px |
| `%%SYMBOL%%` | recorte do mesmo SVG | `0 0 388 257` | só o mascote: rodapé |
| `%%BZ_LOGO_VERTICAL%%` | `assets/logo-vertical.svg` | `0 0 601 558` | mascote em cima e wordmark embaixo: fecho |
| `%%BZ_WIBX_LOCKUP%%` | `assets/wibx-lockup.img.svg` | `0 0 755 221` | selo "Powered by Wibx" sobre fundo escuro (`<img src>`) |
| `%%BZ_WIBX_LOCKUP_INK%%` | `assets/wibx-lockup-ink.img.svg` | idem | o mesmo selo em escuro e verde, para slide verde |

- O logo é um único `<path>` de retângulos: `shape-rendering: crispEdges`, ou o pixel borra.
- O selo Wibx entra como imagem (`.img.svg` vira data URI no build), então o verde e o preto da Wibx
  (`#22ff7b`, `#070707`) não entram na paleta BoostZone. Assim o D1 continua pegando o verde Wibx
  usado por engano, que é parecido com o `#4af82c`.

## Cor

| Nome | HEX | Uso |
|---|---|---|
| Verde | `#4af82c` | cor da marca: destaque, rótulo, logo, ícone, fundo do capítulo, faixa melt |
| Verde escuro / Verde claro | `#2fc417` / `#b6ff9f` | brilho de canto / fim do degradê dos títulos grandes |
| Fundo | `#020a17` | fundo do slide; texto sobre o verde |
| Navy | `#021129` | cartão, nó de diagrama, moldura do celular |
| Contorno | `#141d3f` | contorno dos grafismos pixel (vira preto sobre o verde) |
| Texto / apoio / SVG | `#f4f6fa` / `#cccccc` / `#ffffff` | texto padrão, texto secundário de diagrama, títulos |
| Azul, Âmbar, Vermelho | `#5797ff`, `#ffb600`, `#ff4d4d` | **só em diagrama e `.tag.y`/`.tag.b`**, nunca em título |

O deck original tem dois vermelhos para o mesmo papel (`#ff4d4d` e `#ed2b2b`). O pacote fica só com
`#ff4d4d`, o que está em uso. As cores das outras comunidades (`#faf851`, `#ff7f00`, `#2520e7`) só
aparecem nos halos dos celulares de outros apps e não entram aqui.

Degradê é da marca, com papel fixo: o brilho radial de canto, o título verde em degradê (`.grad`,
que vira verde chapado no PDF) e o cartão `.pxc.on`. Isso vale só para a BoostZone; a Bora é chapada.

## Tipografia

- **Clash Display** 600 (Fontshare, licença gratuita da Fontshare): títulos, números, nomes.
- **Inter** 300 a 600 (Google Fonts, OFL): texto, rótulos e rodapé.
- A marca é "tudo 600": hierarquia por tamanho, cor e caixa alta, não por peso.
- O deck original embute as woff2. O pacote usa o CDN, como as outras marcas do motor.

## Elementos

| Elemento | Classe / parte | Receita |
|---|---|---|
| Capa em duas metades (navy em cima, verde embaixo) | `.cv-*` no starter | R1 |
| Borda melt pixelada | `%%BZ_MELT%%` (`.bz-melt`, `.flip`) | componente 3.3 |
| Capítulo em pôster verde, título empilhado, grafismo na linha | `.slide.dv` | R2 |
| Cartão chanfrado (degrau no canto, sem raio, sem borda) | `.pxc`, `.pxc.on`, `--st` | 3.7 |
| Quadrado de ícone ou número | `.pix`, `.pix.on` | 3.7 |
| Grafismos 8-bit: raio, coração, coroa, WOW, play | `%%BZ_PX_RAIO%%` e afins | 1.5 |
| Rótulo com fio verde à esquerda | `.tag`, `.tag.y`, `.tag.b` | 1.3 |
| Cabeçalho BoostZone + Powered by Wibx; rodapé em grade de 4 colunas | `.top`, `.foot` | 1.6 |
| Tour, toque guiado e tela que rola | `templates/motion/` | C1, C2, C4 |

Peças com CSS e partes: `components/pixel.css` (`%%BZ_PIXEL_CSS%%`). Receitas e medidas completas:
`references/receitas-comerciais.md` e o relatório da análise do deck (fora do repo).

## O que fica de fora do repo

As telas do app, os retratos, a moeda 3D (WebP de 2 MB, a mesma do deck Bora × MRV) e os textos da
proposta. São material do deck só para sócios, e este repositório é público. Num deck real, as telas
entram pelo `parts.py` do projeto.

## O que quebra a identidade

Fundo claro; verde Wibx (`#22ff7b`) como cor de destaque, porque a Wibx entra só no selo; cantos
arredondados nos cartões pixel; azul ou âmbar em título; grafismo pixel borrado (falta `crispEdges`);
texto verde sobre o verde.
