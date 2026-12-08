#!/usr/bin/env python3
"""Wireframe de qualquer objeto, na cor da marca (lições C6). Só stdlib.

Uso:
  python3 wireframe.py --shape coin|globe|phone|card  -o objeto.svg [--json objeto.json]
  python3 wireframe.py modelo.obj|.stl|.glb           -o objeto.svg [--json objeto.json]
  opções: --yaw 28 --pitch 22 (graus) · --angle 25 (dobra mínima) · --wire (todas as arestas de polígono)
          --size 800 · --stroke 1.4 · --title "Moeda Wibx" · --simplify 150 (modelo pesado)
  python3 wireframe.py --selftest

O desenho é o de um desenhista: contorno, dobras acima de --angle e silhueta; face de trás não aparece
(faces opacas pintadas de trás para frente, com a cor de --wf-fill). Saída:
- SVG com traço em currentColor e preenchimento var(--wf-fill): a cor vem do deck (D8), nítido em
  qualquer tamanho, e é o quadro parado de PDF e reduced-motion;
- JSON opcional para templates/wibx-objects/wireframe.js girar o objeto no slide.
Mesma ideia do linework (github.com/isaacrowntree/linework, MIT): arestas de dobra, silhueta e
pintor; escrito do zero para não trazer dependência. Modelos de terceiros: só CC0 ou com licença
registrada ao lado do arquivo.
"""
import argparse
import base64
import json
import math
import re
import struct
import sys
from pathlib import Path


# ---------- leitura ----------

def read_obj(text):
    vs, fs = [], []
    for line in text.splitlines():
        p = line.split()
        if not p:
            continue
        if p[0] == "v":
            vs.append(tuple(float(x) for x in p[1:4]))
        elif p[0] == "f":
            idx = [int(t.split("/")[0]) for t in p[1:]]
            fs.append([i - 1 if i > 0 else len(vs) + i for i in idx])
    return vs, fs


def read_stl(data):
    vs, fs = [], []
    if len(data) >= 84 and 84 + 50 * struct.unpack("<I", data[80:84])[0] == len(data):
        for i in range(struct.unpack("<I", data[80:84])[0]):
            o = 84 + 50 * i + 12
            tri = [struct.unpack("<3f", data[o + 12 * k: o + 12 * k + 12]) for k in range(3)]
            fs.append([len(vs), len(vs) + 1, len(vs) + 2])
            vs += tri
        return vs, fs
    pts = [tuple(float(x) for x in l.split()[1:4]) for l in data.decode("utf-8", "ignore").splitlines() if l.strip().startswith("vertex")]
    for i in range(0, len(pts) - 2, 3):
        fs.append([i, i + 1, i + 2])
    return pts, fs


def _mat_mul(a, b):
    return [sum(a[r + 4 * k] * b[k + 4 * c] for k in range(4)) for c in range(4) for r in range(4)]


def _node_matrix(n):
    if "matrix" in n:
        return n["matrix"]
    tx, ty, tz = n.get("translation", (0, 0, 0))
    x, y, z, w = n.get("rotation", (0, 0, 0, 1))
    sx, sy, sz = n.get("scale", (1, 1, 1))
    r = [1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w), 0,
         2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w), 0,
         2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y), 0, 0, 0, 0, 1]
    s = [sx, 0, 0, 0, 0, sy, 0, 0, 0, 0, sz, 0, 0, 0, 0, 1]
    t = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, tx, ty, tz, 1]
    return _mat_mul(t, _mat_mul(r, s))


