#!/usr/bin/env python3
"""Monta o report de perfil ou white label (arquivo único) a partir de <projeto>/data.json.

Uso:
    python3 build_report.py <projeto> [saida.html]     # saída padrão: <projeto>/report.html

<projeto>/data.json        números e textos no contrato de data.schema.json (campo "brand" escolhe a marca)
<projeto>/report.src.html  opcional: fonte próprio; sem ele vale templates/report/report.src.html
Marca: brands/<brand>/report.css (variáveis --viz-* e --c-* e as fontes); marca sem esse arquivo não tem report ainda.
Depois: python3 scripts/qa_static.py <projeto>/report.html  (inclui S1: nada interno no arquivo distribuído).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATES = HERE.parent
sys.path.insert(0, str(TEMPLATES))
import brands  # noqa: E402
from build import logo_svg, unique_ids  # noqa: E402

REQUIRED = {"brand": str, "titulo": list, "fonte": str}
SECTIONS = ("kpis", "tempo", "divisao", "funis", "rankings", "tabela")


def check(d: dict) -> list[str]:
    """Conferência mínima do contrato (sem dependência de jsonschema): campos obrigatórios e coerência das séries."""
    errs = [f"campo obrigatório ausente ou do tipo errado: {k}" for k, t in REQUIRED.items() if not isinstance(d.get(k), t)]
    if not any(k in d for k in SECTIONS):
        errs.append(f"nenhuma seção: use ao menos uma de {', '.join(SECTIONS)}")
    t = d.get("tempo")
    if t:
        ids = {m["id"] for m in t["metricas"]}
        for g in t["grupos"]:
            for m in ids:
                if len(g["series"].get(m, [])) != len(g["labels"]):
                    errs.append(f"tempo.{g['id']}: série '{m}' com {len(g['series'].get(m, []))} valores para {len(g['labels'])} rótulos")
    v = d.get("divisao")
    if v:
        for it in v["items"]:
            for m in v["medidas"]:
                if m["id"] not in it["values"]:
                    errs.append(f"divisao: '{it['name']}' sem o valor '{m['id']}'")
    tb = d.get("tabela")
    if tb:
        cols = [c["id"] for c in tb["colunas"]]
        for i, r in enumerate(tb["linhas"]):
            miss = [c for c in cols if c not in r]
            if miss:
                errs.append(f"tabela.linhas[{i}] sem {miss}")
                break
    return errs


def main() -> int:
    if len(sys.argv) not in (2, 3):
        print(__doc__)
        return 2
    root = Path(sys.argv[1]).resolve()
    out = Path(sys.argv[2]) if len(sys.argv) == 3 else root / "report.html"
    data = json.loads((root / "data.json").read_text())
    errs = check(data)
    if errs:
        print("data.json fora do contrato:")
        for e in errs:
            print("  -", e)
        return 1
    b = brands.resolve(data["brand"])
    css = brands.BRANDS / data["brand"] / "report.css"
    if not css.exists():
        print(f"a marca '{data['brand']}' não tem report.css (brands/{data['brand']}/report.css): crie a partir do de music-lovers ou wibx")
        return 1
    src = root / "report.src.html"
    html = (src if src.exists() else HERE / "report.src.html").read_text()
    html = html.replace("%%BRAND%%", data["brand"])
    html = brands.META.sub(lambda m: m.group(0) + f'>\n<meta name="apthtml-fonts" content="{"|".join(b["fonts"])}"', html, count=1)
    html = unique_ids(html, logo_svg(b["logo"]), "LOGO")
    parts = {
        "REPORT_CSS": css.read_text(),
        "REPORT_LAYOUT_CSS": (HERE / "report.css").read_text(),
        "MAESTRO_PARTS_CSS": (HERE / "maestro-parts.css").read_text(),
        "VIZ_CSS": (TEMPLATES / "viz" / "viz.css").read_text(),
        "REPORT_FIX_CSS": (HERE / "report-fix.css").read_text(),
        "VIZ_JS": (TEMPLATES / "viz" / "viz.js").read_text(),
        "REPORT_JS": (HERE / "report.js").read_text(),
        # JSON dentro de <script>: "</" fecharia a tag
        "REPORT_DATA": json.dumps(data, ensure_ascii=False).replace("</", "<\\/"),
    }
    for k, v in parts.items():
        html = html.replace(f"%%{k}%%", v)
    import re
    left = set(re.findall(r"%%[A-Z_0-9]+%%", html))
    if left:
        print(f"placeholders sem valor: {sorted(left)}")
        return 1
    out.write_text(html)
    print(f"{out}: {out.stat().st_size / 1024:.0f} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
