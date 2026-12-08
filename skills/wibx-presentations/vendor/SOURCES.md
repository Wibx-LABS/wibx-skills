# Vendor: origem de cada pasta

Cópias fiéis dos plugins/skills que o pacote apthtml carrega, trazidas para dentro do pacote
em vez de instaladas como plugin (decisão de 2026-09-24: sem dependência de marketplace de
terceiro; atualização é manual, recopiando). Todas MIT, licença na própria pasta.
`security-audit` rodado em cada repo em 2026-09-24: 0 achados no que foi copiado (só MEDIUMs
nos workflows de CI do upstream, que não vêm junto).
`ai-website-cloner/` entrou em 2026-10-21 (cópia do pacote creativecode, Matheus DOMM, conferida
contra o upstream): `security-audit` rodado no clone, 0 achados nos 5 arquivos copiados (só markdown;
os CRITICAL/HIGH do `npm audit` são do projeto Next.js do template, que não vem junto).
`diagram-design/` foi atualizado em 2026-12-08 de `dc1ace47` para `0eeda75`: `security-audit` rodado no clone em `0eeda75` e na pasta copiada, 0 achados na pasta copiada
(os HIGH de padrão são fixtures e utilitários de teste do `scripts/` da raiz do upstream, os MEDIUM são do `auto-bump.yml`; nada disso vem junto). Os scripts novos da pasta
(`export_png.py`, `export_svg.py`, `verify_geometry.py`, `plantuml_extract.py`) foram lidos: só stdlib, sem rede, sem `eval`/`exec`/`subprocess`; só o `export_png.py` importa Playwright
(não instalar nem rodar no fluxo do deck). Antes da troca a pasta só diferia do upstream no `LICENSE` acrescentado, mantido.

| Pasta | Origem | Commit | Recorte |
|---|---|---|---|
| `frontend-slides/` | github.com/zarazhangrui/frontend-slides `plugins/frontend-slides/skills/frontend-slides` | `9906a34d640d2111f724544cbc50f7f130569ae1` | **sem `scripts/deploy.sh`** (publica na Vercel e faz `npm install -g`; o SKILL.md da skill já proíbe) |
| `diagram-design/` | github.com/cathrynlavery/diagram-design `skills/diagram-design` | `0eeda75a708f419560d5e032693618bb9954f17b` | inteiro, mais o `LICENSE` da raiz do upstream (não vem dentro de `skills/diagram-design`; idêntico em `dc1ace47` e `0eeda75`); `assets/` é a galeria dos 90 modelos (52 tipos; eram 61 modelos em 41 tipos em `dc1ace47`) |
| `gsap-skills/` | github.com/greensock/gsap-skills `skills/` | `aed9cfd3277740755f6bfc1155c7aa645403b760` | só `gsap-core`, `gsap-timeline`, `gsap-plugins`, `gsap-performance` |
| `taste-skill/design-taste-frontend/` | github.com/Leonxlnx/taste-skill `skills/taste-skill` | `c184364c58658b2f131b4ae8bd3d206cabb3deee` | inteiro |
| `taste-skill/high-end-visual-design/` | idem, `skills/soft-skill` | idem | inteiro |
| `taste-skill/redesign-existing-projects/` | idem, `skills/redesign-skill` | idem | inteiro |
| `ai-website-cloner/` | github.com/JCodesMore/ai-website-cloner-template `.agents/skills/clone-website` + `LICENSE` | `ee3f5a2f31fd549b9593fa4f7cf6d2955ee593bb` (HEAD do main em 2026-10-21; os 3 arquivos da skill não mudam desde `cb2cc05`) | só markdown da skill clone-website; o projeto Next.js não vem. `README.md` **não é do upstream** (escrito no pacote creativecode, Matheus DOMM); `SKILL.md`, `references/` e `LICENSE` são idênticos ao upstream |
| `frontend-design/` | pacote apthtml (skill da Anthropic, `LICENSE.txt`) | n/a | inteiro |

Para atualizar: clonar o upstream, rodar `security-audit`, recopiar a pasta e trocar o commit aqui.