def read_glb(data):
    """GLB com buffer embutido, triângulos, transformações de nó. Sem Draco."""
    if data[:4] != b"glTF":
        raise ValueError("não é GLB")
    jlen = struct.unpack("<I", data[12:16])[0]
    gl = json.loads(data[20:20 + jlen])
    o = 20 + jlen
    binb = data[o + 8: o + 8 + struct.unpack("<I", data[o:o + 4])[0]] if o < len(data) else b""

    def acc(i):
        a = gl["accessors"][i]
        bv = gl["bufferViews"][a["bufferView"]]
        comp = {5121: "B", 5123: "H", 5125: "I", 5126: "f"}[a["componentType"]]
        n = {"SCALAR": 1, "VEC3": 3}[a["type"]]
        size = struct.calcsize("<" + comp) * n
        stride = bv.get("byteStride", size)
        start = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        return [struct.unpack_from("<" + comp * n, binb, start + stride * k) for k in range(a["count"])]

    vs, fs = [], []

    def walk(ni, m):
        n = gl["nodes"][ni]
        m = _mat_mul(m, _node_matrix(n))
        if "mesh" in n:
            for pr in gl["meshes"][n["mesh"]]["primitives"]:
                if pr.get("mode", 4) != 4 or "extensions" in pr:
                    continue
                base = len(vs)
                for x, y, z in acc(pr["attributes"]["POSITION"]):
                    vs.append(tuple(m[r] * x + m[r + 4] * y + m[r + 8] * z + m[r + 12] for r in range(3)))
                idx = [i[0] for i in acc(pr["indices"])] if "indices" in pr else list(range(len(vs) - base))
                fs.extend([base + idx[k], base + idx[k + 1], base + idx[k + 2]] for k in range(0, len(idx) - 2, 3))
        for c in n.get("children", []):
            walk(c, m)

    scene = gl["scenes"][gl.get("scene", 0)]
    for ni in scene["nodes"]:
        walk(ni, [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1])
    return vs, fs


# ---------- formas prontas ----------

def lathe(profile, seg):
    """Gira um perfil (r, y), ordenado de cima para baixo, em volta do eixo Y."""
    vs, fs, ring = [], [], []
    for r, y in profile:
        if r == 0:
            ring.append([len(vs)] * seg)
            vs.append((0.0, y, 0.0))
        else:
            ring.append(list(range(len(vs), len(vs) + seg)))
            vs += [(r * math.cos(2 * math.pi * j / seg), y, r * math.sin(2 * math.pi * j / seg)) for j in range(seg)]
    for i in range(len(profile) - 1):
        for j in range(seg):
            k = (j + 1) % seg
            q = [ring[i][j], ring[i][k], ring[i + 1][k], ring[i + 1][j]]
            q = [v for n, v in enumerate(q) if v not in q[:n]]
            if len(q) >= 3:
                fs.append(q)
    return vs, fs


def slab(w, h, rad, d, z0=0.0, cseg=6):
    """Placa de cantos arredondados (celular, cartão), frente em z0 + d."""
    pts = []
    for cx, cy, a0 in ((w / 2 - rad, h / 2 - rad, 0), (-w / 2 + rad, h / 2 - rad, 90), (-w / 2 + rad, -h / 2 + rad, 180), (w / 2 - rad, -h / 2 + rad, 270)):
        pts += [(cx + rad * math.cos(math.radians(a0 + 90 * t / cseg)), cy + rad * math.sin(math.radians(a0 + 90 * t / cseg))) for t in range(cseg + 1)]
    n = len(pts)
    vs = [(x, y, z0 + d) for x, y in pts] + [(x, y, z0) for x, y in pts]
    fs = [list(range(n)), list(range(2 * n - 1, n - 1, -1))]
    fs += [[(i + 1) % n, i, n + i, n + (i + 1) % n] for i in range(n)]
    return vs, fs


def merge(*meshes):
    vs, fs = [], []
    for mv, mf in meshes:
        fs += [[i + len(vs) for i in f] for f in mf]
        vs += mv
    return vs, fs


def shape(name):
    if name == "coin":
        h, l = 0.11, 0.035
        top = [(0, h), (0.07, h), (0.3, h), (0.52, h), (0.72, h), (0.78, h + l), (0.95, h + l), (1, h)]
        prof = top + [(1, -h)] + [(r, -y) for r, y in reversed(top)]
        return lathe(prof, 56), True
    if name == "globe":
        prof = [(math.sin(math.pi * i / 12), math.cos(math.pi * i / 12)) for i in range(13)]
        return lathe([(0 if i in (0, 12) else r, y) for i, (r, y) in enumerate(prof)], 24), True
    if name == "phone":
        return merge(slab(0.98, 2.0, 0.16, 0.11), slab(0.88, 1.88, 0.11, 0.006, 0.11),
                     slab(0.26, 0.07, 0.035, 0.006, 0.116, 3)), False
    if name == "card":
        return merge(slab(1.7, 1.07, 0.09, 0.03), slab(0.28, 0.21, 0.03, 0.006, 0.03, 3)), False
    raise ValueError(f"forma desconhecida: {name}")


# ---------- geometria ----------

