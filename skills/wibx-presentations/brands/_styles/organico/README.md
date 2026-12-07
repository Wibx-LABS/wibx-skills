# Estilo orgânico: lâmina viva

Origem: `maestro/brand/branding-v2` (Wibx-LABS/maestro, pasta `brand/`), a identidade orgânica proposta em
outubro de 2026. Lá ficam o manual completo (43 páginas), o brandbook em 7 pranchas e o deck comercial do
Maestro v4, que é o exemplo de referência deste estilo. Leia o README de lá antes de um deck grande.

Vale só para `wibx`; outra marca com `/organico` faz o build parar. Deck do Maestro = `wibx/organico` com "Wibx Maestro" escrito no texto (rodapé, capa): o Maestro usa paleta e logo do Manual Wibx e não tem pacote próprio enquanto não houver identidade visual só dele.

## Regras (resumo do branding-v2)

- **Papel** `#f3eee4` no fundo, **tinta** `#070707` em todo texto e traço, verde só no organismo e como
  marca-texto (`.accent`). Proporção: 70 papel, 20 tinta, 10 verde. Verde nunca é texto sobre papel.
- Clash Display 400/500/600; títulos grandes e apertados; rótulo em caixa alta com barra verde.
- **O organismo é conteúdo, não decoração.** Grande, sangra pela borda, abraça os blocos de texto
  (parede), liga ideias (filamento). A célula com núcleo é a marca.
- Espécies por sentido: anéis (tempo, camadas), poros (rede, comunidade), retícula (dado, mídia),
  gel (a marca, o destaque), op-art (ruído, disputa).
- Acabamento de prancha impressa: halo, retícula, grão e marcas de corte (`.bio-marks`).
- Quebra a identidade: objeto 3D girando, células pequenas espalhadas sem relação com o texto, texto verde
  sobre papel, foto de banco com ícones, degradê lavando o fundo, logo todo verde.

## Como funciona aqui

- `bio.js` (parte `BIO_JS`): o shader `window.bio` do deck do Maestro com quatro lâminas genéricas
  (`capa`, `tres`, `destaque`, `fecho`) que casam com o layout do `deck.src.html` deste estilo.
- Cada slide: `data-bio="<lâmina>"` + `<div class="bio" aria-hidden="true" data-qa-ignore></div>`.
- `bio/*.jpg` (partes `BIO_*`): pose parada de cada lâmina, para o PDF (sem WebGL) e o reduced-motion.
  Gravadas com `scripts/bake_bio.mjs`.

## Layout novo

1. Copie `bio.js` para o projeto e ajuste `PLATES` (paredes com as mesmas medidas dos blocos de texto).
2. No `parts.py` do projeto: `PARTS = {"BIO_JS": Path("bio.js").read_text(), ...}` (o do projeto vence o do estilo).
3. Monte, rode `node <skill>/scripts/bake_bio.mjs <projeto>/deck.html <projeto>/bio`, aponte os `BIO_*`
   do `parts.py` para `raw_data_uri(<projeto>/bio/<lâmina>.jpg)` e monte de novo.

## Decisões em aberto (herdadas do branding-v2)

Verde `#22ff7b` × `#00ff70`; CMYK do papel; sentido das espécies ainda é proposta.
