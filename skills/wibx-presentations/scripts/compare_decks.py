#!/usr/bin/env python3
"""Compara decks HTML de clientes diferentes e separa o que é comum do que é feito para cada um.

    python3 compare_decks.py <pasta> [--share 0.6] [--out <pasta do relatório>]

A pasta tem um .html por deck, com slides de classe "slide" (os da skill e os do Wibx Creative; baixe pelo "Exportar HTML"
de lá, que já traz as edições do time). Um decks.json opcional diz o cliente e a data de cada arquivo:

    {"acme-v3.html": {"client": "Acme", "date": "2026-12-01"}}

Sem ele, o cliente é o nome do arquivo e a data é a do arquivo. Do mesmo cliente entra só o deck mais novo.

Cada slide cai em um de três grupos:
  core      mesmo slide em pelo menos --share dos decks: vai para o modelo, na versão do deck mais novo
  adapted   mesmo desenho em pelo menos --share dos decks, com texto que muda por cliente: vira slide de preencher
  client    só aparece em poucos decks: feito para aquele pitch

Escreve report.md (para ler) e outline.json (a ordem do modelo: slides do core e lugares do cliente). O relatório cita texto
de cliente: fica na pasta do trabalho, nunca no git. Só stdlib.
"""
import argparse
import hashlib
import json
import re
import statistics
import sys
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
SILENT = {"script", "style", "template", "noscript"}
CHROME = {"foot", "pg", "sec", "deck-controls", "notes"}  # rodapé e número de página mudam sem o slide mudar
SAME_TEXT, SAME_SHAPE, ADAPTED_TEXT = 0.80, 0.85, 0.15


