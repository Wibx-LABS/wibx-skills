#!/bin/bash
# Monta o selo de missão Bora: cena no Blender, laço de 120 quadros, WebP animado + pose parada.
# Uso: make.sh <pasta_saida>   (precisa de blender e img2webp/cwebp no PATH: brew install blender webp)
# Grava em <pasta_saida>: seal.blend, seal.webp (laço) e seal-still.webp (PDF).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$(mkdir -p "$1" && cd "$1" && pwd)"
rm -rf "$OUT/frames" && mkdir "$OUT/frames"
blender -b --factory-startup --python "$HERE/build.py" -- --logo "$HERE/../../assets/logo.svg" \
  --blend "$OUT/seal.blend" --still "$OUT/still.png" --frames "$OUT/frames" --size 480 | grep -c RENDER
img2webp -loop 0 -mixed -q 72 -m 4 -d 33 "$OUT"/frames/f_*.png -o "$OUT/seal.webp"
cwebp -quiet -q 82 -alpha_q 90 "$OUT/still.png" -o "$OUT/seal-still.webp"
ls -lh "$OUT"/seal*.webp
