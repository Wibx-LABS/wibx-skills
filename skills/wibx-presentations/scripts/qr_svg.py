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
import ipaddress
import os
import re
import sys
from urllib.parse import urlsplit


# endereço de túnel ou de teste: muda, vence ou some, e o QR impresso no deck fica morto
TEMPORARY = ("trycloudflare.com", "cfargotunnel.com", "ngrok.io", "ngrok.app", "ngrok.dev", "ngrok-free.app", "ngrok-free.dev", "loca.lt", "localtunnel.me",
             "localhost.run", "lhr.life", "serveo.net", "serveousercontent.com", "devtunnels.ms", "pinggy.link", "pinggy.io", "bore.pub", "tunnelmole.net",
             "zrok.io", "telebit.io", "playit.gg", "nip.io", "sslip.io", "app.github.dev", "gitpod.io")
# nome que só existe dentro de uma rede
INTERNAL = ("local", "localhost", "localdomain", "internal", "intranet", "lan", "home", "corp", "private", "arpa", "test", "example", "invalid", "onion", "ts.net")
DOMAIN = re.compile(r"(?=.{4,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+(?:[a-z]{2,63}|xn--[a-z0-9-]{2,59})")


def check_url(url: str) -> None:
    try:
        u = urlsplit(url)
        host, port = (u.hostname or "").rstrip("."), u.port
    except ValueError:
        raise ValueError("endereço ilegível") from None
    if u.scheme != "https" or not host or u.username is not None or port not in (None, 443) or any(c.isspace() or not c.isprintable() for c in url):
        raise ValueError("o QR do deck precisa de um endereço https completo, sem usuário e sem porta")
    try:
        ipaddress.ip_address(host)
    except ValueError:
        pass
    else:
        raise ValueError("o QR do deck precisa de um nome, não de um número de IP")
    within = lambda names: any(host == n or host.endswith("." + n) for n in names)  # noqa: E731
    if within(TEMPORARY):
        raise ValueError("endereço de túnel temporário: muda a cada início e o QR do deck fica morto")
    # 127.1 e 0x7f.1 também são IP para o navegador, e caem aqui: a última parte tem de ser um domínio
    if within(INTERNAL) or not DOMAIN.fullmatch(host):
        raise ValueError("endereço que o celular do cliente não alcança")


def qr_svg(url: str, title: str) -> str:
    check_url(url)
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
