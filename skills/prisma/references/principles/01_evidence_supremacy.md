# 01 — Supremacia da evidência

> **Nada pode aparecer no Job JSON ou na Persona se não estiver suportado por evidência explícita.**

Este é o axioma fundador de PRISMA. Não é um conselho. Não é uma boa prática. É a regra que separa uma persona defensável de uma persona inventada.

---

## O que é evidência, neste repositório

Evidência é qualquer **artefato observável e citável** produzido pela pessoa (ou pelo grupo) sobre quem você está construindo a persona ou a simulação:

- Texto literal de posts, comentários, artigos, transcrições.
- Datas, plataformas, URLs, autores, contexto da publicação.
- Métricas associadas (likes, shares, views) quando disponíveis.
- Documentos públicos (whitepapers, sites, perfis).

**Não é evidência:**

- Inferência sobre motivação ("ela deve estar querendo X").
- Generalização baseada em arquétipo ("VCs costumam pensar Y").
- Resumo opinativo de comportamento ("ele é o tipo que…").
- Qualquer coisa precedida por "provavelmente", "tende a", "parece que".

---

## Como aplicar

Todo campo crítico no Job JSON e na Persona precisa carregar `evidence_refs`:

```json
{
  "decision_criteria": [
    {
      "criterion": "Aceita reuniões de 30min ou menos",
      "evidence_refs": ["content_id_4", "comment_id_12"]
    }
  ]
}
```

Se o campo não tem `evidence_refs`, ele não pode existir.

Se a evidência é fraca (ex.: 1 ocorrência isolada), marque:

```json
"confidence": "low"
```

Se a evidência é insuficiente, marque:

```json
"insufficient_evidence": true
```

E **pare** — não complete o campo "no melhor esforço".

---

## Por que isso importa

A tentação de "completar bonito" é a maior força gravitacional contra personas defensáveis. O LLM quer fechar a gestalt. O operador quer entregar rápido. O cliente quer um deliverable "completo".

O preço dessa tentação é cobrado depois: quando a persona vira input de uma campanha de marketing, de uma estratégia de vendas, de um treinamento de executivos — e desmorona porque foi construída sobre nada.

**Personas defensáveis falham menos no contato com a realidade. Personas interessantes falham mais.**

---

## Teste mental

Antes de incluir qualquer afirmação numa persona, responda:

> "Se um stakeholder cético me parar amanhã e perguntar **'de onde você tirou isso?'**, eu consigo apontar para uma fonte específica?"

Se a resposta é não — remova a afirmação. Não "amacie", não "qualifique" — remova.

---

## Relação com os outros axiomas

- [[02_defensible_over_interesting]] — supremacia da evidência é a operacionalização de "defensável > interessante".
- [[03_hierarchy_of_truth]] — só faz sentido falar em hierarquia se cada camada respeitar essa supremacia.
- [[04_anti_hallucination_gates]] — os gates são mecanismos que tornam violação deste axioma detectável e bloqueável.
