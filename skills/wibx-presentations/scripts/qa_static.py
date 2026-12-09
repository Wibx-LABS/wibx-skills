#!/usr/bin/env python3
"""QA estático do deck final (arquivo único).

Uso:
    python3 qa_static.py deck.html [--no-palette]
    python3 qa_static.py --selftest

Checa (ver references/licoes.md):
  D2  travessões (— e –) no texto visível
  E*  placeholders %%X%% que sobraram do build
  A5  ids duplicados
  D1  HEX fora da paleta da marca do deck (brands/<marca>/brand.json; sem meta, Manual Wibx)
  A4  contrato de acessibilidade dos SVGs de diagrama (role=img)
  B5  colisão de classe CSS (mesma classe como regra solta em 2+ lugares)
  C3  elemento controlado por hook de animação que também tem data-r
  E24 data-hook="x" no slide sem window.deckHooks.x definido no deck
  E20 HTML salvo do navegador (saved from url, CSS de extensão stndz-)
  E21 revelação longa: data-step x maior data-seq acima de 8 s
  E23 role="button" sem nenhum manipulador de clique no deck (checagem do arquivo inteiro: não pega
      o botão sem clique num deck que tem outro clique ligado)
  E17 texto com degradê (background-clip: text) sem cor sólida no @media print (Preview do Mac vira bloco)
  E27 <mask> de SVG com degradê (Preview do Mac ignora a máscara no PDF)
  S1  dado interno no arquivo distribuído: UUID, URL de painel/API interna, SQL, token (report de perfil: só com --report)
Sai com código 1 se houver falha.
"""
import argparse
import collections
import re
import sys
from pathlib import Path


def visible_text(html: str) -> str:
    html = re.sub(r"<(style|script)\b.*?</\1>", " ", html, flags=re.S | re.I)
    html = re.sub(r"<!--.*?-->", " ", html, flags=re.S)
    html = re.sub(r"<title\b.*?</title>", " ", html, flags=re.S)  # <title> de SVG é texto real também
    return re.sub(r"<[^>]+>", " ", html)


def strip_at_blocks(css: str) -> str:
    """Remove blocos @media/@keyframes/@font-face/@supports inteiros (com chaves aninhadas)."""
    out, i = [], 0
    while True:
        m = re.search(r"@(media|keyframes|font-face|supports)\b[^{]*\{", css[i:])
        if not m:
            out.append(css[i:])
            return "".join(out)
        out.append(css[i:i + m.start()])
        j, depth = i + m.end(), 1
        while j < len(css) and depth:
            depth += {"{": 1, "}": -1}.get(css[j], 0)
            j += 1
        i = j


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "templates"))
import brands  # noqa: E402  (paleta da marca declarada no deck; sem meta = Manual Wibx)


def brand_palette(src: str) -> tuple[str, set[str]]:
    b = brands.resolve(*brands.declared(src)[:2])
    return b["name"], b["palette"]


def print_blocks(css: str) -> str:
    """Conteúdo de todos os blocos @media print (chaves aninhadas)."""
    out = []
    for m in re.finditer(r"@media\s+print\b[^{]*\{", css):
        i, depth = m.end(), 1
        while i < len(css) and depth:
            depth += {"{": 1, "}": -1}.get(css[i], 0)
            i += 1
        out.append(css[m.end(): i - 1])
    return "\n".join(out)


