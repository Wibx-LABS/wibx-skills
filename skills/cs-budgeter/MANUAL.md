# Manual: CS Budgeter Skill

---

#### 🇺🇸 English
**What it does:**
The method for calculating and validating Wibx campaign budgets for the CS team: the order of the steps, the different debit base per mechanic (Indica+ charges max 24h reward × campaign days; Play charges the whole campaign total), the balance check, the comparison with past campaigns and the approval. It stores no numbers: quote, fee and reward are read on the day, from Maestro or from the user. Outputs the ready-to-paste line for the balance-request card.

**Key Features:**
- **No Remembered Numbers:** Every value carries its source and timestamp. No source, no math: the skill asks.
- **Maestro First:** With the Maestro connector, reads past campaigns, the monthly scoreboard and the budget proposals Maestro calculated. Without it, asks the user for today's values.
- **Per-Mechanic Debit Base:** Encodes the classic trap — Indica+ and Play are billed on different bases.
- **Fee Applied Both Ways:** Registers `target / (1 + fee)` with today's fee, showing the math in both directions.
- **History Validation, Mandatory:** Compares against 2–3 similar past campaigns before approving a number.
- **Balance Check as a Blocker:** Budget above the wallet's free balance blocks; low balance raises an alert.
- **Approval Rules:** Prior validation with the designated approvers; a reward outside the current standard needs explicit sign-off.

---

#### 🇧🇷 Português
**O que faz:**
O método para calcular e validar budget de campanhas Wibx para o time de CS: a ordem dos passos, a base de débito de cada mecânica (Indica+ cobra recompensa máxima em 24h × dias; Play cobra o total da campanha), a conferência de saldo, a comparação com o histórico e a aprovação. Não guarda número: cotação, taxa e recompensa são lidas no dia, no Maestro ou com a pessoa. Entrega a linha pronta para o card de Solicitação de saldo.

**Principais Recursos:**
- **Nenhum Número de Memória:** Cada valor sai com fonte e data/hora. Sem fonte não há conta: a skill pergunta.
- **Maestro Primeiro:** Com o conector do Maestro, lê as campanhas da marca, o placar do mês e as propostas de verba que ele calculou. Sem ele, pede os valores do dia.
- **Base de Débito por Mecânica:** Codifica a pegadinha clássica — Indica+ e Play são cobradas em bases diferentes.
- **Taxa Conferida nos Dois Sentidos:** Cadastra `alvo ÷ (1 + taxa)` com a taxa do dia e mostra a conta de ida e volta.
- **Validação Histórica Obrigatória:** Compara com 2–3 campanhas parecidas antes de aprovar um número.
- **Saldo Como Bloqueio:** Budget acima do saldo livre da carteira bloqueia; saldo baixo vira alerta.
- **Regras de Aprovação:** Validação prévia com os aprovadores designados; recompensa fora do padrão vigente exige aprovação explícita.
