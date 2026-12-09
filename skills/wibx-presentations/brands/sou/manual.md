# SOU: identidade para decks

Fonte: **Apresentação SOU** da agência CORE (Google Slides "Hinode_Core_SOU", linkado na página Notion
"SOU (HINODE WL)"), lida em 2026-12-09. Paleta e degradês saem dos valores do PDF exportado; fontes, do
`pdffonts` do mesmo PDF. Não existe manual de marca com regras de uso nem logo vetorial oficial: quando
aparecerem, eles vencem este arquivo e o `brand.json`.

SOU é o super app white label da Wibx para o Grupo SALC (ex-Hinode Group), feito para os afiliados. Assina
"SOU by Hinode". Hinode e OULAB são perfis dentro do app; não entram neste pacote.

## Conceito e tom

- **Nome:** quem trabalha com a Hinode tem orgulho de ser. "Sou" reforça isso e lembra "Sol", o símbolo da Hinode.
- **Assinatura:** "SOU. A força do Sol na palma da sua mão."
- **Defesa:** quem é SOU é o sol que transforma realidades; o app põe essa potência no dia a dia do afiliado.
- **Tom de voz:** amigo, caloroso e explicativo. Fala com "você", acompanha de perto, explica o caminho.
- **Público:** afiliados, empreendedores que transformam a paixão pela marca em oportunidade.

## Logo

`assets/logo.svg` (viewBox `0 0 2160 484`, `fill="currentColor"`): logotipo "SOU" sob medida, o O é o sol e
as letras têm a distorção do sol tocando o mar. **Vetorizado** do PNG do slide 13 da apresentação
(1080×242, máscara alfa) com vtracer; no Brave, a diferença para o original é de 1,3% dos pixels do logo,
só na borda (antialias).

- `%%LOGO%%` = logotipo; `%%SYMBOL%%` = só o O (viewBox `690 -10 750 504`), usado como marca no rodapé.
- Cor: creme `#ffe4bf` no escuro; preto quente `#0d0000` sobre os degradês claros.
- Não esticar, não contornar, não trocar a fonte do logotipo.

## Cor

| Nome (apresentação) | HEX | Uso no starter |
|---|---|---|
| Creme / Pêssego claro | `#ffe4bf` | logo, títulos de passo, início do degradê quente |
| Amarelo alaranjado | `#ffbb54` | destaque de título, anel dos passos, progresso, dado principal |
| Laranja dos títulos | `#ffa726` | palavra-chave (a cor dos títulos da apresentação) |
| Vermelho ferrugem | `#8b1d00` | meio do degradê, superfície de diagrama, dado negativo |
| Azul acinzentado | `#7aa8aa` | rótulos, rodapé, segunda cor de dado, degradê frio |
| Preto quente | `#0d0000` | fundo do slide e do palco; texto sobre degradê |
| Texto | `#f3f3f3` / `#ffffff` | texto corrido (o `#f3f3f3` da apresentação) |

A paleta vem dos momentos do Sol, do amanhecer ao entardecer, e se aproxima das marcas do Grupo SALC.
Proporção da apresentação: azul acinzentado e preto são a base; pêssego, laranja e vermelho são destaque e
iluminação. O starter usa o preto como fundo.
Cards são creme a 6% sobre o preto (`rgba`), sem borda e sem sombra.

## Degradês

Os três da apresentação ("paletas mais quentes, mais frias e mesclando todas"), em `--g-warm`, `--g-cold`,
`--g-mix`, só com cores da paleta:

- **Quente:** creme, amarelo, ferrugem, preto (esquerda para direita). Slide de assinatura, horizonte da capa.
- **Frio:** preto, azul acinzentado, amarelo. Faixa do fechamento.
- **Mescla:** creme, amarelo, ferrugem, preto, azul acinzentado.

Card de destaque usa só o trecho claro do quente (creme, amarelo, laranja) para o texto preto ficar legível.
O sol (`.sol`) é um disco radial creme, amarelo, ferrugem, que nasce na capa e se põe no fechamento.

## Tipografia

- **Título:** Space Grotesk 500/600 (Google Fonts, OFL), a fonte de título da apresentação.
- **Texto:** Lexend 300/400/500 (Google Fonts, OFL), a fonte da assinatura e da defesa na apresentação.
- A apresentação também usa Roboto ExtraLight no cabeçalho da CORE; é da agência, não entra.

## Elementos do starter

| Elemento | Onde |
|---|---|
| Sol nascendo atrás do horizonte | capa (`.sol`, `.horizon`) |
| "Sou ≈ Sol" | slide de conceito (`.pair`) |
| Slide todo no degradê quente | assinatura (`.sign`) |
| Anel numerado (o O do logo) | passos (`.ring`) |
| Bento com destaque em degradê | números (`.card.hero`) |
| Faixa fria e sol se pondo | fechamento (`.close`) |

## O que quebra a identidade

Verde Wibx `#22ff7b` ou qualquer verde; roxo e amarelo da Hinode (a Hinode é perfil dentro do app, não a cor
do SOU); dourado e creme da OULAB como cor de marca; texto com degradê; logotipo redesenhado em fonte comum;
degradê com cor fora da paleta.

## Banners do app

Os banners oficiais (`SOU_BANNERS_APP*.png`, pasta do Drive enviada ao Caio em 2026-12-09) mostram a marca
aplicada: degradês quentes, céu azul, reflexo de luz e fotos de estilo de vida. Use como referência de
composição; não estão neste pacote.