def check(src: str, palette: bool) -> list[str]:
    fails: list[str] = []

    text = visible_text(src)
    for m in re.finditer(r"[—–]", text):
        ctx = text[max(0, m.start() - 30): m.end() + 30].replace("\n", " ")
        fails.append(f"[D2] travessão no texto: ...{ctx.strip()}...")

    for ph in sorted(set(re.findall(r"%%[A-Z0-9_]+%%", src))):
        fails.append(f"[E] placeholder não substituído: {ph}")

    ids = re.findall(r'\sid="([^"]+)"', src)
    for k, v in collections.Counter(ids).items():
        if v > 1:
            fails.append(f"[A5] id duplicado ({v}x): {k}")

    if palette:
        bname, pal = brand_palette(src)
        no_data = re.sub(r"data:[^\"')]+", "", src)
        used = collections.Counter(h.lower() for h in re.findall(r"#[0-9a-fA-F]{6}\b", no_data))
        for h, n in used.items():
            if h not in pal:
                fails.append(f"[D1] cor fora da paleta {bname}: {h} ({n}x)")

    for m in re.finditer(r"<svg\b[^>]*role=\"img\"[^>]*>(.*?)</svg>", src, flags=re.S):
        tag = src[m.start(): src.index(">", m.start()) + 1]
        body = m.group(1).lstrip()
        lab = re.search(r'aria-labelledby="(\S+) (\S+)"', tag)
        if not lab:
            fails.append(f"[A4] SVG sem aria-labelledby title+desc: {tag[:80]}")
            continue
        t, d = lab.groups()
        if not body.startswith(f'<title id="{t}"'):
            fails.append(f"[A4] <title id={t}> não é o primeiro filho")
        if f'<desc id="{d}">' not in body:
            fails.append(f"[A4] <desc id={d}> ausente")
        if t in ("title", "desc") or d in ("title", "desc"):
            fails.append(f"[A4] ids de title/desc sem prefixo: {t}, {d}")

    # B5: colisão de classe CSS (a mesma classe simples definida como regra solta em 2+ lugares).
    page = re.sub(r"<svg\b.*?</svg>", "", src, flags=re.S)  # <style> dentro de SVG (logos) é escopo do SVG
    css = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", page, flags=re.S))
    css = strip_at_blocks(css)  # @media/@keyframes/@font-face redefinem de propósito
    framework = {"slide", "deck-stage", "deck-viewport", "deck-controls"}  # viewport-base + extensões intencionais
    solo = collections.Counter(re.findall(r"(?:^|\})\s*\.([a-zA-Z][\w-]*)\s*\{", css, flags=re.M))
    for cls, n in solo.items():
        if n > 1 and cls not in framework:
            fails.append(f"[B5] classe .{cls} definida {n}x como regra solta: colisão entre componentes; prefixe (ex.: .{cls} -> .componente-{cls})")

    # C3: elemento controlado por hook não pode ter data-r (dois donos: o reveal padrão o mostra antes da hora)
    for hm in re.finditer(r"deckHooks\.(\w+)\s*=\s*\(.*?\n\};", src, flags=re.S):
        name, body = hm.group(1), hm.group(0)
        # dono = elemento guardado em variável E usado como alvo de animação (g/tl .set/.to/.fromTo)
        var_cls = dict(re.findall(r"const (\w+) = slide\.querySelector\('\.([\w-]+)'\)", body))
        targets = set(re.findall(r"\b(?:g|tl)\.(?:set|to|fromTo)\((\w+)\s*,", body))
        classes = {var_cls[v] for v in targets if v in var_cls}
        sec = re.search(rf'<section\b[^>]*data-hook="{name}".*?</section>', src, flags=re.S)
        if not sec:
            continue
        for tag in re.findall(r"<[a-z]+\b[^>]*\bdata-r\b[^>]*>", sec.group(0)):
            cls = re.search(r'class="([^"]+)"', tag)
            owned = classes & set(cls.group(1).split()) if cls else set()
            if owned:
                fails.append(f"[C3] .{sorted(owned)[0]} é controlado pelo hook \"{name}\" e também tem data-r: remova o data-r")

    # A7: pacotes de dados. Legado (translateX / class="packet") é proibido; caminho parcial também.
    if re.search(r'class="packet"|@keyframes packet|translateX\(var\(--d', src):
        fails.append("[A7] pacote legado (class=\"packet\"/translateX): use data-packet no conector")
    for n_svg, m in enumerate(re.finditer(r"<svg\b.*?</svg>", src, flags=re.S), 1):
        conns = re.findall(r"<(?:path|line|polyline)\b[^>]*\bclass=\"[^\"]*\bdraw\b[^\"]*\"[^>]*>", m.group(0))
        by_stroke: dict[str, list[bool]] = collections.defaultdict(list)
        for c in conns:
            st = re.search(r'stroke="([^"]+)"', c)
            by_stroke[st.group(1) if st else "?"].append("data-packet" in c)
        for stroke, flags in by_stroke.items():
            if any(flags) and not all(flags):
                title = re.search(r"<title[^>]*>(.*?)</title>", m.group(0), re.S)
                fails.append(f"[A7] caminho com pacote parcial ({sum(flags)}/{len(flags)} conectores stroke={stroke}) no SVG \"{title.group(1).strip() if title else n_svg}\"")

    # E20: HTML salvo do navegador não é fonte (reconstruir pelo deck.src.html + build.py)
    if re.search(r"<!-- saved from url=", src) or re.search(r'id="stndz-', src):
        fails.append("[E20] HTML salvo do navegador (saved from url / CSS de extensão stndz-): refaça pelo deck.src.html + build.py")

    # E24: data-hook pedido sem window.deckHooks.<nome> definido (o slide entra sem a animação, sem erro visível)
    defined = set(re.findall(r"deckHooks\.(\w+)\s*=", src))
    for lit in re.finditer(r"deckHooks\s*=\s*(?:window\.deckHooks\s*\|\|\s*)?\{", src):   # objeto literal: { nome(slide) {...}, nome: ... }
        defined |= set(re.findall(r"^\s*(\w+)\s*(?:\(|:)", src[lit.end():lit.end() + 200000], flags=re.M))
    for name in sorted(set(re.findall(r'<section\b[^>]*\bdata-hook="(\w+)"', src)) - defined):
        fails.append(f"[E24] data-hook=\"{name}\" sem window.deckHooks.{name}: inclua o JS do componente (ex.: %%MOTION_JS%%, %%VIZ_JS%%)")

    # E21: revelação longa sem passo manual: data-step x maior data-seq acima de 8 s
    for n_sec, sec in enumerate(re.findall(r"<section\b[^>]*class=\"slide[\s\"].*?</section>", src, flags=re.S), 1):
        step = re.search(r'^<section\b[^>]*\bdata-step="([\d.]+)"', sec)
        seqs = [float(v) for v in re.findall(r'\bdata-seq="([\d.]+)"', sec)]
        if seqs and float(step.group(1) if step else 0.32) * max(seqs) > 8:
            fails.append(f"[E21] slide {n_sec}: revelação leva {float(step.group(1) if step else 0.32) * max(seqs):.0f} s (data-step x maior data-seq > 8 s): divida o slide ou encurte o passo")


    # E17: texto com degradê vira bloco sólido no Preview do Mac; no print precisa de cor sólida
    full_css = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", page, flags=re.S))
    printed = re.sub(r"\s+", " ", print_blocks(full_css))
    for sel, body in re.findall(r"([^{}@;]+)\{([^{}]*)\}", strip_at_blocks(full_css)):
        if re.search(r"(?<![\w-])(?:-webkit-)?background-clip\s*:\s*text", body):
            for s in (x.strip() for x in sel.split(",")):
                if s and not re.search(re.escape(re.sub(r"\s+", " ", s)) + r"\s*[,{]", printed):
                    fails.append(f"[E17] {s} usa background-clip: text sem regra no @media print: ponha background: none e uma cor sólida da paleta")

    # E27: <mask> com degradê some no Preview do Mac (PDF)
    for mk in re.findall(r"<mask\b.*?</mask>", src, flags=re.S | re.I):
        if re.search(r"Gradient|url\(#", mk):
            fails.append("[E27] <mask> com degradê: o Preview do Mac ignora no PDF; use camada HTML com degradê opaco da cor de fundo")
            break

    # E23: role="button" promete clique; sem nenhum manipulador no deck, nada acontece
    if re.search(r'\brole="button"', src) and not re.search(r"addEventListener\(\s*['\"](click|pointerdown|keydown)|\bonclick\s*=", src):
        fails.append("[E23] role=\"button\" sem manipulador de clique no deck: ligue o clique ou tire o role")

    return fails


