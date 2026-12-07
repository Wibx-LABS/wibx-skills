# Componentes de dados (viz)

Componentes que leem os números de um bloco JSON e desenham o slide com as cores da marca. Servem para report de performance, pitch, dados e documentação, em qualquer marca.

| `data-viz` | O que mostra | Movimento na entrada |
|---|---|---|
| `kpis` | 3 a 4 cards: número, variação com seta, tendência, meta ou contexto | número conta, tendência se desenha, variação aparece |
| `chart` | barras e/ou linhas, meta tracejada, notas; `class="vz-eq"` = barras-cápsula em degradê | barras sobem da mais antiga à mais nova, linha depois, meta e notas por último |
| `race` | ranking por período (quem subiu, quem caiu) | linhas trocam de lugar período a período |
| `funnel` | etapas, taxa de passagem entre elas, maior queda marcada | barras abrem em sequência, números contam |
| `roadmap` | linha do tempo com marcos, "hoje", feito e próximo | progresso até hoje, marcos entram, "hoje" pulsa |
| `phone` | celular com telas do app trocando (HTML livre ou prints) | troca de tela a cada `data-interval` s |

Ritmo: ease-out, sem quique, ~4 s por slide. Sem GSAP, com reduced-motion e no PDF fica o quadro final (os componentes já desenham o resultado ao carregar).

## Como usar

1. No `<style>` do fonte: `%%VIZ_CSS%%` e as variáveis da marca (ver abaixo).
2. Num `<script>` ANTES do `<script>` do `%%CONTROLLER_JS%%`: `%%VIZ_JS%%`.
3. No `<section>`: `data-hook="viz"`. Elemento de componente não leva `data-r`.
4. O componente é um `div` com `data-viz` e tamanho dado pelo slide (posição, `height`); os dados vão num `<script type="application/json">` dentro dele.

```html
<section class="slide" data-hook="viz">
  <div class="area vz-kpis" data-viz="kpis" style="top: 400px; height: 430px">
    <script type="application/json">{"vs": "vs out", "source": "Fonte: CRM · nov 2026", "items": [
      {"label": "Fãs ativos", "value": 48210, "prev": 41870, "spark": [29800, 35400, 41870, 48210]},
      {"label": "Churn mensal", "value": 3.1, "prev": 3.8, "fmt": "pct", "good": "down", "ctx": "Menor taxa desde o lançamento"}
    ]}</script>
  </div>
</section>
```

## Variáveis da marca

```css
:root {
  --viz-fg; --viz-muted; --viz-bg; --viz-card; --viz-surface; --viz-line;
  --viz-accent; --viz-accent-2;   /* destaque e segunda cor do degradê */
  --viz-up; --viz-down;           /* variação boa e ruim */
  --viz-display; --viz-body; --viz-radius;
}
```

Use só cores da paleta da marca (o `qa_static.py` acusa D1). Os exemplos têm os dois conjuntos prontos.

## Campos

- Formatos de número (`fmt`, `axisFmt`): `int`, `dec1`, `pct`, `brl`, `compact` (mil, mi). Separadores pt-BR.
- `source`: linha de fonte e data embaixo do componente. Número sem fonte não entra em deck (lições D7).
- `kpis`: `vs`, `items[]` com `label`, `value`, `prev`, `fmt`, `good` (`up` | `down`: o sentido bom; churn caindo é verde), `spark[]`, `ctx` ou `target`.
- `chart`: `labels[]`, `series[]` com `name`, `values[]`, `kind` (`bar` | `line`), `fmt`, `axisFmt`, `goal`, `goalLabel`, `notes[]` com `at` (índice), `text`, `series`.
- `race`: `periods[]`, `items[]` com `name`, `values[]` (um por período), `highlight`, `fmt`.
- `funnel`: `stages[]` com `label`, `value`; `fmt`.
- `roadmap`: `start`, `end` (`AAAA-MM`), `today` (`AAAA-MM-DD`), `items[]` com `date`, `title`, `text`.
- `phone`: sem JSON. Filhos `.vz-screen` com HTML livre; para prints use `class="vz-phone vz-shots"` e `<div class="vz-screen vz-shot"><img src="%%PARTE%%"></div>`.

## Exemplos (dados fictícios)

- `examples/report-music-lovers.src.html`: report mensal com os 6 componentes; o celular usa as telas reais do app (`brands/music-lovers/assets/app/`, prints da App Store).
- `examples/report-wibx.src.html`: report trimestral Wibx (KPIs, gráfico barras + linha, funil, roadmap).

Para testar: copie o exemplo para `<projeto>/deck.src.html` e rode `build.py <projeto>` e o QA normal.

## Limites conhecidos

- `race` com mais de 8 itens fica apertado; corte o ranking.
- `chart` com mais de 12 rótulos: rótulos do eixo começam a encostar.
- A capa do starter Wibx (`templates/deck.src.html`) já falha no QA de navegador ("`.title` estoura na vertical") no `main`; não é dos componentes.