def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def normal(pts):
    nx = ny = nz = 0.0
    for i, a in enumerate(pts):
        b = pts[(i + 1) % len(pts)]
        nx += (a[1] - b[1]) * (a[2] + b[2]); ny += (a[2] - b[2]) * (a[0] + b[0]); nz += (a[0] - b[0]) * (a[1] + b[1])
    m = math.sqrt(nx * nx + ny * ny + nz * nz) or 1
    return (nx / m, ny / m, nz / m)


def orient(vs, faces):
    """Mesmo sentido em faces vizinhas (aresta percorrida ao contrário) e normal para fora (volume > 0)."""
    by_edge = {}
    for fi, f in enumerate(faces):
        for k in range(len(f)):
            by_edge.setdefault(frozenset((f[k], f[(k + 1) % len(f)])), []).append(fi)
    done = [False] * len(faces)
    for s in range(len(faces)):
        if done[s]:
            continue
        done[s], stack, comp = True, [s], [s]
        while stack:
            fi = stack.pop(); f = faces[fi]
            for k in range(len(f)):
                a, b = f[k], f[(k + 1) % len(f)]
                for gj in by_edge[frozenset((a, b))]:
                    if done[gj]:
                        continue
                    g = faces[gj]
                    same = any(g[q] == a and g[(q + 1) % len(g)] == b for q in range(len(g)))
                    if same:
                        faces[gj] = g[::-1]
                    done[gj] = True; stack.append(gj); comp.append(gj)
        vol = 0.0
        for fi in comp:
            f = faces[fi]; a = vs[f[0]]
            for k in range(1, len(f) - 1):
                b, c = vs[f[k]], vs[f[k + 1]]
                vol += a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0])
        if vol < 0:
            for fi in comp:
                faces[fi] = faces[fi][::-1]
    return faces


def prepare(vs, fs, angle, wire, swap_yz=False, simplify=0):
    """Solda, centra, normaliza e marca as arestas fixas (borda e dobra).

    simplify=N junta os vértices numa grade de N células por eixo (agrupamento de vértices):
    modelo pesado cai para poucas mil faces, ao custo de detalhe menor que 1/N do objeto.
    """
    if swap_yz:
        vs = [(x, z, -y) for x, y, z in vs]
    lo = [min(v[i] for v in vs) for i in range(3)]
    hi = [max(v[i] for v in vs) for i in range(3)]
    c = [(lo[i] + hi[i]) / 2 for i in range(3)]
    s = max(hi[i] - lo[i] for i in range(3)) or 1
    grid = 1.0 / simplify if simplify else 1e-4
    key, out, remap = {}, [], []
    for v in vs:
        p = tuple((v[i] - c[i]) / s for i in range(3))
        k = tuple(round(x / grid) for x in p)
        if k not in key:
            key[k] = len(out); out.append((p[0], -p[1], p[2]))  # y para baixo (tela)
        remap.append(key[k])
    faces, seen = [], set()
    for f in fs:
        g = [remap[i] for i in f]
        g = [v for n, v in enumerate(g) if v != g[n - 1]] if len(g) > 1 else g
        k = frozenset(g)
        if len(k) >= 3 and len(k) == len(g) and k not in seen:  # sem degenerada nem repetida (a grade cria as duas)
            seen.add(k); faces.append(g)
    faces = orient(out, faces)
    norms = [normal([out[i] for i in f]) for f in faces]
    owner = {}
    for fi, f in enumerate(faces):
        for k in range(len(f)):
            a, b = f[k], f[(k + 1) % len(f)]
            owner.setdefault((min(a, b), max(a, b)), []).append(fi)
    thr = math.cos(math.radians(1 if wire else angle))
    edges, closed = [], True
    for (a, b), fl in owner.items():
        if len(fl) != 2:
            closed = False
            edges.append([a, b, fl[0], -1, 1])
        else:
            bent = dot(norms[fl[0]], norms[fl[1]]) < thr
            # --wire: toda aresta de polígono conta; só cai a diagonal entre dois triângulos no mesmo plano
            diagonal = len(faces[fl[0]]) == 3 and len(faces[fl[1]]) == 3
            fixed = bent or (wire and not diagonal)
            edges.append([a, b, fl[0], fl[1], 1 if fixed else 0])
    return {"v": [[round(x, 5) for x in p] for p in out], "f": faces, "e": edges, "closed": closed}