# S1: o que nunca sai num report distribuído (cliente, artista, parceiro). Procura no arquivo inteiro, JSON embutido incluso.
S1 = [
    (r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", "UUID (id de perfil, white label, empresa ou campanha)"),
    (r"https?://(?:[\w-]+\.)*(?:wibx\.io|wibx\.com\.br|grafana\.[\w.-]+)(?:/|\b)", "URL interna (painel, API ou sistema da casa)"),
    (r"\b(?:dashboard|grafana)\.wibx\.io\b", "endereço do Grafana"),
    (r"(?i)\bselect\b[^<]{0,200}\bfrom\b\s+[a-z_]+\.", "SQL"),
    (r"(?i)\b(?:bearer\s+[a-z0-9._-]{16,}|glsa_[a-z0-9_]{20,}|service[ _-]?account)\b", "token ou conta de serviço"),
    (r"(?i)\b(?:datasource|rawSql|uid)\s*[\"':=]", "metadado do Grafana"),
]


def check_report(src: str) -> list[str]:
    no_code = re.sub(r"<script>.*?</script>", " ", src, flags=re.S)  # JS dos componentes (<script> sem atributo) fica fora; o JSON de dados entra
    fails = []
    for pat, what in S1:
        for m in re.finditer(pat, no_code):
            ctx = no_code[max(0, m.start() - 40): m.end() + 20].replace("\n", " ")
            fails.append(f"[S1] {what}: ...{ctx.strip()[:110]}...")
            break
    return fails


def selftest() -> int:
    def page(css: str = "", body: str = "", js: str = "") -> str:
        return f"<style>{css}</style>{body}<script>{js}</script>"

    hook = "window.deckHooks.h = (slide, g) => {\n const el = slide.querySelector('.x');\n g.set(el, {});\n};"
    cases = [
        ("B5 duplicada", page(".a{x:1} .a{x:2}"), "[B5] classe .a", True),
        ("B5 em @media", page(".a{} @media print{.a{}}"), "[B5]", False),
        ("B5 framework", page(".slide{} .slide{}"), "[B5]", False),
        ("C3 hook+data-r", page(body='<section data-hook="h"><div class="x" data-r></div></section>', js=hook), "[C3] .x", True),
        # D1 por marca: o verde Wibx passa sem meta e falha num deck Music Lovers
        ("D1 wibx", page(".a{color:#22ff7b}"), "[D1]", False),
        ("D1 music-lovers", '<meta name="apthtml-brand" content="music-lovers">' + page(".a{color:#22ff7b}"), "[D1] cor fora da paleta Music Lovers", True),
        ("D1 bora", '<meta name="apthtml-brand" content="bora">' + page(".a{color:#22ff7b}"), "[D1]", True),
        ("D1 bora lima", '<meta name="apthtml-brand" content="bora">' + page(".a{color:#d7ff1f}"), "[D1]", False),
        ("D1 boostzone verde Wibx", '<meta name="apthtml-brand" content="boostzone">' + page(".a{color:#22ff7b}"), "[D1] cor fora da paleta BoostZone", True),
        ("D1 boostzone verde", '<meta name="apthtml-brand" content="boostzone">' + page(".a{color:#4af82c}"), "[D1]", False),
        ("D1 uau-caixa laranja ML", '<meta name="apthtml-brand" content="uau-caixa">' + page(".a{color:#ff6e00}"), "[D1] cor fora da paleta Wibx × Uau Caixa", True),
        ("D1 uau-caixa azul e verde Wibx", '<meta name="apthtml-brand" content="uau-caixa">' + page(".a{color:#0033ff}.b{color:#22ff7b}"), "[D1]", False),
        ("D1 sou verde Wibx", '<meta name="apthtml-brand" content="sou">' + page(".a{color:#22ff7b}"), "[D1] cor fora da paleta SOU", True),
        ("D1 sou ferrugem e azul", '<meta name="apthtml-brand" content="sou">' + page(".a{color:#8b1d00}.b{color:#7aa8aa}"), "[D1]", False),
        ("D1 orgânico", '<meta name="apthtml-brand" content="maestro">' + page(".a{color:#f3eee4}"), "[D1]", False),
        # E20: HTML salvo do navegador; E24: hook pedido e não definido; E21: revelação longa; E23: botão sem clique
        ("E20 saved", "<!-- saved from url=(0014)about:internet -->" + page(), "[E20]", True),
        ("E20 extensão", page() + '<style id="stndz-cookie-banners-1"></style>', "[E20]", True),
        ("E24 hook ausente", page(body='<section class="slide" data-hook="nada"></section>'), "[E24] data-hook=\"nada\"", True),
        ("E24 hook ok", page(body='<section class="slide" data-hook="h"><div class="x"></div></section>', js=hook), "[E24]", False),
        ("E24 objeto literal", page(body='<section class="slide" data-hook="w"></section>', js="window.deckHooks = {\n  flow(slide) {},\n  w: (slide) => [],\n};"), "[E24]", False),
        ("E21 longa", page(body='<section class="slide" data-step="2"><i data-seq="1"></i><i data-seq="11"></i></section>'), "[E21]", True),
        ("E21 curta", page(body='<section class="slide" data-step="0.4"><i data-seq="11"></i></section>'), "[E21]", False),
        ("E17 sem print", page(".g{background:linear-gradient(red,blue);-webkit-background-clip:text;background-clip:text;color:transparent}"), "[E17] .g", True),
        ("E17 com print", page(".g{background:linear-gradient(red,blue);background-clip:text;color:transparent}@media print{.g{background:none;color:red}}"), "[E17]", False),
        ("E17 seletor composto", page("body .hl, .t{background-clip:text}@media print{ body .hl, .t { background:none } }"), "[E17]", False),
        ("E17 border-box não conta", page(".b{background-clip:border-box}"), "[E17]", False),
        ("E27 mask com degradê", page(body='<svg><mask id="m"><rect fill="url(#g)"/></mask></svg>'), "[E27]", True),
        ("E27 mask sólida", page(body='<svg><mask id="m"><rect fill="white"/></mask></svg>'), "[E27]", False),
        ("E23 sem clique", page(body='<div role="button" tabindex="0">x</div>'), "[E23]", True),
        ("E23 com clique", page(body='<div role="button">x</div>', js="el.addEventListener('click', f)"), "[E23]", False),
    ]
    rep = '<script id="report-data" type="application/json">{"fonte": "%s"}</script>'
    for name, html, needle, want in [
        ("S1 uuid", rep % "WL 53408617-335c-4568-88f0-094d67f6dc0e", "[S1] UUID", True),
        ("S1 url", rep % "https://dashboard.wibx.io/d/x", "[S1]", True),
        ("S1 limpo", rep % "Grafana da WibX, painel do Music Lovers", "[S1]", False),
    ]:
        got = any(needle in f for f in check_report(html))
        if got != want:
            print(f"FAIL {name}: esperado {'falha' if want else 'sem falha'} com {needle!r}")
            return 1
    bad = 0
    for name, html, needle, want in cases:
        got = any(needle in f for f in check(html, needle.startswith("[D1]")))
        if got != want:
            bad += 1
            print(f"FAIL {name}: esperado {'falha' if want else 'sem falha'} com {needle!r}")
    print("selftest: OK" if not bad else f"selftest: {bad} caso(s) falharam")
    return 1 if bad else 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("html", nargs="?")
    ap.add_argument("--no-palette", action="store_true")
    ap.add_argument("--report", action="store_true", help="report de perfil para distribuir: roda também a S1")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.html:
        ap.error("html é obrigatório (ou use --selftest)")
    src = Path(a.html).read_text()
    fails = check(src, not a.no_palette) + (check_report(src) if a.report or 'id="report-data"' in src else [])
    n_slides = len(re.findall(r'class="slide[\s"]', src))
    if fails:
        print(f"QA estático: {len(fails)} falha(s) em {n_slides} slides")
        for f in fails:
            print("  -", f)
        return 1
    print(f"QA estático: OK ({n_slides} slides)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
