#!/bin/bash
# Monta o cartão Gold Edition: cena no Blender, laço de 120 quadros, WebP animado + pose parada.
# Uso: make.sh <pasta_saida>   (precisa de blender e img2webp/cwebp no PATH: brew install blender webp)
# Grava em <pasta_saida>: gold-card.blend, gold-card.webp (laço, ~2 MB), gold-card-still.webp (PDF).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$(mkdir -p "$1" && cd "$1" && pwd)"
FONT="$OUT/unbounded-800.woff"
# Unbounded 800 (OFL), versão fixa do Fontsource
[ -f "$FONT" ] || curl -sfL -o "$FONT" https://cdn.jsdelivr.net/npm/@fontsource/unbounded@5.1.0/files/unbounded-latin-800-normal.woff
rm -rf "$OUT/frames" && mkdir "$OUT/frames"
blender -b --factory-startup --python "$HERE/build.py" -- --logo "$HERE/../../assets/logo.svg" --font "$FONT" \
  --blend "$OUT/gold-card.blend" --still "$OUT/still.png" --frames "$OUT/frames" --size 480 | grep -c RENDER
# -m 4: -m 6 leva minutos e não ganha peso que se veja
img2webp -loop 0 -mixed -q 72 -m 4 -d 33 "$OUT"/frames/f_*.png -o "$OUT/gold-card.webp"
cwebp -quiet -q 82 -alpha_q 90 "$OUT/still.png" -o "$OUT/gold-card-still.webp"
ls -lh "$OUT"/gold-card*.webp
