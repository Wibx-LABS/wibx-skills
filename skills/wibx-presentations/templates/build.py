#!/usr/bin/env python3
"""Monta o deck final (arquivo único) a partir de <projeto>/deck.src.html.

Uso:
    python3 build.py <projeto> [saida.html]      # saída padrão: <projeto>/deck.html

Substitui no fonte:
  %%STAGE_CSS%%       templates/stage.css (palco 1920x1080, print, reduced-motion)
  %%CONTROLLER_JS%%   templates/controller.js (navegação, GSAP, modo edição)
  %%VIZ_CSS%%, %%VIZ_JS%%  templates/viz/ (componentes de dados: KPIs, gráfico, ranking, funil, roadmap, celular)
  %%MOTION_CSS%%, %%MOTION_JS%%  templates/motion/ (tour de celulares, toque guiado, tela que rola, divisor)
  %%WO_...%%          templates/wibx-objects/ (moeda 3D, moeda que cai, wireframes); ver o README da pasta
  %%LOGO%%            logo da marca do deck (brands/<marca>/brand.json; Wibx: logo oficial "wibx COMPANY"
                      de wibx-brand/assets/manual/logo-light.svg, cores trocadas para #22ff7b / #070707)
  %%SYMBOL%%          mesmo SVG recortado só no símbolo (symbol_viewbox do brand.json)
  %%<PARTE>%%         partes do pacote de marca e de estilo (brand.json/style.json "parts")
  %%<NOME>%%          qualquer chave de PARTS em <projeto>/parts.py (opcional), p.ex. SVG gerado
                      por diagrams.py ou imagem com alfa via alpha_circle_webp()
                      ou WebP/GIF animado com os bytes originais via raw_data_uri()
Marca: <meta name="apthtml-brand" content="marca[/estilo]"> no fonte; sem ela, wibx/escuro (ver brands.py).
Numera <span class="pg">NN</span> com o índice real do slide (lições E4) e falha se sobrar placeholder.
Fontes vêm de CDN (link no deck.src.html); nada de woff2 embutido.
"""
from __future__ import annotations  # `str | None` roda no Python 3.9 do macOS (/usr/bin/python3)

import base64
import importlib.util
import re
import sys
from pathlib import Path

TEMPLATES = Path(__file__).resolve().parent
SKILL = TEMPLATES.parent
sys.path.insert(0, str(TEMPLATES))
import brands  # noqa: E402  (pacotes de marca em brands/)


def logo_svg(logo: dict, viewbox: str | None = None) -> str:
    svg = Path(logo["file"]).read_text()
    svg = re.sub(r"<\?xml[^>]*\?>\s*", "", svg)
    refs = set(re.findall(r'url\(#([\w-]+)\)|href="#([\w-]+)"', svg))
    refs = {a or b for a, b in refs}  # id usado por gradiente/clip fica (renomeado por cópia em unique_ids)
    svg = re.sub(r'\s(id|data-name)="([^"]*)"', lambda m: m.group(0) if m.group(2) in refs else "", svg)
    for src, dst in logo.get("recolor", {}).items():
        svg = svg.replace(src, dst)
    if viewbox:
        svg = re.sub(r'viewBox="[^"]*"', f'viewBox="{viewbox}"', svg, count=1)
    # tamanho vem do CSS: width/height fixos no <svg> raiz mostram o lockup inteiro em volta do recorte do símbolo
    svg = re.sub(r"<svg\b[^>]*>", lambda m: re.sub(r'\s(width|height)="[^"]*"', "", m.group(0)), svg, count=1)
    return svg.replace("<svg ", '<svg aria-hidden="true" ', 1)


def unique_ids(html: str, svg: str, key: str) -> str:
    """Troca cada %%KEY%% por uma cópia do SVG com ids próprios (logo na capa e no fecho não duplica id)."""
    ids = re.findall(r'\sid="([\w-]+)"', svg)
    if not ids:
        return html.replace(f"%%{key}%%", svg)
    n = iter(range(1, 10**6))

    def copy(_: re.Match) -> str:
        k, out = next(n), svg
        for i in ids:
            out = re.sub(rf'(id="|url\(#|href="#){re.escape(i)}\b', rf"\g<1>{i}-{key.lower()}{k}", out)
        return out
    return re.sub(f"%%{key}%%", copy, html)


def brand_parts(files: dict) -> dict:
    """Partes do pacote de marca/estilo: imagem vira data URI, o resto entra como texto.
    SVG entra inline (herda currentColor e CSS do deck); só *.img.svg vira data URI para <img>, o que
    isola as cores de um selo de terceiro (ex.: "Powered by Wibx" num deck BoostZone) do D1."""
    def image(p: Path) -> bool:
        return p.suffix.lower() in MIME and (p.suffix.lower() != ".svg" or p.name.endswith(".img.svg"))
    return {k: raw_data_uri(p) if image(p) else p.read_text() for k, p in files.items()}


