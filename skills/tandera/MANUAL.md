# Manual: Tandera

---

#### 🇺🇸 English
**What it does:**
The Olho de Tandera family (WIBX LABS) for visibility in search and in AI answers, as one skill with four modes:
- **Audit:** GEO/AEO readiness score for any site (AI bot policy in robots.txt, schema, llms.txt, own narrative). `scripts/audit.sh`, curl only, ~15 s.
- **Presence:** real share of voice in ChatGPT, AI Overviews, Gemini, Meta AI, Perplexity and Copilot, with repeated runs (n≥5) and a map of cited sources.
- **Content:** LLM-citable content for Wibx properties ("what is" page, FAQ, institutional narrative) behind the mandatory WBX compliance gate.
- **SEO:** crawls **every** page of a build folder or sitemap with `scripts/audit.py` (stdlib only) and **fixes** what it finds in the repo, on a branch, through the repo's gates. 76% of pages cited in AI Overviews rank top-10 organically.

**Single source of truth:** bot policy, gotchas, WBX compliance and the query pack each live in one file under `references/`; modes point to them instead of copying. The compliance file holds no list: it says how to read the rule in Maestro, and the skill stops without it. The `sexy-copy` skill uses the same file in Wibx mode.

**Usage:**
"audit wibx.io for GEO", "does our brand show up in ChatGPT?", "write a citable FAQ", "audit and fix this site's SEO", or `bash scripts/audit.sh wibx.io` / `python3 scripts/audit.py dist`.

---

#### 🇧🇷 Português
**O que faz:**
A família Olho de Tandera (WIBX LABS) para visibilidade em busca e nas respostas de IA, numa skill só com quatro modos:
- **Auditoria:** nota de prontidão GEO/AEO de qualquer site (política de bots de IA no robots.txt, schema, llms.txt, narrativa própria). `scripts/audit.sh`, só curl, ~15 s.
- **Presença:** share of voice real em ChatGPT, AI Overviews, Gemini, Meta AI, Perplexity e Copilot, com runs repetidos (n≥5) e mapa de fontes citadas.
- **Conteúdo:** conteúdo citável por LLMs para propriedades Wibx (página "o que é", FAQ, narrativa institucional) com o gate de compliance WBX obrigatório.
- **SEO:** varre **todas** as páginas do build ou do sitemap com `scripts/audit.py` (só stdlib) e **corrige** no repo, numa branch, passando pelos gates. 76% das páginas citadas em AI Overviews estão no top-10 orgânico.

**Fonte única:** política de bots, gotchas, compliance WBX e pack de queries ficam cada um num arquivo de `references/`; os modos apontam para eles em vez de copiar. O arquivo de compliance não traz a lista: diz como ler a regra no Maestro, e sem ela a skill para. A skill `sexy-copy` usa o mesmo arquivo no modo Wibx.

**Uso:**
"audita o GEO do wibx.io", "a marca aparece no ChatGPT?", "escreve um FAQ citável", "audita e corrige o SEO do site", ou `bash scripts/audit.sh wibx.io` / `python3 scripts/audit.py dist`.

**Substitui:** `tandera-audit`, `tandera-sov`, `tandera-conteudo` e `seo-geo` (que viraram os quatro modos).
