# Componentes animados Music Lovers

Prontos no starter `../deck.src.html`. Para usar num deck: copie o `<section>` e o CSS do componente do
starter; as partes (`%%ML_...%%`) vêm do `brand.json` sozinhas.

| Componente | Slide do starter | Como anima | Parte |
|---|---|---|---|
| Cartão Gold Edition | "Colecionável digital" | render 3D do Blender em WebP com laço (4 s, 2 MB); pose parada no PDF | `%%ML_GOLD_CARD%%`, `%%ML_GOLD_CARD_STILL%%` |
| Ingressos embaralhando | "Experiências" (`data-hook="ml-tickets"`) | GSAP: pilha no centro, distribui como cartas, flutua; nome corre na borda | `%%ML_MOTION_JS%%` |
| Onda sonora | "Do artista para o fã" (`data-hook="ml-wave"`) | GSAP: três sinais com os lóbulos do M correndo pela tela | `%%ML_MOTION_JS%%` |

- **`motion.js`:** os hooks entram num `<script>` antes do script do controller (o starter já faz isso).
  Sem GSAP (PDF, reduced-motion) vale o HTML estático: ingressos no lugar e a onda no quadro t=0.
- **Ingressos:** posição final e inclinação ficam no `style` de cada `.tk` (`left`, `top`, `--r`). O hook
  parte delas, então mover ou girar um ingresso é só editar o `style`. Borda: o mesmo nome 12 vezes dentro do `<span>`.
- **Onda:** o `d` dos três `<path>` no HTML é o quadro parado. Mudou a fórmula em `motion.js`? Gere de novo com
  `node -e "global.window={};eval(require('fs').readFileSync('motion.js','utf8'));console.log(window.mlWavePath(0,0))"` (camadas 0, 1 e 2).

## Cartão Gold Edition (`gold-card/`)

A cena é montada do zero em `build.py`: o símbolo M vem do logo oficial (`../assets/logo.svg`) e o texto
usa Unbounded 800 (OFL, no lugar da Telgra). A referência visual é o `GOLDCARDML.webp` do musiclovers.app.
O `.blend` não fica no git porque o `make.sh` o gera de novo.

```bash
# no Mac, com blender e webp do Homebrew (brew install blender webp); ~1 min
brands/music-lovers/components/gold-card/make.sh ~/.hermes/cache/scratch/gold-card
# confira e copie gold-card.webp e gold-card-still.webp para gold-card/
```

Para mexer no visual, abra o `gold-card.blend` gerado no Blender. O que vale levar para o próximo render
precisa voltar para o `build.py`: material (`GOLD`, `INK`, `WEAVE`), luz (`chave`, `recorte`, `topo`,
`rebatedor`) e movimento (balanço de ±32° em Y, laço de 120 quadros).
Antes de trocar o WebP, revise a folha de contato sobre fundo de cor: borda, alfa e brilho estourado
(lições H9).
