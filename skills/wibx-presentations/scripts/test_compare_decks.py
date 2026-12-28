#!/usr/bin/env python3
"""Testa o compare_decks.py com decks inventados: python3 test_compare_decks.py"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import compare_decks as cd  # noqa: E402

COVER = '<section class="slide cover active"><h1>Proposta para {c}</h1><p>Um app da casa, pronto para usar.</p></section>'
WHO = '<section class="slide who"><h2>Quem é a Exemplo Co</h2><ul><li>Dez anos de mercado</li><li>Três produtos no ar</li><li>{x}</li></ul><footer class="foot"><span class="pg">{n}</span></footer></section>'
VALUE = '<section class="slide value"><div class="head"><h2>{t}</h2></div><div class="card"><p>{a}</p></div><div class="card"><p>{b}</p></div><footer class="foot">Proposta para {c}</footer></section>'
MAP = '<section class="slide map"><img src="mapa.png"></section>'
END = '<section class="slide end"><h2>Próximo passo</h2><p>Marcar uma conversa de trinta minutos com o time.</p></section>'


def deck(*slides):
    return "<!doctype html><html><head><style>.slide{}</style></head><body><script>'<section class=\"slide\">'</script><div id='deckStage'>" + "".join(slides) + "</div></body></html>"


def value(c, t, a, b):
    return VALUE.format(c=c, t=t, a=a, b=b)


class CompareDecks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        new = "Suporte todos os dias"
        self.put("padaria.html", deck(COVER.format(c="Padaria Sol"), WHO.format(x=new, n=2), value("Padaria Sol", "O que a Padaria Sol ganha com o app", "Quem compra pão volta mais vezes na semana", "O troco vira ponto"), MAP,
                                      '<section class="slide x"><h2>Forno aberto ao público</h2><table><tr><td>sábado</td></tr></table></section>', END))
        self.put("oficina.html", deck(COVER.format(c="Oficina Lua"), WHO.format(x=new, n=2), value("Oficina Lua", "O que a Oficina Lua ganha com o app", "Quem troca o óleo volta na revisão", "O orçamento chega no celular"), MAP, END))
        self.put("escola.html", deck(COVER.format(c="Escola Mar"), WHO.format(x="Suporte em horário comercial", n=2), value("Escola Mar", "O que a Escola Mar ganha com o app", "Quem indica um aluno ganha desconto", "A agenda da turma fica à mão"), END))
        self.put("padaria-velha.html", deck(COVER.format(c="Padaria Sol"), '<section class="slide"><h2>Slide aposentado</h2></section>'))
        self.meta = {"padaria.html": {"client": "Padaria Sol", "date": "2026-12-10"}, "oficina.html": {"client": "Oficina Lua", "date": "2026-11-01"},
                     "escola.html": {"client": "Escola Mar", "date": "2026-10-01"}, "padaria-velha.html": {"client": "Padaria Sol", "date": "2026-01-01"}}
        self.put("decks.json", json.dumps(self.meta))

    def put(self, name, body):
        (self.dir / name).write_text(body, encoding="utf-8")

    def kinds(self, share=0.6):
        decks, skipped = cd.load(self.dir)
        found = cd.classify(cd.group(decks), len(decks), share)
        return decks, skipped, found, {f["slides"][0]["title"]: f["kind"] for f in found}

    def test_shared_adapted_and_client_slides(self):
        decks, skipped, found, kinds = self.kinds()
        self.assertEqual([d["client"] for d in decks], ["Padaria Sol", "Oficina Lua", "Escola Mar"])
        self.assertEqual(skipped, ["padaria-velha.html"])
        self.assertEqual(kinds, {"Proposta para Padaria Sol": "adapted", "Quem é a Exemplo Co": "core", "O que a Padaria Sol ganha com o app": "adapted",
                                 "Slide 4": "core", "Forno aberto ao público": "client", "Próximo passo": "core"})

    def test_no_slide_is_ready_and_the_client_name_is_flagged(self):
        decks, _, found, _ = self.kinds()
        slides = {o["title"]: o for o in cd.outline(found, [d["client"] for d in decks]) if o["kind"] != "client"}
        self.assertFalse(any(o["cleared"] for o in slides.values()))
        cover = slides["Proposta para Padaria Sol"]["to_clear"]
        self.assertEqual(cover["clients"], ["Padaria Sol"])
        self.assertEqual(cover["differs"], ["escola", "lua", "mar", "oficina", "padaria", "sol"])
        self.assertEqual(slides["Próximo passo"]["to_clear"], {"clients": [], "differs": [], "figures": [], "images": 0})
        self.assertIn("comercial", slides["Quem é a Exemplo Co"]["to_clear"]["differs"])
        self.assertEqual(slides["Slide 4"]["to_clear"]["images"], 1)

    def test_price_and_other_client_name_in_a_shared_slide_are_flagged(self):
        price = '<section class="slide price"><h2>Quanto custa</h2><p>A partir de {v} por mês, até {d}, como na Oficina Lua: 12% de volta em 3 mil lojas.</p></section>'
        for f, v, d in (("padaria.html", "R$ 4.900,00", "31/12/2026"), ("oficina.html", "R$ 7.200,00", "30/11/2026"), ("escola.html", "R$ 4.900,00", "31/10/2026")):
            self.put(f, deck(price.format(v=v, d=d)))
        decks, _, found, kinds = self.kinds()
        c = cd.to_clear(found[0]["slides"], [d["client"] for d in decks])
        self.assertEqual(c["clients"], ["Oficina Lua"])
        self.assertEqual(c["figures"], ["12%", "3 mil", "31/12/2026", "R$ 4.900,00"])
        self.assertIn("7", c["differs"])

    def test_client_name_outside_the_visible_text_is_flagged(self):
        hidden = ('<img src="logo-oficina-lua.png">', '<img src="a.png" alt="Padaria Sol">', "<!-- Escola Mar -->", '<footer class="foot">Oficina Lua, 12/2026</footer>')
        for extra in hidden:
            with self.subTest(extra):
                for f in ("padaria.html", "oficina.html", "escola.html"):
                    self.put(f, deck(f'<section class="slide"><h2>Quem somos nós de verdade</h2>{extra}</section>'))
                decks, _, found, _ = self.kinds()
                c = cd.to_clear(found[0]["slides"], [d["client"] for d in decks])
                self.assertEqual(len(c["clients"]), 1)
        self.assertEqual(c["figures"], ["12/2026"])

    def test_client_slot_before_a_shared_slide_does_not_hide_the_name(self):
        end = '<section class="slide end"><h2>Próximo passo</h2><p>Marcar uma conversa de trinta minutos com o time.</p><footer class="foot">Oficina Lua</footer></section>'
        own = '<section class="slide x"><h2>Forno aberto ao público</h2><table><tr><td>sábado</td></tr></table></section>'
        self.put("padaria.html", deck(MAP, own, end))
        self.put("oficina.html", deck(MAP, end))
        self.put("escola.html", deck(MAP, end))
        decks, _, found, _ = self.kinds()
        out = cd.outline(found, [d["client"] for d in decks])
        self.assertEqual([o["kind"] for o in out], ["core", "client", "core"])
        self.assertEqual(out[2]["to_clear"]["clients"], ["Oficina Lua"])

    def test_check_fails_until_every_slide_is_cleared(self):
        run = lambda *a: subprocess.run([sys.executable, str(HERE / "compare_decks.py"), *map(str, a)], capture_output=True, text=True)  # noqa: E731
        self.assertEqual(run(self.dir).returncode, 0)
        path = self.dir / "outline.json"
        r = run("--check", path)
        self.assertEqual(r.returncode, 1)
        self.assertIn("Próximo passo", r.stderr)
        path.write_text(path.read_text(encoding="utf-8").replace('"cleared": false', '"cleared": true'), encoding="utf-8")
        self.assertEqual(run("--check", path).returncode, 0)

    def test_refuses_to_write_inside_a_git_tree(self):
        repo = self.dir / "repo"
        (repo / ".git").mkdir(parents=True)
        r = subprocess.run([sys.executable, str(HERE / "compare_decks.py"), str(self.dir), "--out", str(repo / "a/b")], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("repositório git", r.stderr)
        self.assertFalse((repo / "a").exists())

    def test_newest_version_represents_the_group(self):
        *_, found, _ = self.kinds()
        who = next(f["slides"] for f in found if f["slides"][0]["title"] == "Quem é a Exemplo Co")
        self.assertEqual(len(who), 3)
        self.assertIn("Suporte todos os dias", who[0]["text"])

    def test_outline_keeps_order_and_marks_the_client_slot(self):
        *_, found, _ = self.kinds()
        self.assertEqual([o["kind"] for o in cd.outline(found, [])], ["adapted", "core", "adapted", "core", "client", "core"])

    def test_one_slide_per_deck_in_a_group(self):
        self.put("padaria.html", deck(END, END, COVER.format(c="Padaria Sol")))
        *_, found, _ = self.kinds()
        for f in found:
            self.assertEqual(len({s["deck"] for s in f["slides"]}), len(f["slides"]))

    def test_command_writes_the_report(self):
        r = subprocess.run([sys.executable, str(HERE / "compare_decks.py"), str(self.dir), "--out", str(self.dir / "out")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        text = (self.dir / "out/report.md").read_text(encoding="utf-8")
        self.assertIn("3 comuns, 2 de preencher, 1 de um cliente só", r.stdout)
        self.assertIn("Quem troca o óleo volta na revisão", text)
        self.assertIn("TEM NOME DE CLIENTE: Padaria Sol", text)
        self.assertIn("5. Forno aberto ao público", text)
        self.assertNotIn("Slide aposentado", text)

    def test_refuses_a_single_client(self):
        for f in ("oficina.html", "escola.html"):
            (self.dir / f).unlink()
            self.meta.pop(f)
        self.put("decks.json", json.dumps(self.meta))
        r = subprocess.run([sys.executable, str(HERE / "compare_decks.py"), str(self.dir)], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("pelo menos dois clientes", r.stderr)


if __name__ == "__main__":
    unittest.main()