def fold(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(c for c in s if not unicodedata.combining(c))


class Slides(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.slides, self.stack, self.slide, self.depth = [], [], None, 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = (a.get("class") or "").split()
        if self.slide is None and "slide" in classes:
            self.slide = {"title": a.get("data-title") or a.get("aria-label") or "", "head": [], "text": [], "shape": Counter(), "images": set()}
            self.depth = len(self.stack)
        if self.slide is not None and not self._in(SILENT):
            self.slide["shape"][tag] += 1
            self.slide["shape"].update(c for c in classes if c not in ("active", "visible"))
            src = a.get("src") or a.get("href") if tag in ("img", "image", "video") else None
            if src and not src.startswith("#"):
                self.slide["images"].add(hashlib.sha256(src.encode()).hexdigest()[:12])
        if tag not in VOID:
            self.stack.append((tag, frozenset(classes)))

    def handle_endtag(self, tag):
        at = next((i for i in range(len(self.stack) - 1, -1, -1) if self.stack[i][0] == tag), None)
        if at is None:
            return
        del self.stack[at:]
        if self.slide is not None and len(self.stack) <= self.depth:
            self.slides.append(self.slide)
            self.slide = None

    def handle_data(self, data):
        if self.slide is None or not data.strip() or self._in(SILENT) or any(c & CHROME for _, c in self.stack):
            return
        self.slide["text"].append(data.strip())
        if self._in({"h1", "h2", "h3"}):
            self.slide["head"].append(data.strip())

    def _in(self, tags):
        return any(t in tags for t, _ in self.stack)


def read_deck(path: Path, client: str, date: str) -> dict:
    p = Slides()
    p.feed(path.read_text(encoding="utf-8", errors="replace"))
    p.close()
    name = {w for w in re.findall(r"\w+", fold(client)) if len(w) > 2}
    for i, s in enumerate(p.slides):
        # o nome do cliente não torna um slide comum diferente
        s["words"] = Counter("<cliente>" if w in name else w for w in re.findall(r"\w+", fold(" ".join(s["text"]))))
        s["title"] = " ".join(" ".join(s["head"]).split()) or s["title"] or " ".join(s["text"])[:80] or f"Slide {i + 1}"
        s.update(n=i + 1, at=i / max(1, len(p.slides) - 1), deck=path.name, client=client, date=date)
    return {"file": path.name, "client": client, "date": date, "slides": p.slides}


def overlap(a: Counter, b: Counter) -> float:
    total = sum((a | b).values())
    return sum((a & b).values()) / total if total else 0.0


def compare(a: dict, b: dict) -> tuple:
    """(texto, desenho), de 0 a 1. Slide quase sem texto é comparado pelas imagens."""
    text = overlap(a["words"], b["words"])
    if max(sum(a["words"].values()), sum(b["words"].values())) < 4:
        union = a["images"] | b["images"]
        text = len(a["images"] & b["images"]) / len(union) if union else text
    return text, overlap(a["shape"], b["shape"])


def related(a, b) -> float:
    text, shape = compare(a, b)
    if text >= SAME_TEXT:
        return 1 + text
    if shape >= SAME_SHAPE and text >= ADAPTED_TEXT:
        return (text + shape) / 2
    return 0.0


def group(decks: list) -> list:
    """Junta os slides que são o mesmo entre decks. O mais novo representa o grupo; cada deck entra uma vez por grupo."""
    groups = []
    for d in sorted(decks, key=lambda d: d["date"], reverse=True):
        pairs = sorted(((related(g[0], s), gi, si) for gi, g in enumerate(groups) for si, s in enumerate(d["slides"])), reverse=True)
        used_g, used_s = set(), set()
        for score, gi, si in pairs:
            if score > 0 and gi not in used_g and si not in used_s:
                groups[gi].append(d["slides"][si])
                used_g.add(gi)
                used_s.add(si)
        groups += [[s] for si, s in enumerate(d["slides"]) if si not in used_s]
    return groups


def classify(groups: list, decks: int, share: float) -> list:
    need = max(2, -(-decks * share // 1))
    out = []
    for g in groups:
        kind = "client"
        if len(g) >= need:
            same = [compare(g[0], s)[0] >= SAME_TEXT for s in g[1:]]
            kind = "core" if sum(same) + 1 >= need else "adapted"
        out.append({"kind": kind, "slides": g, "at": statistics.median(s["at"] for s in g)})
    return out


def outline(found: list) -> list:
    """A ordem do modelo: o core e os de preencher na posição típica deles, com um lugar do cliente entre dois vizinhos."""
    fixed = sorted((f for f in found if f["kind"] != "client"), key=lambda f: f["at"])
    own = [f for f in found if f["kind"] == "client"]
    out = []
    for i, f in enumerate([*fixed, None]):
        low = fixed[i - 1]["at"] if i else -1.0
        high = f["at"] if f else 2.0
        here = [o for o in own if low <= o["at"] < high]
        if here:
            clients = {s["client"] for o in here for s in o["slides"]}
            out.append({"kind": "client", "decks": len(clients), "seen": len(here)})
        if f:
            s = f["slides"][0]
            out.append({"kind": f["kind"], "title": s["title"], "deck": s["deck"], "slide": s["n"], "decks": len(f["slides"])})
    return out


def report(decks: list, found: list, skipped: list) -> str:
    n = len(decks)
    lines = ["# Comparação de decks", "", f"{n} decks, um por cliente, do mais novo para o mais antigo:", ""]
    lines += [f"- {d['client']} · {d['date'][:10]} · {len(d['slides'])} slides · `{d['file']}`" for d in decks]
    if skipped:
        lines += ["", "Fora, por haver versão mais nova do mesmo cliente ou nenhum slide: " + ", ".join(f"`{s}`" for s in skipped)]
    for kind, head in (("core", "Comuns: vão para o modelo"), ("adapted", "Mesmo desenho, texto por cliente: slides de preencher")):
        lines += ["", f"## {head}", ""]
        rows = sorted((f for f in found if f["kind"] == kind), key=lambda f: f["at"])
        if not rows:
            lines.append("Nenhum.")
        for f in rows:
            g = f["slides"]
            lines.append(f"### {g[0]['title']}")
            lines.append(f"Em {len(g)} de {n}. Versão mais nova: {g[0]['client']}, slide {g[0]['n']}.")
            if kind == "adapted":
                lines += [f"- {s['client']}, slide {s['n']}: {' · '.join(s['text'])[:280]}" for s in g]
            else:
                old = [s for s in g[1:] if compare(g[0], s)[0] < 1]
                lines += [f"- texto um pouco diferente em {s['client']}, slide {s['n']}" for s in old]
            lines.append("")
    lines += ["## Feitos para um cliente", ""]
    for d in decks:
        mine = sorted((s for f in found if f["kind"] == "client" for s in f["slides"] if s["deck"] == d["file"]), key=lambda s: s["n"])
        if mine:
            lines += [f"### {d['client']}", *[f"- {s['n']}. {s['title']}" for s in mine], ""]
    return "\n".join(lines).rstrip() + "\n"


def load(folder: Path) -> tuple:
    known = json.loads((folder / "decks.json").read_text(encoding="utf-8")) if (folder / "decks.json").exists() else {}
    missing = [f for f in known if not (folder / f).exists()]
    if missing:
        raise SystemExit(f"decks.json cita arquivo que não está na pasta: {', '.join(missing)}")
    decks, skipped = [], []
    for p in sorted(folder.glob("*.html")):
        k = known.get(p.name, {})
        date = k.get("date") or datetime.fromtimestamp(p.stat().st_mtime, timezone.utc).isoformat()
        d = read_deck(p, k.get("client") or p.stem, date)
        (decks if d["slides"] else skipped).append(d if d["slides"] else p.name)
    newest = {}
    for d in sorted(decks, key=lambda d: d["date"]):
        if old := newest.get(fold(d["client"])):
            skipped.append(old["file"])
        newest[fold(d["client"])] = d
    return sorted(newest.values(), key=lambda d: d["date"], reverse=True), skipped


def main() -> int:
    ap = argparse.ArgumentParser(description="Separa o que é comum do que é de cada cliente em decks HTML.")
    ap.add_argument("folder", type=Path)
    ap.add_argument("--share", type=float, default=0.6, help="parte dos decks em que um slide precisa aparecer (padrão 0.6)")
    ap.add_argument("--out", type=Path, help="padrão: a própria pasta")
    a = ap.parse_args()
    decks, skipped = load(a.folder)
    if len(decks) < 2:
        raise SystemExit("preciso de decks de pelo menos dois clientes")
    found = classify(group(decks), len(decks), a.share)
    out = a.out or a.folder
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.md").write_text(report(decks, found, skipped), encoding="utf-8")
    (out / "outline.json").write_text(json.dumps(outline(found), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    c = Counter(f["kind"] for f in found)
    print(f"{len(decks)} decks: {c['core']} comuns, {c['adapted']} de preencher, {c['client']} de um cliente só. Veja {out / 'report.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
