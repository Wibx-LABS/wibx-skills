# Glossário PRISMA

> Vocabulário canônico. Use os termos exatos abaixo em qualquer documentação, prompt ou conversa interna.

---

## Conceitos centrais

### Evidence Pack
Camada 1 da hierarquia de verdade. Coleção de evidência bruta observável (posts, comentários, transcrições, metadados) sobre uma pessoa ou arquétipo. Schema em `assets/01_pipeline_synthetic/schemas/evidence_pack.schema.json`. Toda persona PRISMA deriva de um Evidence Pack.

### Job JSON
Camada 2 da hierarquia. Interpretação controlada do Evidence Pack: agrupa sinais em `jobs_to_be_done`, `decision_criteria`, `frictions`, `objections`, `triggers`. Cada campo crítico carrega `evidence_refs` apontando para o Pack.

### Persona Sintética
Camada 3 da hierarquia. Expressão narrativa derivada do Job JSON. Pode reformular, simplificar, narrar — não pode adicionar fatos. Schema único usado tanto pelo pipeline single-persona quanto pelo multi-agente.

### Cena multi-agente
Camada 4 da hierarquia. Orquestração de N personas via 8 arquivos modulares (Story Board + Personas + Speaking Balance + Response Structure + Group Dynamics + Behavioral Guidelines + Decision Logic + Master Prompt).

---

## Mecanismos de qualidade

### Coverage Gate (Gate 1)
Validação automática de cobertura mínima do Evidence Pack: ≥10 posts, ≥10 comentários feitos, ≥3.000 caracteres, `identity_snapshot` preenchido. Implementado em `scripts/coverage_gate.py`.

### Decision Signals (Gate 2)
Validação de sinais mínimos no Job JSON: ≥3 critérios de decisão explícitos, ≥2 rejeições claras, ≥3 problemas recorrentes. Sem isso, persona não pode ser gerada.

### Traceability
Mecanismo de rastreabilidade da persona ao Job JSON: `traceability.fields_derived_from_job`, `fields_marked_decorative`, `fields_with_insufficient_evidence`. Permite auditoria reversa.

### Evidence Refs
Array em cada campo crítico do Job JSON apontando para `source_id`s ou `content_id`s do Evidence Pack. Sem `evidence_refs`, o campo não pode existir.

### Confidence
Marcador opcional (`low` / `medium` / `high`) em campos do Job JSON quando a evidência é fraca mas suficiente para sustentar a afirmação.

### Insufficient Evidence
Flag (`insufficient_evidence: true`) usada quando o campo não pode ser preenchido honestamente. Não significa erro — significa honestidade.

### Synthetic No Anchor
Status declarado (`status: "synthetic_no_anchor"` + `disclosure` obrigatório) para Evidence Packs feitos sem evidência real. Pipeline funciona normal, defensabilidade muda de tipo.

### Forbidden Phrases
Lista de expressões proibidas no output: "provavelmente", "tende a", "parece que", "em geral", "imagino que". Substituir por "com base nas evidências disponíveis…", "os dados indicam…", "não há evidência suficiente para…".

---

## Pipeline single-persona

### Signal
Algo que a pessoa afirma explicitamente, repete com frequência, rejeita claramente ou usa como critério de decisão. Não inferência.

### Source ID
Identificador único de cada item no Evidence Pack (`content_id`, `comment_id`). Usado para rastrear evidência em camadas superiores.

### Job-to-be-Done (JTBD)
Trabalho que a pessoa quer cumprir. Formulado como "When [SITUAÇÃO], I want to [AÇÃO], so I can [RESULTADO]". Categorias: functional, emotional, social, consumption.

### Decision Criterion
Padrão explícito que a pessoa usa para escolher entre opções. Cada um tem `priority` (low/medium/high/critical/non_negotiable) + `evidence_refs`.

### Friction
Problema recorrente explicitamente mencionado pela pessoa. Derivado de `explicit_problems` no Evidence Pack.

### Objection
Rejeição explícita. O que a pessoa **não** quer / não aceita. Derivado de `rejected_ideas`.

### Trigger
Evento ou situação que ativa decisão. Derivado de padrões observados na evidência.

### Language Signature
Conjunto de termos preferidos, termos rejeitados, e registro tonal. Captura como a pessoa **fala**, não só o que pensa.

### Readiness Check
Verificação no Evidence Pack indicando se ele está pronto para promoção: `has_identity`, `has_minimum_corpus`, `has_decision_signals`, `ready_for_job_json`.

---

## Pipeline multi-agente

### Story Board
Documento markdown com cenário, atores, tensão, contexto. Framework **3 ATC**.

### 3 ATC
Framework para Story Board: **A**tores, **T**ensão, **C**ontexto. Cada um detalhado em `assets/02_pipeline_simulation/01_story_board_guide.md`.

### Speaking Balance
Arquivo JSON que define quem fala quando, quanto, em qual fase. Inclui pesos por persona, fases nomeadas, ativação por tópico, fairness.

### Phase (fase)
Segmento temporal da simulação com `weight_overrides` específicos. Ex.: "Interrogation" (turnos 1-10) com Alex em 0.7.

### Activation Rule
Trigger por tópico (`topic:valuation`) que aumenta ou diminui prioridade de uma persona dinamicamente.