def alpha_circle_webp(path: Path, threshold: int = 14) -> str:
    """Objeto circular recortável (moeda, selo) em JPG com fundo preto -> WebP com alfa, base64.
    Detecta a borda por luminância e aplica máscara circular com supersampling (lições C2). Requer Pillow."""
    import io

    from PIL import Image, ImageDraw

    im = Image.open(path).convert("RGB")
    px = im.convert("L").load()
    w, h = im.size
    xs = [x for x in range(w) if any(px[x, y] > threshold for y in range(0, h, 2))]
    ys = [y for y in range(h) if any(px[x, y] > threshold for x in range(0, w, 2))]
    cx, cy = (xs[0] + xs[-1]) / 2, (ys[0] + ys[-1]) / 2
    r = ((xs[-1] - xs[0]) + (ys[-1] - ys[0])) / 4 - 1
    s = 4
    mask = Image.new("L", (w * s, h * s), 0)
    ImageDraw.Draw(mask).ellipse([(cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s], fill=255)
    im.putalpha(mask.resize((w, h), Image.LANCZOS))
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=86, method=6)
    return base64.b64encode(buf.getvalue()).decode()


MIME = {".webp": "image/webp", ".gif": "image/gif", ".png": "image/png", ".jpg": "image/jpeg", ".svg": "image/svg+xml"}


def raw_data_uri(path: Path) -> str:
    """Data URI com os BYTES originais do arquivo (WebP, GIF, PNG, JPG ou SVG, animado ou não). Sem Pillow.
    Embutir os bytes sem reprocessar: PIL achata a animação (lição E11). Outra extensão: ValueError."""
    ext = path.suffix.lower()
    if ext not in MIME:
        raise ValueError(f"raw_data_uri: extensão não suportada: {ext or '(sem extensão)'}")
    return f"data:{MIME[ext]};base64," + base64.b64encode(path.read_bytes()).decode()


def wibx_objects(html: str) -> dict:
    """Partes de templates/wibx-objects/, lidas só se o deck pede (%%WO_...%%): sem pedido, nada muda.

    WO_CSS, WO_JS, WO_COIN, WO_COIN_STILL, WO_COIN_MINI, WO_COIN_WIRE (data URI) e, para cada
    wire/<nome>.svg gerado pelo scripts/wireframe.py, WO_WIRE_<NOME> (SVG inline) e WO_WIRE_<NOME>_JSON.
    """
    if "%%WO_" not in html:
        return {}
    d = TEMPLATES / "wibx-objects"
    out = {"WO_CSS": (d / "wibx-objects.css").read_text(), "WO_JS": (d / "wireframe.js").read_text()}
    for key, name in (("WO_COIN", "coin-3d.webp"), ("WO_COIN_STILL", "coin-3d-still.webp"),
                      ("WO_COIN_MINI", "coin-mini.webp"), ("WO_COIN_WIRE", "coin-wire.webp")):
        if f"%%{key}%%" in html:
            out[key] = raw_data_uri(d / "assets" / name)
    for svg in sorted((d / "wire").glob("*.svg")):
        k = "WO_WIRE_" + svg.stem.upper().replace("-", "_")
        out[k] = svg.read_text()
        out[k + "_JSON"] = svg.with_suffix(".json").read_text()
    return out


def project_parts(root: Path) -> dict:
    f = root / "parts.py"
    if not f.exists():
        return {}
    sys.path[:0] = [str(TEMPLATES), str(root)]  # parts.py pode importar diagrams / build
    spec = importlib.util.spec_from_file_location("parts", f)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.PARTS


def main() -> int:
    if len(sys.argv) not in (2, 3):
        print(__doc__)
        return 2
    root = Path(sys.argv[1]).resolve()
    out = Path(sys.argv[2]) if len(sys.argv) == 3 else root / "deck.html"
    html = (root / "deck.src.html").read_text()
    name, style, explicit = brands.declared(html)
    b = brands.resolve(name, style)
    if explicit:  # o qa_browser.js lê as fontes da marca daqui (D4)
        html = brands.META.sub(lambda m: m.group(0) + f'>\n<meta name="apthtml-fonts" content="{"|".join(b["fonts"])}"', html, count=1)
    logo, symbol = logo_svg(b["logo"]), logo_svg(b["logo"], b["logo"]["symbol_viewbox"])
    html = unique_ids(unique_ids(html, logo, "LOGO"), symbol, "SYMBOL")
    parts = {
        "STAGE_CSS": (TEMPLATES / "stage.css").read_text(),
        "CONTROLLER_JS": (TEMPLATES / "controller.js").read_text(),
        "VIZ_CSS": (TEMPLATES / "viz" / "viz.css").read_text(),
        "VIZ_JS": (TEMPLATES / "viz" / "viz.js").read_text(),
        "MOTION_CSS": (TEMPLATES / "motion" / "motion.css").read_text(),
        "MOTION_JS": (TEMPLATES / "motion" / "motion.js").read_text(),
        **brand_parts(b["parts"]),
        **project_parts(root),
    }
    parts.update(wibx_objects(html))
    for k, v in parts.items():
        html = html.replace(f"%%{k}%%", v)

    # <span class="pg"> recebe o número real do slide em que está (capa sem rodapé não desloca a conta)
    chunks = re.split(r'(?=<section class="slide[\s"])', html)
    html = chunks[0] + "".join(
        re.sub(r'<span class="pg">\d+</span>', f'<span class="pg">{n:02d}</span>', c) for n, c in enumerate(chunks[1:], 1)
    )

    left = set(re.findall(r"%%[A-Z_0-9]+%%", html))
    if left:
        print(f"placeholders sem valor: {sorted(left)}")
        return 1
    out.write_text(html)
    print(f"{out}: {out.stat().st_size / 1024:.0f} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
