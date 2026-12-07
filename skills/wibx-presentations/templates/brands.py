"""Pacotes de marca e de estilo (brands/). Lido pelo build.py, qa_static.py e brand_gallery.py.

O deck escolhe a marca no próprio fonte:
    <meta name="apthtml-brand" content="music-lovers">          marca, estilo padrão (escuro)
    <meta name="apthtml-brand" content="wibx/organico">         marca/estilo
Sem a meta, a marca é wibx/escuro (decks antigos continuam iguais).

brands/<marca>/brand.json:
    name            nome para mensagens
    palette         HEX permitidos (D1); palette_from: arquivo de onde ler mais HEX (ex.: o manual)
    fonts           famílias permitidas no texto (D4), a primeira é a de título
    logo            {file, recolor {de: para}, symbol_viewbox}
    styles          estilos permitidos ("escuro" é o padrão)
    parts           {CHAVE: arquivo}: vira %%CHAVE%% no build (texto, ou data URI se for imagem)
    starter         deck.src.html de partida da marca
    diagram_map     mapa de cor da galeria de diagramas (brand_gallery.py)
brands/_styles/<estilo>/style.json: palette, fonts (opcional), brands (marcas que aceitam), parts, starter.
Caminhos dentro do JSON são relativos à pasta do próprio JSON.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
BRANDS = SKILL / "brands"
DEFAULT = "wibx"
META = re.compile(r'<meta name="apthtml-brand" content="([^"]+)"')


def declared(html: str) -> tuple[str, str, bool]:
    """(marca, estilo, veio_da_meta)."""
    m = META.search(html)
    if not m:
        return DEFAULT, "escuro", False
    brand, _, style = m.group(1).partition("/")
    return brand, style or None, True   # sem estilo: o primeiro de "styles" da marca


def _load(path: Path) -> dict:
    if not path.exists():
        raise SystemExit(f"pacote não encontrado: {path.relative_to(SKILL)}")
    data = json.loads(path.read_text())
    data["_dir"] = path.parent
    return data


def resolve(brand: str, style: str | None = None) -> dict:
    """Marca + estilo já combinados: palette, fonts, logo, parts, starter, diagram_map.
    Sem estilo, vale o primeiro de "styles" da marca (Maestro só tem organico)."""
    b = _load(BRANDS / brand / "brand.json")
    style = style or b.get("styles", ["escuro"])[0]
    if style not in b.get("styles", ["escuro"]):
        raise SystemExit(f"estilo '{style}' não vale para a marca '{brand}' (aceita: {', '.join(b.get('styles', ['escuro']))})")
    s = _load(BRANDS / "_styles" / style / "style.json") if style != "escuro" else {"_dir": None}
    if s["_dir"] and brand not in s.get("brands", []):
        raise SystemExit(f"o estilo '{style}' não aceita a marca '{brand}'")

    def paths(pack: dict, key: str) -> dict:
        return {k: pack["_dir"] / v for k, v in pack.get(key, {}).items()}

    pal = {h.lower() for h in b.get("palette", []) + s.get("palette", [])}
    for pack in (b, s):
        if pack.get("palette_from"):
            pal |= {h.lower() for h in re.findall(r"#[0-9a-fA-F]{6}\b", (pack["_dir"] / pack["palette_from"]).read_text())}
    logo = dict(b["logo"], file=b["_dir"] / b["logo"]["file"])
    return {
        "brand": brand, "style": style, "name": b["name"],
        "palette": pal | {"#000000", "#ffffff"},
        "fonts": s.get("fonts") or b["fonts"],
        "logo": logo,
        "parts": {**paths(b, "parts"), **paths(s, "parts")},
        "starter": (s["_dir"] / s["starter"]) if s.get("starter") else b["_dir"] / b["starter"],
        "diagram_map": b["_dir"] / b["diagram_map"],
    }
