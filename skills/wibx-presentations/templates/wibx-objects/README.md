# Objetos Wibx

Peças que dão a cara da Wibx a um deck de qualquer marca: a moeda 3D girando, a moedinha que cai na carteira, a moeda wireframe do divisor de capítulo e o wireframe de qualquer objeto, gerado a partir de um modelo 3D. Sem HEX no CSS: a cor vem da marca do deck.

Origem: decks comerciais do Wibx Creative (dez/2026). A moeda é identidade da própria Wibx, como o logo, e pode ir em repo público. Telas de app, fotos e cases dos decks não entram.

## Partes (o `build.py` só lê esta pasta se o fonte tiver `%%WO_`)

| Parte | O que é | Peso |
|---|---|---|
| `%%WO_CSS%%` | estilos de todas as peças, no `<style>` | 3 KB |
| `%%WO_JS%%` | gira os wireframes; num `<script>` antes do controller | 4 KB |
| `%%WO_COIN%%` | moeda 3D girando, WebP animado 460×460, 100 quadros | 2,0 MB |
| `%%WO_COIN_STILL%%` | quadro parado da moeda (PDF, reduced-motion) | 30 KB |
| `%%WO_COIN_MINI%%` | moedinha 132×132 animada, para cair na carteira | 300 KB |
| `%%WO_COIN_WIRE%%` | moeda wireframe verde original (1300×694), só para deck Wibx | 235 KB |
| `%%WO_WIRE_<NOME>%%` + `%%WO_WIRE_<NOME>_JSON%%` | wireframe gerado (`wire/<nome>.svg` e `.json`) | 5 a 75 KB |

Os WebP entram com `raw_data_uri` (os bytes como estão). Nunca reprocessar com PIL: achata a animação (lições E11).

## Uso

Moeda 3D (o parado vem antes do animado; o CSS troca só com `.slide.active` e movimento liberado):

```html
<div class="wo-coin" style="--wo-size: 560px" role="img" aria-label="Moeda Wibx girando" data-qa-ignore>
  <img class="wo-still" src="%%WO_COIN_STILL%%" alt=""><img class="wo-anim" src="%%WO_COIN%%" alt="">
</div>
```

Moeda que cai na carteira e solta o selo de ganho. Para casar com o toque guiado de `templates/motion/`, ponha o `--wo-delay` igual ao tempo do toque:

```html
<div class="wo-drop" style="--wo-delay: 0.8s" data-qa-ignore>
  <img src="%%WO_COIN_MINI%%" alt=""><span class="wo-gain">+120 WBX</span>
</div>
```

Wireframe girando (o SVG é o quadro parado; o canvas só roda no slide ativo e para ao sair):

```html
<div class="wo-wire" data-spin="14" style="--wo-size: 420px">
  %%WO_WIRE_PHONE%%<script type="application/json">%%WO_WIRE_PHONE_JSON%%</script>
</div>
```

Sem o `<script type="application/json">`, o wireframe fica parado (só o SVG).

## Cor

- `--wo-accent`: traço e brilho. Sem ele, usa `--green` da marca (verde Wibx, `#4af82c` no BoostZone, lima no Bora).
- `--wf-fill`: o preenchimento que esconde as linhas de trás. Padrão `--slide-bg`; em fundo diferente, ponha a cor do fundo.
- `--wf-stroke`: espessura do traço no canvas (padrão 1.4).
- `--wo-ink`: cor do texto do selo `.wo-gain`.

`%%WO_COIN_WIRE%%` é imagem, então fica verde Wibx. Em outra marca use `%%WO_WIRE_COIN%%`, que pega a cor da marca.

## Wireframe de qualquer objeto

```bash
# na pasta da skill, no Mac
python3 scripts/wireframe.py --shape phone --title "Celular" -o templates/wibx-objects/wire/phone.svg --json templates/wibx-objects/wire/phone.json
python3 scripts/wireframe.py modelo.glb --title "Tênis" -o tenis.svg --json tenis.json   # também OBJ e STL (--z-up para STL de CAD)
```

Modelo pesado: `--simplify 150` (o script avisa acima de 20 mil faces). Formas prontas: `coin`, `globe`, `phone`, `card`. Para outro objeto, use um modelo CC0 (Poly Haven, Kenney, Quaternius) e registre a fonte e a licença ao lado do arquivo. Receita completa e regras: lições C6. Arquivo gerado no projeto vira parte do projeto (`parts.py`); na pasta `wire/` daqui, vira `%%WO_WIRE_<NOME>%%` para todos os decks.

## Exemplo

`examples/objetos-wibx.src.html`: capa com a moeda 3D, divisor com a moeda wireframe, ganho na carteira, os 4 wireframes girando e fechamento. Passa em `qa_static.py`, `qa_headless.mjs` e `test_edits.mjs`.
