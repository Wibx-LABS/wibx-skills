#!/usr/bin/env python3
"""Cópia "só apresentação" de um deck pronto (lições E26): sem o modo edição.

Uso: python3 strip_editor.py <deck>.html [saida.html]
Sem saída: grava "<deck> (apresentacao).html" ao lado. O original não muda.

Tira o botão e o canto do modo edição (o controller.js vê que faltam e não liga a edição) e o lixo de
extensão do navegador que entra quando alguém salva o HTML pelo navegador (lições E20). Mantém palco,
navegação e animações. Origem: scripts/strip_editor.py do CreativeCode V5 (Matheus DOMM), adaptado
à marcação do APTHTML.
"""
import re
import sys
from pathlib import Path

CUTS = (
    r'<button[^>]*\bid="editToggle"[^>]*>.*?</button>',
    r'<div[^>]*\bid="editHotzone"[^>]*>\s*</div>',
    r'<script src="chrome-extension://[^"]*"></script>',
    r'<style id="stndz-[^"]*">.*?</style>',
)
# rede de segurança se o HTML vier com outra marcação
HIDE = '<style>.edit-toggle,.edit-hotzone,#editToggle,#editHotzone{display:none!important}</style>'
LEFTOVERS = ('id="editToggle"', 'id="editHotzone"')


def strip(html: str) -> tuple[str, int]:
    total = 0
    for pat in CUTS:
        html, n = re.subn(pat, "", html, flags=re.S)
        total += n
    html = html.replace("</head>", HIDE + "</head>", 1)
    return html, total


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    src = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else src.with_name(f"{src.stem} (apresentacao).html")
    if out.resolve() == src.resolve():
        sys.exit("A saída não pode sobrescrever o original.")
    html, n = strip(src.read_text(encoding="utf-8"))
    left = [w for w in LEFTOVERS if w in html]
    if left:
        sys.exit(f"Ainda sobrou ferramenta de edição: {left}. Nada gravado.")
    out.write_text(html, encoding="utf-8")
    print(f"{n} blocos removidos -> {out}")


if __name__ == "__main__":
    main()
