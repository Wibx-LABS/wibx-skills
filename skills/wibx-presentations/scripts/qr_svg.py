#!/usr/bin/env python3
"""QR de um endereço, como SVG para pôr dentro do deck (arquivo único, sem CDN).

No parts.py do projeto, com o endereço fora do git:

    import os
    from qr_svg import qr_svg
    PARTS = {"MOCKUP_QR": qr_svg(os.environ["MOCKUP_URL"], "Abrir o app no celular")}

e %%MOCKUP_QR%% no slide (templates/qr-slide.html). Ou direto: MOCKUP_URL=https://... python3 qr_svg.py > qr.svg

O código sai escuro sobre branco, com a margem que a câmera precisa: fundo do slide e cor da marca não entram nele.
O tamanho é do CSS do slide; num palco de 1920x1080, use pelo menos 420 px.
Precisa do segno (Python puro): ~/.venvs/apthtml/bin/pip install segno
"""
import html
import os
import sys
from urllib.parse import urlsplit


def qr_svg(url: str, title: str) -> str:
    u = urlsplit(url)
    if u.scheme != "https" or not u.hostname or u.username or any(c.isspace() for c in url):
        raise ValueError("o QR do deck precisa de um endereço https completo")
    if u.hostname.endswith(".trycloudflare.com"):
        raise ValueError("endereço de túnel temporário: muda a cada início e o QR do deck fica morto")
    if u.hostname == "localhost" or u.hostname.endswith((".local", ".ts.net")) or u.hostname.replace(".", "").isdigit():
        raise ValueError("endereço que o celular do cliente não alcança")
    import segno

    rows = [bytes(r) for r in segno.make(url, error="m", micro=False).matrix_iter(border=4)]
    path = "".join(f"M{x} {y}h1v1h-1z" for y, row in enumerate(rows) for x, dark in enumerate(row) if dark)
    n, t = len(rows), html.escape(title)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" class="qr" role="img" aria-labelledby="qr-title qr-desc" viewBox="0 0 {n} {n}" shape-rendering="crispEdges">'
            f'<title id="qr-title">{t}</title><desc id="qr-desc">Código QR: aponte a câmera do celular.</desc>'
            f'<rect width="{n}" height="{n}" fill="#fff"/><path d="{path}" fill="#000"/></svg>')


if __name__ == "__main__":
    try:
        print(qr_svg(os.environ.get("MOCKUP_URL", ""), "Abrir no celular"))
    except ValueError as e:
        sys.exit(str(e))
