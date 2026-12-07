#!/usr/bin/env python3
"""Roda os painéis de um dashboard do Grafana com as variáveis fixadas por você (perfil, white label, empresa)
e grava o resultado bruto de cada painel. Só leitura: usa /api/dashboards e /api/ds/query.

Uso:
    GRAFANA_URL=... GRAFANA_TOKEN=... python3 grafana_profile_pull.py <dashboard_uid> \\
        --set all_wlcs=<wlc> [--set outra=v1,v2] --from 2025-12-01 [--to 2026-12-07] [--only 6,11] --out panels.json

Por que não é um fetch simples: as SQLs dos painéis citam variáveis de template (${all_wlcs:singlequote},
${campaigns:raw}...) que o FRONTEND do Grafana resolve antes; a API não expande. Este script resolve as variáveis
que você não fixou, na ordem de dependência, rodando as queries delas (custom: todas as opções), e substitui no SQL
com o formato pedido. Variável que depende do usuário logado (${__user...}) fica de fora: fixe com --set se o painel usar.

Token: service account somente-leitura, por variável de ambiente; nunca no código nem no data.json.
Painel pesado pode dar 504 no proxy: o script tenta 2 vezes; persistindo, reduza a janela (--from) e rode só ele (--only).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

VAR = re.compile(r"\$\{([A-Za-z_]\w*)(?::(\w+))?\}|\$([A-Za-z_]\w*)")


def api(path: str, body: dict | None = None, timeout: int = 150) -> dict:
    req = urllib.request.Request(os.environ["GRAFANA_URL"].rstrip("/") + path, json.dumps(body).encode() if body else None,
                                 {"Authorization": "Bearer " + os.environ["GRAFANA_TOKEN"], "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=timeout))


def fmt(vals: list[str], f: str | None, in_quotes: bool) -> str:
    quoted = ",".join("'" + v.replace("'", "''") + "'" for v in vals) or "''"
    if f in ("singlequote", "sqlstring"):
        return quoted
    if f in ("raw", "csv"):
        return ",".join(vals)
    return ",".join(vals) if in_quotes else quoted  # sem formato: dentro de aspas no SQL vai cru, fora vai aspeado


def substitute(sql: str, vars_: dict[str, list[str]]) -> str:
    def rep(m: re.Match) -> str:
        name, f = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), None)
        if name not in vars_ or name.startswith("__"):
            return m.group(0)
        s, e = m.start(), m.end()
        in_q = s > 0 and m.string[s - 1] == "'" and e < len(m.string) and m.string[e] == "'"
        return fmt(vars_[name], f, in_q)
    return VAR.sub(rep, sql)


def query_text(v: dict) -> str:
    q = v.get("query")
    return q if isinstance(q, str) else (q or {}).get("rawSql") or (q or {}).get("query") or ""


def run_sql(ds: dict | None, sql: str, frm: int, to: int) -> dict:
    body = {"queries": [{"refId": "A", "datasource": ds, "rawSql": sql, "format": "table"}], "from": str(frm), "to": str(to)}
    err = ""
    for _ in range(2):
        try:
            r = api("/api/ds/query", body)["results"]["A"]
            if r.get("error"):
                return {"error": r["error"]}
            fr = (r.get("frames") or [{}])[0]
            return {"fields": [f["name"] for f in fr.get("schema", {}).get("fields", [])], "values": fr.get("data", {}).get("values", [])}
        except Exception as e:  # 504 do proxy é intermitente
            err = str(e)
    return {"error": err}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dashboard")
    ap.add_argument("--set", action="append", default=[], metavar="VAR=V1,V2")
    ap.add_argument("--from", dest="frm", required=True)
    ap.add_argument("--to")
    ap.add_argument("--only", default="")
    ap.add_argument("--out", default="panels.json")
    a = ap.parse_args()
    for k in ("GRAFANA_URL", "GRAFANA_TOKEN"):
        if not os.environ.get(k):
            sys.exit(f"defina {k} no ambiente")
    ms = lambda d: int(time.mktime(dt.datetime.strptime(d, "%Y-%m-%d").timetuple()) * 1000)  # noqa: E731
    frm, to = ms(a.frm), ms(a.to) + 86_399_999 if a.to else int(time.time() * 1000)

    dash = api(f"/api/dashboards/uid/{a.dashboard}")["dashboard"]
    tv = {v["name"]: v for v in dash.get("templating", {}).get("list", [])}
    vars_: dict[str, list[str]] = {}
    for s in a.set:
        k, _, v = s.partition("=")
        vars_[k] = [x for x in v.split(",") if x]

    pending = [n for n in tv if n not in vars_]
    while pending:
        ready = [n for n in pending if all(r not in tv or r in vars_ or r == n for r in (m.group(1) or m.group(3) for m in VAR.finditer(query_text(tv[n]))))]
        if not ready:
            print(f"aviso: variáveis sem resolver (dependência circular ou não fixada): {pending}", file=sys.stderr)
            break
        for n in ready:
            pending.remove(n)
            v, q = tv[n], query_text(tv[n])
            if "__user" in q:
                print(f"aviso: '{n}' depende do usuário logado; fixe com --set se algum painel usar", file=sys.stderr)
                continue
            if v.get("type") == "custom":
                vals = [o["value"] for o in v.get("options", []) if o.get("value") not in (None, "$__all")]
                vars_[n] = vals or [p.split(":")[-1].strip() for p in q.split(",") if p.strip()]
            elif v.get("type") in ("constant", "textbox"):
                vars_[n] = [q]
            elif v.get("type") == "query":
                ds = v.get("datasource") if isinstance(v.get("datasource"), dict) else None
                r = run_sql(ds, substitute(q, vars_), frm, to)
                if "error" in r:
                    sys.exit(f"variável '{n}': {r['error'][:300]}")
                col = r["fields"].index("__value") if "__value" in r["fields"] else 0
                vars_[n] = [str(x) for x in (r["values"][col] if r["values"] else [])]
            print(f"{n}: {len(vars_.get(n, []))} valor(es)", file=sys.stderr)

    panels = []
    def walk(ps: list) -> None:
        for p in ps:
            walk(p.get("panels", []))
            for t in p.get("targets", []):
                if t.get("rawSql"):
                    ds = t.get("datasource") if isinstance(t.get("datasource"), dict) and "$" not in str(t["datasource"].get("uid", "")) else p.get("datasource")
                    panels.append({"title": p.get("title") or "", "type": p.get("type"), "ds": ds, "sql": t["rawSql"]})
    walk(dash.get("panels", []))
    idx = [int(x) for x in a.only.split(",") if x] or list(range(len(panels)))

    def go(i: int) -> dict:
        p, t0 = panels[i], time.time()
        r = run_sql(p["ds"], substitute(p["sql"], vars_), frm, to)
        r.update(index=i, title=p["title"], type=p["type"], secs=round(time.time() - t0, 1))
        print(f"{i:>2} {p['type']} '{p['title']}' {r['secs']}s {r.get('error', '')[:120]}", file=sys.stderr)
        return r

    with ThreadPoolExecutor(2) as ex:
        out = list(ex.map(go, idx))
    json.dump({"dashboard": a.dashboard, "from": frm, "to": to, "collected": dt.datetime.now().isoformat(timespec="minutes"), "panels": out},
              open(a.out, "w"), ensure_ascii=False, default=str)
    bad = [p["index"] for p in out if "error" in p]
    print(f"{a.out}: {len(out)} painéis" + (f"; com erro: {bad} (rode de novo com --only e janela menor)" if bad else ""), file=sys.stderr)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
