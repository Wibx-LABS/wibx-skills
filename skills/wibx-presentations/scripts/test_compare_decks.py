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
        self.assertEqual(kinds, {"Proposta para Padaria Sol": "core", "Quem é a Exemplo Co": "core", "O que a Padaria Sol ganha com o app": "adapted",
                                 "Slide 4": "core", "Forno aberto ao público": "client", "Próximo passo": "core"})

    def test_newest_version_represents_the_group(self):
        *_, found, _ = self.kinds()
        who = next(f["slides"] for f in found if f["slides"][0]["title"] == "Quem é a Exemplo Co")
        self.assertEqual(len(who), 3)
        self.assertIn("Suporte todos os dias", who[0]["text"])

    def test_outline_keeps_order_and_marks_the_client_slot(self):
        *_, found, _ = self.kinds()
        self.assertEqual([o["kind"] for o in cd.outline(found)], ["core", "core", "adapted", "core", "client", "core"])

    def test_one_slide_per_deck_in_a_group(self):
        self.put("padaria.html", deck(END, END, COVER.format(c="Padaria Sol")))
        *_, found, _ = self.kinds()
        for f in found:
            self.assertEqual(len({s["deck"] for s in f["slides"]}), len(f["slides"]))

    def test_command_writes_the_report(self):
        r = subprocess.run([sys.executable, str(HERE / "compare_decks.py"), str(self.dir), "--out", str(self.dir / "out")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        text = (self.dir / "out/report.md").read_text(encoding="utf-8")
        self.assertIn("4 comuns, 1 de preencher, 1 de um cliente só", r.stdout)
        self.assertIn("Quem troca o óleo volta na revisão", text)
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