def render_svg(m, yaw, pitch, size, stroke, title, desc=None):
    cy_, sy_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    f = 4.0
    R = []
    for x, y, z in m["v"]:
        x, z = x * cy_ + z * sy_, -x * sy_ + z * cy_
        y, z = y * cp + z * sp, -y * sp + z * cp  # pitch > 0 olha de cima (y da tela para baixo)
        R.append((x, y, z))
    k = size * 0.8
    P = [(size / 2 + k * x * f / (f - z), size / 2 + k * y * f / (f - z)) for x, y, z in R]
    cam = (0, 0, f)
    front = []
    for face in m["f"]:
        pts = [R[i] for i in face]
        front.append(dot(normal(pts), sub(cam, pts[0])) > 0)
    per_face = {}
    for a, b, fa, fb, fixed in m["e"]:
        sil = fb >= 0 and front[fa] != front[fb]
        if fixed or sil:
            for fi in (fa, fb):
                if fi >= 0:
                    per_face.setdefault(fi, []).append((a, b))
    order = sorted(range(len(m["f"])), key=lambda i: sum(R[j][2] for j in m["f"][i]) / len(m["f"][i]))
    fmt = lambda p: f"{p[0]:.0f} {p[1]:.0f}"
    body, run = [], []  # faces seguidas sem aresta viram um só preenchimento (mesma cor, ordem não importa)
    for i in order:
        if m["closed"] and not front[i]:
            continue
        run.append("M" + "L".join(fmt(P[j]) for j in m["f"][i]) + "Z")
        e = per_face.get(i)
        if e:
            body.append(f'<path class="wf-f" d="{"".join(run)}"/><path class="wf-e" d="' + "".join(f"M{fmt(P[a])}L{fmt(P[b])}" for a, b in e) + '"/>')
            run = []
    if run:
        body.append(f'<path class="wf-f" d="{"".join(run)}"/>')
    import unicodedata as _ud
    slug = re.sub(r"[^a-z0-9]+", "-", _ud.normalize("NFD", title.lower()).encode("ascii", "ignore").decode()).strip("-") or "obj"
    desc = desc or f"Wireframe de {title.lower()}, em traço da cor da marca."
    return (f'<svg class="wf" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" role="img" '
            f'aria-labelledby="wf-{slug}-t wf-{slug}-d"><title id="wf-{slug}-t">{title}</title><desc id="wf-{slug}-d">{desc}</desc>'
            f'<style>.wf-f{{fill:var(--wf-fill,#000)}}.wf-e{{fill:none;stroke:currentColor;stroke-width:{stroke};'
            f'stroke-linecap:round;vector-effect:non-scaling-stroke}}</style>{"".join(body)}</svg>\n')


def load(args):
    if args.shape:
        (vs, fs), wire = shape(args.shape)
        return vs, fs, wire or args.wire, args.shape
    p = Path(args.model)
    ext = p.suffix.lower()
    vs, fs = read_obj(p.read_text()) if ext == ".obj" else read_stl(p.read_bytes()) if ext == ".stl" else read_glb(p.read_bytes()) if ext == ".glb" else (None, None)
    if vs is None:
        sys.exit("formato não suportado (OBJ, STL ou GLB)")
    return vs, fs, args.wire, p.stem


# ---------- teste ----------

