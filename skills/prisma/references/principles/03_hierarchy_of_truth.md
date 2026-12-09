# 03 — Hierarquia de verdade

> **Nada sobe se não existir abaixo.**

PRISMA opera sobre quatro camadas, cada uma sustentada pela anterior. A regra de promoção entre camadas é dura: **uma camada só pode conter o que foi derivado da camada imediatamente abaixo**. Nada pode "aparecer do nada" numa camada superior.

```
┌─────────────────────────────────────────────────┐
│  4. CENA MULTI-AGENTE  (orquestração)           │
│     speaking_balance, group_dynamics,           │
│     decision_logic, response_structure,         │
│     behavioral_guidelines                       │
└─────────────────────────────────────────────────┘
              ↑ derivado de
┌─────────────────────────────────────────────────┐
│  3. PERSONA SINTÉTICA  (expressão)              │
│     persona.json — perfil acionável             │
└─────────────────────────────────────────────────┘
              ↑ derivado de
┌─────────────────────────────────────────────────┐
│  2. JOB JSON  (interpretação controlada)        │
│     critérios de decisão, jobs-to-be-done,      │
│     fricções, objeções, gatilhos                │
└─────────────────────────────────────────────────┘
              ↑ derivado de
┌─────────────────────────────────────────────────┐
│  1. EVIDENCE PACK  (verdade bruta)              │
│     identity, content, comments, signals        │
│     — tudo com source_id, data, URL             │
└─────────────────────────────────────────────────┘
```

---

## Regra de promoção

### Camada 1 → 2 (Evidence Pack → Job JSON)

- Cada critério de decisão no Job JSON precisa de pelo menos um `source_id` apontando para uma evidência no Pack.
- Cada job-to-be-done precisa ser justificável por padrões repetidos na evidência (não por inferência de motivação).
- Cada objeção/fricção precisa ter rejeição explícita rastreável na evidência.

### Camada 2 → 3 (Job JSON → Persona)

- A Persona pode **traduzir** o Job JSON em linguagem narrativa, simplificar, organizar.
- A Persona **não pode** adicionar fatos novos, desejos novos, medos novos.
- Se um campo da Persona não tem correspondente no Job JSON, ele não pode existir.

### Camada 3 → 4 (Persona → Cena multi-agente)

- As regras de orquestração (quem fala quando, quem pode vetar, qual critério de decisão dispara veto) precisam ser consistentes com o Job JSON da persona.
- Se Alex Pierce no Job JSON tem "exige clareza sobre 30% IRR", então no `decision_logic.json` ela precisa ter veto rule baseado em IRR.
- Se uma persona não tem padrão de interrupção no Job JSON, ela não pode ter `can_interrupt: true` no `speaking_balance.json` sem justificativa.

---

## Por que não pular camadas

A tentação é grande: alguém te dá um briefing de 1 página e pede "uma simulação de board meeting". Pular para a Camada 4 direto parece eficiente.

Não é. O resultado é:

- Personas que quebram personagem porque não têm Job JSON consistente atrás.
- Decisões da simulação que não fazem sentido porque o `decision_logic` foi inventado sem critério evidencial.
- Operadores que não conseguem auditar por que a simulação chegou no veredito X em vez de Y.
- Stakeholders que perdem confiança no instrumento.

Pular camadas é a forma mais rápida de transformar PRISMA em "geração de personagens fofos com adornos de simulação".

---

## Como detectar violação

Você sabe que alguém pulou camada quando:

- Há campos na Persona que não rastreiam para nenhum campo no Job JSON.
- Há regras no `decision_logic.json` que não rastreiam para nenhum critério na Persona.
- Há comportamentos no `behavioral_guidelines.json` que contradizem a Persona declarada.
- O Story Board tem detalhes do enredo que ninguém pode justificar com fato.

Cada uma dessas violações é um vetor de erro futuro. Bloqueie no momento da detecção.

---

## A exceção honesta: persona sintética sem âncora declarada

Há casos em que você quer uma persona sintética sem evidência real (ex.: cliente quer treinar vendedores para um perfil hipotético de comprador que ainda não existe no mercado).

Nesses casos, PRISMA aceita — **desde que** o Evidence Pack esteja explicitamente marcado:

```json
{
  "evidence_pack_id": "synth-2026-001",
  "status": "synthetic_no_anchor",
  "disclosure": "Este pack contém evidência sintética declarada, não rastreável a pessoa real. Não use a persona resultante como input de decisão sobre indivíduos reais."
}
```

O pipeline funciona igual. A defensabilidade muda de tipo: agora é defensável dizer "esta é uma persona sintética declarada", em vez de "esta persona é fiel ao indivíduo X".

---

## Relação com os outros axiomas

- [[01_evidence_supremacy]] — a hierarquia é a arquitetura espacial da supremacia da evidência.
- [[02_defensible_over_interesting]] — a hierarquia é o que torna a defensabilidade operável.
- [[04_anti_hallucination_gates]] — os gates ficam nos pontos de promoção entre camadas.
