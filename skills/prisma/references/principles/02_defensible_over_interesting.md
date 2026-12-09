# 02 — Defensável precede interessante

> **Uma persona boa não é a mais interessante. É a mais defensável.**

Este é o critério estético-político de PRISMA. Existem dois mundos possíveis para uma persona sintética:

| Persona interessante | Persona defensável |
|---|---|
| Tem narrativa redonda | Tem evidência atrás de cada afirmação |
| Soa "real" no primeiro contato | Soa um pouco crua, com lacunas explicitadas |
| Vale 15 minutos de oohs e aahs | Vale meses de uso operacional |
| Convence o cliente no kickoff | Convence o oncall às 3 da manhã quando a campanha estourar |
| Carrega arquétipo (a CEO obstinada, o engenheiro cético) | Carrega evidência (esses 17 posts, esses 12 comentários, essa thread) |
| Quebra no contato com dados reais | Aguenta auditoria externa |

PRISMA escolhe o segundo mundo. Sempre.

---

## A tentação

A pressão para ser interessante é constante:

- O cliente quer um deliverable "vivo".
- O LLM quer fechar a gestalt e gera adornos.
- O operador quer entregar rápido e o adorno é o caminho mais curto.
- O time de marketing quer um slide bonito para apresentar.

Cada uma dessas pressões é legítima — e nenhuma vence o axioma. Em PRISMA, o critério de aceite é: **se um stakeholder cético pedir a fonte de qualquer linha da persona, a fonte existe e está rastreável**.

---

## Como operacionalizar

Quando você (humano ou IA) estiver para incluir um campo "que daria um charme" na persona, faça três perguntas:

1. **Tem evidência específica?** Se não → fora.
2. **A evidência sustenta a afirmação na intensidade em que você está afirmando?** Um comentário casual sobre uma reunião chata não sustenta "ela odeia reuniões longas".
3. **Esse charme é decorativo ou operacional?** Se for decorativo (não muda o uso real da persona), corte. Decoração é o vetor principal de descrédito quando a persona é desafiada.

---

## Sinal de que você está cedendo

Você sabe que cedeu à tentação do interessante quando:

- A persona tem mais campos preenchidos do que evidência justifica.
- Há frases proibidas no output ("provavelmente", "tende a", "parece que").
- A persona soa "típica de" alguém em vez de ser **aquela pessoa específica**.
- Stakeholders dizem coisas como "ela é tão real!" antes de "ela é tão útil".

---

## Custo de oportunidade explícito

Aceitar este axioma significa:

- Entregar personas que parecem mais "secas" no primeiro contato.
- Recusar pedidos do tipo "completa o que falta no melhor esforço".
- Ter campos vazios ou marcados `insufficient_evidence: true` sem se desculpar.
- Demorar mais na coleta de evidência (que é o trabalho real, e não a redação da persona).

Esse custo é o preço de não ter que reconstruir tudo daqui a 3 meses quando a persona não sobreviver ao primeiro confronto com a realidade.

---

## Relação com os outros axiomas

- [[01_evidence_supremacy]] — defensabilidade é a saída direta da supremacia da evidência.
- [[03_hierarchy_of_truth]] — a hierarquia é a arquitetura que garante a defensabilidade.
- [[04_anti_hallucination_gates]] — os gates são as cancelas que impedem o interessante de virar persona.
