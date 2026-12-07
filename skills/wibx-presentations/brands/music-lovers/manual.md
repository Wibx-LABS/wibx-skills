# Music Lovers: identidade para decks

Medido do site oficial `musiclovers.app` em 2026-12-07: CSS computado, SVG do logo e amostragem de
captura para as cores que só existem em imagem. **Falta confirmar com o dono da marca.** Se surgir um
manual oficial, ele vence este arquivo.

Music Lovers é a linha comercial de música da Wibx (app de fãs: missões, shopping em WIBX,
colecionável digital, experiências com o artista). Assinatura "Powered by Wibx".

## Logo

`assets/logo.svg` (viewBox `0 0 421 140`): símbolo M em degradê laranja + wordmark "music lovers"
branco em duas linhas. Arquivo original do site (`lg-musiclovers-wt-2.svg`), sem edição.

- `%%LOGO%%` = lockup inteiro; `%%SYMBOL%%` = só o símbolo (viewBox `0 0 134 140`).
- Fundo sempre escuro (o wordmark é branco). Sobre a faixa laranja, use o símbolo em branco
  (`path { fill: #ffffff }`), como a capa do starter faz.
- Não recolorir o degradê do símbolo, não esticar, não separar o wordmark do símbolo no lockup.

## Cor

| Nome | HEX | Uso | Origem |
|---|---|---|---|
| Laranja | `#ff6e00` | cor da marca: rótulo, botão, faixa cheia | CSS do site |
| Onda A / Onda B | `#ff4000` / `#ff9233` | degradê do símbolo e de destaque (`20deg`, 25% a 100%) | SVG do logo |
| Preto | `#000000` | fundo de toda peça | CSS do site |
| Card / Superfície | `#141414` / `#1f1f1f` | cards e pílulas escuras | CSS do site |
| Branco / Cinza claro / Cinza | `#ffffff` / `#e4e4e4` / `#bdbdbd` | texto, botão claro, texto de apoio | CSS do site |
| Ingresso amarelo / coral / azul / lilás | `#f8eb80` / `#fb6c61` / `#2d18fa` / `#c191e2` | só nas bordas dos ingressos | amostragem da captura |

Proporção: preto domina, laranja é a única cor de marca. As cores de ingresso não viram texto nem fundo de slide.

## Tipografia

- **Título:** Telgra (Drizy Studio), largo, caixa alta, apertado. Licença comercial é paga e o
  arquivo só existe no servidor do site (sem CORS), então o deck usa **Unbounded** (Google Fonts, OFL)
  no lugar. Se a Wibx tiver a licença da Telgra, instale e ela entra na frente da pilha sozinha.
- **Texto:** Poppins 400/500/600 (Google Fonts, OFL).

## Elementos visuais

| Elemento | De onde vem | No starter |
|---|---|---|
| Ondas / equalizador | o símbolo M são três ondas sonoras | `.eq`: barras-cápsula no degradê que respiram no ritmo |
| Cápsula de palco | o hero do site, recortado em estádio | `.capsule` com arcos concêntricos laranja (a tela do app) |
| Faixa laranja cheia | seção "CONEXÕES REAIS COM QUEM IMPORTA" | slide `.manifesto` |
| Seta em círculo | os botões "↗" do site | `.arrow` |
| Pílula | "Entrar no app", "BAIXE O APP" | `.pill`, `.pill.hot` |
| Card com brilho laranja no pé | cards "Seus favoritos", "Dê o play" | `.ml-card` |
| Ingressos inclinados | "ENSAIO • ARTEFATO • STUDIO SESSIONS" | `.tk` com o nome repetido na borda |
| Rótulo laranja em caixa alta | "DO ARTISTA PARA O FÃ" | `.kicker` |
| Cartão Gold Edition em 3D | `GOLDCARDML.webp` do site | componente `gold-card` (Blender), slide "Colecionável digital" |
| Ingressos embaralhando | os ingressos acima, em movimento | componente `ml-tickets` |
| Onda sonora correndo | os três lóbulos do M | componente `ml-wave` |

Componentes animados: `components/README.md`.

## O que quebra a identidade

Fundo claro; laranja em texto longo; verde Wibx como cor de destaque (Wibx entra só como "Powered by");
ingresso sem rotação ou com cor fora das quatro; título em fonte estreita ou em caixa baixa.

## Telas do app

`assets/app/tela-1..5.webp`: telas reais do app Music Lovers (1 início, 2 interações, 3 carteira, 4 Music Lovers Play, 5 Indica+), recortadas dos prints da App Store (id 6749379861) em 2026-12-07. Partes `ML_APP_1..5`. Para uso no componente `phone` (`templates/viz/README.md`). Quando o app mudar, trocar os prints.
