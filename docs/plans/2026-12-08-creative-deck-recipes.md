# wibx-presentations ← Wibx Creative + creativecode V5: plano

Fecha o item pendente do spec `docs/specs/2026-12-07-multi-brand-decks-design.md` (receitas do
Wibx Creative), agora que a conta do Caio foi liberada, e traz a parte de deck do creativecode V5
(Matheus DOMM, zip "CreativeCode by DomM V5", recebido em 2026-12-08).

Branch `creative-deck-recipes`, worktree `.worktrees/creative-deck-recipes`, um commit por tarefa.

## Decisões do Caio (2026-12-08)

- O deck `BOOSTZONE ESPORTES/deck/BoostZone-Esportes.html` do Wibx Creative é a fonte oficial da
  identidade da BoostZone. Isso abre uma exceção ao antiobjetivo do spec ("copiar cor, fonte, texto
  ou logo do Wibx Creative"): para BoostZone e Uau Caixa, cor, fonte e logo vêm dos decks.
- Pacotes novos agora: BoostZone e Uau Caixa.
- Do V5 entra só o que serve a deck (Modo A), com a regra de outubro: merge seletivo, nada copiado
  por cima de arquivo existente. Modo B (site, app) e Modo C (branding, brandbook) ficam fora.

## Fontes

- Decks: 29 no Wibx Creative, 26 únicos por SHA-256 (3 cópias). Baixados para
  `~/LABS/_wibx-creative-decks/` (fora do repo: arquivos "só sócios", não vão para o git), índice em
  `_index.json`.
- Zip V5 extraído em `~/.hermes/cache/scratch/cc5/creativecode` (abaixo, `$CC`). Skill de destino
  `skills/wibx-presentations` (abaixo, `$SK`).

## Tarefas

- [x] 1. Inventário V5 × `$SK` (esta seção abaixo).
- [ ] 2. Análise dos 26 decks: captura headless e catálogo de receitas em
      `references/receitas-comerciais.md` (deck e slide de origem em cada receita).
- [ ] 3. Componentes animados padronizados no motor (`templates/`), sem marca, com QA.
- [ ] 4. Pacote BoostZone (`brands/boostzone/`), origem anotada.
- [ ] 5. Pacote Uau Caixa (`brands/uau-caixa/`), depois de checar a licença de Caixa Display/Text.
- [ ] 6. Merge seletivo do V5 (lista "Entra" abaixo).
- [ ] 7. Deck de exemplo por marca nova, `build.py` + `qa_static.py` + `qa_headless.mjs`, testes
      negativos de D1, spec atualizado, PR.

## Tarefa 1: inventário V5 × `$SK`

Método: `cmp`/`diff` de cada arquivo de `$CC/templates`, `$CC/scripts` e `$CC/references` com o
homônimo em `$SK` (fora de `vendor/`); lições comparadas por título (os IDs colidem porque o merge de
outubro renumerou as nossas).

### `$SK` já está à frente (fica o nosso)

Nos arquivos abaixo o diff mostra correções nossas que o V5 não tem; o V5 não traz nada novo além do
nome `creativecode`.

| Arquivo | O que só o nosso tem |
|---|---|
| `templates/controller.js` | contador no valor real sem GSAP (E5); dasharray com dois valores (A8); `--packet` por marca; hook que devolve um só tween |
| `templates/stage.css` | `box-sizing` (B7); pausa só com movimento ligado; `@page` 1920×1080 |
| `templates/duel*.{css,js,html}` | tokens do deck e prefixo `duel-` |
| `scripts/export_pdf.sh` | `CHROME=` configurável; sai 3 sem Pillow |
| `scripts/blender_to_webp.py` | acha o Blender.app; `--disable-autoexec` |
| `scripts/qa_browser.js` | B8, B9, D4 por marca (`meta apthtml-fonts`) |
| `scripts/qa_static.py` | D1 pelo `brands/<marca>/brand.json` (o V5 lê `~/.creativecode/brands/<slug>/BRAND.md`) |
| `scripts/brand_gallery.py`, `templates/diagrams.py`, `extract_svg.py`, `frames_to_webp.py`, `video_to_webp.py`, `check_verbatim.py` | só nome, caminho ou exemplo |

### Entra (tarefa 6)

| Item | Por quê | Cuidado |
|---|---|---|
| `scripts/strip_editor.py` | cópia "só apresentação" sem as ferramentas de edição (lição L5, nascida no deck BoostZone) | trocar `creativecode` por `apthtml` nos seletores |
| Correção J6 do `controller.js` (chave das edições com assinatura do texto original) | edições salvas caem no slide errado quando o deck muda | a chave `apthtml-edits-${SLUG}-v1` é restrição de outubro: ler a v1 uma vez e migrar, nunca apagar |
| `scripts/check_glyphs.py` | confere acento na fonte antes de usar; serve aos pacotes novos (Caixa Display/Text) | precisa de Pillow; sai com mensagem clara sem ele |
| `templates/kit.py` + `icon-anim.{css,js}` | ícones da marca animados e globo; fora em outubro porque a Wibx não tem ícones | só se a tarefa 4 ou 5 achar kit de ícones nos decks |
| Lições novas de deck: B7 (texto de card pequeno), E15, E16, E18 (PDF: gradiente, links, `mask`), E17 (fotos de equipe), F9 (barra do iPhone), H3, H13, H14, H15, I1, J1 a J6, L1 a L5, A4 (self-check do diagram-design) | regras que custaram rodadas em decks reais | IDs novos sem colisão; sem travessão |
| `vendor/diagram-design` para `0eeda75` (52 tipos, 82 modelos; o nosso é mais antigo, 290 arquivos diferem) | tipos novos que servem a deck (unit-grid, steps, arc-diagram, git-graph) | recopiar do upstream no commit fixado e rodar `security-audit`, não copiar do zip |

### Fica fora

- Modo B e Modo C: `extract_brand_kit.py`, `notion_assets.py`, `brandbook-modelo.md`, `templates/brandbook/`, `templates/branding/`, lições D7, E9, K1 a K11.
- Manutenção do bundle: `verify_bundle.py`, `playwright-cli.sh`, `upstreams.md`, `novidades.md`, `diagram-map.example.json` (o nosso `brand_gallery.py --brand` lê o `brand.json`).
- Skills do bundle que não servem a deck ou exigem decisão à parte: tasteskill, classics, react-bits, lenis, threejs-r3f, hairline, playwright-cli, web-design-guidelines. `higgsfield` gera mídia paga: fora sem decisão explícita do Caio. `algorithmic-art` (fundo generativo) fica como candidato da tarefa 3 se a análise dos decks mostrar uso.
- `frontend-slides/scripts/deploy.sh`: fora de propósito desde outubro (`vendor/SOURCES.md`).