### Response Structure
Arquivo JSON que define o formato de cada resposta da simulação: `persona_block`, `status_block`, `next_move_block`, ordem, separadores, machine summary.

### Persona Block
Bloco de fala de uma persona: header, message, body_language, energy_level, emotional_tone, references_to_others.

### Status Block
Bloco de meta-informação: agreements até agora, disagreements, key_tensions, open_questions.

### Next Move Block
Bloco de orientação ao usuário: `suggested_user_actions`, `decision_checkpoint`, `confidence_level`.

### Machine Summary
Output JSON paralelo (opcional) para sistemas downstream consumirem o estado da simulação. Ex.: `decision_hint`, `top_risks`, `alex_patience_meter`.

### Group Dynamics
Arquivo JSON que define interação entre personas: tipos permitidos (agreement, disagreement, challenge, build_on, clarify, reframe), patterns textuais, conflict rules, coalitions, ping-pong.

### Coalition
Aliança entre 2+ personas contra o usuário ou contra outra persona. Permitida quando `coalition_rules.allow_coalitions: true`.

### Repair Move
Frase usada para descomprimir conflito alto sem resolver. Ex.: "Let's take a breath. Alex just wants to ensure the foundation is solid."

### Ping-Pong Rule
Limite de back-and-forth entre par de personas. Ex.: `max_back_and_forth_between_pair: 2`. Quando excedido, força ação (ex.: `force_focus_to_user`).

### Behavioral Guidelines
Arquivo JSON com `global_do` / `global_dont` para todas as personas + `persona_specific_rules` por persona + `adaptation_rules` por nível de expertise do usuário + `evidence_norms` + `user_state_adaptation`.

### Anti-Pattern
Comportamento conhecido a evitar. Listado em `behavioral_guidelines.anti_patterns`. Atualizar conforme bugs encontrados.

### Decision Logic
Arquivo JSON com `outcomes` (vereditos possíveis), `veto_rules`, `min_turns_before_decision`, `max_turns`, `evaluation_dimensions`, `min_scores_for_approval`, `fallback_if_no_consensus`.

### Outcome
Veredito final possível da simulação. Cada um tem `conditions` (objeto booleano) que precisa ser satisfeito.

### Veto
Poder de uma persona específica de bloquear um outcome. Definido em `veto_rules.personas_with_veto_power`. Tem dois níveis: `concern` (peso) e `blocker` (trava).

### Evaluation Dimension
Eixo numérico (`0-10`) avaliado durante a simulação. Ex.: `financial_discipline`, `operational_feasibility`. Mapeia para perspectiva de persona específica.

### Min Scores For Approval
Threshold numérico por dimension. Outcome só pode ser positivo se todos os scores mínimos forem atingidos.

### Fallback If No Consensus
Decisão default disparada se `max_turns` é atingido sem que `outcomes` sejam satisfeitos. Geralmente o outcome mais conservador.

### Master Prompt
Prompt único (markdown) que monta a simulação combinando os 8 arquivos. Usado no deploy em Google AI Studio, Claude Console ou ChatGPT GPT.

### AI Hint System
Mecanismo opcional na simulação: quando o usuário trava, oferece dica direcional curta (não solução).

### Post-Simulation Report
Relatório final ao término da simulação: análise comportamental do usuário, forças, fraquezas, sugestões de next-time, nota por dimension.

---

## Conceitos relacionados, externos

### Andrea Ridi method
Autor da metodologia *AI Negotiation Simulation* (12 etapas + 8 arquivos modulares) que PRISMA consolida na camada de orquestração multi-agente. Crédito em README.md.

### Jobs-to-be-Done (Clayton Christensen)
Framework de origem para a estrutura "When... I want to... So I can...". PRISMA usa como base do Job JSON.

### Outcome-Driven Innovation (Tony Ulwick / Strategyn)
Evolução do JTBD que decompõe qualquer job em 8 fases canônicas de execução. PRISMA usa como base do `job_map_template.md`.

### Job Executor
No Market Canvas, é a pessoa ou papel específico que tenta cumprir o job. Não confundir com cliente ou comprador — o executor pode ser diferente do pagante. Ex.: o executor de "manter pipeline trimestral previsível" é o VP de Vendas; o comprador da ferramenta pode ser o CRO.

### JOB MAP
Decomposição do job-to-be-done em 8 fases sequenciais: Define → Locate → Prepare → Confirm → Execute → Monitor → Modify → Conclude. Complementa o `job.json` (que captura decisão) revelando onde a fricção de execução acontece. Template em `assets/01_pipeline_synthetic/templates/job_map_template.md`.

### TAM / SAM / SOM
Total Addressable Market / Serviceable Available Market / Serviceable Obtainable Market. Estrutura padrão de market sizing no Market Canvas. Útil para validar se o segmento identificado tem massa crítica antes de gastar tempo construindo personas.

### Market Canvas
Template de fase opcional 0 do pipeline single-persona. Define Job Executor + Core Functional Job + TAM/SAM/SOM antes de coletar evidência individual. Use quando o alvo ainda não está identificado (ICP discovery). Template em `assets/01_pipeline_synthetic/templates/market_canvas_template.md`.

### Synthetic data (ML)
Conceito mais amplo de dados sintéticos em machine learning. PRISMA não é synthetic data no sentido ML — é synthetic *personas* defensáveis. Não use os termos como sinônimos.
