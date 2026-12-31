---
name: tandera
description: >-
  Família Olho de Tandera (WIBX LABS): visibilidade em busca e em IAs, em quatro modos.
  AUDITORIA: nota GEO/AEO de qualquer site (robots.txt e bots de IA, schema, llms.txt,
  narrativa própria) com audit.sh. PRESENÇA: share of voice real da marca em ChatGPT, AI
  Overviews, Gemini, Meta AI, Perplexity e Copilot, com runs repetidos e mapa de fontes.
  CONTEÚDO: conteúdo citável por LLMs para propriedades Wibx (página "o que é", FAQ) com gate
  de compliance WBX. SEO: auditar todas as páginas do build ou sitemap com audit.py e corrigir
  no código (meta, canonical, hreflang, JSON-LD, SPA sem prerender, sitemap). Use quando
  pedirem para auditar site, avaliar GEO/AEO, medir presença em LLMs ou ciclo de SoV, escrever
  conteúdo para aparecer em IA, corrigir o framing da marca nas IAs, otimizar ou corrigir SEO,
  meta tags, schema, "por que não aparecemos no Google". Copy de venda é a sexy-copy.
---

# Tandera: visibilidade em busca e em IAs

Metodologia **Olho de Tandera** (WIBX LABS). Um modo por pergunta; cada modo tem o seu
arquivo em `references/`. **Leia o arquivo do modo inteiro antes de agir.**

| Pergunta | Modo | Arquivo |
|---|---|---|
| "Qual a nota GEO/AEO do site?" / política de bots de IA | **auditoria** | `references/auditoria.md` |
| "A marca aparece no ChatGPT, Perplexity, Meta AI?" | **presença** (Bloco P do score) | `references/presenca.md` |
| "Escreve a página 'o que é' / FAQ citável / corrige o framing" | **conteúdo** (gate de compliance WBX) | `references/conteudo.md` |
| "Corrige o SEO de todas as páginas, no código" | **SEO** (executor) | `references/seo.md` |

Pedido que cruza modos segue esta ordem: **auditoria → SEO** (corrigir o técnico) **→
conteúdo** (narrativa citável) **→ presença** (medir o efeito). O score final da auditoria
soma os 75 pontos automáticos com os 25 do modo presença.

## Fonte única (cada regra vive num arquivo só)

| Arquivo | O que define | Quem usa |
|---|---|---|
| `references/robots_txt_para_geo.md` | política de bots por categoria (treino, search, user-fetch) | auditoria, SEO (`audit.sh`, `audit.py`) |
| `references/gotchas_2026.md` | 13 gotchas empíricos; ler antes de interpretar qualquer relatório | auditoria, SEO |
| `references/compliance_wbx.md` | como ler a regra de compliance no Maestro e o gate antes de entregar (a lista não mora aqui) | conteúdo; também o modo Wibx da skill `sexy-copy` |
| `references/prompts_wibx.md` | pack de queries reais (famílias A-G) com framing-alvo | presença, conteúdo |
| `references/template_relatorio_mensal.md` | relatório mensal de SoV | presença |
| `references/seo_checklist.md`, `references/seo_stacks.md` | itens de SEO técnico e onde corrigir por stack | SEO |

Não copie regra de um arquivo para outro: aponte para ele. Mudou a política de bots, muda só o
arquivo de origem. O compliance muda no Maestro, nunca aqui.

## Scripts

- `scripts/audit.sh <domínio>`: score T/G/C (75 pts) via curl, ~15 s. Só `bash` e `curl`.
- `scripts/audit.py <pasta-de-build | URL> [--max N]`: auditoria por página, só stdlib. Exit 1
  quando há ERROR, então serve de gate.

## Regras que valem para todos os modos

- Site que bloqueia clientes não-browser ("🚫 NÃO AUDITÁVEL via curl", 403): não existe score
  válido. Registre e siga `references/gotchas_2026.md` §1; nunca estime.
- Rating técnico não prevê visibilidade: ~84% das citações de IA vêm de terceiros. Diga isso
  ao entregar qualquer nota.
- Conteúdo público Wibx passa pelo gate de `references/compliance_wbx.md` (sem o documento do
  Maestro, pare e peça) e sai marcado
  "⚠ requer revisão humana antes de publicar".
- Correção em código segue a regra de branch/PR do repo do site; nunca direto na main.
