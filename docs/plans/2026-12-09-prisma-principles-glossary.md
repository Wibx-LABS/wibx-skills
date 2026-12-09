# PRISMA: princípios e glossário entram na skill

O repo Wibx-LABS/PRISMA vai ser apagado; a skill `prisma` já tinha prompts, schemas, templates,
playbooks e o validator. Faltavam os 4 princípios (`00_principles/`) e o glossário (`06_glossary.md`).

Descartado: trazer o exemplo `03_examples/nutriloop_negotiation`. Cenário, personagens e arquivos
originais são de Andrea Ridi (AI GPT Universe, Lesson #10) e este repo é público. O exemplo fica no
backup do repo PRISMA, fora do git.

- [x] Copiar princípios para `skills/prisma/references/principles/` e glossário para
  `skills/prisma/references/glossary.md`, com caminhos ajustados para a estrutura da skill.
  O que saiu: todos os caminhos citados existem na skill; texto dos princípios mantido como estava,
  menos a frase dos validators (só existe `scripts/coverage_gate.py`).
- [x] Apontar os arquivos na SKILL.md, logo abaixo dos axiomas; reempacotar `packages/prisma.skill`.
