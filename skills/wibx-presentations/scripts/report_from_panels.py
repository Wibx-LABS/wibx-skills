#!/usr/bin/env python3
"""Converte a saída do grafana_profile_pull.py (dashboard "Performance Report - Music Lovers V 2.0" ou outro com os
mesmos painéis) no data.json do report de perfil. Acha cada painel pelas COLUNAS que ele devolve, não pela posição,
então sobrevive a painel movido no dashboard. Painel que faltar: a seção correspondente sai do report e o script avisa.

Uso:
    python3 report_from_panels.py panels.json --perfil "Nome do Perfil" --linha "Music Lovers" --brand music-lovers --out data.json

Os textos (títulos, notas) saem prontos para revisar; edite o data.json antes do build se quiser outro tom.
O data.json não leva id, URL, SQL nem nome de dashboard (regra S1).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys

MES = ["JAN", "FEV", "MAR", "ABR", "MAI", "JUN", "JUL", "AGO", "SET", "OUT", "NOV", "DEZ"]


def rows(p: dict | None) -> list[dict]:
    return [dict(zip(p["fields"], r)) for r in zip(*p["values"])] if p and p.get("values") else []


def num(x) -> float:
    try:
        return float(x or 0)
    except (TypeError, ValueError):
        return 0.0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("panels")
    ap.add_argument("--perfil", required=True)
    ap.add_argument("--linha", default="Music Lovers")
    ap.add_argument("--brand", default="music-lovers")
    ap.add_argument("--out", default="data.json")
    a = ap.parse_args()
    P = [p for p in json.load(open(a.panels))["panels"] if "error" not in p]
    warn: list[str] = []

    def find(*cols: str, title: str | None = None) -> dict | None:
        for p in P:
            if all(c in p.get("fields", []) for c in cols) and (title is None or p.get("title") == title):
                return p
        warn.append(f"painel com colunas {cols}" + (f" e título '{title}'" if title else "") + " não encontrado")
        return None

    def one(p: dict | None, col: str | None = None) -> float:
        r = rows(p)[0] if p and rows(p) else {}
        return num(r.get(col) if col else next(iter(r.values()), 0))

    cons = find("usuarios_impactados", "total_impressoes", "total_conversoes", "wibx_distribuidas")
    daily = find("time", "total_conversoes", "total_impressoes", "total_wibx")
    mec = find("Mecânica", "Conversões", "Wibx Distribuídas")
    plat = find("Plataforma", "Engajamentos", "% Total")
    plat_conv = find("plataforma", "percentual")
    camp, bud = find("Título", "Início", "Fim"), find("Título", "WiBX Reservadas", "WiBX Utilizadas")
    alc, eng = find("Título", "Participantes", "Recompensados"), find("Título", "Registrados", "Aceitos", "Rejeitados")
    excedentes = find(title="Excedentes")
    c = rows(cons)[0] if cons else {}
    K = {k: num(c.get(k)) for k in ("usuarios_impactados", "usuarios_convertidos", "total_impressoes", "total_conversoes", "taxa_conversao_engajamentos",
                                      "taxa_conversao_usuarios", "wibx_reservadas", "wibx_distribuidas", "brl_distribuido", "percentual_budget", "custo_por_usuario")}

    # Série diária: janela útil = do primeiro ao último dia com atividade; mês corrente incompleto sai do gráfico mensal (nota)
    D = [r for r in rows(daily) if any(num(r[k]) for k in ("total_conversoes", "total_impressoes", "total_wibx"))]
    first = dt.datetime.utcfromtimestamp(D[0]["time"] / 1000).date() if D else None
    last = dt.datetime.utcfromtimestamp(D[-1]["time"] / 1000).date() if D else None
    MET = {"conv": "total_conversoes", "imp": "total_impressoes", "rej": "total_rejeicoes", "wibx": "total_wibx", "brl": "total_brl"}

    def bucket(kind: str) -> dict:
        agg: dict = {}
        for r in rows(daily):
            d = dt.datetime.utcfromtimestamp(r["time"] / 1000).date()
            if first is None or last is None or d < first or d > last:
                continue
            if kind == "mes":
                k, lab = (d.year, d.month), f"{MES[d.month - 1]} {str(d.year)[2:]}"
            else:
                m = d - dt.timedelta(days=d.weekday())
                k, lab = m, m.strftime("%d/%m")
            b = agg.setdefault(k, {"label": lab, **{m: 0.0 for m in MET}})
            for m, f in MET.items():
                b[m] += num(r.get(f))
        return {"labels": [v["label"] for v in agg.values()], **{m: [round(v[m], 2) for v in agg.values()] for m in MET}}

    tempo = None
    if D and first and last:
        mes, sem = bucket("mes"), bucket("semana")
        totais = {m: round(sum(mes[m]), 2) for m in MET}
        partial = last.month == (last + dt.timedelta(days=1)).month  # último dia com dado não fecha o mês
        nota = f"{MES[last.month - 1].title()}/{last.year} (até o dia {last.day}) fica fora do gráfico por mês; os totais incluem." if partial else ""
        if partial:
            mes = {k: v[:-1] for k, v in mes.items()}
        tempo = {"titulo": "Ao longo do tempo", "metricas": [
            {"id": "conv", "label": "Conversões", "fmt": "compact"}, {"id": "imp", "label": "Engajamentos", "fmt": "compact"},
            {"id": "rej", "label": "Rejeições", "fmt": "compact"}, {"id": "wibx", "label": "WiBX distribuídas", "fmt": "compact"},
            {"id": "brl", "label": "R$ distribuídos", "fmt": "brl"}],
            "grupos": [{"id": "mes", "label": "Mês", "labels": mes["labels"], "series": {m: mes[m] for m in MET}, "totais": totais, "nota": nota},
                       {"id": "semana", "label": "Semana", "labels": sem["labels"], "series": {m: sem[m] for m in MET}, "totais": totais, "rotulo_a_cada": 4}]}

    # Campanhas: as quatro tabelas do dashboard, juntas por posição e conferidas pelo título
    linhas = []
    if camp and bud and alc and eng:
        for cr, b, al, e in zip(rows(camp), rows(bud), rows(alc), rows(eng)):
            if not cr["Título"] == b["Título"] == al["Título"] == e["Título"]:
                sys.exit(f"tabelas de campanha fora de ordem: {cr['Título']!r} x {b['Título']!r}")
            t = " ".join(str(cr["Título"]).replace("“", "").replace("”", "").replace('"', "").split())
            linhas.append({"campanha": t, "mec": cr["Mecânica"], "inicio": cr["Início"], "nome": f"{cr['Início'][:5]} · {t}",
                           "part": num(al["Participantes"]), "recomp": num(al["Recompensados"]), "conv_pct": num(al["% Conversão"]),
                           "reg": num(e["Registrados"]), "aceitos": num(e["Aceitos"]), "rej_pct": num(e["% Rejeição"]),
                           "uso_wibx": num(b["WiBX Utilizadas"]), "uso_brl": num(b["R$ Utilizado"]), "uso_pct": num(b["% Utilizado"])})

    pc = {r["plataforma"]: num(r["percentual"]) for r in rows(plat_conv)}
    mec_items = [{"name": r["Mecânica"], "values": {"conv": num(r["Conversões"]), "wibx": num(r["Wibx Distribuídas"])},
                  "nota": f"{num(r['Wibx Distribuídas']) / max(num(r['Conversões']), 1):.1f}".replace(".", ",") + " WiBX por conversão"} for r in rows(mec)]
    spark = lambda m: tempo["grupos"][0]["series"][m] if tempo else None  # noqa: E731
    fmt_br = lambda v, d=1: f"{v:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")  # noqa: E731

    data = {
        "brand": a.brand, "kicker": "Report de performance · do artista para o fã" if a.brand == "music-lovers" else "Report de performance",
        "titulo": a.perfil.split(" ", 1) if " " in a.perfil else [a.perfil],
        "linha": a.linha,
        "meta": [["Perfil", f"{a.perfil} · {a.linha}"], ["Janela", f"{first:%d/%m/%Y} a {last:%d/%m/%Y}" if D else "sem atividade"],
                 ["Coletado em", dt.datetime.now().strftime("%d/%m/%Y %H:%M")]],
        "kpis": {"titulo": "Números principais", "texto": "Tudo o que o perfil fez na janela. Troque o grupo para ver público, engajamento ou dinheiro.", "grupos": [
            {"id": "publico", "label": "Público", "items": [
                {"label": "Fãs impactados", "value": K["usuarios_impactados"], "fmt": "int", "ctx": "pessoas distintas que tentaram ao menos uma ação"},
                {"label": "Fãs convertidos", "value": K["usuarios_convertidos"], "fmt": "int", "ctx": "receberam ao menos uma recompensa"},
                {"label": "Conversão de fãs", "value": K["taxa_conversao_usuarios"], "fmt": "pct", "ctx": "convertidos ÷ impactados"},
                {"label": "Campanhas", "value": len(linhas), "fmt": "int", "ctx": "na janela"}]},
            {"id": "engaj", "label": "Engajamento", "items": [
                {"label": "Engajamentos", "value": K["total_impressoes"], "fmt": "compact", "spark": spark("imp"), "ctx": "ações registradas"},
                {"label": "Conversões", "value": K["total_conversoes"], "fmt": "compact", "spark": spark("conv"), "ctx": "ações aprovadas e pagas"},
                {"label": "Taxa de conversão", "value": K["taxa_conversao_engajamentos"], "fmt": "pct", "ctx": "conversões ÷ engajamentos"},
                {"label": "Excedentes", "value": one(excedentes), "fmt": "compact", "ctx": "ações rejeitadas ou acima do limite"}]},
            {"id": "dinheiro", "label": "WiBX e R$", "items": [
                {"label": "WiBX distribuídas", "value": K["wibx_distribuidas"], "fmt": "compact", "spark": spark("wibx"), "ctx": "pagas aos fãs"},
                {"label": "Em reais", "value": K["brl_distribuido"], "fmt": "brl", "spark": spark("brl"), "ctx": "R$ do momento de cada pagamento"},
                {"label": "Budget usado", "value": K["percentual_budget"], "fmt": "pct", "ctx": f"de {fmt_br(K['wibx_reservadas'] / 1e6)} mi WiBX reservadas"},
                {"label": "WiBX por fã", "value": K["custo_por_usuario"], "fmt": "int", "ctx": "distribuídas ÷ fãs convertidos"}]}]},
        "funis": {"titulo": "Funil", "grupos": [
            {"id": "acoes", "label": "Ações", "stages": [{"label": "Engajamentos", "value": K["total_impressoes"]}, {"label": "Conversões", "value": K["total_conversoes"]}],
             "texto": f"De cada 100 ações registradas, {fmt_br(K['taxa_conversao_engajamentos'])} viram pagamento."},
            {"id": "fas", "label": "Fãs", "stages": [{"label": "Fãs impactados", "value": K["usuarios_impactados"]}, {"label": "Fãs convertidos", "value": K["usuarios_convertidos"]}],
             "texto": f"{fmt_br(K['taxa_conversao_usuarios'])}% dos fãs que tentaram foram recompensados ao menos uma vez."},
            {"id": "budget", "label": "Budget", "fmt": "compact", "stages": [{"label": "WiBX reservadas", "value": K["wibx_reservadas"]}, {"label": "WiBX distribuídas", "value": K["wibx_distribuidas"]}],
             "texto": f"{fmt_br(K['percentual_budget'])}% do budget reservado foi usado."}]},
        "fonte": f"Grafana da WibX, painel de performance do {a.linha}, filtrado só no perfil {a.perfil}, com todas as mecânicas e todas as campanhas do perfil.",
        "notas": [],
    }
    if tempo:
        data["tempo"] = tempo
    if mec_items:
        data["divisao"] = {"titulo": "Por mecânica", "texto": "Quanto cada mecânica converteu e quanto pagou.",
                           "medidas": [{"id": "conv", "label": "Conversões", "unit": "conversões"}, {"id": "wibx", "label": "WiBX pagas", "unit": "WiBX"}], "items": mec_items}
    data["rankings"] = []
    if plat:
        data["rankings"].append({"titulo": "Plataformas", "texto": "Onde o fã engaja.", "max": 10, "medidas": [
            {"id": "eng", "label": "Engajamentos"}, {"id": "pct", "label": "% dos engajamentos", "fmt": "pct"}, {"id": "conv_pct", "label": "% das conversões", "fmt": "pct"}],
            "items": [{"name": str(r["Plataforma"]).title(), "values": {"eng": num(r["Engajamentos"]), "pct": num(r["% Total"]), "conv_pct": pc.get(r["Plataforma"], 0)}} for r in rows(plat)]})
    if linhas:
        data["rankings"].append({"titulo": "Campanhas no topo", "texto": "As 10 campanhas na medida escolhida. Data de início antes do nome: o mesmo título roda em várias levas.", "max": 10,
            "medidas": [{"id": "aceitos", "label": "Conversões"}, {"id": "uso_wibx", "label": "WiBX pagas"}, {"id": "part", "label": "Participantes"},
                        {"id": "conv_pct", "label": "% conversão", "fmt": "pct", "min": {"col": "part", "value": 100}, "texto": "Só campanhas com 100 participantes ou mais."},
                        {"id": "rej_pct", "label": "% rejeição", "fmt": "pct", "min": {"col": "part", "value": 100}, "texto": "Só campanhas com 100 participantes ou mais."}],
            "items": [{"name": r["nome"], "values": {k: r[k] for k in ("aceitos", "uso_wibx", "part", "conv_pct", "rej_pct")}} for r in linhas]})
        data["tabela"] = {"titulo": "Todas as campanhas", "texto": "Clique no cabeçalho para ordenar. Filtre por mecânica.", "filtro": "mec", "sub": "mec", "ordem": "aceitos",
            "colunas": [{"id": "campanha", "label": "Campanha", "fmt": "text"}, {"id": "inicio", "label": "Início", "fmt": "date"}, {"id": "part", "label": "Partic."},
                        {"id": "recomp", "label": "Recomp."}, {"id": "conv_pct", "label": "% conv.", "fmt": "pct"}, {"id": "reg", "label": "Registr."},
                        {"id": "aceitos", "label": "Aceitos"}, {"id": "rej_pct", "label": "% rej.", "fmt": "pct"}, {"id": "uso_wibx", "label": "WiBX pagas"},
                        {"id": "uso_brl", "label": "R$ pagos", "fmt": "brl2"}, {"id": "uso_pct", "label": "% budget", "fmt": "pct"}],
            "linhas": [{k: v for k, v in r.items() if k != "nome"} for r in linhas]}

    # Conferências que viram nota (o dashboard tem definições diferentes para a mesma palavra)
    aceitos = sum(r["aceitos"] for r in linhas)
    if linhas and abs(aceitos - K["total_conversoes"]) > 0.005 * max(K["total_conversoes"], 1):
        data["notas"].append(f"Conversões: o total consolidado dá {fmt_br(K['total_conversoes'], 0)}; a soma de \"Aceitos\" campanha a campanha dá {fmt_br(aceitos, 0)}. São definições diferentes; este report usa o consolidado.")
    card_eng = one(find(title="Engajamentos")) if find(title="Engajamentos") else 0
    if card_eng and abs(card_eng - K["total_impressoes"]) > 0.005 * K["total_impressoes"]:
        data["notas"].append(f"Engajamentos: a contagem de ações registradas dá {fmt_br(card_eng, 0)}; o consolidado dá {fmt_br(K['total_impressoes'], 0)}. Duas definições; este report usa o consolidado.")
    data["notas"].append("Usuários são pessoas distintas na janela inteira; não somam por mês, por isso não estão no gráfico do tempo.")
    wsum = sum(r["uso_wibx"] for r in linhas)
    if linhas and round(wsum) != round(K["wibx_distribuidas"]):
        warn.append(f"WiBX: soma das campanhas {wsum} difere do consolidado {K['wibx_distribuidas']}: confira antes de distribuir")

    json.dump(data, open(a.out, "w"), ensure_ascii=False, indent=1)
    for w in warn:
        print("aviso:", w, file=sys.stderr)
    print(f"{a.out}: {len(linhas)} campanhas, seções: {[k for k in ('kpis', 'tempo', 'divisao', 'funis', 'rankings', 'tabela') if data.get(k)]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
