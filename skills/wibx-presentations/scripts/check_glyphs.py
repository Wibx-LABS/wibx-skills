#!/usr/bin/env python3
"""Confere se uma fonte tem os caracteres do português antes de propô-la (lições D9).

Uso:
  python3 check_glyphs.py fonte.ttf [fonte2.otf ...] [--extra "texto real do deck"]
  python3 check_glyphs.py --selftest

Lê a tabela cmap da fonte (TTF, OTF ou WOFF; só stdlib). WOFF2 usa Brotli, que não está na stdlib:
converta antes, ou baixe a TTF/OTF da mesma família. Sai com 1 se faltar letra ou acento; pontuação
faltando é só aviso. Origem: check_glyphs.py do CreativeCode V5 (lição K2: Mortend e Archimoto
chegaram sem acento e só deu para ver com o logo montado), reescrito sem Pillow.
"""
import argparse
import struct
import sys
import zlib
from pathlib import Path

BASE = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
PT = "ÁÂÃÀÉÊÍÓÔÕÚÜÇáâãàéêíóôõúüç"
PUNCT = ".,:;!?'\"()[]/&@#%$€+=*°ºª_|<>×·"


def tables(data: bytes) -> dict[str, bytes]:
    tag = data[:4]
    if tag == b"wOF2":
        raise ValueError("WOFF2 precisa de Brotli: use a TTF/OTF da família")
    out = {}
    if tag == b"wOFF":
        n = struct.unpack(">H", data[12:14])[0]
        for i in range(n):
            t, off, clen, olen, _ = struct.unpack(">4sIIII", data[44 + 20 * i: 64 + 20 * i])
            raw = data[off: off + clen]
            out[t.decode("latin-1")] = zlib.decompress(raw) if clen < olen else raw
        return out
    if tag not in (b"\x00\x01\x00\x00", b"OTTO", b"true"):
        raise ValueError("não é TTF, OTF nem WOFF")
    n = struct.unpack(">H", data[4:6])[0]
    for i in range(n):
        t, _, off, ln = struct.unpack(">4sIII", data[12 + 16 * i: 28 + 16 * i])
        out[t.decode("latin-1")] = data[off: off + ln]
    return out


def codepoints(cmap: bytes) -> set[int]:
    """Formatos 4 (BMP) e 12 (completo) das subtabelas Unicode."""
    cps: set[int] = set()
    n = struct.unpack(">H", cmap[2:4])[0]
    for i in range(n):
        plat, enc, off = struct.unpack(">HHI", cmap[4 + 8 * i: 12 + 8 * i])
        if not (plat == 0 or (plat == 3 and enc in (1, 10))):
            continue
        fmt = struct.unpack(">H", cmap[off: off + 2])[0]
        if fmt == 4:
            seg2 = struct.unpack(">H", cmap[off + 6: off + 8])[0]
            ends = struct.unpack(f">{seg2 // 2}H", cmap[off + 14: off + 14 + seg2])
            p = off + 16 + seg2
            starts = struct.unpack(f">{seg2 // 2}H", cmap[p: p + seg2])
            deltas = struct.unpack(f">{seg2 // 2}h", cmap[p + seg2: p + 2 * seg2])
            ro_at = p + 2 * seg2
            ranges = struct.unpack(f">{seg2 // 2}H", cmap[ro_at: ro_at + seg2])
            for k, (s, e) in enumerate(zip(starts, ends)):
                for c in range(s, e + 1):
                    if c == 0xFFFF:
                        continue
                    if ranges[k] == 0:
                        g = (c + deltas[k]) & 0xFFFF
                    else:
                        gp = ro_at + 2 * k + ranges[k] + 2 * (c - s)
                        g = struct.unpack(">H", cmap[gp: gp + 2])[0]
                        g = (g + deltas[k]) & 0xFFFF if g else 0
                    if g:
                        cps.add(c)
        elif fmt == 12:
            ng = struct.unpack(">I", cmap[off + 12: off + 16])[0]
            for j in range(ng):
                s, e, g = struct.unpack(">III", cmap[off + 16 + 12 * j: off + 28 + 12 * j])
                cps.update(range(s, e + 1) if g else range(s + 1, e + 1))
    return cps


def check(path: Path, extra: str = "") -> bool:
    cps = codepoints(tables(path.read_bytes())["cmap"])
    groups = {"básico": BASE, "acentos PT-BR": PT, "pontuação": PUNCT}
    if extra:
        groups["texto do deck"] = "".join(sorted(set(extra) - {" ", "\n"}))
    print(path)
    ok = True
    for name, chars in groups.items():
        miss = [c for c in chars if ord(c) not in cps]
        print(f"  {'OK' if not miss else 'FALTA':5} {name:15} {''.join(miss)}")
        ok &= not miss or name == "pontuação"
    print("  =>", "serve para português" if ok else "NÃO serve para português sem ajuste (lições D9)")
    return ok


def _font(chars: str) -> bytes:
    """TTF mínima só com cmap formato 4, para o selftest."""
    cs = sorted({ord(c) for c in chars}) + [0xFFFF]
    seg = len(cs)
    sub = struct.pack(">HHHHHHH", 4, 16 + 8 * seg, 0, 2 * seg, 0, 0, 0)
    sub += struct.pack(f">{seg}H", *cs) + b"\0\0" + struct.pack(f">{seg}H", *cs)
    sub += struct.pack(f">{seg}h", *[(1 - c) if c != 0xFFFF else 1 for c in cs]) + struct.pack(f">{seg}H", *[0] * seg)
    cmap = struct.pack(">HHHHI", 0, 1, 3, 1, 12) + sub
    return b"\x00\x01\x00\x00" + struct.pack(">HHHH", 1, 16, 0, 0) + struct.pack(">4sIII", b"cmap", 0, 28, len(cmap)) + cmap


def selftest() -> None:
    import io
    import tempfile
    from contextlib import redirect_stdout
    fails = []
    with tempfile.TemporaryDirectory() as d:
        for name, chars, want in (("completa", BASE + PT + PUNCT, True), ("sem acento", BASE + PUNCT, False)):
            p = Path(d) / f"{name}.ttf"
            p.write_bytes(_font(chars))
            with redirect_stdout(io.StringIO()):
                got = check(p)
            if got is not want:
                fails.append(f"{name}: esperado {want}, veio {got}")
        p = Path(d) / "x.woff2"
        p.write_bytes(b"wOF2" + b"\0" * 60)
        try:
            check(p)
            fails.append("woff2: esperado erro claro")
        except ValueError:
            pass
    print("selftest:", "OK" if not fails else "FALHOU\n  " + "\n  ".join(fails))
    sys.exit(1 if fails else 0)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("fonts", nargs="*")
    ap.add_argument("--extra", default="", help="texto real do deck (marca, títulos)")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
    if not a.fonts:
        sys.exit(__doc__)
    ok = True
    for f in a.fonts:
        try:
            ok &= check(Path(f), a.extra)
        except (ValueError, KeyError, struct.error) as e:
            print(f"{f}: {e}")
            ok = False
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
