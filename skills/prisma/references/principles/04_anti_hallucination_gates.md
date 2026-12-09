# 04 — Gates anti-alucinação

> **Cada ponto de promoção entre camadas tem um gate. Se o gate não passa, a promoção não acontece.**

Os três axiomas anteriores são princípios. Este axioma é a engenharia que os torna executáveis.

---

## Os gates de PRISMA

### Gate 1 — Cobertura mínima do Evidence Pack

Antes de promover Evidence Pack para Job JSON, valide:

- **Posts**: ≥ 10
- **Comentários feitos pela pessoa**: ≥ 10
- **Corpus textual total**: ≥ 3.000 caracteres
- **Identity snapshot**: preenchido
- **Pelo menos 1 fonte externa** (se a pessoa tem presença além de uma única plataforma)
- **Metadados completos**: data, plataforma, URL, tipo

Se qualquer item falhar:

```json
{
  "status": "needs_review",
  "ready_for_job_json": false
}
```

E **pare**. Não é diplomático "fazer o que dá com o que tem" — o gate existe porque abaixo dele a persona não é estatisticamente defensável.

### Gate 2 — Decision signals mínimos para Job JSON

Antes de promover Job JSON para Persona, valide:

- ≥ 3 critérios de decisão explícitos
- ≥ 2 rejeições claras
- ≥ 3 problemas recorrentes

Sem esses sinais, o Job JSON é apenas um agrupamento de tópicos — não é uma descrição de **como a pessoa decide**. E Persona derivada disso é decorativa.

### Gate 3 — Rastreabilidade na Persona

Antes de entregar a Persona, valide:

- Cada campo crítico (motivações, push factors, decision triggers, red flags) tem correspondência rastreável no Job JSON.
- Nenhum campo da Persona introduz fato, desejo ou medo ausente no Job JSON.
- Nenhuma frase proibida está presente.
- Nenhum adjetivo psicológico ("ansiosa", "narcisista", "burnout") aparece sem evidência comportamental rastreável.

### Gate 4 — Consistência da Cena multi-agente

Antes de promover Personas para Cena, valide:

- Cada regra de veto no `decision_logic.json` rastreia para um critério da persona correspondente.
- Cada padrão de interrupção no `speaking_balance.json` rastreia para um padrão comportamental na persona.
- Os triggers de ativação por tópico (`topic:X`) batem com áreas de expertise/foco declaradas.
- O Story Board não introduz fatos sobre personas que não estejam nos `persona.json`s.

---

## O comportamento esperado quando um gate bloqueia

1. **Não silenciosamente avance**. Não "complete o que dá".
2. **Diga ao usuário qual gate bloqueou** e por quê.
3. **Indique o que falta** para o gate passar (ex.: "preciso de 4 comentários a mais para atingir cobertura mínima").
4. **Ofereça caminhos honestos**: (a) coletar mais evidência, (b) declarar persona como sintética-sem-âncora ([[03_hierarchy_of_truth]] — exceção honesta), (c) reduzir o escopo da persona para o subconjunto que a evidência sustenta.

---

## Bloqueio automático

Algumas condições disparam **bloqueio total**:

- Corpus < mínimo + ausência de declaração `synthetic_no_anchor`.
- Sinais contraditórios sem evidência dominante (sem >60% de prevalência de um lado).
- Decisões inferidas sem nenhum `evidence_ref`.
- Persona contém adjetivo clínico (depressão, ansiedade, TDAH) sem laudo declarado pelo próprio indivíduo.
- Persona é de figura pública identificável sem consentimento documentado de uso.

Bloqueio total significa: você (humano ou IA) **não entrega a persona**. Você entrega o relatório de bloqueio.

---

## Validação automatizável

PRISMA inclui validators em `scripts/` (hoje só o `coverage_gate.py`, do pipeline single-persona). Eles checam:

- Conformidade ao schema JSON.
- Presença de `evidence_refs` em campos críticos.
- Ausência de frases proibidas.
- Cobertura mínima.
- Rastreabilidade entre camadas (sample-based).

Rode os validators antes de cada handoff. Se o validator falha, a entrega não acontece.

---

## Por que gates, e não "guidelines"

Guidelines são violadas sob pressão. Gates não — eles param o processo. A diferença operacional é enorme:

- Guideline: "evite alucinar" → o operador faz o que dá.
- Gate: "se cobertura < 10 posts, pare" → o operador para.

Engenheiros que constroem sistemas de IA confiáveis sabem disso. A diferença entre um pipeline robusto e um pipeline frágil é quantos gates ele tem entre input e output.

---

## Relação com os outros axiomas

- [[01_evidence_supremacy]] — os gates são as cancelas que defendem a supremacia.
- [[02_defensible_over_interesting]] — sem gates, a tentação do interessante vence sempre.
- [[03_hierarchy_of_truth]] — os gates ficam exatamente nos pontos de promoção entre camadas.