def selftest():
    fails = []
    cube_v = [(x, y, z) for x in (0, 1) for y in (0, 1) for z in (0, 1)]
    quads = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]
    tris = [t for q in quads for t in ([q[0], q[1], q[2]], [q[0], q[2], q[3]])]
    m = prepare(cube_v, tris, 25, False)
    fixed = sum(e[4] for e in m["e"])
    if fixed != 12:
        fails.append(f"cubo triangulado: esperado 12 arestas de dobra, veio {fixed}")
    if not m["closed"]:
        fails.append("cubo devia ser fechado")
    svg = render_svg(m, 30, 20, 400, 1.4, "cubo")
    vis = sum(d.count("Z") for d in re.findall(r'class="wf-f" d="([^"]*)"', svg))
    if vis != 6:  # 3 faces de quadrado visíveis, 2 triângulos cada
        fails.append(f"cubo visto de quina: esperado 6 triângulos visíveis, veio {vis}")
    for name in ("coin", "globe", "phone", "card"):
        (vs, fs), wire = shape(name)
        mm = prepare(vs, fs, 25, wire)
        if not mm["closed"]:
            fails.append(f"{name}: malha aberta")
        if "wf-e" not in render_svg(mm, 28, 22, 400, 1.4, name):
            fails.append(f"{name}: sem aresta")
    (gv0, gf0), _ = shape("globe")
    full, simp = prepare(gv0, gf0, 25, True), prepare(gv0, gf0, 25, True, simplify=8)
    if not len(simp["f"]) < len(full["f"]):
        fails.append(f"--simplify 8 no globo: esperado menos faces, veio {len(simp['f'])} de {len(full['f'])}")
    obj = "v 0 0 0\nv 1 0 0\nv 0 1 0\nf 1 2 3\n"
    mo = prepare(*read_obj(obj), 25, False)
    if mo["closed"] or len(mo["e"]) != 3:
        fails.append("triângulo solto: esperado aberto com 3 arestas")
    stl = b"\0" * 80 + struct.pack("<I", 1) + struct.pack("<12fH", 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0)
    if len(read_stl(stl)[1]) != 1:
        fails.append("STL binário: esperado 1 triângulo")
    pos = struct.pack("<9f", 0, 0, 0, 1, 0, 0, 0, 1, 0)
    gj = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "translation": [5, 0, 0]}],
          "meshes": [{"primitives": [{"attributes": {"POSITION": 0}}]}], "buffers": [{"byteLength": 36}],
          "bufferViews": [{"buffer": 0, "byteLength": 36}], "accessors": [{"bufferView": 0, "componentType": 5126, "count": 3, "type": "VEC3"}]}
    js = json.dumps(gj).encode(); js += b" " * (-len(js) % 4)
    glb = b"glTF" + struct.pack("<II", 2, 12 + 8 + len(js) + 8 + 36) + struct.pack("<I", len(js)) + b"JSON" + js + struct.pack("<I", 36) + b"BIN\0" + pos
    gv, gf = read_glb(glb)
    if len(gf) != 1 or abs(gv[0][0] - 5) > 1e-6:
        fails.append(f"GLB: esperado 1 triângulo transladado em x=5, veio {gv[:1]}")
    print("selftest:", "OK" if not fails else "FALHOU\n  " + "\n  ".join(fails))
    sys.exit(1 if fails else 0)


def main():
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("model", nargs="?")
    ap.add_argument("--shape", choices=["coin", "globe", "phone", "card"])
    ap.add_argument("-o", "--out")
    ap.add_argument("--json")
    ap.add_argument("--yaw", type=float, default=28)
    ap.add_argument("--pitch", type=float, default=22)
    ap.add_argument("--angle", type=float, default=25)
    ap.add_argument("--wire", action="store_true")
    ap.add_argument("--z-up", action="store_true", help="modelo com Z para cima (STL de CAD)")
    ap.add_argument("--size", type=int, default=800)
    ap.add_argument("--stroke", type=float, default=1.4)
    ap.add_argument("--title")
    ap.add_argument("--desc", help="descrição para leitor de tela (A4)")
    ap.add_argument("--simplify", type=int, default=0, metavar="N", help="junta vértices numa grade N×N×N (modelo pesado: 100 a 200)")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
    if not (a.model or a.shape) or not (a.out or a.json):
        ap.error("informe um modelo ou --shape, e -o e/ou --json")
    vs, fs, wire, name = load(a)
    m = prepare(vs, fs, a.angle, wire, a.z_up, a.simplify)
    if len(m['f']) > 20000:
        print(f"aviso: {len(m['f'])} faces; o SVG fica pesado. Use --simplify 150 (ou menor) ou um modelo low-poly.", file=sys.stderr)
    if a.out:
        svg = render_svg(m, a.yaw, a.pitch, a.size, a.stroke, a.title or name, a.desc)
        Path(a.out).write_text(svg)
        print(f"{a.out}: {len(m['f'])} faces, {sum(e[4] for e in m['e'])} arestas fixas, {len(svg) // 1024} KB")
    if a.json:
        Path(a.json).write_text(json.dumps({"v": m["v"], "f": m["f"], "e": m["e"], "closed": m["closed"],
                                            "yaw": a.yaw, "pitch": a.pitch}, separators=(",", ":")))
        print(f"{a.json}: {Path(a.json).stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
