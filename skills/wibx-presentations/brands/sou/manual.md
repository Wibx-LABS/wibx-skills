# SOU: identidade para decks

Fontes: **Apresentação SOU** da agência CORE (Google Slides "Hinode_Core_SOU", linkado na página Notion
"SOU (HINODE WL)"), lida em 2026-12-09 (paleta e degradês dos valores do PDF exportado), e os **banners oficiais do app**
(uso de cor, dois tons a mais e a fonte). Não existe manual de marca com regras de uso nem logo vetorial oficial: quando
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

- `%%LOGO%%` = logotipo; `%%SYMBOL%%` = só o O (viewBox `690 -10 750 504`), marca do rodapé.
- Cor: preto quente `#0d0000` nos fundos claros (o logo gigante do banner principal); creme `#ffe4bf` no slide escuro
  (o ícone de perfil do app).
- Não esticar, não contornar, não trocar a fonte do logotipo.

## Cor

Duas fontes: a paleta e os degradês vêm da apresentação da CORE; o **uso** vem dos banners oficiais do app,
que são a marca aplicada. Nos banners o fundo é claro e chapado, o texto é preto e o escuro aparece só no
ícone de perfil e no fim do degradê do carrossel.

| Nome | HEX | Origem | Uso no starter |
|---|---|---|---|
| Creme / Pêssego claro | `#ffe4bf` | apresentação | fundo padrão do slide, 1º degrau do carrossel, logo no escuro |
| Amarelo claro | `#ffd471` | banners (Circuito, Indica+) | fundo de slide de frase, card de destaque, 2º degrau |
| Amarelo alaranjado | `#ffbb54` | apresentação | 3º degrau, sol no slide escuro |
| Laranja | `#ffa726` | apresentação (títulos) | fim do degradê quente |
| Céu | `#74b4d4` | banners (Play, principal) | fundo de slide de dados, topo do degradê da capa |
| Azul acinzentado | `#7aa8aa` | apresentação | apoio em gráfico e diagrama |
| Vermelho ferrugem | `#8b1d00` | apresentação | o O de "Sol", dado principal, barra de progresso; meio do degradê escuro |
| Preto quente | `#0d0000` | apresentação | todo texto e ícone nos fundos claros; fundo do slide escuro |
| Branco | `#ffffff` | banners | cards sobre o céu |

Regras de uso (dos banners):
- Fundo claro e chapado domina; um slide por fundo (creme, amarelo claro ou céu), sem misturar dois no mesmo slide.
- Texto sempre preto quente nos claros; nunca texto amarelo, laranja ou céu sobre claro.
- Ferrugem só em detalhe (uma letra, um número, uma barra), nunca em bloco grande sobre fundo claro.
- Escuro só no fechamento ou num slide de virada: o ícone de perfil, sol nascendo no preto quente, texto creme.

## Degradês

| Token | Cores | De onde |
|---|---|---|
| `--g-sky` | céu para creme, de cima para baixo | banner principal (capa) |
| `--g-warm` | creme, amarelo claro, amarelo, laranja | degraus do carrossel |
| `--g-night` | amarelo, ferrugem, preto quente, radial de baixo | ícone de perfil (fechamento) |

A apresentação também traz degradês até o preto e o frio com azul acinzentado; use só em fundo, nunca com texto
preto por cima do trecho escuro.

## Tipografia

Os banners usam uma grotesca **larga**, entreletra fechada, frase em caixa baixa com uma palavra em negrito
("Conheça o app do **Salc Group**"). O nome da fonte não está em nenhum material. Comparada lado a lado no Brave
com 40 famílias do Google Fonts, a mais próxima é **Mona Sans** (OFL) com `font-stretch: 125%`, que é a família
única do pacote:

- Título: 400 com a palavra-chave em `<b>` (650), entreletra -0,035em.
- Texto: 400 com `font-stretch: 112%`.
- A apresentação da CORE usa Space Grotesk e Lexend; ficam de fora porque os banners, que são o app, não usam.

Quando aparecer o nome da fonte dos banners, ela substitui a Mona Sans.

## Elementos do starter

| Elemento | Onde |
|---|---|
| Céu para creme e logo gigante preto sangrando no rodapé | capa (banner principal) |
| "Sou ≈ Sol" com o O em ferrugem | conceito |
| Frase sobre amarelo chapado | assinatura (banner Circuito) |
| Três cartões nos degraus do carrossel, anel preto com número | passos |
| Fundo céu, cartões brancos, destaque amarelo | números (banner Play) |
| Sol nascendo no preto quente, O creme gigante | fechamento (ícone de perfil) |

## O que quebra a identidade

Deck escuro dominando; texto colorido sobre fundo claro; verde Wibx `#22ff7b` ou qualquer verde; roxo e
amarelo da Hinode (a Hinode é perfil dentro do app); dourado da OULAB como cor de marca; fonte estreita ou
título todo em caixa alta; texto com degradê; logotipo redesenhado em fonte comum.

## Banners do app

Os banners oficiais (`SOU_BANNERS_APP*.png`, pasta do Drive enviada ao Caio em 2026-12-09) também têm fotos de
estilo de vida e reflexos de luz em arco-íris, que ainda não estão no starter. Não estão neste pacote.
